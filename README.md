# 🤖 Coin Paper Bot — Tur 2: Long + Short, en fazla 5x

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 11:00  ·  Bitiş 05.12 11:00 (TR saati)  ·  Kalan ~23.5 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **100.88$** (+0.88%) |
| BTC al-tut (karşılaştırma) | 99.04$ (-0.96%) |
| BTC/ETH/SOL sepet al-tut | 98.96$ (-1.04%) |
| Açık pozisyon büyüklüğü | 455.81$ (bakiyenin 4.5 katı) |
| En büyük düşüş (zirveden) | -%0.3 |
| Kapanan işlem / kârlı | 0 / — · likidasyon: 0 |
| Komisyon / funding | 0.228$ / -0.001$ |
| Son tarama | 04.12 11:30 · 85 coin · 7. tarama |
| Son taramada sinyal | TRUMP:SHORT, ZAMA:SHORT |
| 24s yükselenler / düşenler | ZEC +20.2%, INIT +10.8%, NIGHT +8.5% / MEME -22.6%, WLFI -16.1%, MARSCOIN -14.4% |

Şu an bot, BTC'yi alıp tutmaktan **daha iyi**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Hedef | Likidasyon |
|---|---|---|---|---|---|---|---|---|
| ASTERUSDT | SHORT | 5.0x | 0.395105 | 0.3918 | +1.31$ | 0.40141 | 0.382494 | 0.47215 |
| TRUMPUSDT | SHORT | 4.0x | 0.80919 | 0.81 | -0.20$ | 0.827362 | 0.772847 | 1.00705 |
| ZAMAUSDT | SHORT | 4.6x | 0.0515384 | 0.05159 | -0.23$ | 0.0525549 | 0.0495055 | 0.0625746 |

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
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
