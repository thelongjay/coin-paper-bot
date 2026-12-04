"""
Sanal 100$ ile 24 saatlik kripto paper trading botu — tüm piyasa taraması.

Her çalıştırmada (GitHub Actions, 5 dakikada bir):
  1. Binance'teki tüm USDT spot paritelerini çeker, likit olmayanları ve stabil coinleri eler
  2. Her coin için canlı 15 dakikalık mumları çeker (veri: data-api.binance.vision)
  3. Açık pozisyonlarda stop-loss / take-profit / trend dönüşü kontrol eder
  4. Tüm piyasada giriş sinyali arar, en likit adaylardan başlayarak alır
  5. state.json, trades.csv, equity.csv, equity.svg ve README.md dosyalarını günceller

Gerçek emir YOKTUR. Komisyon (%0.1) ve kayma (%0.1) hesaba katılır.
"""
import csv
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta

# ---------------- Ayarlar ----------------
START_CASH = 100.0
BENCH = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]   # karşılaştırma sepeti
INTERVAL = "15m"
DURATION_HOURS = 24
MAX_POSITIONS = 3
MIN_QUOTE_VOL = 5_000_000   # 24 saatlik hacmi 5M$ altındaki coinler taranmaz (gerçekçi dolum için)
MAX_24H_PUMP = 25.0         # son 24 saatte %25+ fırlamış coine binilmez
FEE = 0.001                 # Binance spot taker komisyonu
SLIPPAGE = 0.001            # altcoinlerde kayma daha fazla
ATR_LEN = 14
STOP_ATR = 1.5              # stop = 1.5 x ATR ...
STOP_MIN, STOP_MAX = 0.015, 0.05   # ... ama %1.5 ile %5 arasında
REWARD_RISK = 2.0           # hedef = 2 x stop mesafesi
EMA_FAST, EMA_SLOW, EMA_TREND = 9, 21, 100
RSI_LEN = 14
RSI_MIN, RSI_MAX = 50, 70
COOLDOWN_MIN = 60           # bir coinden çıktıktan sonra 60 dk o coine tekrar girilmez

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


# ---------------- Veri ----------------
def http_json(url, tries=3):
    last = None
    for _ in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "coin-paper-bot"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            last = e
            time.sleep(1.5)
    raise last


def universe():
    """Likit USDT paritelerini 24s hacme göre sıralı döndürür: {symbol: ticker}"""
    tickers = http_json(f"{API}/ticker/24hr")
    out = {}
    for t in tickers:
        sym = t["symbol"]
        if not sym.endswith("USDT"):
            continue
        base = sym[:-4]
        if base in STABLE or base.endswith(("UP", "DOWN", "BULL", "BEAR")):
            continue
        if float(t["quoteVolume"]) < MIN_QUOTE_VOL or float(t["lastPrice"]) <= 0:
            continue
        if time.time() * 1000 - int(t["closeTime"]) > 3600_000:   # işlem görmeyen / delist edilmiş
            continue
        out[sym] = {"vol": float(t["quoteVolume"]), "chg": float(t["priceChangePercent"])}
    return dict(sorted(out.items(), key=lambda kv: -kv[1]["vol"]))


def klines(symbol, limit=200):
    rows = http_json(f"{API}/klines?symbol={symbol}&interval={INTERVAL}&limit={limit}")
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


def log_trade(s, ts, symbol, side, price, qty, usd, reason, pnl=None):
    append_csv(TRADES, ["zaman_tr", "coin", "işlem", "fiyat", "miktar", "usd", "sebep", "kar_zarar_usd"],
               [fmt_time(ts), symbol, side, f"{price:.8g}", f"{qty:.8g}", f"{usd:.2f}", reason,
                "" if pnl is None else f"{pnl:.2f}"])
    s["log"].append({"t": ts, "coin": symbol, "side": side, "price": price, "usd": round(usd, 2),
                     "reason": reason, "pnl": None if pnl is None else round(pnl, 2)})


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
    s["wins"] += pnl > 0
    s.setdefault("cooldown", {})[symbol] = max(ts, now_ms()) + COOLDOWN_MIN * 60_000
    log_trade(s, ts, symbol, "SAT", price, pos["qty"], net, reason, pnl)


def buy(s, symbol, price_raw, ts, usd, stop_pct, reason):
    price = price_raw * (1 + SLIPPAGE)
    fee = usd * FEE
    qty = (usd - fee) / price
    s["cash"] -= usd
    s["fees"] += fee
    s["positions"][symbol] = {"qty": qty, "entry": price, "cost": usd, "t": ts, "risk": stop_pct,
                              "stop": price * (1 - stop_pct), "tp": price * (1 + REWARD_RISK * stop_pct),
                              "peak": price}
    log_trade(s, ts, symbol, "AL", price, qty, usd, reason)


