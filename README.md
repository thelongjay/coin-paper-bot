# 🤖 Coin Paper Bot — Tur 2: Long + Short, en fazla 5x

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 11:00  ·  Bitiş 05.12 11:00 (TR saati)  ·  Kalan ~11.7 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **90.53$** (-9.47%) |
| BTC al-tut (karşılaştırma) | 95.33$ (-4.67%) |
| BTC/ETH/SOL sepet al-tut | 95.28$ (-4.72%) |
| Açık pozisyon büyüklüğü | 285.63$ (bakiyenin 3.2 katı) |
| En büyük düşüş (zirveden) | -%12.1 |
| Kapanan işlem / kârlı | 21 / 7/21 · likidasyon: 0 |
| Komisyon / funding | 3.003$ / +0.000$ |
| Son tarama | 04.12 23:19 · 74 coin · 126. tarama |
| Son taramada sinyal | RWUSD:SHORT, SOXSB:LONG |
| 24s yükselenler / düşenler | ACT +23.5%, BIGTIME +22.6%, SOXSB +16.7% / MEME -17.3%, WLFI -17.2%, SOXLB -17.0% |

Şu an bot, BTC'yi alıp tutmaktan **daha kötü**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Hedef | Likidasyon |
|---|---|---|---|---|---|---|---|---|
| STRKUSDT | SHORT | 2.3x | 0.0330869 | 0.03237 | +1.49$ | 0.0329876 | 0.0304753 | 0.0474301 |
| MEMEUSDT | SHORT | 2.3x | 0.000372627 | 0.000378 | -1.05$ | 0.000387382 | 0.000343116 | 0.000534713 |
| RWUSDUSDT | SHORT | 5.0x | 0.9991 | 1.0001 | -0.22$ | 1.01409 | 0.969127 | 1.19392 |

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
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
| 04.12 21:09 | ASTERUSDT | AÇ | SHORT | 5.0x | 0.397902 | 157.46 | EMA9↓EMA21, trend↓, RSI 47, stop %1.5 |  |
| 04.12 21:00 | ETHUSDT | KAPAT | SHORT | 5.0x | 1554.69 | 147.13 | başabaş stop | +0.15$ |
| 04.12 20:04 | STRKUSDT | AÇ | SHORT | 2.3x | 0.0330869 | 70.38 | EMA9↓EMA21, trend↓, RSI 39, stop %3.9 |  |
| 04.12 20:04 | RWUSDUSDT | KAPAT | LONG | 5.0x | 0.9991 | 155.91 | trend döndü | -0.48$ |
| 04.12 18:39 | ETHUSDT | AÇ | SHORT | 5.0x | 1557.81 | 147.13 | EMA9↓EMA21, trend↓, RSI 42, stop %1.5 |  |
| 04.12 18:39 | BTCUSDT | AÇ | SHORT | 5.0x | 51000.9 | 151.19 | EMA9↓EMA21, trend↓, RSI 42, stop %1.8 |  |
| 04.12 16:45 | SOXLBUSDT | KAPAT | SHORT | 4.7x | 39.9502 | 130.91 | take-profit | +5.09$ |
| 04.12 18:00 | DOGEUSDT | KAPAT | LONG | 5.0x | 0.0551993 | 150.84 | stop-loss | -2.57$ |
| 04.12 16:30 | SOXLBUSDT | AÇ | SHORT | 4.7x | 41.6084 | 130.91 | EMA9↓EMA21, trend↓, RSI 48, stop %2.0 |  |
| 04.12 16:30 | NBISBUSDT | KAPAT | SHORT | 5.0x | 108.479 | 139.64 | stop-loss | -2.49$ |

## Strateji

- **Piyasa:** Binance USDT vadeli simülasyonu · 24s hacmi 5M$ üstü tüm coinler · 15 dakikalık mumlar · 5 dakikada bir tarama
- **LONG:** EMA9, EMA21'i yukarı keser + fiyat EMA100 üstünde + RSI 50–70
- **SHORT:** EMA9, EMA21'i aşağı keser + fiyat EMA100 altında + RSI 30–50
- **Kaldıraç:** Her işlemde stop olursa bakiyenin ~%3'ü gidecek büyüklük, pozisyon başına ve toplamda en fazla 5x · en fazla 3 pozisyon
- **Çıkış:** Oynaklığa göre stop (1.5×ATR, %1.5–%5) · hedef 2× stop · stop mesafesi kadar kâra geçince stop başabaşa · trend dönerse çık · çıkılan coine 60 dk girilmez
- **Maliyetler:** komisyon %0.05 · kayma %0.1 · funding: sabit %0.01/8s · stop'un ötesinde açılan mumda kötü fiyattan dolum · likidasyon simülasyonu
- **Gerçek emir yok.** Tüm işlemler sanaldır.

Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · Önceki test: [Tur 1 — sadece long, kaldıraçsız](tur1/README.md)
