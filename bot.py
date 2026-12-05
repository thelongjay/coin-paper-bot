"""
Sanal 100$ ile 24 saatlik kripto paper trading botu — tüm piyasa, LONG + SHORT, en fazla 5x kaldıraç.

Binance USDT vadeli (perpetual) işlemlerinin simülasyonu. Her çalıştırmada (5 dakikada bir):
  1. Binance'teki likit USDT paritelerini tarar (stabil coinler ve kaldıraçlı tokenler hariç)
  2. Her coin için canlı 15 dakikalık mumları çeker (data-api.binance.vision)
  3. Açık pozisyonlarda stop / hedef / likidasyon / trend dönüşü kontrol eder, funding ücretini işler
  4. Yükseliş trendinde LONG, düşüş trendinde SHORT sinyali arar
  5. state.json, trades.csv, equity.csv, equity.svg ve README.md dosyalarını günceller

Gerçek emir YOKTUR. Vadeli komisyonu (%0.05), kayma (%0.1) ve funding hesaba katılır.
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

# ---------------- Ayarlar ----------------
START_CASH = 100.0
BENCH = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
INTERVAL = "15m"
DURATION_HOURS = 24
MAX_POSITIONS = 3
MAX_LEV = 5.0               # pozisyon başına ve toplamda en fazla 5x
RISK_PER_TRADE = 0.03       # stop olursa bakiyenin en fazla ~%3'ü gider
MIN_QUOTE_VOL = 5_000_000
MAX_24H_MOVE = 25.0         # 24s'te %25+ fırlamış coine long, %25+ çökmüş coine short açılmaz
FEE = 0.0005                # Binance vadeli taker komisyonu
SLIPPAGE = 0.001
MMR = 0.005                 # bakım teminatı oranı (likidasyon hesabı için)
DEFAULT_FUNDING = 0.0001    # gerçek funding alınamazsa 8 saatte %0.01 (long öder, short alır)
ATR_LEN = 14
STOP_ATR = 1.5
STOP_MIN, STOP_MAX = 0.015, 0.05
REWARD_RISK = 2.0
EMA_FAST, EMA_SLOW, EMA_TREND = 9, 21, 100
RSI_LEN = 14
LONG_RSI = (50, 70)
SHORT_RSI = (30, 50)
COOLDOWN_MIN = 60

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
H8 = 8 * 3600 * 1000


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
    """Gerçek funding oranları ({symbol: oran}); erişilemezse None (sabit oran kullanılır)."""
    try:
        return {x["symbol"]: float(x["lastFundingRate"]) for x in http_json(f"{FAPI}/premiumIndex", tries=1, timeout=8)}
    except Exception as e:
        print(f"[bilgi] vadeli funding verisi alınamadı, sabit oran kullanılacak: {e}", file=sys.stderr)
        return None


def universe(perps):
    tickers = http_json(f"{API}/ticker/24hr")
    out = {}
    for t in tickers:
        sym = t["symbol"]
        if not sym.endswith("USDT"):
            continue
        base = sym[:-4]
        if base in STABLE or base.endswith(("UP", "DOWN", "BULL", "BEAR")):
            continue
        if perps is not None and sym not in perps:      # vadelisi olmayan coin
            continue
        if float(t["quoteVolume"]) < MIN_QUOTE_VOL or float(t["lastPrice"]) <= 0:
            continue
        if time.time() * 1000 - int(t["closeTime"]) > 3600_000:
            continue
        out[sym] = {"vol": float(t["quoteVolume"]), "chg": float(t["priceChangePercent"])}
    return dict(sorted(out.items(), key=lambda kv: -kv[1]["vol"]))


def klines(symbol, limit=200):
    rows = http_json(f"{API}/klines?symbol={urllib.parse.quote(symbol)}&interval={INTERVAL}&limit={limit}")
    return [{"t": int(r[0]), "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": float(r[4]),
             "close_t": int(r[6])} for r in rows]


def fetch_all(symbols):
    def one(sym):
        try:
            k = klines(sym)
            return sym, k if len(k) > EMA_TREND + 5 else None
        except Exception as e:
            print(f"[uyarı] {sym}: {e}", file=sys.stderr)
            return sym, None
    with ThreadPoolExecutor(max_workers=12) as ex:
        return {s: k for s, k in ex.map(one, symbols) if k}


# ---------------- Göstergeler ----------------
def ema(values, n):
    k = 2 / (n + 1)
    out, prev = [], None
    for v in values:
        prev = v if prev is None else v * k + prev * (1 - k)
        out.append(prev)
    return out


def rsi(values, n=14):
    gains, losses = [0.0], [0.0]
    for i in range(1, len(values)):
        d = values[i] - values[i - 1]
        gains.append(max(d, 0))
        losses.append(max(-d, 0))
    out = [50.0] * len(values)
    ag = sum(gains[1:n + 1]) / n
    al = sum(losses[1:n + 1]) / n
    for i in range(n + 1, len(values)):
        ag = (ag * (n - 1) + gains[i]) / n
        al = (al * (n - 1) + losses[i]) / n
        out[i] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
    return out


def atr(kl, n=14):
    trs = [kl[0]["h"] - kl[0]["l"]]
    for i in range(1, len(kl)):
        pc = kl[i - 1]["c"]
        trs.append(max(kl[i]["h"] - kl[i]["l"], abs(kl[i]["h"] - pc), abs(kl[i]["l"] - pc)))
    return ema(trs, n)


def indicators(kl):
    closes = [k["c"] for k in kl]
    return {"fast": ema(closes, EMA_FAST), "slow": ema(closes, EMA_SLOW), "trend": ema(closes, EMA_TREND),
            "rsi": rsi(closes, RSI_LEN), "atr": atr(kl, ATR_LEN)}


# ---------------- Durum ----------------
def now_ms():
    return int(time.time() * 1000)


def fmt_time(ms):
    return datetime.fromtimestamp(ms / 1000, TR).strftime("%d.%m %H:%M")


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as f:
            return json.load(f)
    return None


def save_state(s):
    with open(STATE, "w") as f:
        json.dump(s, f, indent=1)


def append_csv(path, header, row):
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerow(row)


def log_trade(s, ts, symbol, action, price, pos, reason, pnl=None):
    append_csv(TRADES, ["zaman_tr", "coin", "işlem", "yön", "kaldıraç", "fiyat", "pozisyon_usd", "teminat_usd",
                        "sebep", "net_kar_zarar_usd"],
               [fmt_time(ts), symbol, action, pos["side"], f"{pos['lev']:.1f}x", f"{price:.8g}",
                f"{pos['notional']:.2f}", f"{pos['margin']:.2f}", reason, "" if pnl is None else f"{pnl:.2f}"])
    s["log"].append({"t": ts, "coin": symbol, "action": action, "side": pos["side"], "lev": round(pos["lev"], 1),
                     "price": price, "notional": round(pos["notional"], 2), "reason": reason,
                     "pnl": None if pnl is None else round(pnl, 2)})


def sign(pos):
    return 1 if pos["side"] == "LONG" else -1


def upnl(pos, price):
    return sign(pos) * (price - pos["entry"]) * pos["qty"]


def close(s, symbol, price_raw, ts, reason, liquidated=False):
    pos = s["positions"].pop(symbol)
    price = price_raw * (1 - sign(pos) * SLIPPAGE)       # long kapatırken ucuza, short kapatırken pahalıya
    if liquidated:
        pnl = -pos["margin"]
        fee = 0.0
    else:
        fee = pos["qty"] * price * FEE
        pnl = upnl(pos, price) - fee
    s["cash"] += pnl
    s["fees"] += fee
    s["closed"] += 1
    net = pnl - pos["paid"]                     # açılış komisyonu ve funding dahil net sonuç
    s["wins"] += net > 0
    s["liquidations"] += liquidated
    s.setdefault("cooldown", {})[symbol] = max(ts, now_ms()) + COOLDOWN_MIN * 60_000
    log_trade(s, ts, symbol, "KAPAT", price, pos, reason, net)


def open_pos(s, symbol, side, price_raw, ts, margin, notional, stop_pct, reason):
    mult = 1 if side == "LONG" else -1
    price = price_raw * (1 + mult * SLIPPAGE)
    qty = notional / price
    fee = notional * FEE
    lev = notional / margin
    s["cash"] -= fee
    s["fees"] += fee
    pos = {"side": side, "qty": qty, "entry": price, "notional": notional, "margin": margin, "lev": lev,
           "t": ts, "risk": stop_pct, "paid": fee,      # paid: açılış komisyonu + funding (net K/Z için)
           "stop": price * (1 - mult * stop_pct), "tp": price * (1 + mult * REWARD_RISK * stop_pct),
           "liq": price * (1 - mult * (1 / lev - MMR)), "best": price}
    s["positions"][symbol] = pos
    log_trade(s, ts, symbol, "AÇ", price, pos, reason)


def manage(s, sym, kl, last_check, t):
    """Son kontrolden beri oluşan mumlarda likidasyon / stop / hedef tara."""
    pos = s["positions"][sym]
    long = pos["side"] == "LONG"
    for k in kl:
        if k["close_t"] <= last_check or k["t"] <= pos["t"] or k["t"] > t:
            continue
        adverse = k["l"] if long else k["h"]
        favorable = k["h"] if long else k["l"]
        if (adverse <= pos["stop"]) if long else (adverse >= pos["stop"]):
            gap = (k["o"] < pos["stop"]) if long else (k["o"] > pos["stop"])   # mum stop'un ötesinde açıldı
            fill = k["o"] if gap else pos["stop"]
            if (fill <= pos["liq"]) if long else (fill >= pos["liq"]):
                close(s, sym, pos["liq"], k["t"], "LİKİDASYON", liquidated=True)
            else:
                losing = (pos["stop"] < pos["entry"]) if long else (pos["stop"] > pos["entry"])
                close(s, sym, fill, k["t"], "stop-loss" if losing else "başabaş stop")
            return
        if (favorable >= pos["tp"]) if long else (favorable <= pos["tp"]):
            close(s, sym, pos["tp"], k["t"], "take-profit")
            return
        pos["best"] = max(pos["best"], favorable) if long else min(pos["best"], favorable)
        if (pos["best"] / pos["entry"] - 1) * sign(pos) >= pos["risk"]:     # +1R kâra geçince başabaş
            be = pos["entry"] * (1 + sign(pos) * (2 * FEE + 2 * SLIPPAGE))
            pos["stop"] = max(pos["stop"], be) if long else min(pos["stop"], be)


# ---------------- Strateji ----------------
def run():
    t = now_ms()
    s = load_state()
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
        s = {"start": t, "end": t + DURATION_HOURS * 3600 * 1000, "cash": START_CASH, "positions": {},
             "fees": 0.0, "funding": 0.0, "closed": 0, "wins": 0, "liquidations": 0, "log": [],
             "last_check": t, "runs": 0, "finished": False, "peak_equity": START_CASH, "max_dd": 0.0,
             "hold_start": {b: data[b][-1]["c"] for b in BENCH}}
        print("Yeni oturum başladı:", fmt_time(t))

    finishing = t >= s["end"]
    last_check = s["last_check"]
    prices = {sym: kl[-1]["c"] for sym, kl in data.items()}
    for sym, p in s["positions"].items():
        prices.setdefault(sym, s.get("prices", {}).get(sym, p["entry"]))

    # --- funding (son kontrolden bu yana geçen süre kadar, orantılı) ---
    dt = max(0, t - last_check)
    for sym, pos in s["positions"].items():
        rate = (rates or {}).get(sym, DEFAULT_FUNDING)
        cost = sign(pos) * rate * pos["qty"] * prices[sym] * dt / H8     # pozitif oran: long öder
        s["cash"] -= cost
        s["funding"] += cost
        pos["paid"] += cost

    # --- 1) açık pozisyonlar ---
    for sym in list(s["positions"]):
        if sym not in data:
            continue
        manage(s, sym, data[sym], last_check, min(t, s["end"]))   # test bitişinden sonraki mumlar sayılmaz
        if sym not in s["positions"]:
            continue
        pos, kl = s["positions"][sym], data[sym]
        ind = indicators(kl)
        i = max(j for j, k in enumerate(kl) if k["close_t"] < t)
        flipped = (ind["fast"][i] < ind["slow"][i]) if pos["side"] == "LONG" else (ind["fast"][i] > ind["slow"][i])
        if finishing:
            at_end = [k for k in kl if k["t"] <= s["end"]]           # bitiş anındaki fiyattan kapat
            close(s, sym, at_end[-1]["o"] if at_end else prices[sym], s["end"], "test sonu")
        elif flipped:
            close(s, sym, prices[sym], t, "trend döndü")

    # --- 2) tüm piyasada long ve short sinyali tara ---
    signals = []
    for sym in uni:
        if sym not in data or sym in s["positions"] or s.get("cooldown", {}).get(sym, 0) > t:
            continue
        kl = data[sym]
        ind = indicators(kl)
        i = max(j for j, k in enumerate(kl) if k["close_t"] < t)
        f, sl, r, c, chg = ind["fast"], ind["slow"], ind["rsi"][i], kl[i]["c"], uni[sym]["chg"]
        stop_pct = min(max(STOP_ATR * ind["atr"][i] / c, STOP_MIN), STOP_MAX)
        up = any(f[j - 1] <= sl[j - 1] and f[j] > sl[j] for j in (i, i - 1)) and f[i] > sl[i]
        down = any(f[j - 1] >= sl[j - 1] and f[j] < sl[j] for j in (i, i - 1)) and f[i] < sl[i]
        if up and c > ind["trend"][i] and LONG_RSI[0] <= r <= LONG_RSI[1] and chg < MAX_24H_MOVE:
            signals.append((sym, "LONG", r, stop_pct))
        elif down and c < ind["trend"][i] and SHORT_RSI[0] <= r <= SHORT_RSI[1] and chg > -MAX_24H_MOVE:
            signals.append((sym, "SHORT", r, stop_pct))

    opened = []
    if not finishing:
        for sym, side, r, stop_pct in signals:          # en likitten başlayarak
            if len(s["positions"]) >= MAX_POSITIONS:
                break
            equity = s["cash"] + sum(upnl(p, prices[c]) for c, p in s["positions"].items())
            free = equity - sum(p["margin"] for p in s["positions"].values())
            margin = min(equity / MAX_POSITIONS, free)
            if margin < 5:
                break
            notional = min(RISK_PER_TRADE * equity / stop_pct, MAX_LEV * margin)
            trend_txt = "EMA9↑EMA21, trend↑" if side == "LONG" else "EMA9↓EMA21, trend↓"
            open_pos(s, sym, side, prices[sym], t, margin, notional, stop_pct,
                     f"{trend_txt}, RSI {r:.0f}, stop %{stop_pct*100:.1f}")
            opened.append(f"{sym}:{side}")

    # --- 3) değerleme ---
    equity = s["cash"] + sum(upnl(p, prices[c]) for c, p in s["positions"].items())
    hold_btc = START_CASH * (1 - 0.001) * prices["BTCUSDT"] / s["hold_start"]["BTCUSDT"]
    hold_mix = sum(START_CASH / len(BENCH) * (1 - 0.001) * prices[b] / s["hold_start"][b] for b in BENCH)
    movers = sorted(((sym, v["chg"]) for sym, v in uni.items()), key=lambda x: -x[1])
    s["peak_equity"] = max(s["peak_equity"], equity)
    s["max_dd"] = max(s["max_dd"], 1 - equity / s["peak_equity"])

    s.update({"last_check": t, "runs": s["runs"] + 1, "equity": equity, "hold_btc": hold_btc,
              "hold_mix": hold_mix, "scanned": len([x for x in uni if x in data]),
              "funding_source": "Binance vadeli (gerçek)" if rates else f"sabit %{DEFAULT_FUNDING*100:.2f}/8s",
              "prices": {c: prices[c] for c in set(s["positions"]) | set(BENCH)},
              "last_signals": [f"{x[0]}:{x[1]}" for x in signals], "top_movers": movers[:3],
              "bottom_movers": movers[-3:][::-1], "finished": finishing})

    exposure = sum(p["notional"] for p in s["positions"].values())
    append_csv(EQUITY, ["zaman_tr", "unix_ms", "bot_usd", "btc_tut_usd", "sepet_tut_usd", "cuzdan", "acik_pozisyon",
                        "toplam_pozisyon_usd", "taranan"],
               [fmt_time(t), t, f"{equity:.4f}", f"{hold_btc:.4f}", f"{hold_mix:.4f}", f"{s['cash']:.4f}",
                len(s["positions"]), f"{exposure:.2f}", s["scanned"]])
    save_state(s)
    write_svg()
    write_readme(s)
    open_list = [c + ":" + p["side"] for c, p in s["positions"].items()]
    print(f"{fmt_time(t)}  taranan={s['scanned']}  sinyal={len(signals)}  açılan={opened}  "
          f"bot={equity:.2f}$  btc_tut={hold_btc:.2f}$  açık={open_list}")
    return finishing


# ---------------- Rapor ----------------
def read_equity():
    if not os.path.exists(EQUITY):
        return []
    with open(EQUITY) as f:
        return list(csv.DictReader(f))


def write_svg():
    rows = read_equity()
    W, H, P = 720, 320, 44
    if len(rows) < 2:
        rows = rows * 2
    xs = [int(r["unix_ms"]) for r in rows]
    series = {
        "Bot": ([float(r["bot_usd"]) for r in rows], "#2563eb"),
        "BTC al-tut": ([float(r["btc_tut_usd"]) for r in rows], "#f59e0b"),
        "Sepet al-tut": ([float(r["sepet_tut_usd"]) for r in rows], "#9ca3af"),
    }
    allv = [v for vals, _ in series.values() for v in vals] + [START_CASH]
    lo, hi = min(allv), max(allv)
    pad = max((hi - lo) * 0.15, 0.5)
    lo, hi = lo - pad, hi + pad
    x0, x1 = xs[0], max(xs[-1], xs[0] + 1)

    def X(x): return P + (x - x0) / (x1 - x0) * (W - 2 * P)
    def Y(v): return H - P - (v - lo) / (hi - lo) * (H - 2 * P)

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="12">',
             f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        parts.append(f'<line x1="{P}" x2="{W-P}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#e5e7eb"/>')
        parts.append(f'<text x="{P-6}" y="{Y(v)+4:.1f}" text-anchor="end" fill="#6b7280">{v:.1f}</text>')
    parts.append(f'<line x1="{P}" x2="{W-P}" y1="{Y(START_CASH):.1f}" y2="{Y(START_CASH):.1f}" '
                 f'stroke="#111827" stroke-dasharray="4 4" stroke-width="1"/>')
    for idx in (0, len(rows) // 2, len(rows) - 1):
        parts.append(f'<text x="{X(xs[idx]):.1f}" y="{H-P+18}" text-anchor="middle" fill="#6b7280">'
                     f'{rows[idx]["zaman_tr"]}</text>')
    for name, (vals, color) in reversed(list(series.items())):
        pts = " ".join(f"{X(x):.1f},{Y(v):.1f}" for x, v in zip(xs, vals))
        w = 2.5 if name == "Bot" else 1.5
        parts.append(f'<polyline fill="none" stroke="{color}" stroke-width="{w}" points="{pts}"/>')
    lx = P
    for name, (vals, color) in series.items():
        parts.append(f'<rect x="{lx}" y="12" width="12" height="12" fill="{color}"/>')
        parts.append(f'<text x="{lx+16}" y="22" fill="#111827">{name}: {vals[-1]:.2f}$</text>')
        lx += 170
    parts.append("</svg>")
    with open(SVG, "w") as f:
        f.write("\n".join(parts))


def write_readme(s):
    eq, hb, hm = s["equity"], s["hold_btc"], s["hold_mix"]
    pct = (eq / START_CASH - 1) * 100
    status = "✅ Test bitti" if s["finished"] else "🟢 Çalışıyor"
    left = max(0, s["end"] - s["last_check"]) / 3600000
    verdict = "BTC'yi alıp tutmaktan **daha iyi**" if eq > hb else "BTC'yi alıp tutmaktan **daha kötü**"
    wr = f"{s['wins']}/{s['closed']}" if s["closed"] else "—"
    sig = ", ".join(x.replace("USDT", "") for x in s["last_signals"][:10]) or "yok"
    up = ", ".join(f"{m.replace('USDT', '')} {c:+.1f}%" for m, c in s["top_movers"])
    dn = ", ".join(f"{m.replace('USDT', '')} {c:+.1f}%" for m, c in s["bottom_movers"])
    exposure = sum(p["notional"] for p in s["positions"].values())

    lines = [
        "# 🤖 Coin Paper Bot — Tur 2: Long + Short, en fazla 5x",
        "",
        f"**Durum:** {status}  ·  Başlangıç {fmt_time(s['start'])}  ·  Bitiş {fmt_time(s['end'])} (TR saati)"
        + ("" if s["finished"] else f"  ·  Kalan ~{left:.1f} saat"),
        "",
        "| | Değer |",
        "|---|---|",
        f"| **Bot bakiyesi** | **{eq:.2f}$** ({pct:+.2f}%) |",
        f"| BTC al-tut (karşılaştırma) | {hb:.2f}$ ({(hb/START_CASH-1)*100:+.2f}%) |",
        f"| BTC/ETH/SOL sepet al-tut | {hm:.2f}$ ({(hm/START_CASH-1)*100:+.2f}%) |",
        f"| Açık pozisyon büyüklüğü | {exposure:.2f}$ (bakiyenin {exposure/max(eq, 1e-9):.1f} katı) |",
        f"| En büyük düşüş (zirveden) | -%{s['max_dd']*100:.1f} |",
        f"| Kapanan işlem / kârlı | {s['closed']} / {wr} · likidasyon: {s['liquidations']} |",
        f"| Komisyon / funding | {s['fees']:.3f}$ / {s['funding']:+.3f}$ |",
        f"| Son tarama | {fmt_time(s['last_check'])} · {s['scanned']} coin · {s['runs']}. tarama |",
        f"| Son taramada sinyal | {sig} |",
        f"| 24s yükselenler / düşenler | {up} / {dn} |",
        "",
        f"Şu an bot, {verdict}.",
        "",
        "![Bakiye grafiği](equity.svg)",
        "",
        "## Açık pozisyonlar",
        "",
    ]
    if s["positions"]:
        lines += ["| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Hedef | Likidasyon |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for c, p in s["positions"].items():
            now = s["prices"][c]
            pnl = upnl(p, now) - p["paid"]
            lines.append(f"| {c} | {p['side']} | {p['lev']:.1f}x | {p['entry']:.6g} | {now:.6g} | {pnl:+.2f}$ | "
                         f"{p['stop']:.6g} | {p['tp']:.6g} | {p['liq']:.6g} |")
    else:
        lines.append("Yok — bot nakitte bekliyor.")
    lines += ["", "## Son işlemler", ""]
    if s["log"]:
        lines += ["| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for e in reversed(s["log"][-20:]):
            pnl = "" if e["pnl"] is None else f"{e['pnl']:+.2f}$"
            lines.append(f"| {fmt_time(e['t'])} | {e['coin']} | {e['action']} | {e['side']} | {e['lev']}x | "
                         f"{e['price']:.6g} | {e['notional']:.2f} | {e['reason']} | {pnl} |")
    else:
        lines.append("Henüz işlem yok. Bot sinyal bekliyor.")
    lines += [
        "",
        "## Strateji",
        "",
        f"- **Piyasa:** Binance USDT vadeli simülasyonu · 24s hacmi {MIN_QUOTE_VOL/1e6:.0f}M$ üstü tüm coinler · "
        "15 dakikalık mumlar · 5 dakikada bir tarama",
        f"- **LONG:** EMA{EMA_FAST}, EMA{EMA_SLOW}'i yukarı keser + fiyat EMA{EMA_TREND} üstünde + RSI {LONG_RSI[0]}–{LONG_RSI[1]}",
        f"- **SHORT:** EMA{EMA_FAST}, EMA{EMA_SLOW}'i aşağı keser + fiyat EMA{EMA_TREND} altında + RSI {SHORT_RSI[0]}–{SHORT_RSI[1]}",
        f"- **Kaldıraç:** Her işlemde stop olursa bakiyenin ~%{RISK_PER_TRADE*100:.0f}'ü gidecek büyüklük, "
        f"pozisyon başına ve toplamda en fazla {MAX_LEV:.0f}x · en fazla {MAX_POSITIONS} pozisyon",
        f"- **Çıkış:** Oynaklığa göre stop (1.5×ATR, %{STOP_MIN*100:.1f}–%{STOP_MAX*100:.0f}) · hedef {REWARD_RISK:.0f}× stop · "
        "stop mesafesi kadar kâra geçince stop başabaşa · trend dönerse çık · çıkılan coine 60 dk girilmez",
        f"- **Maliyetler:** komisyon %{FEE*100:.2f} · kayma %{SLIPPAGE*100:.1f} · funding: {s['funding_source']} · "
        "stop'un ötesinde açılan mumda kötü fiyattan dolum · likidasyon simülasyonu",
        "- **Gerçek emir yok.** Tüm işlemler sanaldır.",
        "",
        "Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · "
        "Önceki test: [Tur 1 — sadece long, kaldıraçsız](tur1/README.md)",
        "",
    ]
    with open(README, "w") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    done = run()
    sys.exit(10 if done else 0)
