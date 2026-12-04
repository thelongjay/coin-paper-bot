"""
Sanal 100$ ile 24 saatlik kripto paper trading botu.

Her çalıştırmada (GitHub Actions, ~15 dakikada bir):
  1. Canlı Binance 15 dakikalık mumlarını çeker (veri: data-api.binance.vision, yedek: Kraken)
  2. Açık pozisyonlarda stop-loss / take-profit / trend dönüşü kontrol eder
  3. Yeni giriş sinyallerini değerlendirir
  4. state.json, trades.csv, equity.csv, equity.svg ve README.md dosyalarını günceller

Gerçek emir YOKTUR. Komisyon (%0.1) ve kayma (%0.05) hesaba katılır.
"""
import csv
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone, timedelta

# ---------------- Ayarlar ----------------
START_CASH = 100.0
SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
INTERVAL = "15m"
DURATION_HOURS = 24
MAX_POSITIONS = 3
FEE = 0.001          # Binance spot taker komisyonu
SLIPPAGE = 0.0005    # alışta biraz pahalı, satışta biraz ucuz
STOP_LOSS = 0.02     # -%2
TAKE_PROFIT = 0.035  # +%3.5
TRAIL_TRIGGER = 0.015  # +%1.5 kâra geçince stop'u girişe (+komisyon) çek
EMA_FAST, EMA_SLOW, EMA_TREND = 9, 21, 100
RSI_LEN = 14
RSI_MIN, RSI_MAX = 50, 70

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "state.json")
TRADES = os.path.join(HERE, "trades.csv")
EQUITY = os.path.join(HERE, "equity.csv")
SVG = os.path.join(HERE, "equity.svg")
README = os.path.join(HERE, "README.md")

TR = timezone(timedelta(hours=3))


# ---------------- Veri ----------------
def http_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "coin-paper-bot"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


def klines_binance(symbol, limit=300):
    url = f"https://data-api.binance.vision/api/v3/klines?symbol={symbol}&interval={INTERVAL}&limit={limit}"
    rows = http_json(url)
    return [
        {"t": int(r[0]), "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": float(r[4]), "close_t": int(r[6])}
        for r in rows
    ]


KRAKEN_PAIRS = {"BTCUSDT": "XBTUSDT", "ETHUSDT": "ETHUSDT", "SOLUSDT": "SOLUSDT"}


