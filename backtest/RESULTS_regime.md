# Backtest — son 365 gün (05.12.2025 – 05.12.2026)

60 coin · 15 dakikalık mumlar · başlangıç 100$ · komisyon %0.05 + kayma %0.1 + funding · BTC al-tut: **-51.0%** · BTC günlük rejimi: boğa %30, ayı %58, kararsız %12 zaman

![Bakiye eğrileri](equity_regime.svg)

| Varyant | Son bakiye | Getiri | Max düşüş | İşlem | Kazanma | Profit factor | Long (adet/K/Z) | Short (adet/K/Z) | Komisyon | Maliyet öncesi K/Z | Likidasyon |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v3 tam — her yöne (referans) | 14.76$ | -85.2% | -87.0% | 195 | 41% | 0.47 | 88 / -59.3$ | 107 / -25.9$ | 16.5$ | -69.1$ | 0 |
| sadece short, geniş stop (referans) | 52.80$ | -47.2% | -69.6% | 922 | 46% | 0.84 | 0 / +0.0$ | 922 / -47.2$ | 30.3$ | -22.3$ | 0 |
| rejim: boğada long, ayıda short, kararsızda bekle | 45.52$ | -54.5% | -71.9% | 931 | 48% | 0.80 | 322 / -20.3$ | 609 / -34.2$ | 28.1$ | -28.5$ | 0 |
| rejim: kararsızda iki yön | 24.27$ | -75.7% | -85.0% | 1129 | 46% | 0.73 | 457 / -35.9$ | 672 / -39.8$ | 27.0$ | -50.4$ | 0 |

**90 günlük dilimler (%):**

- v3 tam — her yöne (referans): -85.2 · +0.0 · +0.0 · +0.0 · +0.0
- sadece short, geniş stop (referans): -16.7 · -30.8 · -27.4 · +10.8 · +14.1
- rejim: boğada long, ayıda short, kararsızda bekle: -29.5 · -16.7 · -24.4 · -10.0 · +14.1
- rejim: kararsızda iki yön: -34.9 · -39.3 · -26.4 · -26.8 · +14.1

Not: Coin listesi bugünkü en yüksek hacimli coinlerden seçildi (hayatta kalma yanlılığı). Sonuçlar geleceği garanti etmez.
