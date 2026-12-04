# 🤖 Coin Paper Bot — Tur 2: Long + Short, en fazla 5x

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 11:00  ·  Bitiş 05.12 11:00 (TR saati)  ·  Kalan ~13.0 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **98.48$** (-1.52%) |
| BTC al-tut (karşılaştırma) | 96.63$ (-3.37%) |
| BTC/ETH/SOL sepet al-tut | 96.36$ (-3.64%) |
| Açık pozisyon büyüklüğü | 336.87$ (bakiyenin 3.4 katı) |
| En büyük düşüş (zirveden) | -%12.1 |
| Kapanan işlem / kârlı | 17 / 6/17 · likidasyon: 0 |
| Komisyon / funding | 2.522$ / +0.000$ |
| Son tarama | 04.12 21:59 · 73 coin · 110. tarama |
| Son taramada sinyal | ZEC:LONG, MON:LONG |
| 24s yükselenler / düşenler | BIGTIME +22.7%, ACT +15.4%, SOXSB +12.1% / MEME -17.7%, STRK -17.4%, WLFI -16.9% |

Şu an bot, BTC'yi alıp tutmaktan **daha iyi**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Hedef | Likidasyon |
|---|---|---|---|---|---|---|---|---|
| STRKUSDT | SHORT | 2.3x | 0.0330869 | 0.03194 | +2.41$ | 0.0343927 | 0.0304753 | 0.0474301 |
| ASTERUSDT | SHORT | 5.0x | 0.397902 | 0.398 | -0.12$ | 0.404032 | 0.385641 | 0.475493 |
| ZECUSDT | LONG | 3.3x | 936.926 | 935.99 | -0.16$ | 911.496 | 987.786 | 659.054 |

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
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
| 04.12 15:45 | DOGEUSDT | AÇ | LONG | 5.0x | 0.056096 | 150.84 | EMA9↑EMA21, trend↑, RSI 59, stop %1.5 |  |
| 04.12 15:30 | STRKUSDT | KAPAT | LONG | 2.6x | 0.0350672 | 80.61 | take-profit | +5.32$ |
| 04.12 15:25 | NBISBUSDT | AÇ | SHORT | 5.0x | 106.683 | 139.64 | EMA9↓EMA21, trend↓, RSI 47, stop %1.6 |  |
| 04.12 15:15 | ASTERUSDT | KAPAT | SHORT | 5.0x | 0.404243 | 139.93 | stop-loss | -2.58$ |
| 04.12 15:00 | ASTERUSDT | AÇ | SHORT | 5.0x | 0.397302 | 139.93 | EMA9↓EMA21, trend↓, RSI 46, stop %1.6 |  |
| 04.12 15:00 | MSTRBUSDT | KAPAT | SHORT | 4.8x | 70.1701 | 140.18 | trend döndü | -1.15$ |
| 04.12 14:50 | MSTRBUSDT | AÇ | SHORT | 4.8x | 69.6703 | 140.18 | EMA9↓EMA21, trend↓, RSI 50, stop %1.9 |  |
| 04.12 14:45 | FETUSDT | KAPAT | LONG | 5.0x | 0.116236 | 152.35 | stop-loss | -2.83$ |

## Strateji

- **Piyasa:** Binance USDT vadeli simülasyonu · 24s hacmi 5M$ üstü tüm coinler · 15 dakikalık mumlar · 5 dakikada bir tarama
- **LONG:** EMA9, EMA21'i yukarı keser + fiyat EMA100 üstünde + RSI 50–70
- **SHORT:** EMA9, EMA21'i aşağı keser + fiyat EMA100 altında + RSI 30–50
- **Kaldıraç:** Her işlemde stop olursa bakiyenin ~%3'ü gidecek büyüklük, pozisyon başına ve toplamda en fazla 5x · en fazla 3 pozisyon
- **Çıkış:** Oynaklığa göre stop (1.5×ATR, %1.5–%5) · hedef 2× stop · stop mesafesi kadar kâra geçince stop başabaşa · trend dönerse çık · çıkılan coine 60 dk girilmez
- **Maliyetler:** komisyon %0.05 · kayma %0.1 · funding: sabit %0.01/8s · stop'un ötesinde açılan mumda kötü fiyattan dolum · likidasyon simülasyonu
- **Gerçek emir yok.** Tüm işlemler sanaldır.

Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · Önceki test: [Tur 1 — sadece long, kaldıraçsız](tur1/README.md)
