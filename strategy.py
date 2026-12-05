"""
Ortak strateji çekirdeği: göstergeler, sinyaller ve sanal vadeli pozisyon yönetimi.
Canlı bot (bot.py) ve geçmiş veri testi (backtest.py) birebir bu kodu kullanır.
"""

# ---------------- Varsayılan ayarlar (v3) ----------------
DEFAULTS = dict(
    START_CASH=100.0,
    MAX_POSITIONS=3,
    MAX_LEV=5.0,            # pozisyon başına ve toplamda en fazla 5x
    RISK=0.03,              # stop olursa bakiyenin ~%3'ü
    FEE=0.0005,             # vadeli taker komisyonu
    SLIP=0.001,             # kayma
    MMR=0.005,              # bakım teminatı (likidasyon)
    FUNDING=0.0001,         # 8 saatte %0.01 (long öder, short alır)
    ATR_LEN=14, STOP_ATR=1.5, STOP_MIN=0.015, STOP_MAX=0.05,
    EMA_FAST=9, EMA_SLOW=21, EMA_TREND=100, RSI_LEN=14,
    LONG_RSI=(50, 70), SHORT_RSI=(30, 50),
    MAX_MOVE_24H=25.0,      # 24s'te %25+ fırlamış coine long / çökmüşe short yok
    COOLDOWN_MIN=60,
    H1_FAST=20, H1_SLOW=50, # 1 saatlik trend
    TRAIL_ATR=2.5,          # iz süren stop: en iyi fiyattan 2.5 ATR geride
    TP_R=2.0,               # yalnız exit_mode="tp" iken
    btc_filter=True,        # BTC 1s trendine ters işlem açma
    h1_filter=True,         # coinin 1s trendi de aynı yönde olmalı
    exit_mode="trail",      # "trail" = hedef yok, kâr koşar · "tp" = sabit 2R hedef
    flip_exit="1h",         # trend dönüş çıkışı: "1h" veya "15m"
    allow_long=True, allow_short=True,
    regime_mode=None,       # None · "wait" = boğada long, ayıda short, kararsızda bekle · "both" = kararsızda iki yön
    D_FAST=20, D_SLOW=50,   # günlük BTC trendi
)

H1 = 3600_000
H8 = 8 * H1
M15 = 15 * 60_000


# ---------------- Göstergeler ----------------
def ema(values, n):
    k = 2 / (n + 1)
    out, prev = [], None
    for v in values:
        prev = v if prev is None else v * k + prev * (1 - k)
        out.append(prev)
    return out


def rsi(values, n=14):
    out = [50.0] * len(values)
    if len(values) <= n:
        return out
    gains = [0.0] + [max(values[i] - values[i - 1], 0) for i in range(1, len(values))]
    losses = [0.0] + [max(values[i - 1] - values[i], 0) for i in range(1, len(values))]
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


def indicators(kl, p):
    """Tüm göstergeler nedenseldir (i. değer yalnızca 0..i mumlarını kullanır)."""
    c = [k["c"] for k in kl]
    ind = {"fast": ema(c, p["EMA_FAST"]), "slow": ema(c, p["EMA_SLOW"]), "trend": ema(c, p["EMA_TREND"]),
           "rsi": rsi(c, p["RSI_LEN"]), "atr": atr(kl, p["ATR_LEN"]), "c": c}
    # 15 dakikalıklardan 1 saatlik mumlar; her 15m mum için o an TAMAMLANMIŞ son saat
    hours, hidx = [], []
    for k in kl:
        hs = k["t"] // H1 * H1
        if not hours or hours[-1][0] != hs:
            hours.append([hs, k["c"]])
        else:
            hours[-1][1] = k["c"]
        done = len(hours) - 1 if (k["t"] % H1) == H1 - M15 else len(hours) - 2
        hidx.append(done)
    hc = [h[1] for h in hours]
    hf, hsl = ema(hc, p["H1_FAST"]), ema(hc, p["H1_SLOW"])
    ind["h1_up"] = [None if j < p["H1_SLOW"] else hf[j] > hsl[j] for j in hidx]
    return ind


def last_closed(kl, now):
    """now anında kapanmış son 15m mumun indeksi."""
    for j in range(len(kl) - 1, -1, -1):
        if kl[j]["close_t"] < now:
            return j
    return None


