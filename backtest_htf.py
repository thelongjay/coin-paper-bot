"""
Yüksek zaman dilimi (4 saatlik mum) strateji aileleri — 2 yıllık backtest.

  A) 4s trend takibi      : EMA20 / EMA100 kesişmesi, iz süren ATR stop
  B) 20 günlük kırılım    : 120 mumluk (20 gün) zirve/dip kırılımı, 10 günlük ters kanal ya da ATR stop ile çıkış
  C) Haftalık göreceli güç: her hafta son 30 günün en güçlü K coininde long, en zayıf K coininde short

A ve B, strategy.py'nin pozisyon motorunu (komisyon, kayma, funding, likidasyon, gap'li stop) kullanır.
Kullanım: python3 backtest_htf.py [gün=730] [coin=60]
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta

import strategy as S
from backtest import http_json, universe, history_daily, API, BENCH, OUT, TR
import urllib.parse

H4 = 4 * 3600_000
BARS_DAY = 6
MIN_VOL_24H = 5_000_000
WARMUP_DAYS = 60

BASE = dict(S.DEFAULTS, MAX_POSITIONS=5, RISK=0.01, MAX_LEV=3.0, STOP_MIN=0.03, STOP_MAX=0.25,
            exit_mode="trail", COOLDOWN_MIN=240, btc_filter=False, h1_filter=False)

VARIANTS = {
    "A) 4s trend takibi": dict(kind="trend", STOP_ATR=3.0, TRAIL_ATR=4.0),
    "A) 4s trend + günlük rejim": dict(kind="trend", STOP_ATR=3.0, TRAIL_ATR=4.0, regime_mode="wait"),
    "B) 20 günlük kırılım": dict(kind="breakout", STOP_ATR=5.0, TRAIL_ATR=6.0),
    "B) 20 günlük kırılım + günlük rejim": dict(kind="breakout", STOP_ATR=5.0, TRAIL_ATR=6.0, regime_mode="wait"),
    "C) Haftalık göreceli güç (3+3)": dict(kind="momentum", K=3),
    "C) Haftalık göreceli güç (5+5)": dict(kind="momentum", K=5),
}
ROBUST = {
    "A temel (EMA 20/100, stop 3 ATR, iz 4 ATR)": dict(kind="trend", STOP_ATR=3.0, TRAIL_ATR=4.0),
    "A EMA 15/80": dict(kind="trend", STOP_ATR=3.0, TRAIL_ATR=4.0, EF=15, ES=80),
    "A EMA 25/125": dict(kind="trend", STOP_ATR=3.0, TRAIL_ATR=4.0, EF=25, ES=125),
    "A dar stop (2 ATR, iz 3 ATR)": dict(kind="trend", STOP_ATR=2.0, TRAIL_ATR=3.0),
    "A geniş stop (4 ATR, iz 5 ATR)": dict(kind="trend", STOP_ATR=4.0, TRAIL_ATR=5.0),
    "A sadece ilk 30 coin (en likit)": dict(kind="trend", STOP_ATR=3.0, TRAIL_ATR=4.0, TOPN=30),
}
COLORS = ["#2563eb", "#93c5fd", "#10b981", "#6ee7b7", "#a855f7", "#d8b4fe"]


def history4h(sym, start, end):
    rows, t = [], start
    while t < end:
        q = f"{API}/klines?symbol={urllib.parse.quote(sym)}&interval=4h&startTime={t}&endTime={end}&limit=1000"
        batch = http_json(q)
        if not batch:
            break
        rows += batch
        t = int(batch[-1][0]) + H4
        if len(batch) < 1000:
            break
    return [{"t": int(r[0]), "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": float(r[4]),
             "close_t": int(r[6]), "qv": float(r[7])} for r in rows]


def prep(kl):
    c = [k["c"] for k in kl]
    f, sl = S.ema(c, 20), S.ema(c, 100)
    a = S.atr(kl, 14)
    n = len(kl)
    hi120 = [None] * n
    lo120 = [None] * n
    hi60 = [None] * n
    lo60 = [None] * n
    for i in range(n):
        if i >= 120:
            w = kl[i - 120:i]
            hi120[i], lo120[i] = max(k["h"] for k in w), min(k["l"] for k in w)
        if i >= 60:
            w = kl[i - 60:i]
            hi60[i], lo60[i] = max(k["h"] for k in w), min(k["l"] for k in w)
    vol, run = [], 0.0
    for i, k in enumerate(kl):
        run += k["qv"] - (kl[i - BARS_DAY]["qv"] if i >= BARS_DAY else 0)
        vol.append(run if i >= BARS_DAY - 1 else 0)
    return {"c": c, "fast": f, "slow": sl, "atr": a, "hi120": hi120, "lo120": lo120, "hi60": hi60, "lo60": lo60,
            "vol": vol}


def run_stop_variant(ov, data, P_, idx, grid, first, regs):
    p = dict(BASE, **ov)
    trades = []
    if "EF" in p:                                   # farklı EMA uzunlukları
        P_ = {sym: dict(x, fast=S.ema(x["c"], p["EF"]), slow=S.ema(x["c"], p["ES"])) for sym, x in P_.items()}
    if "TOPN" in p:
        keep = set(list(data)[:p["TOPN"] + 3])
        data = {k: v for k, v in data.items() if k in keep}

    def log(s, ts, sym, action, price, pos, reason, net):
        if action == "KAPAT":
            trades.append({"net": net, "side": pos["side"], "reason": reason})

    s = S.new_state(p, grid[first], grid[-1], {})
    prices, curve, rp, regime = {}, [], 0, "neutral"
    for T in grid[first:]:
        now = T + H4
        while rp < len(regs) and regs[rp][0] < now:
            regime = regs[rp][1]
            rp += 1
        for sym, kl in data.items():
            i = idx[sym].get(T)
            if i is not None:
                prices[sym] = kl[i]["c"]
        for sym in list(s["positions"]):
            i = idx[sym].get(T)
            if i is None or T <= s["positions"][sym]["t"]:
                continue
            S.manage_candle(s, p, sym, data[sym][i], now, log)
        S.accrue_funding(s, p, prices, H4)
        # çıkış kuralları (mum kapanışında)
        for sym in list(s["positions"]):
            i = idx[sym].get(T)
            if i is None:
                continue
            x, pos = P_[sym], s["positions"][sym]
            long = pos["side"] == "LONG"
            if p["kind"] == "trend":
                out = (x["fast"][i] < x["slow"][i]) if long else (x["fast"][i] > x["slow"][i])
            else:
                out = (x["lo60"][i] is not None and x["c"][i] < x["lo60"][i]) if long else \
                      (x["hi60"][i] is not None and x["c"][i] > x["hi60"][i])
            if out:
                S.close_pos(s, p, sym, prices[sym], now, "çıkış sinyali", now, log)
        # girişler
        allow_l = allow_s = True
        if p["regime_mode"] == "wait":
            allow_l, allow_s = regime == "bull", regime == "bear"
        cands = []
        for sym in data:
            i = idx[sym].get(T)
            if (i is None or i < 121 or sym in s["positions"] or s["cooldown"].get(sym, 0) > now
                    or P_[sym]["vol"][i] < MIN_VOL_24H):
                continue
            x = P_[sym]
            side = None
            if p["kind"] == "trend":
                if x["fast"][i - 1] <= x["slow"][i - 1] and x["fast"][i] > x["slow"][i]:
                    side = "LONG"
                elif x["fast"][i - 1] >= x["slow"][i - 1] and x["fast"][i] < x["slow"][i]:
                    side = "SHORT"
            else:
                if x["c"][i] > x["hi120"][i]:
                    side = "LONG"
                elif x["c"][i] < x["lo120"][i]:
                    side = "SHORT"
            if side == "LONG" and not allow_l or side == "SHORT" and not allow_s:
                side = None
            if side:
                stop_pct = min(max(p["STOP_ATR"] * x["atr"][i] / x["c"][i], p["STOP_MIN"]), p["STOP_MAX"])
                cands.append((x["vol"][i], sym, side, stop_pct, x["atr"][i]))
        for _, sym, side, stop_pct, a in sorted(cands, reverse=True):
            if not S.open_pos(s, p, sym, side, prices[sym], T, prices, stop_pct, a, "", log):
                break
        eq = S.equity(s, prices)
        S.mark(s, eq)
        curve.append((now, eq))
    for sym in list(s["positions"]):
        S.close_pos(s, p, sym, prices[sym], grid[-1], "test sonu", grid[-1], log)
    return s, trades, curve


def run_momentum(ov, data, P_, idx, grid, first):
    p = dict(BASE, **ov)
    K = p["K"]
    lookback = 30 * BARS_DAY
    trades = []
    s = S.new_state(p, grid[first], grid[-1], {})
    prices, curve = {}, []
    for n, T in enumerate(grid[first:]):
        now = T + H4
        for sym, kl in data.items():
            i = idx[sym].get(T)
            if i is not None:
                prices[sym] = kl[i]["c"]
        S.accrue_funding(s, p, prices, H4)
        eq = S.equity(s, prices)
        if eq <= 0:
            curve.append((now, 0.0))
            break
        if n % (7 * BARS_DAY) == 0:                     # haftalık yeniden dengeleme
            ranks = []
            for sym in data:
                i = idx[sym].get(T)
                if i is None or i < lookback or P_[sym]["vol"][i] < MIN_VOL_24H:
                    continue
                ranks.append((P_[sym]["c"][i] / P_[sym]["c"][i - lookback] - 1, sym))
            ranks.sort()
            if len(ranks) >= 2 * K:
                want = {sym: "LONG" for _, sym in ranks[-K:]}
                want.update({sym: "SHORT" for _, sym in ranks[:K]})
            else:
                want = {}
            for sym in list(s["positions"]):
                if want.get(sym) != s["positions"][sym]["side"]:
                    net = S.close_pos(s, p, sym, prices[sym], now, "dengeleme", now)
                    trades.append({"net": net, "side": "x", "reason": ""})
            eq = S.equity(s, prices)
            notional = eq * 2 / (2 * K)                 # toplam 2x brüt pozisyon (1x long + 1x short)
            for sym, side in want.items():
                if sym in s["positions"]:
                    continue
                m = 1 if side == "LONG" else -1
                price = prices[sym] * (1 + m * p["SLIP"])
                fee = notional * p["FEE"]
                s["cash"] -= fee
                s["fees"] += fee
                s["positions"][sym] = {"side": side, "qty": notional / price, "entry": price, "notional": notional,
                                       "margin": notional / 2, "lev": 2.0, "t": T, "paid": fee, "risk": 0,
                                       "atr": 0, "stop": 0, "tp": None, "liq": 0, "best": price}
        eq = S.equity(s, prices)
        S.mark(s, eq)
        curve.append((now, eq))
    for sym in list(s["positions"]):
        trades.append({"net": S.close_pos(s, p, sym, prices[sym], grid[-1], "test sonu", grid[-1]),
                       "side": "x", "reason": ""})
    return s, trades, curve


def summarize(s, trades, curve, start_cash):
    gp = sum(t["net"] for t in trades if t["net"] > 0)
    gl = -sum(t["net"] for t in trades if t["net"] < 0)
    final = curve[-1][1] if curve else start_cash
    q, q0, span = [], start_cash, 90 * BARS_DAY
    for j in range(0, len(curve), span):
        seg = curve[j:j + span]
        if len(seg) < span * 0.5:
            break
        q.append((seg[-1][1] / q0 - 1) * 100 if q0 > 0 else 0)
        q0 = seg[-1][1]
    return {"son": final, "getiri": (final / start_cash - 1) * 100, "dd": s["max_dd"] * 100, "işlem": len(trades),
            "kazanma": 100 * sum(t["net"] > 0 for t in trades) / max(len(trades), 1),
            "pf": gp / gl if gl else float("inf"), "komisyon": s["fees"], "funding": s["funding"],
            "maliyet_öncesi": final - start_cash + s["fees"] + s["funding"],
            "çeyrekler": q, "pozitif_çeyrek": sum(x > 0 for x in q), "likidasyon": s["liquidations"],
            "long_kz": sum(t["net"] for t in trades if t["side"] == "LONG"),
            "short_kz": sum(t["net"] for t in trades if t["side"] == "SHORT")}


def svg(curves, btc, path):
    W, H, Pd = 760, 380, 50
    allv = [v for c in curves.values() for _, v in c] + [v for _, v in btc] + [100]
    lo, hi = max(min(allv), 1), max(allv)
    import math
    L = lambda v: math.log(max(v, 1))
    llo, lhi = L(lo) - 0.05, L(hi) + 0.05
    t0, t1 = btc[0][0], btc[-1][0]
    X = lambda t: Pd + (t - t0) / (t1 - t0) * (W - 2 * Pd)
    Y = lambda v: H - Pd - (L(v) - llo) / (lhi - llo) * (H - 2 * Pd)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>']
    for v in (10, 25, 50, 100, 200, 400, 800):
        if lo * 0.9 <= v <= hi * 1.1:
            col, dash = ("#111", ' stroke-dasharray="4 4"') if v == 100 else ("#e5e7eb", "")
            o.append(f'<line x1="{Pd}" x2="{W-Pd}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{col}"{dash}/>')
            o.append(f'<text x="{Pd-6}" y="{Y(v)+4:.1f}" text-anchor="end" fill="#6b7280">{v}</text>')
    for t in (t0, (t0 + t1) // 2, t1):
        o.append(f'<text x="{X(t):.1f}" y="{H-Pd+18}" text-anchor="middle" fill="#6b7280">{datetime.fromtimestamp(t/1000, TR):%m.%Y}</text>')
    series = [("BTC al-tut", btc, "#f59e0b")] + [(n, c, COLORS[i]) for i, (n, c) in enumerate(curves.items())]
    for n, c, col in series:
        step = max(1, len(c) // 700)
        pts = " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in c[::step] + [c[-1]])
        o.append(f'<polyline fill="none" stroke="{col}" stroke-width="1.6" points="{pts}"/>')
    for i, (n, c, col) in enumerate(series):
        y = 14 + i * 15
        o.append(f'<rect x="{Pd+6}" y="{y-9}" width="10" height="10" fill="{col}"/>')
        o.append(f'<text x="{Pd+20}" y="{y}" fill="#111">{n}: {c[-1][1]:.0f}$</text>')
    o.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(o))


def main():
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 730
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    vset = sys.argv[3] if len(sys.argv) > 3 else "htf"
    variants = ROBUST if vset == "robust" else VARIANTS
    tag = "htf" if vset == "htf" else vset
    os.makedirs(OUT, exist_ok=True)
    end = int(time.time() * 1000) // H4 * H4
    test_start = end - days * 86400_000
    start = test_start - WARMUP_DAYS * 86400_000
    syms = universe(n)
    print(f"{len(syms)} coin, 4 saatlik mumlar indiriliyor ({days}+{WARMUP_DAYS} gün)...")
    with ThreadPoolExecutor(max_workers=8) as ex:
        res = dict(ex.map(lambda s_: (s_, history4h(s_, start, end)), syms))
    data = {s_: kl for s_, kl in res.items() if len(kl) > 200}
    grid = [k["t"] for k in data["BTCUSDT"]]
    first = next(i for i, t in enumerate(grid) if t >= test_start)
    idx = {s_: {k["t"]: i for i, k in enumerate(kl)} for s_, kl in data.items()}
    P_ = {s_: prep(kl) for s_, kl in data.items()}
    regs = S.daily_regimes(history_daily("BTCUSDT", start - 80 * 86400_000, end), S.DEFAULTS)
    print(f"{len(data)} coin hazır, {len(grid) - first} test mumu")

    results, curves = {}, {}
    for name, ov in variants.items():
        t0 = time.time()
        if ov["kind"] == "momentum":
            s, tr, cv = run_momentum(ov, data, P_, idx, grid, first)
        else:
            s, tr, cv = run_stop_variant(ov, data, P_, idx, grid, first, regs)
        results[name] = summarize(s, tr, cv, 100.0)
        curves[name] = cv
        r = results[name]
        print(f"{name}: {r['son']:.2f}$ ({r['getiri']:+.1f}%)  dd=-{r['dd']:.0f}%  işlem={r['işlem']}  "
              f"pozitif çeyrek={r['pozitif_çeyrek']}/{len(r['çeyrekler'])}  ({time.time()-t0:.0f}s)")

    b = data["BTCUSDT"]
    b0 = b[first]["c"]
    btc = [(t + H4, 100 * 0.999 * b[idx["BTCUSDT"][t]]["c"] / b0) for t in grid[first:]]
    btc_ret = btc[-1][1] - 100
    bq, q0 = [], 100.0
    for j in range(0, len(btc), 90 * BARS_DAY):
        seg = btc[j:j + 90 * BARS_DAY]
        if len(seg) < 45 * BARS_DAY:
            break
        bq.append((seg[-1][1] / q0 - 1) * 100)
        q0 = seg[-1][1]
    svg(curves, btc, os.path.join(OUT, f"equity_{tag}.svg"))
    fmt = lambda ms: datetime.fromtimestamp(ms / 1000, TR).strftime("%d.%m.%Y")
    rt = {"bull": 0, "bear": 0, "neutral": 0}
    for T in grid[first:]:
        rt[S.regime_at(regs, T + H4)] += 1
    tot = sum(rt.values())
    L = [f"# Yüksek zaman dilimi stratejileri — son {days} gün ({fmt(test_start)} – {fmt(end)})", "",
         f"{len(data)} coin · 4 saatlik mumlar · 100$ · komisyon %0.05 + kayma %0.1 + funding · A/B: işlem başına %1 risk, "
         f"en fazla 3x, en fazla 5 pozisyon · C: toplam 2x (1x long + 1x short)", "",
         f"BTC al-tut: **{btc_ret:+.1f}%** · BTC günlük rejimi: boğa %{100*rt['bull']/tot:.0f}, ayı %{100*rt['bear']/tot:.0f}, "
         f"kararsız %{100*rt['neutral']/tot:.0f} zaman", "",
         f"![Bakiye eğrileri (log ölçek)](equity_{tag}.svg)", "",
         "| Strateji | Son bakiye | Getiri | Max düşüş | İşlem | Kazanma | Profit factor | Long / Short K/Z | Komisyon | Maliyet öncesi K/Z | Kârlı çeyrek |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n_, r in results.items():
        L.append(f"| {n_} | {r['son']:.2f}$ | {r['getiri']:+.1f}% | -{r['dd']:.0f}% | {r['işlem']} | {r['kazanma']:.0f}% | "
                 f"{r['pf']:.2f} | {r['long_kz']:+.1f}$ / {r['short_kz']:+.1f}$ | {r['komisyon']:.1f}$ | {r['maliyet_öncesi']:+.1f}$ | {r['pozitif_çeyrek']}/{len(r['çeyrekler'])} |")
    L += ["", "**90 günlük çeyrekler (%):**", "", "- BTC al-tut: " + " · ".join(f"{x:+.0f}" for x in bq)]
    for n_, r in results.items():
        L.append(f"- {n_}: " + " · ".join(f"{x:+.0f}" for x in r["çeyrekler"]))
    L += ["", "Not: Coin listesi bugünkü en yüksek hacimli coinlerden seçildi (hayatta kalma yanlılığı); "
          "geçmiş sonuçlar geleceği garanti etmez.", ""]
    with open(os.path.join(OUT, f"RESULTS_{tag}.md"), "w") as f:
        f.write("\n".join(L))
    with open(os.path.join(OUT, f"results_{tag}.json"), "w") as f:
        json.dump({"btc_%": btc_ret, "btc_q": bq, "results": results}, f, indent=1, default=str)
    print("\n".join(L))


if __name__ == "__main__":
    main()
