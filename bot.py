"""
Sanal 100$ ile 24 saatlik kripto paper trading botu — Tur 3.
Günlük BTC rejimine göre yön (boğada long, ayıda short, kararsızda bekle), tüm piyasa, iz süren stop (sabit kâr hedefi yok),
geniş stop, işlem başına %1 risk, en fazla 3x.

Strateji kodu strategy.py'de; backtest.py aynı kodu geçmiş veride çalıştırır.
Gerçek emir YOKTUR. Vadeli komisyonu, kayma, funding ve likidasyon simüle edilir.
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

# Tur 3 ayarları: günlük BTC rejimine göre yön + geniş stop, düşük risk (backtest/RESULTS_regime.md)
P = dict(S.DEFAULTS, regime_mode="wait", STOP_ATR=3.0, STOP_MAX=0.10, TRAIL_ATR=4.0, RISK=0.01, MAX_LEV=3.0)
BENCH = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
DURATION_HOURS = 24
MIN_QUOTE_VOL = 5_000_000
KLINE_LIMIT = 1000           # 1 saatlik EMA50 için yeterli geçmiş (~250 saat)
STABLE = {"USDC", "FDUSD", "TUSD", "BUSD", "DAI", "USDP", "EUR", "AEUR", "USDE", "XUSD", "RLUSD", "BFUSD",
          "PAXG", "XAUT", "USD1", "EURI", "UST", "USTC", "PYUSD", "GBP", "TRY", "BRL"}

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
    out = {}
    for t in http_json(f"{API}/ticker/24hr"):
        sym = t["symbol"]
        if not sym.endswith("USDT") or not sym.isascii():
            continue
        base = sym[:-4]
        if base in STABLE or base.endswith(("UP", "DOWN", "BULL", "BEAR")):
            continue
        if perps is not None and sym not in perps:
            continue
        if float(t["quoteVolume"]) < MIN_QUOTE_VOL or float(t["lastPrice"]) <= 0:
            continue
        if time.time() * 1000 - int(t["closeTime"]) > 3600_000:
            continue
        out[sym] = {"vol": float(t["quoteVolume"]), "chg": float(t["priceChangePercent"])}
    return dict(sorted(out.items(), key=lambda kv: -kv[1]["vol"]))


def klines(symbol):
    rows = http_json(f"{API}/klines?symbol={urllib.parse.quote(symbol)}&interval=15m&limit={KLINE_LIMIT}")
    return [{"t": int(r[0]), "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": float(r[4]),
             "close_t": int(r[6])} for r in rows]


def btc_regime(now):
    rows = http_json(f"{API}/klines?symbol=BTCUSDT&interval=1d&limit=120")
    dkl = [{"t": int(r[0]), "c": float(r[4]), "close_t": int(r[6])} for r in rows]
    return S.regime_at(S.daily_regimes(dkl, P), now)


def fetch_all(symbols):
    def one(sym):
        try:
            k = klines(sym)
            return sym, k if len(k) > 300 else None
        except Exception as e:
            print(f"[uyarı] {sym}: {e}", file=sys.stderr)
            return sym, None
    with ThreadPoolExecutor(max_workers=12) as ex:
        return {s: k for s, k in ex.map(one, symbols) if k}


# ---------------- Kayıt ----------------
def fmt_time(ms):
    return datetime.fromtimestamp(ms / 1000, TR).strftime("%d.%m %H:%M")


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


# ---------------- Çalıştırma ----------------
def run():
    t = int(time.time() * 1000)
    s = json.load(open(STATE)) if os.path.exists(STATE) else None
    if s and s.get("finished"):
        print("Test bitti, işlem yapılmıyor.")
        return True

    rates = funding_rates()
    uni = universe(set(rates) if rates else None)
    held = list(s["positions"]) if s else []
    data = fetch_all(list(dict.fromkeys(BENCH + held + list(uni))))
    missing = [b for b in BENCH if b not in data]
    if missing:
        raise RuntimeError(f"karşılaştırma verisi yok: {missing}")

    if s is None:
        s = S.new_state(P, t, t + DURATION_HOURS * 3600_000, {b: data[b][-1]["c"] for b in BENCH})
        print("Yeni oturum başladı:", fmt_time(t))

    end = s["end"]
    finishing = t >= end
    t_eval = min(t, end)
    last_check = s["last_check"]
    prices = {sym: kl[-1]["c"] for sym, kl in data.items()}
    for sym, pos in s["positions"].items():
        prices.setdefault(sym, s.get("prices", {}).get(sym, pos["entry"]))
    inds = {}

    def ind(sym):
        if sym not in inds:
            inds[sym] = S.indicators(data[sym], P)
        return inds[sym]

    S.accrue_funding(s, P, prices, max(0, t_eval - last_check), rates)

    # 1) açık pozisyonlar: son kontrolden beri oluşan mumlar
    for sym in list(s["positions"]):
        if sym not in data:
            continue
        for k in data[sym]:
            pos = s["positions"].get(sym)
            if pos is None:
                break
            if k["close_t"] <= last_check or k["t"] <= pos["t"] or k["t"] > t_eval:
                continue
            S.manage_candle(s, P, sym, k, t, log_trade)
        if sym not in s["positions"]:
            continue
        kl = data[sym]
        if finishing:
            at_end = [k for k in kl if k["t"] <= end]
            S.close_pos(s, P, sym, at_end[-1]["o"] if at_end else prices[sym], end, "test sonu", t, log_trade)
            continue
        i = S.last_closed(kl, t)
        if S.trend_flipped(ind(sym), i, s["positions"][sym]["side"], P):
            S.close_pos(s, P, sym, prices[sym], t, "trend döndü (1s)", t, log_trade)

    # 2) sinyaller
    bi = S.last_closed(data["BTCUSDT"], t)
    btc_up = ind("BTCUSDT")["h1_up"][bi]
    regime = btc_regime(t)
    signals = []
    for sym in uni:
        if sym not in data or sym in s["positions"] or s["cooldown"].get(sym, 0) > t:
            continue
        i = S.last_closed(data[sym], t)
        sig = S.signal(ind(sym), i, P, btc_up, regime) if i is not None else None
        if sig:
            signals.append((sym, sig, ind(sym)["atr"][i]))
    opened = []
    if not finishing:
        for sym, (side, stop_pct, r), a in signals:          # en likitten başlayarak
            trend_txt = "EMA9↑EMA21, 15m+1s trend↑" if side == "LONG" else "EMA9↓EMA21, 15m+1s trend↓"
            if not S.open_pos(s, P, sym, side, prices[sym], t, prices, stop_pct, a,
                              f"{trend_txt}, RSI {r:.0f}, stop %{stop_pct*100:.1f}", log_trade):
                break
            opened.append(f"{sym}:{side}")

    # 3) değerleme
    eq = S.equity(s, prices)
    S.mark(s, eq)
    hold_btc = P["START_CASH"] * 0.999 * prices["BTCUSDT"] / s["hold_start"]["BTCUSDT"]
    hold_mix = sum(P["START_CASH"] / len(BENCH) * 0.999 * prices[b] / s["hold_start"][b] for b in BENCH)
    movers = sorted(((sym, v["chg"]) for sym, v in uni.items()), key=lambda x: -x[1])
    s.update({"last_check": t_eval, "runs": s["runs"] + 1, "equity": eq, "hold_btc": hold_btc, "hold_mix": hold_mix,
              "scanned": len([x for x in uni if x in data]), "btc_trend": btc_up, "regime": regime,
              "funding_source": "Binance vadeli (gerçek)" if rates else f"sabit %{P['FUNDING']*100:.2f}/8s",
              "prices": {c: prices[c] for c in set(s["positions"]) | set(BENCH)},
              "last_signals": [f"{x[0]}:{x[1][0]}" for x in signals], "top_movers": movers[:3],
              "bottom_movers": movers[-3:][::-1], "finished": finishing})
    exposure = sum(x["notional"] for x in s["positions"].values())
    append_csv(EQUITY, ["zaman_tr", "unix_ms", "bot_usd", "btc_tut_usd", "sepet_tut_usd", "cuzdan", "acik_pozisyon",
                        "toplam_pozisyon_usd", "taranan"],
               [fmt_time(t), t, f"{eq:.4f}", f"{hold_btc:.4f}", f"{hold_mix:.4f}", f"{s['cash']:.4f}",
                len(s["positions"]), f"{exposure:.2f}", s["scanned"]])
    with open(STATE, "w") as f:
        json.dump(s, f, indent=1)
    write_svg()
    write_readme(s)
    open_list = [c + ":" + x["side"] for c, x in s["positions"].items()]
    trend = "↑" if btc_up else ("↓" if btc_up is False else "?")
    print(f"{fmt_time(t)}  taranan={s['scanned']}  rejim={regime}  btc_trend={trend}  sinyal={len(signals)}  açılan={opened}  "
          f"bot={eq:.2f}$  btc_tut={hold_btc:.2f}$  açık={open_list}")
    return finishing


# ---------------- Rapor ----------------
def write_svg():
    with open(EQUITY) as f:
        rows = list(csv.DictReader(f))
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
    eq, hb, hm = s["equity"], s["hold_btc"], s["hold_mix"]
    sc = P["START_CASH"]
    status = "✅ Test bitti" if s["finished"] else "🟢 Çalışıyor"
    left = max(0, s["end"] - s["last_check"]) / 3600000
    verdict = "BTC'yi alıp tutmaktan **daha iyi**" if eq > hb else "BTC'yi alıp tutmaktan **daha kötü**"
    wr = f"{s['wins']}/{s['closed']}" if s["closed"] else "—"
    sig = ", ".join(x.replace("USDT", "") for x in s["last_signals"][:10]) or "yok"
    up = ", ".join(f"{m.replace('USDT', '')} {c:+.1f}%" for m, c in s["top_movers"])
    dn = ", ".join(f"{m.replace('USDT', '')} {c:+.1f}%" for m, c in s["bottom_movers"])
    exposure = sum(x["notional"] for x in s["positions"].values())
    btc_t = {True: "yükseliş ↑", False: "düşüş ↓"}.get(s.get("btc_trend"), "belirsiz")
    reg_t = {"bull": "🟢 BOĞA — yalnız LONG açılır", "bear": "🔴 AYI — yalnız SHORT açılır",
             "neutral": "⚪ KARARSIZ — yeni işlem açılmaz, bekleniyor"}.get(s.get("regime"), "?")
    L = [
        "# 🤖 Coin Paper Bot — Tur 3: piyasaya göre long / short", "",
        f"**Durum:** {status}  ·  Başlangıç {fmt_time(s['start'])}  ·  Bitiş {fmt_time(s['end'])} (TR saati)"
        + ("" if s["finished"] else f"  ·  Kalan ~{left:.1f} saat"), "",
        "| | Değer |", "|---|---|",
        f"| **Bot bakiyesi** | **{eq:.2f}$** ({(eq/sc-1)*100:+.2f}%) |",
        f"| BTC al-tut (karşılaştırma) | {hb:.2f}$ ({(hb/sc-1)*100:+.2f}%) |",
        f"| BTC/ETH/SOL sepet al-tut | {hm:.2f}$ ({(hm/sc-1)*100:+.2f}%) |",
        f"| **Piyasa rejimi (BTC günlük)** | {reg_t} |",
        f"| BTC 1 saatlik trend | {btc_t} |",
        f"| Açık pozisyon büyüklüğü | {exposure:.2f}$ (bakiyenin {exposure/max(eq, 1e-9):.1f} katı) |",
        f"| En büyük düşüş (zirveden) | -%{s['max_dd']*100:.1f} |",
        f"| Kapanan işlem / kârlı | {s['closed']} / {wr} · likidasyon: {s['liquidations']} |",
        f"| Komisyon / funding | {s['fees']:.3f}$ / {s['funding']:+.3f}$ |",
        f"| Son tarama | {fmt_time(s['last_check'])} · {s['scanned']} coin · {s['runs']}. tarama |",
        f"| Son taramada sinyal | {sig} |",
        f"| 24s yükselenler / düşenler | {up} / {dn} |", "",
        f"Şu an bot, {verdict}.", "", "![Bakiye grafiği](equity.svg)", "", "## Açık pozisyonlar", ""]
    if s["positions"]:
        L += ["| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Likidasyon |", "|---|---|---|---|---|---|---|---|"]
        for c, x in s["positions"].items():
            now = s["prices"][c]
            L.append(f"| {c} | {x['side']} | {x['lev']:.1f}x | {x['entry']:.6g} | {now:.6g} | "
                     f"{S.upnl(x, now) - x['paid']:+.2f}$ | {x['stop']:.6g} | {x['liq']:.6g} |")
    else:
        L.append("Yok — bot nakitte bekliyor.")
    L += ["", "## Son işlemler", ""]
    if s["log"]:
        L += ["| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |", "|---|---|---|---|---|---|---|---|---|"]
        for e in reversed(s["log"][-20:]):
            pnl = "" if e["pnl"] is None else f"{e['pnl']:+.2f}$"
            L.append(f"| {fmt_time(e['t'])} | {e['coin']} | {e['action']} | {e['side']} | {e['lev']}x | {e['price']:.6g} | "
                     f"{e['notional']:.2f} | {e['reason']} | {pnl} |")
    else:
        L.append("Henüz işlem yok. Bot sinyal bekliyor.")
    L += ["", "## Strateji (Tur 3)", "",
          "- **Yön seçimi:** BTC'nin günlük grafiği analiz edilir (kapanış ve EMA20, EMA50'nin üstünde → boğa; altında → ayı; "
          "arada → kararsız). Boğada yalnız long, ayıda yalnız short açılır, kararsızda beklenir.",
          f"- **Piyasa:** Binance USDT vadeli simülasyonu · 24s hacmi {MIN_QUOTE_VOL/1e6:.0f}M$ üstü tüm coinler · 5 dakikada bir tarama",
          "- **LONG (boğada):** 15m EMA9↑EMA21 + fiyat EMA100 üstünde + RSI 50–70 + coinin 1 saatlik trendi yukarı + BTC 1s trendi düşüşte değil",
          "- **SHORT (ayıda):** 15m EMA9↓EMA21 + fiyat EMA100 altında + RSI 30–50 + coinin 1 saatlik trendi aşağı + BTC 1s trendi yükselişte değil",
          f"- **Kaldıraç:** stop olursa bakiyenin ~%{P['RISK']*100:.0f}'ü · pozisyon başına ve toplamda en fazla {P['MAX_LEV']:.0f}x · "
          f"en fazla {P['MAX_POSITIONS']} pozisyon",
          f"- **Çıkış — sabit kâr hedefi yok:** başlangıç stop'u {P['STOP_ATR']:.0f}×ATR (%{P['STOP_MIN']*100:.1f}–%{P['STOP_MAX']*100:.0f}) · "
          f"stop mesafesi kadar kâra geçince stop başabaşa, sonra fiyatı {P['TRAIL_ATR']} ATR geriden izler (hareket sürdükçe kâr büyür) · "
          "coinin 1 saatlik trendi dönerse çık · çıkılan coine 60 dk girilmez",
          f"- **Maliyetler:** komisyon %{P['FEE']*100:.2f} · kayma %{P['SLIP']*100:.1f} · funding: {s['funding_source']} · "
          "gap'li stop dolumu · likidasyon",
          "- **Gerçek emir yok.** Tüm işlemler sanaldır.", "",
          "Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · [365 günlük backtest](backtest/RESULTS_regime.md) · "
          "Önceki testler: [Tur 2 — long+short, 2R hedef, 5x](tur2/README.md) · [Tur 1 — sadece long](tur1/README.md)", ""]
    with open(README, "w") as f:
        f.write("\n".join(L))


if __name__ == "__main__":
    sys.exit(10 if run() else 0)