def daily_regimes(dkl, p):
    """Günlük BTC mumlarından [(kapanış_zamanı, rejim)] — rejim: bull / bear / neutral."""
    c = [k["c"] for k in dkl]
    f, sl = ema(c, p["D_FAST"]), ema(c, p["D_SLOW"])
    out = []
    for i, k in enumerate(dkl):
        if i < p["D_SLOW"]:
            r = "neutral"
        elif c[i] > sl[i] and f[i] > sl[i]:
            r = "bull"
        elif c[i] < sl[i] and f[i] < sl[i]:
            r = "bear"
        else:
            r = "neutral"
        out.append((k["close_t"], r))
    return out


def regime_at(regs, now):
    """now anında kapanmış son günlük mumun rejimi."""
    r = "neutral"
    for ct, rg in regs:
        if ct < now:
            r = rg
        else:
            break
    return r


def signal(ind, i, p, btc_up, regime=None):
    """(yön, stop_yüzdesi, rsi) ya da None. btc_up: True/False/None (bilinmiyor). regime: bull/bear/neutral."""
    if i < max(p["EMA_TREND"], 97):
        return None
    allow_long, allow_short = p["allow_long"], p["allow_short"]
    if p["regime_mode"]:
        if regime == "bull":
            allow_short = False
        elif regime == "bear":
            allow_long = False
        elif p["regime_mode"] == "wait":
            return None
    f, sl, c, r = ind["fast"], ind["slow"], ind["c"], ind["rsi"][i]
    chg24 = (c[i] / c[i - 96] - 1) * 100
    stop_pct = min(max(p["STOP_ATR"] * ind["atr"][i] / c[i], p["STOP_MIN"]), p["STOP_MAX"])
    up = f[i] > sl[i] and any(f[j - 1] <= sl[j - 1] and f[j] > sl[j] for j in (i, i - 1))
    down = f[i] < sl[i] and any(f[j - 1] >= sl[j - 1] and f[j] < sl[j] for j in (i, i - 1))
    h1 = ind["h1_up"][i]
    if (allow_long and up and c[i] > ind["trend"][i] and p["LONG_RSI"][0] <= r <= p["LONG_RSI"][1] and chg24 < p["MAX_MOVE_24H"]
            and (not p["h1_filter"] or h1 is True) and (not p["btc_filter"] or btc_up is not False)):
        return "LONG", stop_pct, r
    if (allow_short and down and c[i] < ind["trend"][i] and p["SHORT_RSI"][0] <= r <= p["SHORT_RSI"][1] and chg24 > -p["MAX_MOVE_24H"]
            and (not p["h1_filter"] or h1 is False) and (not p["btc_filter"] or btc_up is not True)):
        return "SHORT", stop_pct, r
    return None


def trend_flipped(ind, i, side, p):
    if p["flip_exit"] == "1h":
        h1 = ind["h1_up"][i]
        return h1 is not None and (h1 is False if side == "LONG" else h1 is True)
    f, sl = ind["fast"][i], ind["slow"][i]
    return f < sl if side == "LONG" else f > sl


# ---------------- Portföy ----------------
def new_state(p, start, end, hold_start):
    return {"start": start, "end": end, "cash": p["START_CASH"], "positions": {}, "fees": 0.0, "funding": 0.0,
            "closed": 0, "wins": 0, "liquidations": 0, "log": [], "cooldown": {}, "last_check": start,
            "runs": 0, "finished": False, "peak_equity": p["START_CASH"], "max_dd": 0.0, "hold_start": hold_start}


def sgn(pos):
    return 1 if pos["side"] == "LONG" else -1


def upnl(pos, price):
    return sgn(pos) * (price - pos["entry"]) * pos["qty"]


def equity(s, prices):
    return s["cash"] + sum(upnl(pos, prices[c]) for c, pos in s["positions"].items())


def accrue_funding(s, p, prices, dt_ms, rates=None):
    for sym, pos in s["positions"].items():
        rate = (rates or {}).get(sym, p["FUNDING"])
        cost = sgn(pos) * rate * pos["qty"] * prices[sym] * dt_ms / H8
        s["cash"] -= cost
        s["funding"] += cost
        pos["paid"] += cost


