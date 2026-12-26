"""
Coin Paper Bot — Tur 3: 4 saatlik trend takibi, 28 günlük ileri test (sanal 100$).

Strateji (backtest/RESULTS_htf.md ve backtest/RESULTS_robust.md ile seçildi):
  - En likit 30 USDT coini (24s hacme göre), 4 saatlik mumlar
  - LONG : EMA20, EMA100'ü yukarı keser   ·   SHORT: EMA20, EMA100'ü aşağı keser
  - Stop : 3 × ATR(14, 4s)  (%3–%25) · +1R kâra geçince başabaş, sonra fiyatı 4 ATR geriden izler · sabit kâr hedefi yok
  - Çıkış: ters kesişme ya da stop
  - İşlem başına bakiyenin %1'i risk · pozisyon başına ve toplamda en fazla 3x · en fazla 5 pozisyon

Bot 5 dakikada bir çalışır: stop'ları 15 dakikalık mumlarla izler, giriş/çıkış sinyallerini 4 saatlik mum kapanışında değerlendirir.
Gerçek emir YOKTUR. Vadeli komisyonu (%0.05), kayma (%0.1), funding ve likidasyon simüle edilir.
"""
import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta

import strategy as S

# 26.12.2026: kullanıcı isteğiyle işlem başına risk %1 → %20 (pozisyon başına 3x sınırı aynen geçerli)
P = dict(S.DEFAULTS, MAX_POSITIONS=5, RISK=0.20, MAX_LEV=3.0, STOP_ATR=3.0, STOP_MIN=0.03, STOP_MAX=0.25,
         TRAIL_ATR=4.0, exit_mode="trail", COOLDOWN_MIN=240)
EMA_F, EMA_S = 20, 100
TOP_N = 30
BENCH = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
DURATION_DAYS = 28
MIN_QUOTE_VOL = 5_000_000
H4 = 4 * 3600_000
STABLE = {"USDC", "FDUSD", "TUSD", "BUSD", "DAI", "USDP", "EUR", "AEUR", "USDE", "XUSD", "RLUSD", "BFUSD",
          "PAXG", "XAUT", "USD1", "EURI", "UST", "USTC", "PYUSD", "GBP", "TRY", "BRL", "U"}


# Binance'in tokenize hisse/ETF ürünleri (bStocks) — kripto değil, borsa saatlerine bağlı; taranmaz
TOKENIZED = {"SOXSB", "SOXLB", "TQQQB", "SQQQB", "MUUB"}


def is_stable(x):
    """Fiyatı 1$ civarında sabit duran coin (listede olmasa bile): son 30 günde %3'ten az oynamış ve ~1$."""
    c = x["c"][-180:]
    return 0.97 <= c[-1] <= 1.03 and max(c) / min(c) < 1.03

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "state.json")
TRADES = os.path.join(HERE, "trades.csv")
EQUITY = os.path.join(HERE, "equity.csv")
SVG = os.path.join(HERE, "equity.svg")
README = os.path.join(HERE, "README.md")
TR = timezone(timedelta(hours=3))
API = "https://data-api.binance.vision/api/v3"
FAPI = "https://fapi.binance.com/fapi/v1"


# ---------------- Veri ----------------
def http_json(url, tries=3, timeout=20):
    last = None
    for _ in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "coin-paper-bot"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            last = e
            time.sleep(1.5)
    raise last


def funding_rates():
    try:
        return {x["symbol"]: float(x["lastFundingRate"]) for x in http_json(f"{FAPI}/premiumIndex", tries=1, timeout=8)}
    except Exception as e:
        print(f"[bilgi] vadeli funding verisi alınamadı, sabit oran kullanılacak: {e}", file=sys.stderr)
        return None


