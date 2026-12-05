# 🤖 Coin Paper Bot — Tur 2: Long + Short, en fazla 5x

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 11:00  ·  Bitiş 05.12 11:00 (TR saati)  ·  Kalan ~7.4 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **102.40$** (+2.40%) |
| BTC al-tut (karşılaştırma) | 88.86$ (-11.14%) |
| BTC/ETH/SOL sepet al-tut | 88.13$ (-11.87%) |
| Açık pozisyon büyüklüğü | 199.93$ (bakiyenin 2.0 katı) |
| En büyük düşüş (zirveden) | -%12.1 |
| Kapanan işlem / kârlı | 26 / 10/26 · likidasyon: 0 |
| Komisyon / funding | 3.452$ / -0.015$ |
| Son tarama | 05.12 03:33 · 88 coin · 158. tarama |
| Son taramada sinyal | STRK:LONG, CKB:LONG |
| 24s yükselenler / düşenler | BIGTIME +27.7%, SOXSB +26.0%, CKB +10.4% / XPL -38.5%, MARSCOIN -30.7%, MEME -29.9% |

Şu an bot, BTC'yi alıp tutmaktan **daha iyi**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Hedef | Likidasyon |
|---|---|---|---|---|---|---|---|---|
| SOXLBUSDT | SHORT | 2.6x | 38.5015 | 36.29 | +4.39$ | 38.386 | 35.8242 | 53.006 |
| ACTUSDT | SHORT | 1.8x | 0.00698301 | 0.00694 | +0.35$ | 0.00733216 | 0.00628471 | 0.0108275 |
| STRKUSDT | LONG | 1.8x | 0.035015 | 0.03498 | -0.09$ | 0.0332642 | 0.0385165 | 0.0157373 |

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
| 05.12 03:33 | STRKUSDT | AÇ | LONG | 1.8x | 0.035015 | 61.49 | EMA9↑EMA21, trend↑, RSI 67, stop %5.0 |  |
| 05.12 03:33 | RWUSDUSDT | KAPAT | SHORT | 5.0x | 1.001 | 145.09 | trend döndü | -0.41$ |
| 05.12 02:38 | ACTUSDT | AÇ | SHORT | 1.8x | 0.00698301 | 61.39 | EMA9↓EMA21, trend↓, RSI 33, stop %5.0 |  |
| 05.12 02:30 | ALGOUSDT | KAPAT | SHORT | 2.2x | 0.0981572 | 76.98 | stop-loss | -3.31$ |
| 05.12 02:03 | ALGOUSDT | AÇ | SHORT | 2.2x | 0.0942057 | 76.98 | EMA9↓EMA21, trend↓, RSI 42, stop %4.1 |  |
| 05.12 02:00 | KORUBUSDT | KAPAT | SHORT | 4.0x | 6.78303 | 132.75 | take-profit | +5.67$ |
| 05.12 01:58 | KORUBUSDT | AÇ | SHORT | 4.0x | 7.0929 | 132.75 | EMA9↓EMA21, trend↓, RSI 40, stop %2.2 |  |
| 05.12 01:45 | MEMEUSDT | KAPAT | SHORT | 2.3x | 0.000343459 | 70.16 | take-profit | +5.43$ |
| 04.12 23:34 | SOXLBUSDT | AÇ | SHORT | 2.6x | 38.5015 | 77.05 | EMA9↓EMA21, trend↓, RSI 39, stop %3.5 |  |
| 04.12 23:30 | STRKUSDT | KAPAT | SHORT | 2.3x | 0.0330206 | 70.38 | başabaş stop | +0.07$ |
| 04.12 23:19 | RWUSDUSDT | AÇ | SHORT | 5.0x | 0.9991 | 145.09 | EMA9↓EMA21, trend↓, RSI 36, stop %1.5 |  |
| 04.12 23:04 | MEMEUSDT | AÇ | SHORT | 2.3x | 0.000372627 | 70.16 | EMA9↓EMA21, trend↓, RSI 46, stop %4.0 |  |
| 04.12 23:00 | HYPEUSDT | KAPAT | LONG | 5.0x | 62.131 | 158.69 | stop-loss | -3.20$ |
| 04.12 22:30 | ACTUSDT | KAPAT | LONG | 2.5x | 0.00782339 | 81.66 | başabaş stop | +0.08$ |
| 04.12 22:34 | HYPEUSDT | AÇ | LONG | 5.0x | 63.3433 | 158.69 | EMA9↑EMA21, trend↑, RSI 58, stop %1.8 |  |
| 04.12 22:19 | ACTUSDT | AÇ | LONG | 2.5x | 0.0078078 | 81.66 | EMA9↑EMA21, trend↑, RSI 60, stop %3.5 |  |
| 04.12 22:00 | ZECUSDT | KAPAT | LONG | 3.3x | 936.163 | 109.03 | başabaş stop | -0.20$ |
| 04.12 22:00 | ASTERUSDT | KAPAT | SHORT | 5.0x | 0.404436 | 157.46 | stop-loss | -2.74$ |
| 04.12 21:59 | ZECUSDT | AÇ | LONG | 3.3x | 936.926 | 109.03 | EMA9↑EMA21, trend↑, RSI 61, stop %2.7 |  |
| 04.12 21:45 | BTCUSDT | KAPAT | SHORT | 5.0x | 49203.2 | 151.19 | take-profit | +5.19$ |

## Strateji

- **Piyasa:** Binance USDT vadeli simülasyonu · 24s hacmi 5M$ üstü tüm coinler · 15 dakikalık mumlar · 5 dakikada bir tarama
- **LONG:** EMA9, EMA21'i yukarı keser + fiyat EMA100 üstünde + RSI 50–70
- **SHORT:** EMA9, EMA21'i aşağı keser + fiyat EMA100 altında + RSI 30–50
- **Kaldıraç:** Her işlemde stop olursa bakiyenin ~%3'ü gidecek büyüklük, pozisyon başına ve toplamda en fazla 5x · en fazla 3 pozisyon
- **Çıkış:** Oynaklığa göre stop (1.5×ATR, %1.5–%5) · hedef 2× stop · stop mesafesi kadar kâra geçince stop başabaşa · trend dönerse çık · çıkılan coine 60 dk girilmez
- **Maliyetler:** komisyon %0.05 · kayma %0.1 · funding: sabit %0.01/8s · stop'un ötesinde açılan mumda kötü fiyattan dolum · likidasyon simülasyonu
- **Gerçek emir yok.** Tüm işlemler sanaldır.

Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · Önceki test: [Tur 1 — sadece long, kaldıraçsız](tur1/README.md)
