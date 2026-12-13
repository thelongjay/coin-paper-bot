# 🤖 Coin Paper Bot — Tur 3: 4 saatlik trend takibi (28 günlük ileri test)

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 05.12.2026 13:43  ·  Bitiş 02.01.2027 13:43 (TR)  ·  8.0. gün, kalan 20.0 gün

| | Değer |
|---|---|
| **Bot bakiyesi** | **104.86$** (+4.86%) |
| BTC al-tut (karşılaştırma) | 107.22$ (+7.22%) |
| BTC/ETH/SOL sepet al-tut | 104.37$ (+4.37%) |
| En büyük düşüş (zirveden) | -%1.6 |
| Açık pozisyon büyüklüğü | 26.89$ (bakiyenin 0.3 katı) |
| Kapanan işlem / kârlı | 3 / 2/3 · likidasyon: 0 |
| Komisyon / funding | 0.058$ / +0.051$ |
| İzlenen coinler | en likit 28 coin · 4s trendi yukarı: 6, aşağı: 22 |
| Son 4s mum kapanışı / sinyal | 13.12 11:00 · STRK:SHORT |
| Son kontrol | 13.12 14:22 · 1401. kontrol (5 dakikada bir) · Telegram: açık |

Şu an bot, BTC'yi alıp tutmaktan **daha kötü**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Likidasyon |
|---|---|---|---|---|---|---|---|
| NEARUSDT | SHORT | 0.2x | 2.76423 | 2.504 | +0.40$ | 3.43439 | 16.1535 |
| ZECUSDT | SHORT | 0.3x | 800.928 | 721.02 | +0.52$ | 960.381 | 3985.97 |
| PEPEUSDT | LONG | 0.5x | 3.73373e-06 | 3.62e-06 | -0.30$ | 3.3217e-06 | -4.48811e-06 |
| ALLOUSDT | LONG | 0.2x | 0.151351 | 0.1356 | -0.44$ | 0.113513 | -0.604648 |
| BARDUSDT | LONG | 0.2x | 0.0804804 | 0.0786 | -0.10$ | 0.0603603 | -0.321519 |

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
| 12.12 15:01 | BARDUSDT | AÇ | LONG | 0.2x | 0.0804804 | 4.19 | EMA20↑EMA100 (4s), stop %25.0 |  |
| 12.12 14:01 | UUSDT | KAPAT | LONG | 1.7x | 0.9994 | 33.93 | stabil coin — hatalı giriş, düzeltildi | -0.15$ |
| 10.12 03:35 | ALLOUSDT | AÇ | LONG | 0.2x | 0.151351 | 4.18 | EMA20↑EMA100 (4s), stop %25.0 |  |
| 09.12 15:45 | EDENUSDT | KAPAT | LONG | 0.2x | 0.122782 | 4.06 | iz süren stop (kâr) | +3.23$ |
| 09.12 02:05 | PEPEUSDT | AÇ | LONG | 0.5x | 3.73373e-06 | 9.29 | EMA20↑EMA100 (4s), stop %11.0 |  |
| 08.12 15:03 | EDENUSDT | AÇ | LONG | 0.2x | 0.0683082 | 4.06 | EMA20↑EMA100 (4s), stop %25.0 |  |
| 07.12 19:03 | UUSDT | AÇ | LONG | 1.7x | 1.0013 | 33.93 | EMA20↑EMA100 (4s), stop %3.0 |  |
| 07.12 07:04 | ZECUSDT | AÇ | SHORT | 0.3x | 800.928 | 5.11 | EMA20↓EMA100 (4s), stop %19.9 |  |
| 07.12 03:00 | STRKUSDT | KAPAT | LONG | 0.2x | 0.0563873 | 4.00 | iz süren stop (kâr) | +1.70$ |
| 05.12 13:43 | STRKUSDT | AÇ | LONG | 0.2x | 0.0394894 | 4.00 | EMA20↑EMA100 (4s), stop %25.0 |  |
| 05.12 13:43 | NEARUSDT | AÇ | SHORT | 0.2x | 2.76423 | 4.12 | EMA20↓EMA100 (4s), stop %24.2 |  |

## Strateji

- **Coinler:** Binance'te 24 saatlik hacmi en yüksek 30 USDT coini (vadeli simülasyonu) · 4 saatlik mumlar
- **LONG:** EMA20, EMA100'ü yukarı keser · **SHORT:** EMA20, EMA100'ü aşağı keser
- **Stop:** 3 × ATR (%3–%25) · stop mesafesi kadar kâra geçince başabaş, sonra fiyatı 4 ATR geriden izler · **sabit kâr hedefi yok**, trend sürdükçe kâr büyür
- **Çıkış:** ters kesişme ya da stop
- **Risk:** işlem başına bakiyenin %1'i · pozisyon başına ve toplamda en fazla 3x · en fazla 5 pozisyon
- **Maliyetler:** komisyon %0.05 · kayma %0.1 · funding: sabit %0.01/8s · likidasyon simülasyonu
- Bot 5 dakikada bir kontrol eder: stop'lar 15 dakikalık mumlarla izlenir, sinyaller 4 saatlik mum kapanışında değerlendirilir.
- **Gerçek emir yok.** Tüm işlemler sanaldır.

**Neden bu strateji?** 2 yıllık backtest'te +%57 (en büyük düşüş %20, 8 çeyreğin 7'si kârlı); ayarları değiştirilmiş 6 versiyonun hepsi kârlı. Ayrıntılar: [2 yıllık backtest](backtest/RESULTS_htf.md) · [sağlamlık testi](backtest/RESULTS_robust.md)

Kayıtlar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · Önceki testler: [Tur 2 — 15dk, long+short, 5x](tur2/README.md) · [Tur 1 — 15dk, sadece long](tur1/README.md) · [365 gün rejim testi](backtest/RESULTS_regime.md)
