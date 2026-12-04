# 🤖 Coin Paper Bot — Tur 2: Long + Short, en fazla 5x

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 11:00  ·  Bitiş 05.12 11:00 (TR saati)  ·  Kalan ~19.4 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **89.57$** (-10.43%) |
| BTC al-tut (karşılaştırma) | 102.88$ (+2.88%) |
| BTC/ETH/SOL sepet al-tut | 101.53$ (+1.53%) |
| Açık pozisyon büyüklüğü | 376.16$ (bakiyenin 4.2 katı) |
| En büyük düşüş (zirveden) | -%12.0 |
| Kapanan işlem / kârlı | 10 / 2/10 · likidasyon: 0 |
| Komisyon / funding | 1.588$ / +0.005$ |
| Son tarama | 04.12 15:35 · 75 coin · 56. tarama |
| Son taramada sinyal | HYPE:LONG, DOGE:LONG, ADA:LONG, LINK:LONG, AVAX:LONG, INJ:LONG, PUMP:LONG |
| 24s yükselenler / düşenler | ZEC +34.5%, INIT +13.3%, SNXXB +11.7% / MEME -18.8%, WLFI -12.0%, KORUB -7.3% |

Şu an bot, BTC'yi alıp tutmaktan **daha kötü**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Hedef | Likidasyon |
|---|---|---|---|---|---|---|---|---|
| STRKUSDT | LONG | 2.6x | 0.0328628 | 0.03459 | +4.19$ | 0.0329614 | 0.0351023 | 0.0205854 |
| RWUSDUSDT | LONG | 5.0x | 1.0011 | 1.0001 | -0.24$ | 0.986084 | 1.03113 | 0.805886 |
| NBISBUSDT | SHORT | 5.0x | 106.683 | 107.03 | -0.52$ | 108.371 | 103.308 | 127.486 |

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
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
| 04.12 13:40 | STRKUSDT | AÇ | LONG | 2.6x | 0.0328628 | 80.61 | EMA9↑EMA21, trend↑, RSI 62, stop %3.4 |  |
| 04.12 13:30 | XPLUSDT | KAPAT | LONG | 5.0x | 0.0463686 | 150.25 | başabaş stop | +0.15$ |
| 04.12 13:15 | INITUSDT | AÇ | LONG | 2.5x | 0.114685 | 72.96 | EMA9↑EMA21, trend↑, RSI 60, stop %3.7 |  |
| 04.12 13:15 | ANTBUSDT | AÇ | LONG | 5.0x | 119.88 | 148.92 | EMA9↑EMA21, trend↑, RSI 62, stop %1.5 |  |
| 04.12 12:30 | RWUSDUSDT | KAPAT | LONG | 5.0x | 0.999 | 133.50 | trend döndü | -0.41$ |
| 04.12 12:25 | XPLUSDT | AÇ | LONG | 5.0x | 0.0462762 | 150.25 | EMA9↑EMA21, trend↑, RSI 62, stop %1.5 |  |
| 04.12 12:15 | ZAMAUSDT | KAPAT | SHORT | 4.6x | 0.0526074 | 153.80 | stop-loss | -3.34$ |
| 04.12 12:15 | ASTERUSDT | KAPAT | SHORT | 5.0x | 0.401811 | 166.67 | stop-loss | -2.99$ |
| 04.12 12:10 | RWUSDUSDT | AÇ | LONG | 5.0x | 1.0011 | 133.50 | EMA9↑EMA21, trend↑, RSI 53, stop %1.5 |  |
| 04.12 12:00 | TRUMPUSDT | KAPAT | SHORT | 4.0x | 0.828189 | 135.34 | stop-loss | -3.31$ |

## Strateji

- **Piyasa:** Binance USDT vadeli simülasyonu · 24s hacmi 5M$ üstü tüm coinler · 15 dakikalık mumlar · 5 dakikada bir tarama
- **LONG:** EMA9, EMA21'i yukarı keser + fiyat EMA100 üstünde + RSI 50–70
- **SHORT:** EMA9, EMA21'i aşağı keser + fiyat EMA100 altında + RSI 30–50
- **Kaldıraç:** Her işlemde stop olursa bakiyenin ~%3'ü gidecek büyüklük, pozisyon başına ve toplamda en fazla 5x · en fazla 3 pozisyon
- **Çıkış:** Oynaklığa göre stop (1.5×ATR, %1.5–%5) · hedef 2× stop · stop mesafesi kadar kâra geçince stop başabaşa · trend dönerse çık · çıkılan coine 60 dk girilmez
- **Maliyetler:** komisyon %0.05 · kayma %0.1 · funding: sabit %0.01/8s · stop'un ötesinde açılan mumda kötü fiyattan dolum · likidasyon simülasyonu
- **Gerçek emir yok.** Tüm işlemler sanaldır.

Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · Önceki test: [Tur 1 — sadece long, kaldıraçsız](tur1/README.md)
