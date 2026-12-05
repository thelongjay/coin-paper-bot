# Backtest — son 90 gün (06.09.2026 – 05.12.2026)

79 coin · 15 dakikalık mumlar · başlangıç 100$ · komisyon %0.05 + kayma %0.1 + funding · en fazla 5x · BTC al-tut: **-44.6%**

![Bakiye eğrileri](equity_short.svg)

| Varyant | Son bakiye | Getiri | Max düşüş | İşlem | Kazanma | Profit factor | Long (adet/K/Z) | Short (adet/K/Z) | Komisyon | Maliyet öncesi K/Z | Likidasyon |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v3 tam — long + short | 14.57$ | -85.4% | -88.5% | 450 | 44% | 0.77 | 222 / -74.2$ | 228 / -11.3$ | 41.7$ | -43.9$ | 0 |
| v3 — sadece short | 120.08$ | +20.1% | -59.9% | 440 | 50% | 1.04 | 0 / +0.0$ | 440 / +20.1$ | 59.3$ | +72.6$ | 0 |
| sadece short, geniş stop (3 ATR), iz 4 ATR, risk %1, en fazla 3x | 121.15$ | +21.2% | -23.9% | 274 | 47% | 1.16 | 0 / +0.0$ | 274 / +21.2$ | 13.9$ | +32.3$ | 0 |
| sadece short, geniş stop, BTC filtresi yok | 106.93$ | +6.9% | -34.5% | 349 | 45% | 1.04 | 0 / +0.0$ | 349 / +6.9$ | 15.7$ | +19.6$ | 0 |

**30 günlük dilimler (%):**

- v3 tam — long + short: -50.5 · -65.7 · -13.5 · +0.0
- v3 — sadece short: -34.7 · +18.0 · +54.9 · +1.2
- sadece short, geniş stop (3 ATR), iz 4 ATR, risk %1, en fazla 3x: -9.4 · +10.3 · +21.2 · +0.1
- sadece short, geniş stop, BTC filtresi yok: -24.7 · +15.4 · +23.0 · +0.1

Not: Coin listesi bugünkü en yüksek hacimli coinlerden seçildi (hayatta kalma yanlılığı). Sonuçlar geleceği garanti etmez.
