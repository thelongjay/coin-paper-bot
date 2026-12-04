# 🤖 Coin Paper Bot — Tur 2: Long + Short, en fazla 5x

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 11:00  ·  Bitiş 05.12 11:00 (TR saati)  ·  Kalan ~22.7 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **94.01$** (-5.99%) |
| BTC al-tut (karşılaştırma) | 100.28$ (+0.28%) |
| BTC/ETH/SOL sepet al-tut | 99.78$ (-0.22%) |
| Açık pozisyon büyüklüğü | 453.97$ (bakiyenin 4.8 katı) |
| En büyük düşüş (zirveden) | -%7.3 |
| Kapanan işlem / kârlı | 1 / 0/1 · likidasyon: 0 |
| Komisyon / funding | 0.364$ / -0.005$ |
| Son tarama | 04.12 12:15 · 84 coin · 16. tarama |
| Son taramada sinyal | XPL:LONG |
| 24s yükselenler / düşenler | ZEC +23.0%, INIT +13.9%, ALGO +9.7% / MEME -19.7%, MARSCOIN -14.0%, WLFI -13.9% |

Şu an bot, BTC'yi alıp tutmaktan **daha kötü**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Hedef | Likidasyon |
|---|---|---|---|---|---|---|---|---|
| ASTERUSDT | SHORT | 5.0x | 0.395105 | 0.3967 | -0.75$ | 0.40141 | 0.382494 | 0.47215 |
| ZAMAUSDT | SHORT | 4.6x | 0.0515384 | 0.05209 | -1.72$ | 0.0525549 | 0.0495055 | 0.0625746 |
| RWUSDUSDT | LONG | 5.0x | 1.0011 | 1.0001 | -0.20$ | 0.986084 | 1.03113 | 0.805886 |

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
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