def universe(perps):
    out = []
    for t in http_json(f"{API}/ticker/24hr"):
        sym = t["symbol"]
        if not sym.endswith("USDT") or not sym.isascii():
            continue
        base = sym[:-4]
        if base in STABLE or base in TOKENIZED or base.endswith(("UP", "DOWN", "BULL", "BEAR")):
            continue
        if perps is not None and sym not in perps:
            continue
        if float(t["quoteVolume"]) < MIN_QUOTE_VOL or time.time() * 1000 - int(t["closeTime"]) > 3600_000:
            continue
        out.append((float(t["quoteVolume"]), sym, float(t["priceChangePercent"])))
    out.sort(reverse=True)
    return {sym: chg for _, sym, chg in out[:TOP_N]}


def klines(symbol, interval, limit):
    rows = http_json(f"{API}/klines?symbol={urllib.parse.quote(symbol)}&interval={interval}&limit={limit}")
    return [{"t": int(r[0]), "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": float(r[4]),
             "close_t": int(r[6])} for r in rows]


def fetch(symbols, interval, limit):
    def one(sym):
        try:
            return sym, klines(sym, interval, limit)
        except Exception as e:
            print(f"[uyarı] {sym} {interval}: {e}", file=sys.stderr)
            return sym, None
    with ThreadPoolExecutor(max_workers=12) as ex:
        return {s: k for s, k in ex.map(one, symbols) if k}


# ---------------- Telegram ----------------
TG_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
TG_CHAT = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
EVENTS = []          # bu çalıştırmada olan işlemler; değerlemeden sonra tek seferde gönderilir


def telegram(text):
    """Telegram'a mesaj gönderir. Ayarlı değilse ya da hata olursa sessizce geçer (bot durmaz)."""
    if not TG_TOKEN or not TG_CHAT:
        return False
    try:
        body = urllib.parse.urlencode({"chat_id": TG_CHAT, "text": text, "disable_web_page_preview": "true"}).encode()
        req = urllib.request.Request(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage", data=body)
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read().decode()).get("ok", False)
    except Exception as e:
        print(f"[uyarı] Telegram gönderilemedi: {type(e).__name__}", file=sys.stderr)
        return False


def event_text(e, eq):
    if e.get("risk_change"):
        return (f"⚙️ Risk ayarı değişti: işlem başına %1 → %{P['RISK']*100:.0f}\n"
                f"Bakiye: {eq:.2f}$ · Yeni işlemler daha büyük açılacak (pozisyon başına en fazla {P['MAX_LEV']:.0f}x).")
    coin = e["coin"].replace("USDT", "")
    if e["action"] == "AÇ":
        icon = "🟢" if e["side"] == "LONG" else "🔴"
        return (f"{icon} {e['side']} açıldı — {coin}\n"
                f"Fiyat: {e['price']:.6g} · Pozisyon: {e['notional']:.2f}$ ({e['lev']}x)\n"
                f"Stop: {e['stop']:.6g} (%{e['stop_pct']:.1f} uzakta)\n"
                f"Bakiye: {eq:.2f}$")
    icon = "✅" if e["pnl"] > 0 else "❌"
    return (f"{icon} {coin} {e['side']} kapandı — {e['reason']}\n"
            f"Çıkış: {e['price']:.6g} · Net: {e['pnl']:+.2f}$\n"
            f"Bakiye: {eq:.2f}$")


# ---------------- Kayıt ----------------
def fmt_time(ms, f="%d.%m %H:%M"):
    return datetime.fromtimestamp(ms / 1000, TR).strftime(f)


def append_csv(path, header, row):
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerow(row)


def log_trade(s, ts, sym, action, price, pos, reason, net):
    append_csv(TRADES, ["zaman_tr", "coin", "işlem", "yön", "kaldıraç", "fiyat", "pozisyon_usd", "teminat_usd",
                        "sebep", "net_kar_zarar_usd"],
               [fmt_time(ts), sym, action, pos["side"], f"{pos['lev']:.1f}x", f"{price:.8g}",
                f"{pos['notional']:.2f}", f"{pos['margin']:.2f}", reason, "" if net is None else f"{net:.2f}"])
    s["log"].append({"t": ts, "coin": sym, "action": action, "side": pos["side"], "lev": round(pos["lev"], 1),
                     "price": price, "notional": round(pos["notional"], 2), "reason": reason,
                     "pnl": None if net is None else round(net, 2)})
    EVENTS.append(dict(s["log"][-1], stop=pos["stop"], stop_pct=abs(pos["stop"] / pos["entry"] - 1) * 100))