def klines_kraken(symbol):
    pair = KRAKEN_PAIRS[symbol]
    d = http_json(f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=15")
    key = [k for k in d["result"] if k != "last"][0]
    out = []
    for r in d["result"][key]:
        t = int(r[0]) * 1000
        out.append({"t": t, "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": float(r[4]),
                    "close_t": t + 15 * 60 * 1000 - 1})
    return out


def get_klines(symbol):
    for fn in (klines_binance, klines_kraken):
        for attempt in range(3):
            try:
                k = fn(symbol)
                if len(k) > EMA_TREND + 5:
                    return k, fn.__name__.split("_")[1]
            except Exception as e:  # ağ hatası -> tekrar dene / yedeğe geç
                print(f"[uyarı] {fn.__name__} {symbol}: {e}", file=sys.stderr)
                time.sleep(2)
    raise RuntimeError(f"{symbol} için veri alınamadı")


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


def indicators(kl):
    closes = [k["c"] for k in kl]
    return {
        "fast": ema(closes, EMA_FAST),
        "slow": ema(closes, EMA_SLOW),
        "trend": ema(closes, EMA_TREND),
        "rsi": rsi(closes, RSI_LEN),
    }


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
        json.dump(s, f, indent=2)


def append_csv(path, header, row):
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerow(row)


def log_trade(s, ts, symbol, side, price, qty, usd, reason, pnl=""):
    append_csv(TRADES, ["zaman_tr", "coin", "işlem", "fiyat", "miktar", "usd", "sebep", "kar_zarar_usd"],
               [fmt_time(ts), symbol, side, f"{price:.4f}", f"{qty:.8f}", f"{usd:.2f}", reason,
                pnl if pnl == "" else f"{pnl:.2f}"])
    s["log"].append({"t": ts, "coin": symbol, "side": side, "price": price, "usd": round(usd, 2),
                     "reason": reason, "pnl": None if pnl == "" else round(pnl, 2)})


def sell(s, symbol, price_raw, ts, reason):
    pos = s["positions"].pop(symbol)
    price = price_raw * (1 - SLIPPAGE)
    gross = pos["qty"] * price
    fee = gross * FEE
    net = gross - fee
    pnl = net - pos["cost"]
    s["cash"] += net
    s["fees"] += fee
    s["closed"] += 1
    if pnl > 0:
        s["wins"] += 1
    log_trade(s, ts, symbol, "SAT", price, pos["qty"], net, reason, pnl)


def buy(s, symbol, price_raw, ts, usd, reason):
    price = price_raw * (1 + SLIPPAGE)
    fee = usd * FEE
    qty = (usd - fee) / price
    s["cash"] -= usd
    s["fees"] += fee
    s["positions"][symbol] = {"qty": qty, "entry": price, "cost": usd, "t": ts,
                              "stop": price * (1 - STOP_LOSS), "tp": price * (1 + TAKE_PROFIT),
                              "peak": price}
    log_trade(s, ts, symbol, "AL", price, qty, usd, reason)


# ---------------- Strateji ----------------
def run():
    t = now_ms()
    s = load_state()

    data, sources = {}, set()
    for sym in SYMBOLS:
        kl, src = get_klines(sym)
        sources.add(src)
        data[sym] = kl

    if s is None:
        s = {"start": t, "end": t + DURATION_HOURS * 3600 * 1000, "cash": START_CASH,
             "positions": {}, "fees": 0.0, "closed": 0, "wins": 0, "log": [],
             "last_check": t, "runs": 0, "finished": False,
             "hold_start": {sym: data[sym][-1]["c"] for sym in SYMBOLS}}
        print("Yeni oturum başladı:", fmt_time(t))

    if s["finished"]:
        print("Test bitti, işlem yapılmıyor.")
        return

    finishing = t >= s["end"]
    last_check = s["last_check"]

    for sym in SYMBOLS:
        kl = data[sym]
        ind = indicators(kl)
        closed = [i for i, k in enumerate(kl) if k["close_t"] < t]   # yalnız kapanmış mumlar
        i = closed[-1]
        price_now = kl[-1]["c"]

        # --- açık pozisyon yönetimi: son kontrolden beri oluşan mumlarda SL/TP tara ---
        if sym in s["positions"]:
            pos = s["positions"][sym]
            for k in kl:
                # giriş mumu ve önceki kontrolde tamamen görülmüş mumlar atlanır
                if k["close_t"] <= last_check or k["t"] <= pos["t"] or k["t"] > t:
                    continue
                if k["l"] <= pos["stop"]:
                    reason = "stop-loss" if pos["stop"] < pos["entry"] else "başabaş stop"
                    sell(s, sym, pos["stop"], k["t"], reason)
                    break
                if k["h"] >= pos["tp"]:
                    sell(s, sym, pos["tp"], k["t"], "take-profit")
                    break
                pos["peak"] = max(pos["peak"], k["h"])
                if pos["peak"] >= pos["entry"] * (1 + TRAIL_TRIGGER):
                    pos["stop"] = max(pos["stop"], pos["entry"] * (1 + 2 * FEE + 2 * SLIPPAGE))

        if sym in s["positions"]:
            if finishing:
                sell(s, sym, price_now, t, "test sonu")
            elif ind["fast"][i] < ind["slow"][i]:
                sell(s, sym, price_now, t, "trend döndü (EMA9<EMA21)")
            continue

        # --- giriş ---
        if finishing or len(s["positions"]) >= MAX_POSITIONS:
            continue
        cross_up = any(ind["fast"][j - 1] <= ind["slow"][j - 1] and ind["fast"][j] > ind["slow"][j]
                       for j in (i, i - 1))  # son 2 mumda yukarı kesişme
        trend_ok = kl[i]["c"] > ind["trend"][i]
        rsi_ok = RSI_MIN <= ind["rsi"][i] <= RSI_MAX
        if cross_up and trend_ok and rsi_ok and ind["fast"][i] > ind["slow"][i]:
            equity = s["cash"] + sum(p["qty"] * data[c][-1]["c"] for c, p in s["positions"].items())
            usd = min(s["cash"], equity / MAX_POSITIONS)
            if usd >= 5:
                buy(s, sym, price_now, t, usd,
                    f"EMA9↑EMA21, fiyat>EMA100, RSI {ind['rsi'][i]:.0f}")

    # --- değerleme ---
    prices = {sym: data[sym][-1]["c"] for sym in SYMBOLS}
    equity = s["cash"] + sum(p["qty"] * prices[c] for c, p in s["positions"].items())
    hold_btc = START_CASH * (1 - FEE) * prices["BTCUSDT"] / s["hold_start"]["BTCUSDT"]
    hold_mix = sum(START_CASH / len(SYMBOLS) * (1 - FEE) * prices[c] / s["hold_start"][c] for c in SYMBOLS)

    s["last_check"] = t
    s["runs"] += 1
    s["equity"] = equity
    s["prices"] = prices
    s["hold_btc"] = hold_btc
    s["hold_mix"] = hold_mix
    s["source"] = "/".join(sorted(sources))
    if finishing:
        s["finished"] = True

    append_csv(EQUITY, ["zaman_tr", "unix_ms", "bot_usd", "btc_tut_usd", "sepet_tut_usd", "nakit", "acik_pozisyon"],
               [fmt_time(t), t, f"{equity:.4f}", f"{hold_btc:.4f}", f"{hold_mix:.4f}", f"{s['cash']:.4f}",
                len(s["positions"])])
    save_state(s)
    write_svg()
    write_readme(s)
    print(f"{fmt_time(t)}  bot={equity:.2f}$  btc_tut={hold_btc:.2f}$  açık={list(s['positions'])}")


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

    lines = [
        "# 🤖 Coin Paper Bot — sanal 100$ testi",
        "",
        f"**Durum:** {status}  ·  Başlangıç {fmt_time(s['start'])}  ·  Bitiş {fmt_time(s['end'])} (TR saati)"
        + ("" if s["finished"] else f"  ·  Kalan ~{left:.1f} saat"),
        "",
        "| | Değer |",
        "|---|---|",
        f"| **Bot bakiyesi** | **{eq:.2f}$** ({pct:+.2f}%) |",
        f"| BTC al-tut (karşılaştırma) | {hb:.2f}$ ({(hb/START_CASH-1)*100:+.2f}%) |",
        f"| BTC/ETH/SOL sepet al-tut | {hm:.2f}$ ({(hm/START_CASH-1)*100:+.2f}%) |",
        f"| Nakit | {s['cash']:.2f}$ |",
        f"| Kapanan işlem / kârlı | {s['closed']} / {wr} |",
        f"| Ödenen komisyon | {s['fees']:.3f}$ |",
        f"| Son kontrol | {fmt_time(s['last_check'])} · {s['runs']}. çalıştırma · veri: {s['source']} |",
        "",
        f"Şu an bot, {verdict}.",
        "",
        "![Bakiye grafiği](equity.svg)",
        "",
        "## Açık pozisyonlar",
        "",
    ]
    if s["positions"]:
        lines += ["| Coin | Giriş | Şimdi | K/Z | Stop | Hedef |", "|---|---|---|---|---|---|"]
        for c, p in s["positions"].items():
            now = s["prices"][c]
            pnl = p["qty"] * now * (1 - FEE) - p["cost"]
            lines.append(f"| {c} | {p['entry']:.4f} | {now:.4f} | {pnl:+.2f}$ | {p['stop']:.4f} | {p['tp']:.4f} |")
    else:
        lines.append("Yok — bot nakitte bekliyor.")
    lines += ["", "## Son işlemler", ""]
    if s["log"]:
        lines += ["| Zaman | Coin | İşlem | Fiyat | USD | Sebep | K/Z |", "|---|---|---|---|---|---|---|"]
        for e in reversed(s["log"][-15:]):
            pnl = "" if e["pnl"] is None else f"{e['pnl']:+.2f}$"
            lines.append(f"| {fmt_time(e['t'])} | {e['coin']} | {e['side']} | {e['price']:.4f} | "
                         f"{e['usd']:.2f} | {e['reason']} | {pnl} |")
    else:
        lines.append("Henüz işlem yok. Bot sinyal bekliyor.")
    lines += [
        "",
        "## Strateji",
        "",
        f"- Coinler: {', '.join(SYMBOLS)} · 15 dakikalık mumlar · canlı Binance fiyatı",
        f"- **Alış:** EMA{EMA_FAST}, EMA{EMA_SLOW}'i yukarı kesiyor + fiyat EMA{EMA_TREND} üstünde (yükseliş trendi) "
        f"+ RSI {RSI_MIN}–{RSI_MAX} arası",
        f"- **Satış:** -%{STOP_LOSS*100:.0f} stop-loss · +%{TAKE_PROFIT*100:.1f} kâr al · "
        f"+%{TRAIL_TRIGGER*100:.1f} kâra geçince stop başabaşa çekilir · EMA{EMA_FAST} aşağı keserse çık",
        f"- Pozisyon başına bakiyenin 1/{MAX_POSITIONS}'ü · komisyon %{FEE*100:.1f} + kayma %{SLIPPAGE*100:.2f}",
        "- **Gerçek emir yok.** Tüm işlemler sanaldır.",
        "",
        "Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv)",
        "",
    ]
    with open(README, "w") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    run()
