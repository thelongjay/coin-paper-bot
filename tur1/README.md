# Tur 1 — sadece long, kaldıraçsız, tüm piyasa

> **Tur 1 erken durduruldu (04.12 ~11:05).** Strateji long + short ve kaldıraçlı sürüme geçirildi, yeni test ana sayfada. Son durum: bot **95,61$** (-%4,39), BTC al-tut 95,61$ — başa baş. 4 işlem kapandı, 4'ü de stop-loss. Açık kalan TRUMP ve ZAMA pozisyonları son fiyattan değerlendi.

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 09:45  ·  Bitiş 05.12 09:45 (TR saati)  ·  Kalan ~22.8 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **95.61$** (-4.39%) |
| BTC al-tut (karşılaştırma) | 95.61$ (-4.39%) |
| BTC/ETH/SOL sepet al-tut | 96.96$ (-3.04%) |
| Nakit | 30.92$ |
| Kapanan işlem / kârlı | 4 / 0/4 |
| Ödenen komisyon | 0.326$ |
| Son tarama | 04.12 10:55 · 84 coin · 15. tarama |
| Son taramada sinyal | yok |
| 24s en çok yükselenler | ZEC +25.0%, STRK +12.9%, INIT +12.7%, ALGO +11.1%, ZAMA +9.5% |

Şu an bot, BTC'yi alıp tutmaktan **daha iyi**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Giriş | Şimdi | K/Z | Stop | Hedef |
|---|---|---|---|---|---|
| TRUMPUSDT | 0.824824 | 0.817 | -0.37$ | 0.805204 | 0.864063 |
| ZAMAUSDT | 0.0531631 | 0.05299 | -0.17$ | 0.0522193 | 0.0550507 |

## Son işlemler

| Zaman | Coin | İşlem | Fiyat | USD | Sebep | K/Z |
|---|---|---|---|---|---|---|
| 04.12 10:45 | INITUSDT | SAT | 0.109833 | 30.92 | stop-loss | -1.22$ |
| 04.12 10:30 | INITUSDT | AL | 0.113944 | 32.15 | EMA9↑EMA21, trend↑, RSI 55, stop -%3.5 |  |
| 04.12 10:00 | ALGOUSDT | SAT | 0.0972129 | 32.15 | stop-loss | -1.19$ |
| 04.12 10:05 | ZAMAUSDT | AL | 0.0531631 | 32.63 | EMA9↑EMA21, trend↑, RSI 53, stop -%1.8 |  |
| 04.12 10:00 | ZAMAUSDT | SAT | 0.0529453 | 32.63 | stop-loss | -0.66$ |
| 04.12 10:00 | TRUMPUSDT | AL | 0.824824 | 32.54 | EMA9↑EMA21, trend↑, RSI 54, stop -%2.4 |  |
| 04.12 10:00 | TRUMPUSDT | SAT | 0.824175 | 32.47 | stop-loss | -0.84$ |
| 04.12 09:45 | ZAMAUSDT | AL | 0.0539038 | 33.29 | EMA9↑EMA21, trend↑, RSI 59, stop -%1.7 |  |
| 04.12 09:45 | TRUMPUSDT | AL | 0.843843 | 33.31 | EMA9↑EMA21, trend↑, RSI 64, stop -%2.2 |  |
| 04.12 09:45 | ALGOUSDT | AL | 0.1006 | 33.33 | EMA9↑EMA21, trend↑, RSI 63, stop -%3.3 |  |

## Strateji

- **Tarama:** Binance'teki tüm USDT spot pariteleri, 24s hacmi 5M$ üstü olanlar (stabil coinler ve kaldıraçlı tokenler hariç) · 15 dakikalık mumlar · 5 dakikada bir
- **Alış:** EMA9, EMA21'i yukarı kesiyor + fiyat EMA100 üstünde + RSI 50–70 + son 24s'te %25'ten fazla fırlamamış. Birden çok sinyal varsa en likit olan önce.
- **Satış:** Stop = coinin oynaklığına göre (1.5×ATR, %1.5–%5) · hedef = 2× stop · stop mesafesi kadar kâra geçince stop başabaşa çekilir · EMA9 aşağı keserse çık · çıkılan coine 60 dk tekrar girilmez
- En fazla 3 pozisyon, her biri bakiyenin 1/3'ü · komisyon %0.1 + kayma %0.1
- **Gerçek emir yok.** Tüm işlemler sanaldır.

Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv)
