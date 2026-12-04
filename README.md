# 🤖 Coin Paper Bot — sanal 100$, tüm piyasa

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 09:45  ·  Bitiş 05.12 09:45 (TR saati)  ·  Kalan ~24.0 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **99.80$** (-0.20%) |
| BTC al-tut (karşılaştırma) | 99.90$ (-0.10%) |
| BTC/ETH/SOL sepet al-tut | 99.90$ (-0.10%) |
| Nakit | 0.07$ |
| Kapanan işlem / kârlı | 0 / — |
| Ödenen komisyon | 0.100$ |
| Son tarama | 04.12 09:45 · 83 coin · 1. tarama |
| Son taramada sinyal | ALGO, TRUMP, ZAMA |
| 24s en çok yükselenler | STRK +26.3%, ZEC +25.4%, ALGO +24.9%, INIT +14.5%, CKB +13.7% |

Şu an bot, BTC'yi alıp tutmaktan **daha kötü**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Giriş | Şimdi | K/Z | Stop | Hedef |
|---|---|---|---|---|---|
| ALGOUSDT | 0.1006 | 0.1005 | -0.10$ | 0.0973102 | 0.107181 |
| TRUMPUSDT | 0.843843 | 0.843 | -0.10$ | 0.825 | 0.88153 |
| ZAMAUSDT | 0.0539038 | 0.05385 | -0.10$ | 0.0529983 | 0.0557149 |

## Son işlemler

| Zaman | Coin | İşlem | Fiyat | USD | Sebep | K/Z |
|---|---|---|---|---|---|---|
| 04.12 09:45 | ZAMAUSDT | AL | 0.0539038 | 33.29 | EMA9↑EMA21, trend↑, RSI 59, stop -%1.7 |  |
| 04.12 09:45 | TRUMPUSDT | AL | 0.843843 | 33.31 | EMA9↑EMA21, trend↑, RSI 64, stop -%2.2 |  |
| 04.12 09:45 | ALGOUSDT | AL | 0.1006 | 33.33 | EMA9↑EMA21, trend↑, RSI 63, stop -%3.3 |  |

## Strateji

- **Tarama:** Binance'teki tüm USDT spot pariteleri, 24s hacmi 5M$ üstü olanlar (stabil coinler ve kaldıraçlı tokenler hariç) · 15 dakikalık mumlar · 5 dakikada bir
- **Alış:** EMA9, EMA21'i yukarı kesiyor + fiyat EMA100 üstünde + RSI 50–70 + son 24s'te %25'ten fazla fırlamamış. Birden çok sinyal varsa en likit olan önce.
- **Satış:** Stop = coinin oynaklığına göre (1.5×ATR, %1.5–%5) · hedef = 2× stop · stop mesafesi kadar kâra geçince stop başabaşa çekilir · EMA9 aşağı keserse çık
- En fazla 3 pozisyon, her biri bakiyenin 1/3'ü · komisyon %0.1 + kayma %0.1
- **Gerçek emir yok.** Tüm işlemler sanaldır.

Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv)