def open_pos(s, p, sym, side, price_raw, ts, prices, stop_pct, atr_abs, reason, log=None):
    """Bakiye ve kaldıraç sınırlarına göre pozisyon açar; açamazsa False."""
    if len(s["positions"]) >= p["MAX_POSITIONS"]:
        return False
    eq = equity(s, prices)
    free = eq - sum(x["margin"] for x in s["positions"].values())
    margin = min(eq / p["MAX_POSITIONS"], free)
    if margin < 5:
        return False
    notional = min(p["RISK"] * eq / stop_pct, p["MAX_LEV"] * margin)
    m = 1 if side == "LONG" else -1
    price = price_raw * (1 + m * p["SLIP"])
    fee = notional * p["FEE"]
    lev = notional / margin
    s["cash"] -= fee
    s["fees"] += fee
    pos = {"side": side, "qty": notional / price, "entry": price, "notional": notional, "margin": margin,
           "lev": lev, "t": ts, "risk": stop_pct, "atr": atr_abs, "paid": fee,
           "stop": price * (1 - m * stop_pct),
           "tp": price * (1 + m * p["TP_R"] * stop_pct) if p["exit_mode"] == "tp" else None,
           "liq": price * (1 - m * (1 / lev - p["MMR"])), "best": price}
    s["positions"][sym] = pos
    if log:
        log(s, ts, sym, "AÇ", price, pos, reason, None)
    return True


def close_pos(s, p, sym, price_raw, ts, reason, now, log=None, liquidated=False):
    pos = s["positions"].pop(sym)
    price = price_raw * (1 - sgn(pos) * p["SLIP"])
    if liquidated:
        fee, pnl = 0.0, -pos["margin"]
    else:
        fee = pos["qty"] * price * p["FEE"]
        pnl = upnl(pos, price) - fee
    s["cash"] += pnl
    s["fees"] += fee
    net = pnl - pos["paid"]
    s["closed"] += 1
    s["wins"] += net > 0
    s["liquidations"] += liquidated
    s["cooldown"][sym] = max(ts, now) + p["COOLDOWN_MIN"] * 60_000
    if log:
        log(s, ts, sym, "KAPAT", price, pos, reason, net)
    return net


def manage_candle(s, p, sym, k, now, log=None):
    """Bir mumun en yüksek/en düşük değerine göre likidasyon, stop, hedef ve iz süren stop. Kapandıysa True."""
    pos = s["positions"][sym]
    long = pos["side"] == "LONG"
    adverse, favorable = (k["l"], k["h"]) if long else (k["h"], k["l"])
    if (adverse <= pos["stop"]) if long else (adverse >= pos["stop"]):
        gap = (k["o"] < pos["stop"]) if long else (k["o"] > pos["stop"])
        fill = k["o"] if gap else pos["stop"]
        if (fill <= pos["liq"]) if long else (fill >= pos["liq"]):
            close_pos(s, p, sym, pos["liq"], k["t"], "LİKİDASYON", now, log, liquidated=True)
        else:
            gain = (fill / pos["entry"] - 1) * sgn(pos)
            reason = "stop-loss" if gain < -0.001 else ("iz süren stop (kâr)" if gain > 0.004 else "başabaş stop")
            close_pos(s, p, sym, fill, k["t"], reason, now, log)
        return True
    if pos["tp"] is not None and ((favorable >= pos["tp"]) if long else (favorable <= pos["tp"])):
        close_pos(s, p, sym, pos["tp"], k["t"], "take-profit", now, log)
        return True
    pos["best"] = max(pos["best"], favorable) if long else min(pos["best"], favorable)
    moved = (pos["best"] / pos["entry"] - 1) * sgn(pos)
    if moved >= pos["risk"]:                                    # +1R: önce başabaşa
        be = pos["entry"] * (1 + sgn(pos) * (2 * p["FEE"] + 2 * p["SLIP"]))
        new = be
        if p["exit_mode"] == "trail":                           # sonra fiyatı 2.5 ATR geriden izle
            trail = pos["best"] - sgn(pos) * p["TRAIL_ATR"] * pos["atr"]
            new = max(be, trail) if long else min(be, trail)
        pos["stop"] = max(pos["stop"], new) if long else min(pos["stop"], new)
    return False


def mark(s, eq):
    s["peak_equity"] = max(s["peak_equity"], eq)
    s["max_dd"] = max(s["max_dd"], 1 - eq / s["peak_equity"])