# ---------------- Çalıştırma ----------------
def run():
    EVENTS.clear()
    t = int(time.time() * 1000)
    s = json.load(open(STATE)) if os.path.exists(STATE) else None
    if s and s.get("finished"):
        print("Test bitti, işlem yapılmıyor.")
        return True

    rates = funding_rates()
    uni = universe(set(rates) if rates else None)
    held = list(s["positions"]) if s else []
    syms = list(dict.fromkeys(BENCH + held + list(uni)))
    h4 = fetch(syms, "4h", 300)
    m15 = fetch(list(dict.fromkeys(BENCH + held)), "15m", 200)
    if any(b not in h4 for b in BENCH):
        raise RuntimeError("karşılaştırma verisi alınamadı")

    if s is None:
        s = S.new_state(P, t, t + DURATION_DAYS * 86400_000, {b: h4[b][-1]["c"] for b in BENCH})
        s["last_bar"] = None
        print("Yeni oturum başladı:", fmt_time(t))

    end = s["end"]
    finishing = t >= end
    t_eval = min(t, end)
    last_check = s["last_check"]
    prices = {sym: kl[-1]["c"] for sym, kl in h4.items()}
    for sym, kl in m15.items():
        prices[sym] = kl[-1]["c"]
    for sym, pos in s["positions"].items():
        prices.setdefault(sym, s.get("prices", {}).get(sym, pos["entry"]))

    S.accrue_funding(s, P, prices, max(0, t_eval - last_check), rates)
    if s.get("risk_now", 0.01) != P["RISK"]:                      # risk ayarı değişti: anı kaydet
        eq0 = S.equity(s, prices)
        s.setdefault("risk_changes", []).append({"t": t, "from": s.get("risk_now", 0.01), "to": P["RISK"],
                                                 "equity": round(eq0, 4), "hold_btc": round(
            P["START_CASH"] * 0.999 * prices["BTCUSDT"] / s["hold_start"]["BTCUSDT"], 4)})
        s["risk_now"] = P["RISK"]
        EVENTS.append({"risk_change": True, "eq": eq0})

    # 1) stop / iz süren stop: son kontrolden beri oluşan 15 dakikalık mumlar
    for sym in list(s["positions"]):
        for k in m15.get(sym, []):
            pos = s["positions"].get(sym)
            if pos is None:
                break
            if k["close_t"] <= last_check or k["t"] <= pos["t"] or k["t"] > t_eval:
                continue
            S.manage_candle(s, P, sym, k, t, log_trade)

    # 2) 4 saatlik göstergeler (yalnız kapanmış mumlar)
    ind = {}
    for sym, kl in h4.items():
        closed = [k for k in kl if k["close_t"] < t]
        if len(closed) < EMA_S + 5:
            continue
        c = [k["c"] for k in closed]
        ind[sym] = {"t": closed[-1]["t"], "fast": S.ema(c, EMA_F), "slow": S.ema(c, EMA_S),
                    "atr": S.atr(closed, 14), "c": c, "times": [k["t"] for k in closed]}
    bar = ind["BTCUSDT"]["t"]
    new_bar = bar != s.get("last_bar")

    # 3) test sonu ya da ters kesişme ile çıkış
    for sym in list(s["positions"]):
        pos = s["positions"][sym]
        if sym in ind and is_stable(ind[sym]):                 # stabil coine hatayla girilmişse kapat
            S.close_pos(s, P, sym, prices[sym], t, "stabil coin — hatalı giriş, düzeltildi", t, log_trade)
            continue
        if finishing:
            kl = m15.get(sym) or h4.get(sym, [])
            at_end = [k for k in kl if k["t"] <= end]
            S.close_pos(s, P, sym, at_end[-1]["o"] if at_end else prices[sym], end, "test sonu", t, log_trade)
            continue
        x = ind.get(sym)
        if new_bar and x:
            flipped = x["fast"][-1] < x["slow"][-1] if pos["side"] == "LONG" else x["fast"][-1] > x["slow"][-1]
            if flipped:
                S.close_pos(s, P, sym, prices[sym], t, "ters kesişme (4s)", t, log_trade)

    # 4) yeni 4 saatlik mum kapandıysa giriş sinyalleri (en likitten başlayarak)
    signals, opened = [], []
    if new_bar and not finishing:
        prev = s.get("last_bar")
        for sym in uni:
            x = ind.get(sym)
            if not x or sym in s["positions"] or s["cooldown"].get(sym, 0) > t or is_stable(x):
                continue
            f, sl, n = x["fast"], x["slow"], len(x["c"])
            # son değerlendirmeden bu yana kapanan mumlarda (en fazla 2) kesişme var mı, yön hâlâ geçerli mi
            look = [j for j in (n - 1, n - 2) if j > 0 and (prev is None or x["times"][j] > prev)] or [n - 1]
            up = f[-1] > sl[-1] and any(f[j - 1] <= sl[j - 1] and f[j] > sl[j] for j in look)
            down = f[-1] < sl[-1] and any(f[j - 1] >= sl[j - 1] and f[j] < sl[j] for j in look)
            if up or down:
                stop_pct = min(max(P["STOP_ATR"] * x["atr"][-1] / x["c"][-1], P["STOP_MIN"]), P["STOP_MAX"])
                signals.append((sym, "LONG" if up else "SHORT", stop_pct, x["atr"][-1]))
        for sym, side, stop_pct, a in signals:
            txt = "EMA20↑EMA100 (4s)" if side == "LONG" else "EMA20↓EMA100 (4s)"
            if not S.open_pos(s, P, sym, side, prices[sym], t, prices, stop_pct, a,
                              f"{txt}, stop %{stop_pct*100:.1f}", log_trade):
                break
            opened.append(f"{sym}:{side}")
        s["last_bar"] = bar
        s["last_signals"] = [f"{x[0]}:{x[1]}" for x in signals]

    # 5) değerleme ve rapor
    eq = S.equity(s, prices)
    S.mark(s, eq)
    hold_btc = P["START_CASH"] * 0.999 * prices["BTCUSDT"] / s["hold_start"]["BTCUSDT"]
    hold_mix = sum(P["START_CASH"] / len(BENCH) * 0.999 * prices[b] / s["hold_start"][b] for b in BENCH)
    trend = {sym: (x["fast"][-1] > x["slow"][-1]) for sym, x in ind.items() if sym in uni}
    s.update({"last_check": t_eval, "runs": s["runs"] + 1, "equity": eq, "hold_btc": hold_btc, "hold_mix": hold_mix,
              "scanned": len([x for x in uni if x in ind]), "up_count": sum(trend.values()),
              "down_count": len(trend) - sum(trend.values()), "last_bar_close": bar + H4,
              "funding_source": "Binance vadeli (gerçek)" if rates else f"sabit %{P['FUNDING']*100:.2f}/8s",
              "prices": {c: prices[c] for c in set(s["positions"]) | set(BENCH)}, "finished": finishing})
    s.setdefault("last_signals", [])
    exposure = sum(x["notional"] for x in s["positions"].values())
    append_csv(EQUITY, ["zaman_tr", "unix_ms", "bot_usd", "btc_tut_usd", "sepet_tut_usd", "cuzdan", "acik_pozisyon",
                        "toplam_pozisyon_usd"],
               [fmt_time(t), t, f"{eq:.4f}", f"{hold_btc:.4f}", f"{hold_mix:.4f}", f"{s['cash']:.4f}",
                len(s["positions"]), f"{exposure:.2f}"])
    # Telegram bildirimleri
    if TG_TOKEN and TG_CHAT:
        if not s.get("tg_hello"):
            open_txt = ", ".join(f"{c.replace('USDT', '')} {x['side']}" for c, x in s["positions"].items()) or "yok"
            s["tg_hello"] = telegram(f"🤖 Coin Paper Bot bağlandı (sanal 100$, 4 saatlik trend takibi)\n"
                                     f"Bakiye: {eq:.2f}$ · Açık pozisyonlar: {open_txt}\n"
                                     f"Bundan sonra her işlem açılıp kapandığında haber vereceğim.")
        for e in EVENTS:
            telegram(event_text(e, eq))
        if finishing:
            telegram(f"🏁 {DURATION_DAYS} günlük test bitti\nBot: {eq:.2f}$ ({(eq/P['START_CASH']-1)*100:+.2f}%) · "
                     f"BTC al-tut: {hold_btc:.2f}$\nİşlem: {s['closed']} · kârlı: {s['wins']}")
    s["telegram"] = bool(TG_TOKEN and TG_CHAT)
    with open(STATE, "w") as f:
        json.dump(s, f, indent=1)
    write_svg()
    write_readme(s)
    print(f"{fmt_time(t)}  coin={s['scanned']}  yeni_mum={new_bar}  sinyal={len(signals)}  açılan={opened}  "
          f"bot={eq:.2f}$  btc_tut={hold_btc:.2f}$  açık={[c + ':' + x['side'] for c, x in s['positions'].items()]}")
    return finishing


