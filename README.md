# 🤖 Coin Paper Bot — Tur 2: Long + Short, en fazla 5x

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 11:00  ·  Bitiş 05.12 11:00 (TR saati)  ·  Kalan ~23.8 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **99.75$** (-0.25%) |
| BTC al-tut (karşılaştırma) | 99.72$ (-0.28%) |
| BTC/ETH/SOL sepet al-tut | 99.52$ (-0.48%) |
| Açık pozisyon büyüklüğü | 166.67$ (bakiyenin 1.7 katı) |
| En büyük düşüş (zirveden) | -%0.3 |
| Kapanan işlem / kârlı | 0 / — · likidasyon: 0 |
| Komisyon / funding | 0.083$ / +0.000$ |
| Son tarama | 04.12 11:15 · 84 coin · 4. tarama |
| Son taramada sinyal | ASTER:SHORT |
| 24s yükselenler / düşenler | ZEC +23.7%, INIT +11.7%, ALGO +11.6% / MEME -23.6%, WLFI -15.4%, KORUB -15.2% |

Şu an bot, BTC'yi alıp tutmaktan **daha iyi**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Yön | Kaldıraç | Giriş | Şimdi | Net K/Z | Stop | Hedef | Likidasyon |
|---|---|---|---|---|---|---|---|---|
| ASTERUSDT | SHORT | 5.0x | 0.395105 | 0.3955 | -0.25$ | 0.40141 | 0.382494 | 0.47215 |

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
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
