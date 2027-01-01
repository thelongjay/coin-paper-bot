# 🤖 Coin Paper Bot — Tur 3: 4 saatlik trend takibi (28 günlük ileri test)

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 05.12.2026 13:43  ·  Bitiş 02.01.2027 13:43 (TR)  ·  27.1. gün, kalan 0.9 gün

| | Değer |
|---|---|
| **Bot bakiyesi** | **86.76$** (-13.24%) |
| BTC al-tut (karşılaştırma) | 111.18$ (+11.18%) |
| BTC/ETH/SOL sepet al-tut | 110.78$ (+10.78%) |
| En büyük düşüş (zirveden) | -%20.2 |
| Açık pozisyon büyüklüğü | 91.95$ (bakiyenin 1.1 katı) |
| Kapanan işlem / kârlı | 11 / 4/11 · likidasyon: 0 |
| Komisyon / funding | 0.200$ / +0.181$ |
| İzlenen coinler | en likit 30 coin · 4s trendi yukarı: 19, aşağı: 11 |
| Son 4s mum kapanışı / sinyal | 01.01 15:00 · PEPE:SHORT |
| Son kontrol | 01.01 15:05 · 6878. kontrol (5 dakikada bir) · Telegram: açık |

Şu an bot, BTC'yi alıp tutmaktan **daha kötü**.

> ⚙️ **26.12 14:14** itibarıyla işlem başına risk **%1 → %20** (o anki bakiye 105.68$). O andan beri bot -17.90%, BTC al-tut +0.21%.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Likidasyon |
|---|---|---|---|---|---|---|---|
| ALLOUSDT | LONG | 0.2x | 0.151351 | 0.1659 | +0.37$ | 0.151805 | -0.604648 |
| CFGUSDT | LONG | 0.2x | 0.0565565 | 0.0594 | +0.19$ | 0.0424174 | -0.225943 |
| ETHUSDT | LONG | 0.6x | 1549.24 | 1615.19 | +0.48$ | 1415.78 | -1112.14 |
| SOLUSDT | LONG | 3.0x | 61.3713 | 60.75 | -0.59$ | 57.5591 | 41.2211 |
| PEPEUSDT | SHORT | 3.0x | 3.72627e-06 | 3.73e-06 | -0.03$ | 3.97112e-06 | 4.94973e-06 |

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
| 01.01 15:00 | PEPEUSDT | AÇ | SHORT | 3.0x | 3.72627e-06 | 17.84 | EMA20↓EMA100 (4s), stop %6.6 |  |
| 31.12 19:30 | PEPEUSDT | KAPAT | LONG | 3.0x | 3.72873e-06 | 17.82 | stop-loss | -1.25$ |
| 31.12 07:04 | SOLUSDT | AÇ | LONG | 3.0x | 61.3713 | 53.51 | EMA20↑EMA100 (4s), stop %6.2 |  |
| 31.12 07:04 | NEARUSDT | KAPAT | SHORT | 0.2x | 2.65866 | 4.12 | ters kesişme (4s) | +0.18$ |
| 31.12 03:04 | PEPEUSDT | AÇ | LONG | 3.0x | 4.004e-06 | 17.82 | EMA20↑EMA100 (4s), stop %6.8 |  |
| 30.12 18:30 | REDUSDT | KAPAT | LONG | 3.0x | 0.118747 | 62.79 | stop-loss | -15.80$ |
| 30.12 15:03 | REDUSDT | AÇ | LONG | 3.0x | 0.158488 | 62.79 | EMA20↑EMA100 (4s), stop %25.0 |  |
| 29.12 20:45 | HYPEUSDT | KAPAT | LONG | 0.5x | 63.8509 | 10.20 | başabaş stop | -0.03$ |
| 23.12 03:00 | ETHUSDT | AÇ | LONG | 0.6x | 1549.24 | 12.22 | EMA20↑EMA100 (4s), stop %8.6 |  |
| 23.12 01:00 | ZECUSDT | KAPAT | SHORT | 0.3x | 799.324 | 5.11 | başabaş stop | +0.03$ |
| 17.12 03:04 | HYPEUSDT | AÇ | LONG | 0.5x | 63.7237 | 10.20 | EMA20↑EMA100 (4s), stop %10.2 |  |
| 16.12 15:03 | SOXSBUSDT | KAPAT | LONG | 0.3x | 49.95 | 5.58 | ters kesişme (4s) | -0.14$ |
| 16.12 07:03 | SOXSBUSDT | AÇ | LONG | 0.3x | 51.1611 | 5.58 | EMA20↑EMA100 (4s), stop %18.8 |  |
| 16.12 03:03 | CFGUSDT | AÇ | LONG | 0.2x | 0.0565565 | 4.20 | EMA20↑EMA100 (4s), stop %25.0 |  |
| 15.12 23:03 | BARDUSDT | KAPAT | LONG | 0.2x | 0.0653346 | 4.19 | ters kesişme (4s) | -0.80$ |
| 15.12 23:03 | PEPEUSDT | KAPAT | LONG | 0.5x | 3.48651e-06 | 9.29 | ters kesişme (4s) | -0.64$ |
| 12.12 15:01 | BARDUSDT | AÇ | LONG | 0.2x | 0.0804804 | 4.19 | EMA20↑EMA100 (4s), stop %25.0 |  |
| 12.12 14:01 | UUSDT | KAPAT | LONG | 1.7x | 0.9994 | 33.93 | stabil coin — hatalı giriş, düzeltildi | -0.15$ |
| 10.12 03:35 | ALLOUSDT | AÇ | LONG | 0.2x | 0.151351 | 4.18 | EMA20↑EMA100 (4s), stop %25.0 |  |
| 09.12 15:45 | EDENUSDT | KAPAT | LONG | 0.2x | 0.122782 | 4.06 | iz süren stop (kâr) | +3.23$ |
| 09.12 02:05 | PEPEUSDT | AÇ | LONG | 0.5x | 3.73373e-06 | 9.29 | EMA20↑EMA100 (4s), stop %11.0 |  |
| 08.12 15:03 | EDENUSDT | AÇ | LONG | 0.2x | 0.0683082 | 4.06 | EMA20↑EMA100 (4s), stop %25.0 |  |
| 07.12 19:03 | UUSDT | AÇ | LONG | 1.7x | 1.0013 | 33.93 | EMA20↑EMA100 (4s), stop %3.0 |  |
| 07.12 07:04 | ZECUSDT | AÇ | SHORT | 0.3x | 800.928 | 5.11 | EMA20↓EMA100 (4s), stop %19.9 |  |
| 07.12 03:00 | STRKUSDT | KAPAT | LONG | 0.2x | 0.0563873 | 4.00 | iz süren stop (kâr) | +1.70$ |

