"""
Geçmiş veri testi: aynı strateji kodunu (strategy.py) son N günün gerçek 15 dakikalık Binance mumlarında çalıştırır
ve birkaç varyantı yan yana karşılaştırır. Çıktılar backtest/ klasörüne yazılır.

Kullanım: python3 backtest.py [gün=90] [coin_sayısı=80]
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

API = "https://data-api.binance.vision/api/v3"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backtest")
TR = timezone(timedelta(hours=3))
STABLE = {"USDC", "FDUSD", "TUSD", "BUSD", "DAI", "USDP", "EUR", "AEUR", "USDE", "XUSD", "RLUSD", "BFUSD",
          "PAXG", "XAUT", "USD1", "EURI", "UST", "USTC", "PYUSD", "GBP", "TRY", "BRL"}
BENCH = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
MIN_VOL_24H = 5_000_000
WARMUP_DAYS = 12

VARIANTS = {
    "v2 — Tur 2 stratejisi": dict(btc_filter=False, h1_filter=False, exit_mode="tp", flip_exit="15m"),
    "v2 + iz süren stop": dict(btc_filter=False, h1_filter=False, exit_mode="trail", flip_exit="1h"),
    "v3 filtreler + 2R hedef": dict(btc_filter=True, h1_filter=True, exit_mode="tp", flip_exit="15m"),
    "v3 tam (filtreler + iz süren stop)": dict(btc_filter=True, h1_filter=True, exit_mode="trail", flip_exit="1h"),
}
SHORT_VARIANTS = {
    "v3 tam — long + short": dict(),
    "v3 — sadece short": dict(allow_long=False),
    "sadece short, geniş stop (3 ATR), iz 4 ATR, risk %1, en fazla 3x":
        dict(allow_long=False, STOP_ATR=3.0, STOP_MAX=0.10, TRAIL_ATR=4.0, RISK=0.01, MAX_LEV=3.0),
    "sadece short, geniş stop, BTC filtresi yok":
        dict(allow_long=False, STOP_ATR=3.0, STOP_MAX=0.10, TRAIL_ATR=4.0, RISK=0.01, MAX_LEV=3.0, btc_filter=False),
}
WIDE = dict(STOP_ATR=3.0, STOP_MAX=0.10, TRAIL_ATR=4.0, RISK=0.01, MAX_LEV=3.0)
REGIME_VARIANTS = {
    "v3 tam — her yöne (referans)": dict(),
    "sadece short, geniş stop (referans)": dict(allow_long=False, **WIDE),
    "rejim: boğada long, ayıda short, kararsızda bekle": dict(regime_mode="wait", **WIDE),
    "rejim: kararsızda iki yön": dict(regime_mode="both", **WIDE),
}
COLORS = ["#9ca3af", "#a855f7", "#10b981", "#2563eb"]


def http_json(url, tries=4):
    last = None
    for a in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "coin-paper-bot-backtest"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            last = e
            time.sleep(2 * (a + 1))
    raise last


def universe(n):
    out = []
    for t in http_json(f"{API}/ticker/24hr"):
        sym = t["symbol"]
        if not sym.endswith("USDT") or not sym.isascii():
            continue
        base = sym[:-4]
        if base in STABLE or base.endswith(("UP", "DOWN", "BULL", "BEAR")):
            continue
        if time.time() * 1000 - int(t["closeTime"]) > 3600_000:
            continue
        out.append((float(t["quoteVolume"]), sym))
    out.sort(reverse=True)
    syms = [s for _, s in out[:n]]
    return list(dict.fromkeys(BENCH + syms))


def history(sym, start, end):
    rows, t = [], start
    while t < end:
        q = f"{API}/klines?symbol={urllib.parse.quote(sym)}&interval=15m&startTime={t}&endTime={end}&limit=1000"
        batch = http_json(q)
        if not batch:
            break
        rows += batch
        t = int(batch[-1][0]) + S.M15
        if len(batch) < 1000:
            break
    return [{"t": int(r[0]), "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": float(r[4]),
             "close_t": int(r[6]), "qv": float(r[7])} for r in rows]


def history_daily(sym, start, end):
    rows = http_json(f"{API}/klines?symbol={sym}&interval=1d&startTime={start}&endTime={end}&limit=1000")
    return [{"t": int(r[0]), "c": float(r[4]), "close_t": int(r[6])} for r in rows]


def run_variant(name, overrides, data, inds, grid, test_start, vol24, regs=None):
    p = dict(S.DEFAULTS, **overrides)
    idx = {sym: {k["t"]: i for i, k in enumerate(kl)} for sym, kl in data.items()}
    btc_i = idx["BTCUSDT"]
    trades = []

    def log(s, ts, sym, action, price, pos, reason, net):
        if action == "KAPAT":
            trades.append({"zaman": ts, "coin": sym, "yön": pos["side"], "kaldıraç": round(pos["lev"], 2),
                           "giriş": pos["entry"], "çıkış": price, "süre_saat": round((ts - pos["t"]) / 3600_000, 2),
                           "sebep": reason, "net": net, "r": net / max(pos["notional"] * pos["risk"], 1e-9)})

    first = next(i for i, t in enumerate(grid) if t >= test_start)
    hold0 = {b: data[b][idx[b][grid[first]]]["c"] for b in BENCH}
    s = S.new_state(p, grid[first], grid[-1], hold0)
    prices = {}
    curve = []
    rp, regime = 0, "neutral"
    s["regime_time"] = {"bull": 0, "bear": 0, "neutral": 0}
    for T in grid[first:]:
        now = T + S.M15
        while regs and rp < len(regs) and regs[rp][0] < now:
            regime = regs[rp][1]
            rp += 1
        s["regime_time"][regime] += 1
        for sym, kl in data.items():
            i = idx[sym].get(T)
            if i is not None:
                prices[sym] = kl[i]["c"]
        # 1) açık pozisyonlar: bu mumun yüksek/düşüğü
        for sym in list(s["positions"]):
            i = idx[sym].get(T)
            if i is None or T <= s["positions"][sym]["t"]:
                continue
            S.manage_candle(s, p, sym, data[sym][i], now, log)
        S.accrue_funding(s, p, prices, S.M15)
        # 2) trend dönüşü (mum kapanışında)
        for sym in list(s["positions"]):
            i = idx[sym].get(T)
            if i is not None and S.trend_flipped(inds[sym], i, s["positions"][sym]["side"], p):
                S.close_pos(s, p, sym, prices[sym], now, "trend döndü", now, log)
        # 3) sinyaller
        bi = btc_i.get(T)
        btc_up = inds["BTCUSDT"]["h1_up"][bi] if bi is not None else None
        cands = []
        for sym in data:
            i = idx[sym].get(T)
            if (i is None or sym in s["positions"] or s["cooldown"].get(sym, 0) > now
                    or vol24[sym][i] < MIN_VOL_24H):
                continue
            sig = S.signal(inds[sym], i, p, btc_up, regime)
            if sig:
                cands.append((vol24[sym][i], sym, sig, inds[sym]["atr"][i]))
        for _, sym, (side, stop_pct, r), a in sorted(cands, reverse=True):
            if not S.open_pos(s, p, sym, side, prices[sym], T, prices, stop_pct, a, f"RSI {r:.0f}", log):
                break
        eq = S.equity(s, prices)
        S.mark(s, eq)
        curve.append((now, eq))
    for sym in list(s["positions"]):
        S.close_pos(s, p, sym, prices[sym], grid[-1], "test sonu", grid[-1], log)
    return s, trades, curve


def stats(s, trades, curve, start_cash):
    def side(sd):
        t = [x for x in trades if x["yön"] == sd]
        return len(t), sum(x["net"] > 0 for x in t), sum(x["net"] for x in t)
    gp = sum(x["net"] for x in trades if x["net"] > 0)
    gl = -sum(x["net"] for x in trades if x["net"] < 0)
    final = s["cash"]
    # 30 günlük dilimler
    months, m0 = [], curve[0][1] if curve else start_cash
    span = (30 if len(curve) <= 130 * 96 else 90) * 96
    for j in range(0, len(curve), span):
        seg = curve[j:j + span]
        months.append((seg[-1][1] / m0 - 1) * 100)
        m0 = seg[-1][1]
    return {
        "son_bakiye": final, "getiri_%": (final / start_cash - 1) * 100, "max_dd_%": s["max_dd"] * 100,
        "işlem": len(trades), "kazanma_%": 100 * sum(x["net"] > 0 for x in trades) / max(len(trades), 1),
        "profit_factor": gp / gl if gl else float("inf"), "long": side("LONG"), "short": side("SHORT"),
        "komisyon": s["fees"], "funding": s["funding"], "likidasyon": s["liquidations"],
        "maliyet_öncesi": sum(x["net"] for x in trades) + s["fees"] + s["funding"],
        "ort_R": sum(x["r"] for x in trades) / max(len(trades), 1),
        "en_iyi": max((x["net"] for x in trades), default=0), "en_kötü": min((x["net"] for x in trades), default=0),
        "ort_süre_saat": sum(x["süre_saat"] for x in trades) / max(len(trades), 1),
        "aylık_%": months,
    }


def svg(curves, btc_curve, path, start_cash):
    W, H, P = 760, 360, 50
    allv = [v for c in curves.values() for _, v in c] + [v for _, v in btc_curve] + [start_cash]
    lo, hi = min(allv), max(allv)
    pad = (hi - lo) * 0.08 or 1
    lo, hi = lo - pad, hi + pad
    t0, t1 = btc_curve[0][0], btc_curve[-1][0]
    X = lambda t: P + (t - t0) / (t1 - t0) * (W - 2 * P)
    Y = lambda v: H - P - (v - lo) / (hi - lo) * (H - 2 * P)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>']
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        o.append(f'<line x1="{P}" x2="{W-P}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#e5e7eb"/>')
        o.append(f'<text x="{P-6}" y="{Y(v)+4:.1f}" text-anchor="end" fill="#6b7280">{v:.0f}</text>')
    o.append(f'<line x1="{P}" x2="{W-P}" y1="{Y(start_cash):.1f}" y2="{Y(start_cash):.1f}" stroke="#111" stroke-dasharray="4 4"/>')
    for t in (t0, (t0 + t1) // 2, t1):
        o.append(f'<text x="{X(t):.1f}" y="{H-P+18}" text-anchor="middle" fill="#6b7280">'
                 f'{datetime.fromtimestamp(t/1000, TR):%d.%m.%Y}</text>')
    series = [("BTC al-tut", btc_curve, "#f59e0b")] + [(n, c, COLORS[i]) for i, (n, c) in enumerate(curves.items())]
    for n, c, col in series:
        step = max(1, len(c) // 600)
        pts = " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in c[::step] + [c[-1]])
        o.append(f'<polyline fill="none" stroke="{col}" stroke-width="{2.2 if n.startswith("v3 tam") else 1.4}" points="{pts}"/>')
    for i, (n, c, col) in enumerate(series):
        y = 14 + i * 15
        o.append(f'<rect x="{P+6}" y="{y-9}" width="10" height="10" fill="{col}"/>')
        o.append(f'<text x="{P+20}" y="{y}" fill="#111">{n}: {c[-1][1]:.0f}$</text>')
    o.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(o))


def main():
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 90
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 80
    vset = sys.argv[3] if len(sys.argv) > 3 else "main"
    variants = {"short": SHORT_VARIANTS, "regime": REGIME_VARIANTS}.get(vset, VARIANTS)
    out_name = "RESULTS.md" if vset == "main" else f"RESULTS_{vset}.md"
    svg_name = "equity.svg" if vset == "main" else f"equity_{vset}.svg"
    os.makedirs(OUT, exist_ok=True)
    end = int(time.time() * 1000) // S.M15 * S.M15
    test_start = end - days * 86400_000
    start = test_start - WARMUP_DAYS * 86400_000
    syms = universe(n)
    print(f"{len(syms)} coin indiriliyor ({days}+{WARMUP_DAYS} gün)...")
    with ThreadPoolExecutor(max_workers=8) as ex:
        res = dict(ex.map(lambda s_: (s_, history(s_, start, end)), syms))
    data = {s_: kl for s_, kl in res.items() if len(kl) > 500 and kl[-1]["close_t"] < end + S.M15}
    missing = [b for b in BENCH if b not in data]
    if missing:
        raise SystemExit(f"veri yok: {missing}")
    grid = [k["t"] for k in data["BTCUSDT"]]
    regs = S.daily_regimes(history_daily("BTCUSDT", start - 80 * 86400_000, end), S.DEFAULTS)
    print(f"{len(data)} coin hazır, {len(grid)} mum")

    p0 = S.DEFAULTS
    inds = {s_: S.indicators(kl, p0) for s_, kl in data.items()}
    vol24 = {}
    for s_, kl in data.items():
        acc, run_ = [], 0.0
        for i, k in enumerate(kl):
            run_ += k["qv"] - (kl[i - 96]["qv"] if i >= 96 else 0)
            acc.append(run_ if i >= 95 else 0)
        vol24[s_] = acc

    results, curves = {}, {}
    for i, (name, ov) in enumerate(variants.items()):
        t0 = time.time()
        s, trades, curve = run_variant(name, ov, data, inds, grid, test_start, vol24, regs)
        rt = s["regime_time"]
        results[name] = stats(s, trades, curve, p0["START_CASH"])
        curves[name] = curve
        print(f"{name}: {results[name]['son_bakiye']:.2f}$  işlem={results[name]['işlem']}  ({time.time()-t0:.0f}s)")
        if name.startswith("v3 tam") and vset == "main":
            with open(os.path.join(OUT, "trades_v3.csv"), "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(trades[0].keys()) if trades else ["zaman"])
                w.writeheader()
                for t in trades:
                    w.writerow(dict(t, zaman=datetime.fromtimestamp(t["zaman"] / 1000, TR).strftime("%d.%m.%Y %H:%M"),
                                    net=round(t["net"], 3), r=round(t["r"], 2)))

    bidx = {k["t"]: i for i, k in enumerate(data["BTCUSDT"])}
    b0 = data["BTCUSDT"][bidx[curves[next(iter(curves))][0][0] - S.M15]]["c"]
    btc_curve = [(t, p0["START_CASH"] * 0.999 * data["BTCUSDT"][bidx[t - S.M15]]["c"] / b0)
                 for t, _ in curves[next(iter(curves))]]
    btc_ret = (btc_curve[-1][1] / p0["START_CASH"] - 1) * 100
    svg(curves, btc_curve, os.path.join(OUT, svg_name), p0["START_CASH"])

    fmt = lambda ms: datetime.fromtimestamp(ms / 1000, TR).strftime("%d.%m.%Y")
    L = [f"# Backtest — son {days} gün ({fmt(test_start)} – {fmt(end)})", "",
         f"{len(data)} coin · 15 dakikalık mumlar · başlangıç 100$ · komisyon %0.05 + kayma %0.1 + funding · "
         f"BTC al-tut: **{btc_ret:+.1f}%** · BTC günlük rejimi: boğa %{100*rt['bull']/max(sum(rt.values()),1):.0f}, "
         f"ayı %{100*rt['bear']/max(sum(rt.values()),1):.0f}, kararsız %{100*rt['neutral']/max(sum(rt.values()),1):.0f} zaman", "",
         f"![Bakiye eğrileri]({svg_name})", "",
         "| Varyant | Son bakiye | Getiri | Max düşüş | İşlem | Kazanma | Profit factor | Long (adet/K/Z) | Short (adet/K/Z) | Komisyon | Maliyet öncesi K/Z | Likidasyon |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n_, r in results.items():
        L.append(f"| {n_} | {r['son_bakiye']:.2f}$ | {r['getiri_%']:+.1f}% | -{r['max_dd_%']:.1f}% | {r['işlem']} | "
                 f"{r['kazanma_%']:.0f}% | {r['profit_factor']:.2f} | {r['long'][0]} / {r['long'][2]:+.1f}$ | "
                 f"{r['short'][0]} / {r['short'][2]:+.1f}$ | {r['komisyon']:.1f}$ | {r['maliyet_öncesi']:+.1f}$ | {r['likidasyon']} |")
    L += ["", f"**{30 if days <= 130 else 90} günlük dilimler (%):**", ""]
    for n_, r in results.items():
        L.append(f"- {n_}: " + " · ".join(f"{m:+.1f}" for m in r["aylık_%"]))
    L += ["", "Not: Coin listesi bugünkü en yüksek hacimli coinlerden seçildi (hayatta kalma yanlılığı). "
          "Sonuçlar geleceği garanti etmez.", ""]
    with open(os.path.join(OUT, out_name), "w") as f:
        f.write("\n".join(L))
    with open(os.path.join(OUT, out_name.replace(".md", ".json").lower()), "w") as f:
        json.dump({"btc_%": btc_ret, "days": days, "coins": len(data), "results": results}, f, indent=1, default=str)
    print("\n".join(L))


if __name__ == "__main__":
    main()