# ---------------- Strateji ----------------
def run():
    t = now_ms()
    s = load_state()
    if s and s.get("finished"):
        print("Test bitti, işlem yapılmıyor.")
        return True

    uni = universe()
    held = list(s["positions"]) if s else []
    symbols = list(dict.fromkeys(BENCH + held + list(uni)))
    data = fetch_all(symbols)
    missing = [b for b in BENCH if b not in data]
    if missing:
        raise RuntimeError(f"karşılaştırma verisi yok: {missing}")

    if s is None:
        s = {"start": t, "end": t + DURATION_HOURS * 3600 * 1000, "cash": START_CASH,
             "positions": {}, "fees": 0.0, "closed": 0, "wins": 0, "log": [],
             "last_check": t, "runs": 0, "finished": False,
             "hold_start": {b: data[b][-1]["c"] for b in BENCH}}
        print("Yeni oturum başladı:", fmt_time(t))

    finishing = t >= s["end"]
    last_check = s["last_check"]
    prices = {sym: kl[-1]["c"] for sym, kl in data.items()}
    for sym, p in s["positions"].items():            # veri gelmezse son bilinen fiyatı kullan
        prices.setdefault(sym, s.get("prices", {}).get(sym, p["entry"]))

    # --- 1) açık pozisyonlar ---
    for sym in list(s["positions"]):
        if sym not in data:
            continue
        kl, pos = data[sym], s["positions"][sym]
        for k in kl:
            # giriş mumu ve önceki kontrolde tamamen görülmüş mumlar atlanır
            if k["close_t"] <= last_check or k["t"] <= pos["t"] or k["t"] > t:
                continue
            if k["l"] <= pos["stop"]:
                sell(s, sym, pos["stop"], k["t"], "stop-loss" if pos["stop"] < pos["entry"] else "başabaş stop")
                break
            if k["h"] >= pos["tp"]:
                sell(s, sym, pos["tp"], k["t"], "take-profit")
                break
            pos["peak"] = max(pos["peak"], k["h"])
            if pos["peak"] >= pos["entry"] * (1 + pos["risk"]):        # +1R kâra geçince başabaş
                pos["stop"] = max(pos["stop"], pos["entry"] * (1 + 2 * FEE + 2 * SLIPPAGE))
        if sym not in s["positions"]:
            continue
        ind = indicators(kl)
        i = max(j for j, k in enumerate(kl) if k["close_t"] < t)
        if finishing:
            sell(s, sym, prices[sym], t, "test sonu")
        elif ind["fast"][i] < ind["slow"][i]:
            sell(s, sym, prices[sym], t, "trend döndü (EMA9<EMA21)")

    # --- 2) tüm piyasada sinyal tara ---
    signals = []
    for sym in uni:
        if sym not in data or sym in s["positions"] or s.get("cooldown", {}).get(sym, 0) > t:
            continue
        kl = data[sym]
        ind = indicators(kl)
        i = max(j for j, k in enumerate(kl) if k["close_t"] < t)
        cross_up = any(ind["fast"][j - 1] <= ind["slow"][j - 1] and ind["fast"][j] > ind["slow"][j] for j in (i, i - 1))
        if (cross_up and ind["fast"][i] > ind["slow"][i] and kl[i]["c"] > ind["trend"][i]
                and RSI_MIN <= ind["rsi"][i] <= RSI_MAX and uni[sym]["chg"] < MAX_24H_PUMP):
            stop_pct = min(max(STOP_ATR * ind["atr"][i] / kl[i]["c"], STOP_MIN), STOP_MAX)
            signals.append((sym, ind["rsi"][i], stop_pct))

    bought = []
    if not finishing:
        for sym, r, stop_pct in signals:              # en likitten başlayarak
            if len(s["positions"]) >= MAX_POSITIONS:
                break
            equity = s["cash"] + sum(p["qty"] * prices[c] for c, p in s["positions"].items())
            usd = min(s["cash"], equity / MAX_POSITIONS)
            if usd < 5:
                break
            buy(s, sym, prices[sym], t, usd, stop_pct,
                f"EMA9↑EMA21, trend↑, RSI {r:.0f}, stop -%{stop_pct*100:.1f}")
            bought.append(sym)

    # --- 3) değerleme ---
    equity = s["cash"] + sum(p["qty"] * prices[c] for c, p in s["positions"].items())
    hold_btc = START_CASH * (1 - FEE) * prices["BTCUSDT"] / s["hold_start"]["BTCUSDT"]
    hold_mix = sum(START_CASH / len(BENCH) * (1 - FEE) * prices[b] / s["hold_start"][b] for b in BENCH)
    movers = sorted(((sym, v["chg"]) for sym, v in uni.items()), key=lambda x: -x[1])

    s.update({"last_check": t, "runs": s["runs"] + 1, "equity": equity, "hold_btc": hold_btc,
              "hold_mix": hold_mix, "scanned": len([x for x in uni if x in data]),
              "prices": {c: prices[c] for c in set(s["positions"]) | set(BENCH)},
              "last_signals": [x[0] for x in signals], "top_movers": movers[:5], "finished": finishing})

    append_csv(EQUITY, ["zaman_tr", "unix_ms", "bot_usd", "btc_tut_usd", "sepet_tut_usd", "nakit", "acik_pozisyon", "taranan"],
               [fmt_time(t), t, f"{equity:.4f}", f"{hold_btc:.4f}", f"{hold_mix:.4f}", f"{s['cash']:.4f}",
                len(s["positions"]), s["scanned"]])
    save_state(s)
    write_svg()
    write_readme(s)
    print(f"{fmt_time(t)}  taranan={s['scanned']}  sinyal={len(signals)}  alınan={bought}  "
          f"bot={equity:.2f}$  btc_tut={hold_btc:.2f}$  açık={list(s['positions'])}")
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
    movers = ", ".join(f"{m.replace('USDT', '')} {c:+.1f}%" for m, c in s["top_movers"])

    lines = [
        "# 🤖 Coin Paper Bot — sanal 100$, tüm piyasa",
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
        f"| Son tarama | {fmt_time(s['last_check'])} · {s['scanned']} coin · {s['runs']}. tarama |",
        f"| Son taramada sinyal | {sig} |",
        f"| 24s en çok yükselenler | {movers} |",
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
            lines.append(f"| {c} | {p['entry']:.6g} | {now:.6g} | {pnl:+.2f}$ | {p['stop']:.6g} | {p['tp']:.6g} |")
    else:
        lines.append("Yok — bot nakitte bekliyor.")
    lines += ["", "## Son işlemler", ""]
    if s["log"]:
        lines += ["| Zaman | Coin | İşlem | Fiyat | USD | Sebep | K/Z |", "|---|---|---|---|---|---|---|"]
        for e in reversed(s["log"][-20:]):
            pnl = "" if e["pnl"] is None else f"{e['pnl']:+.2f}$"
            lines.append(f"| {fmt_time(e['t'])} | {e['coin']} | {e['side']} | {e['price']:.6g} | "
                         f"{e['usd']:.2f} | {e['reason']} | {pnl} |")
    else:
        lines.append("Henüz işlem yok. Bot sinyal bekliyor.")
    lines += [
        "",
        "## Strateji",
        "",
        f"- **Tarama:** Binance'teki tüm USDT spot pariteleri, 24s hacmi {MIN_QUOTE_VOL/1e6:.0f}M$ üstü olanlar "
        "(stabil coinler ve kaldıraçlı tokenler hariç) · 15 dakikalık mumlar · 5 dakikada bir",
        f"- **Alış:** EMA{EMA_FAST}, EMA{EMA_SLOW}'i yukarı kesiyor + fiyat EMA{EMA_TREND} üstünde "
        f"+ RSI {RSI_MIN}–{RSI_MAX} + son 24s'te %{MAX_24H_PUMP:.0f}'ten fazla fırlamamış. Birden çok sinyal varsa en likit olan önce.",
        f"- **Satış:** Stop = coinin oynaklığına göre (1.5×ATR, %{STOP_MIN*100:.1f}–%{STOP_MAX*100:.0f}) · "
        f"hedef = {REWARD_RISK:.0f}× stop · stop mesafesi kadar kâra geçince stop başabaşa çekilir · EMA{EMA_FAST} aşağı keserse çık · "
        f"çıkılan coine {COOLDOWN_MIN} dk tekrar girilmez",
        f"- En fazla {MAX_POSITIONS} pozisyon, her biri bakiyenin 1/{MAX_POSITIONS}'ü · komisyon %{FEE*100:.1f} + kayma %{SLIPPAGE*100:.1f}",
        "- **Gerçek emir yok.** Tüm işlemler sanaldır.",
        "",
        "Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv)",
        "",
    ]
    with open(README, "w") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    done = run()
    sys.exit(10 if done else 0)