## Strateji

- **Coinler:** Binance'te 24 saatlik hacmi en yüksek 30 USDT coini (vadeli simülasyonu) · 4 saatlik mumlar
- **LONG:** EMA20, EMA100'ü yukarı keser · **SHORT:** EMA20, EMA100'ü aşağı keser
- **Stop:** 3 × ATR (%3–%25) · stop mesafesi kadar kâra geçince başabaş, sonra fiyatı 4 ATR geriden izler · **sabit kâr hedefi yok**, trend sürdükçe kâr büyür
- **Çıkış:** ters kesişme ya da stop
- **Risk:** işlem başına bakiyenin %20'i · pozisyon başına ve toplamda en fazla 3x · en fazla 5 pozisyon
- **Maliyetler:** komisyon %0.05 · kayma %0.1 · funding: sabit %0.01/8s · likidasyon simülasyonu
- Bot 5 dakikada bir kontrol eder: stop'lar 15 dakikalık mumlarla izlenir, sinyaller 4 saatlik mum kapanışında değerlendirilir.
- **Gerçek emir yok.** Tüm işlemler sanaldır.

**Neden bu strateji?** 2 yıllık backtest'te +%57 (en büyük düşüş %20, 8 çeyreğin 7'si kârlı); ayarları değiştirilmiş 6 versiyonun hepsi kârlı. Ayrıntılar: [2 yıllık backtest](backtest/RESULTS_htf.md) · [sağlamlık testi](backtest/RESULTS_robust.md)

Kayıtlar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · Önceki testler: [Tur 2 — 15dk, long+short, 5x](tur2/README.md) · [Tur 1 — 15dk, sadece long](tur1/README.md) · [365 gün rejim testi](backtest/RESULTS_regime.md)