# ---------------- Rapor ----------------
def write_svg():
    with open(EQUITY) as f:
        rows = list(csv.DictReader(f))
    if len(rows) > 1500:                                   # grafik için seyrelt
        step = len(rows) // 1500 + 1
        rows = rows[::step] + [rows[-1]]
    W, H, Pd = 720, 320, 44
    if len(rows) < 2:
        rows = rows * 2
    xs = [int(r["unix_ms"]) for r in rows]
    series = {"Bot": ([float(r["bot_usd"]) for r in rows], "#2563eb"),
              "BTC al-tut": ([float(r["btc_tut_usd"]) for r in rows], "#f59e0b"),
              "Sepet al-tut": ([float(r["sepet_tut_usd"]) for r in rows], "#9ca3af")}
    allv = [v for vals, _ in series.values() for v in vals] + [P["START_CASH"]]
    lo, hi = min(allv), max(allv)
    pad = max((hi - lo) * 0.15, 0.5)
    lo, hi = lo - pad, hi + pad
    x0, x1 = xs[0], max(xs[-1], xs[0] + 1)
    X = lambda x: Pd + (x - x0) / (x1 - x0) * (W - 2 * Pd)
    Y = lambda v: H - Pd - (v - lo) / (hi - lo) * (H - 2 * Pd)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        o.append(f'<line x1="{Pd}" x2="{W-Pd}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#e5e7eb"/>')
        o.append(f'<text x="{Pd-6}" y="{Y(v)+4:.1f}" text-anchor="end" fill="#6b7280">{v:.1f}</text>')
    o.append(f'<line x1="{Pd}" x2="{W-Pd}" y1="{Y(P["START_CASH"]):.1f}" y2="{Y(P["START_CASH"]):.1f}" '
             f'stroke="#111827" stroke-dasharray="4 4"/>')
    for idx in (0, len(rows) // 2, len(rows) - 1):
        o.append(f'<text x="{X(xs[idx]):.1f}" y="{H-Pd+18}" text-anchor="middle" fill="#6b7280">{rows[idx]["zaman_tr"]}</text>')
    for name, (vals, color) in reversed(list(series.items())):
        pts = " ".join(f"{X(x):.1f},{Y(v):.1f}" for x, v in zip(xs, vals))
        o.append(f'<polyline fill="none" stroke="{color}" stroke-width="{2.5 if name == "Bot" else 1.5}" points="{pts}"/>')
    lx = Pd
    for name, (vals, color) in series.items():
        o.append(f'<rect x="{lx}" y="12" width="12" height="12" fill="{color}"/>')
        o.append(f'<text x="{lx+16}" y="22" fill="#111827">{name}: {vals[-1]:.2f}$</text>')
        lx += 170
    o.append("</svg>")
    with open(SVG, "w") as f:
        f.write("\n".join(o))


def write_readme(s):
    eq, hb, hm, sc = s["equity"], s["hold_btc"], s["hold_mix"], P["START_CASH"]
    status = "✅ Test bitti" if s["finished"] else "🟢 Çalışıyor"
    days_left = max(0, s["end"] - s["last_check"]) / 86400_000
    day_n = (s["last_check"] - s["start"]) / 86400_000
    verdict = "BTC'yi alıp tutmaktan **daha iyi**" if eq > hb else "BTC'yi alıp tutmaktan **daha kötü**"
    wr = f"{s['wins']}/{s['closed']}" if s["closed"] else "—"
    sig = ", ".join(x.replace("USDT", "") for x in s["last_signals"][:10]) or "yok"
    exposure = sum(x["notional"] for x in s["positions"].values())
    L = [
        "# 🤖 Coin Paper Bot — Tur 3: 4 saatlik trend takibi (28 günlük ileri test)", "",
        f"**Durum:** {status}  ·  Başlangıç {fmt_time(s['start'], '%d.%m.%Y %H:%M')}  ·  Bitiş {fmt_time(s['end'], '%d.%m.%Y %H:%M')} (TR)"
        + ("" if s["finished"] else f"  ·  {day_n:.1f}. gün, kalan {days_left:.1f} gün"), "",
        "| | Değer |", "|---|---|",
        f"| **Bot bakiyesi** | **{eq:.2f}$** ({(eq/sc-1)*100:+.2f}%) |",
        f"| BTC al-tut (karşılaştırma) | {hb:.2f}$ ({(hb/sc-1)*100:+.2f}%) |",
        f"| BTC/ETH/SOL sepet al-tut | {hm:.2f}$ ({(hm/sc-1)*100:+.2f}%) |",
        f"| En büyük düşüş (zirveden) | -%{s['max_dd']*100:.1f} |",
        f"| Açık pozisyon büyüklüğü | {exposure:.2f}$ (bakiyenin {exposure/max(eq, 1e-9):.1f} katı) |",
        f"| Kapanan işlem / kârlı | {s['closed']} / {wr} · likidasyon: {s['liquidations']} |",
        f"| Komisyon / funding | {s['fees']:.3f}$ / {s['funding']:+.3f}$ |",
        f"| İzlenen coinler | en likit {s['scanned']} coin · 4s trendi yukarı: {s['up_count']}, aşağı: {s['down_count']} |",
        f"| Son 4s mum kapanışı / sinyal | {fmt_time(s['last_bar_close'])} · {sig} |",
        f"| Son kontrol | {fmt_time(s['last_check'])} · {s['runs']}. kontrol (5 dakikada bir) · "
        f"Telegram: {'açık' if s.get('telegram') else 'kapalı'} |", "",
        f"Şu an bot, {verdict}.", ""]
    for rc in s.get("risk_changes", []):
        seg = (eq / rc["equity"] - 1) * 100
        seg_btc = (hb / rc["hold_btc"] - 1) * 100
        L += [f"> ⚙️ **{fmt_time(rc['t'])}** itibarıyla işlem başına risk **%{rc['from']*100:.0f} → %{rc['to']*100:.0f}** "
              f"(o anki bakiye {rc['equity']:.2f}$). O andan beri bot {seg:+.2f}%, BTC al-tut {seg_btc:+.2f}%.", ""]
    L += ["![Bakiye grafiği](equity.svg)", "", "## Açık pozisyonlar", ""]
    if s["positions"]:
        L += ["| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Likidasyon |", "|---|---|---|---|---|---|---|---|"]
        for c, x in s["positions"].items():
            now = s["prices"][c]
            L.append(f"| {c} | {x['side']} | {x['lev']:.1f}x | {x['entry']:.6g} | {now:.6g} | "
                     f"{S.upnl(x, now) - x['paid']:+.2f}$ | {x['stop']:.6g} | {x['liq']:.6g} |")
    else:
        L.append("Yok — bot nakitte, yeni trend kesişmesi bekliyor.")
    L += ["", "## Son işlemler", ""]
    if s["log"]:
        L += ["| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |", "|---|---|---|---|---|---|---|---|---|"]
        for e in reversed(s["log"][-25:]):
            pnl = "" if e["pnl"] is None else f"{e['pnl']:+.2f}$"
            L.append(f"| {fmt_time(e['t'])} | {e['coin']} | {e['action']} | {e['side']} | {e['lev']}x | {e['price']:.6g} | "
                     f"{e['notional']:.2f} | {e['reason']} | {pnl} |")
    else:
        L.append("Henüz işlem yok. 4 saatlik stratejide ilk işlem birkaç saat ya da birkaç gün sürebilir.")
    L += ["", "## Strateji", "",
          f"- **Coinler:** Binance'te 24 saatlik hacmi en yüksek {TOP_N} USDT coini (vadeli simülasyonu) · 4 saatlik mumlar",
          f"- **LONG:** EMA{EMA_F}, EMA{EMA_S}'ü yukarı keser · **SHORT:** EMA{EMA_F}, EMA{EMA_S}'ü aşağı keser",
          f"- **Stop:** {P['STOP_ATR']:.0f} × ATR (%{P['STOP_MIN']*100:.0f}–%{P['STOP_MAX']*100:.0f}) · stop mesafesi kadar kâra geçince "
          f"başabaş, sonra fiyatı {P['TRAIL_ATR']:.0f} ATR geriden izler · **sabit kâr hedefi yok**, trend sürdükçe kâr büyür",
          "- **Çıkış:** ters kesişme ya da stop",
          f"- **Risk:** işlem başına bakiyenin %{P['RISK']*100:.0f}'i · pozisyon başına ve toplamda en fazla {P['MAX_LEV']:.0f}x · "
          f"en fazla {P['MAX_POSITIONS']} pozisyon",
          f"- **Maliyetler:** komisyon %{P['FEE']*100:.2f} · kayma %{P['SLIP']*100:.1f} · funding: {s['funding_source']} · likidasyon simülasyonu",
          "- Bot 5 dakikada bir kontrol eder: stop'lar 15 dakikalık mumlarla izlenir, sinyaller 4 saatlik mum kapanışında değerlendirilir.",
          "- **Gerçek emir yok.** Tüm işlemler sanaldır.", "",
          "**Neden bu strateji?** 2 yıllık backtest'te +%57 (en büyük düşüş %20, 8 çeyreğin 7'si kârlı); ayarları değiştirilmiş "
          "6 versiyonun hepsi kârlı. Ayrıntılar: [2 yıllık backtest](backtest/RESULTS_htf.md) · [sağlamlık testi](backtest/RESULTS_robust.md)", "",
          "Kayıtlar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · Önceki testler: "
          "[Tur 2 — 15dk, long+short, 5x](tur2/README.md) · [Tur 1 — 15dk, sadece long](tur1/README.md) · "
          "[365 gün rejim testi](backtest/RESULTS_regime.md)", ""]
    with open(README, "w") as f:
        f.write("\n".join(L))


if __name__ == "__main__":
    sys.exit(10 if run() else 0)
