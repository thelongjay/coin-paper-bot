# 🤖 Coin Paper Bot — Tur 2: Long + Short, en fazla 5x

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 11:00  ·  Bitiş 05.12 11:00 (TR saati)  ·  Kalan ~21.2 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **92.27$** (-7.73%) |
| BTC al-tut (karşılaştırma) | 101.85$ (+1.85%) |
| BTC/ETH/SOL sepet al-tut | 101.41$ (+1.41%) |
| Açık pozisyon büyüklüğü | 302.50$ (bakiyenin 3.3 katı) |
| En büyük düşüş (zirveden) | -%12.0 |
| Kapanan işlem / kârlı | 5 / 1/5 · likidasyon: 0 |
| Komisyon / funding | 0.895$ / -0.001$ |
| Son tarama | 04.12 13:45 · 80 coin · 34. tarama |
| Son taramada sinyal | FET:LONG, ARB:LONG, OP:LONG, APT:LONG, NIGHT:LONG |
| 24s yükselenler / düşenler | ZEC +30.0%, INIT +21.1%, ZAMA +11.3% / MEME -22.6%, WLFI -13.6%, KORUB -12.0% |

Şu an bot, BTC'yi alıp tutmaktan **daha kötü**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Hedef | Likidasyon |
|---|---|---|---|---|---|---|---|---|
| ANTBUSDT | LONG | 5.0x | 119.88 | 118.69 | -1.55$ | 118.047 | 123.545 | 96.5032 |
| INITUSDT | LONG | 2.5x | 0.114685 | 0.11912 | +2.78$ | 0.115029 | 0.12309 | 0.0692136 |
| STRKUSDT | LONG | 2.6x | 0.0328628 | 0.03327 | +0.96$ | 0.0317431 | 0.0351023 | 0.0205854 |

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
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
