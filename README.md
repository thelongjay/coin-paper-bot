# 🤖 Coin Paper Bot — Tur 2: Long + Short, en fazla 5x

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 11:00  ·  Bitiş 05.12 11:00 (TR saati)  ·  Kalan ~23.8 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **100.00$** (+0.00%) |
| BTC al-tut (karşılaştırma) | 100.28$ (+0.28%) |
| BTC/ETH/SOL sepet al-tut | 100.11$ (+0.11%) |
| Açık pozisyon büyüklüğü | 0.00$ (bakiyenin 0.0 katı) |
| En büyük düşüş (zirveden) | -%0.0 |
| Kapanan işlem / kârlı | 0 / — · likidasyon: 0 |
| Komisyon / funding | 0.000$ / +0.000$ |
| Son tarama | 04.12 11:10 · 84 coin · 3. tarama |
| Son taramada sinyal | yok |
| 24s yükselenler / düşenler | ZEC +25.0%, ALGO +13.1%, INIT +11.1% / MEME -23.8%, KORUB -15.7%, WLFI -15.4% |

Şu an bot, BTC'yi alıp tutmaktan **daha kötü**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

Yok — bot nakitte bekliyor.

## Son işlemler

Henüz işlem yok. Bot sinyal bekliyor.

## Strateji

- **Piyasa:** Binance USDT vadeli simülasyonu · 24s hacmi 5M$ üstü tüm coinler · 15 dakikalık mumlar · 5 dakikada bir tarama
- **LONG:** EMA9, EMA21'i yukarı keser + fiyat EMA100 üstünde + RSI 50–70
- **SHORT:** EMA9, EMA21'i aşağı keser + fiyat EMA100 altında + RSI 30–50
- **Kaldıraç:** Her işlemde stop olursa bakiyenin ~%3'ü gidecek büyüklük, pozisyon başına ve toplamda en fazla 5x · en fazla 3 pozisyon
- **Çıkış:** Oynaklığa göre stop (1.5×ATR, %1.5–%5) · hedef 2× stop · stop mesafesi kadar kâra geçince stop başabaşa · trend dönerse çık · çıkılan coine 60 dk girilmez
- **Maliyetler:** komisyon %0.05 · kayma %0.1 · funding: sabit %0.01/8s · stop'un ötesinde açılan mumda kötü fiyattan dolum · likidasyon simülasyonu
- **Gerçek emir yok.** Tüm işlemler sanaldır.

Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · Önceki test: [Tur 1 — sadece long, kaldıraçsız](tur1/README.md)
