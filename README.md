# 🤖 Coin Paper Bot — Tur 2: Long + Short, en fazla 5x

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 11:00  ·  Bitiş 05.12 11:00 (TR saati)  ·  Kalan ~14.9 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **92.48$** (-7.52%) |
| BTC al-tut (karşılaştırma) | 99.87$ (-0.13%) |
| BTC/ETH/SOL sepet al-tut | 98.67$ (-1.33%) |
| Açık pozisyon büyüklüğü | 368.70$ (bakiyenin 4.0 katı) |
| En büyük düşüş (zirveden) | -%12.1 |
| Kapanan işlem / kârlı | 15 / 4/15 · likidasyon: 0 |
| Komisyon / funding | 2.242$ / +0.009$ |
| Son tarama | 04.12 20:04 · 69 coin · 87. tarama |
| Son taramada sinyal | STRK:SHORT, XPL:LONG |
| 24s yükselenler / düşenler | SOXSB +15.5%, INIT +11.1%, MMT +10.4% / WLFI -18.0%, MEME -17.1%, SOXLB -15.5% |

Şu an bot, BTC'yi alıp tutmaktan **daha kötü**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Hedef | Likidasyon |
|---|---|---|---|---|---|---|---|---|
| BTCUSDT | SHORT | 5.0x | 51000.9 | 50580.6 | +1.17$ | 51924.4 | 49154 | 61006.6 |
| ETHUSDT | SHORT | 5.0x | 1557.81 | 1552.9 | +0.39$ | 1581.95 | 1509.54 | 1861.58 |
| STRKUSDT | SHORT | 2.3x | 0.0330869 | 0.03312 | -0.11$ | 0.0343927 | 0.0304753 | 0.0474301 |

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
| 04.12 20:04 | STRKUSDT | AÇ | SHORT | 2.3x | 0.0330869 | 70.38 | EMA9↓EMA21, trend↓, RSI 39, stop %3.9 |  |
| 04.12 20:04 | RWUSDUSDT | KAPAT | LONG | 5.0x | 0.9991 | 155.91 | trend döndü | -0.48$ |
| 04.12 18:39 | ETHUSDT | AÇ | SHORT | 5.0x | 1557.81 | 147.13 | EMA9↓EMA21, trend↓, RSI 42, stop %1.5 |  |
| 04.12 18:39 | BTCUSDT | AÇ | SHORT | 5.0x | 51000.9 | 151.19 | EMA9↓EMA21, trend↓, RSI 42, stop %1.8 |  |
| 04.12 16:45 | SOXLBUSDT | KAPAT | SHORT | 4.7x | 39.9502 | 130.91 | take-profit | +5.09$ |
| 04.12 18:00 | DOGEUSDT | KAPAT | LONG | 5.0x | 0.0551993 | 150.84 | stop-loss | -2.57$ |
| 04.12 16:30 | SOXLBUSDT | AÇ | SHORT | 4.7x | 41.6084 | 130.91 | EMA9↓EMA21, trend↓, RSI 48, stop %2.0 |  |
| 04.12 16:30 | NBISBUSDT | KAPAT | SHORT | 5.0x | 108.479 | 139.64 | stop-loss | -2.49$ |
| 04.12 15:45 | DOGEUSDT | AÇ | LONG | 5.0x | 0.056096 | 150.84 | EMA9↑EMA21, trend↑, RSI 59, stop %1.5 |  |
| 04.12 15:30 | STRKUSDT | KAPAT | LONG | 2.6x | 0.0350672 | 80.61 | take-profit | +5.32$ |
| 04.12 15:25 | NBISBUSDT | AÇ | SHORT | 5.0x | 106.683 | 139.64 | EMA9↓EMA21, trend↓, RSI 47, stop %1.6 |  |
| 04.12 15:15 | ASTERUSDT | KAPAT | SHORT | 5.0x | 0.404243 | 139.93 | stop-loss | -2.58$ |
| 04.12 15:00 | ASTERUSDT | AÇ | SHORT | 5.0x | 0.397302 | 139.93 | EMA9↓EMA21, trend↓, RSI 46, stop %1.6 |  |
| 04.12 15:00 | MSTRBUSDT | KAPAT | SHORT | 4.8x | 70.1701 | 140.18 | trend döndü | -1.15$ |
| 04.12 14:50 | MSTRBUSDT | AÇ | SHORT | 4.8x | 69.6703 | 140.18 | EMA9↓EMA21, trend↓, RSI 50, stop %1.9 |  |
| 04.12 14:45 | FETUSDT | KAPAT | LONG | 5.0x | 0.116236 | 152.35 | stop-loss | -2.83$ |
| 04.12 14:15 | RWUSDUSDT | AÇ | LONG | 5.0x | 1.0011 | 155.91 | EMA9↑EMA21, trend↑, RSI 53, stop %1.5 |  |
| 04.12 14:00 | INITUSDT | KAPAT | LONG | 2.5x | 0.122967 | 72.96 | take-profit | +5.19$ |
| 04.12 13:50 | FETUSDT | AÇ | LONG | 5.0x | 0.118318 | 152.35 | EMA9↑EMA21, trend↑, RSI 58, stop %1.7 |  |
| 04.12 13:45 | ANTBUSDT | KAPAT | LONG | 5.0x | 117.929 | 148.92 | stop-loss | -2.57$ |

## Strateji

- **Piyasa:** Binance USDT vadeli simülasyonu · 24s hacmi 5M$ üstü tüm coinler · 15 dakikalık mumlar · 5 dakikada bir tarama
- **LONG:** EMA9, EMA21'i yukarı keser + fiyat EMA100 üstünde + RSI 50–70
- **SHORT:** EMA9, EMA21'i aşağı keser + fiyat EMA100 altında + RSI 30–50
- **Kaldıraç:** Her işlemde stop olursa bakiyenin ~%3'ü gidecek büyüklük, pozisyon başına ve toplamda en fazla 5x · en fazla 3 pozisyon
- **Çıkış:** Oynaklığa göre stop (1.5×ATR, %1.5–%5) · hedef 2× stop · stop mesafesi kadar kâra geçince stop başabaşa · trend dönerse çık · çıkılan coine 60 dk girilmez
- **Maliyetler:** komisyon %0.05 · kayma %0.1 · funding: sabit %0.01/8s · stop'un ötesinde açılan mumda kötü fiyattan dolum · likidasyon simülasyonu
- **Gerçek emir yok.** Tüm işlemler sanaldır.

Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · Önceki test: [Tur 1 — sadece long, kaldıraçsız](tur1/README.md)
