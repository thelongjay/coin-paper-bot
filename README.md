# 🤖 Coin Paper Bot — Tur 2: Long + Short, en fazla 5x

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 11:00  ·  Bitiş 05.12 11:00 (TR saati)  ·  Kalan ~22.3 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **90.00$** (-10.00%) |
| BTC al-tut (karşılaştırma) | 100.69$ (+0.69%) |
| BTC/ETH/SOL sepet al-tut | 100.24$ (+0.24%) |
| Açık pozisyon büyüklüğü | 150.25$ (bakiyenin 1.7 katı) |
| En büyük düşüş (zirveden) | -%11.1 |
| Kapanan işlem / kârlı | 4 / 0/4 · likidasyon: 0 |
| Komisyon / funding | 0.669$ / -0.004$ |
| Son tarama | 04.12 12:40 · 83 coin · 21. tarama |
| Son taramada sinyal | yok |
| 24s yükselenler / düşenler | ZEC +28.7%, INIT +17.8%, ZAMA +13.7% / MEME -27.8%, KORUB -12.6%, WLFI -12.5% |

Şu an bot, BTC'yi alıp tutmaktan **daha kötü**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Hedef | Likidasyon |
|---|---|---|---|---|---|---|---|---|
| XPLUSDT | LONG | 5.0x | 0.0462762 | 0.04632 | +0.07$ | 0.0455821 | 0.0476645 | 0.0372524 |

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
| 04.12 12:30 | RWUSDUSDT | KAPAT | LONG | 5.0x | 0.999 | 133.50 | trend döndü | -0.41$ |
| 04.12 12:25 | XPLUSDT | AÇ | LONG | 5.0x | 0.0462762 | 150.25 | EMA9↑EMA21, trend↑, RSI 62, stop %1.5 |  |
| 04.12 12:15 | ZAMAUSDT | KAPAT | SHORT | 4.6x | 0.0526074 | 153.80 | stop-loss | -3.34$ |
| 04.12 12:15 | ASTERUSDT | KAPAT | SHORT | 5.0x | 0.401811 | 166.67 | stop-loss | -2.99$ |
| 04.12 12:10 | RWUSDUSDT | AÇ | LONG | 5.0x | 1.0011 | 133.50 | EMA9↑EMA21, trend↑, RSI 53, stop %1.5 |  |
| 04.12 12:00 | TRUMPUSDT | KAPAT | SHORT | 4.0x | 0.828189 | 135.34 | stop-loss | -3.31$ |
| 04.12 11:30 | ZAMAUSDT | AÇ | SHORT | 4.6x | 0.0515384 | 153.80 | EMA9↓EMA21, trend↓, RSI 35, stop %2.0 |  |
| 04.12 11:30 | TRUMPUSDT | AÇ | SHORT | 4.0x | 0.80919 | 135.34 | EMA9↓EMA21, trend↓, RSI 43, stop %2.2 |  |
| 04.12 11:15 | ASTERUSDT | AÇ | SHORT | 5.0x | 0.395105 | 166.67 | EMA9↓EMA21, trend↓, RSI 45, stop %1.6 |  |

## Strateji

- **Piyasa:** Binance USDT vadeli simülasyonu · 24s hacmi 5M$ üstü tüm coinler · 15 dakikalık mumlar · 5 dakikada bir tarama
- **LONG:** EMA9, EMA21'i yukarı keser + fiyat EMA100 üstünde + RSI 50–70
- **SHORT:** EMA9, EMA21'i aşağı keser + fiyat EMA100 altında + RSI 30–50
- **Kaldıraç:** Her işlemde stop olursa bakiyenin ~%3'ü gidecek büyüklük, pozisyon başına ve toplamda en fazla 5x · en fazla 3 pozisyon
- **Çıkış:** Oynaklığa göre stop (1.5×ATR, %1.5–%5) · hedef 2× stop · stop mesafesi kadar kâra geçince stop başabaşa · trend dönerse çık · çıkılan coine 60 dk girilmez
- **Maliyetler:** komisyon %0.05 · kayma %0.1 · funding: sabit %0.01/8s · stop'un ötesinde açılan mumda kötü fiyattan dolum · likidasyon simülasyonu
- **Gerçek emir yok.** Tüm işlemler sanaldır.

Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · Önceki test: [Tur 1 — sadece long, kaldıraçsız](tur1/README.md)
