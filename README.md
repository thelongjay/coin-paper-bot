# 🤖 Coin Paper Bot — sanal 100$, tüm piyasa

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 09:45  ·  Bitiş 05.12 09:45 (TR saati)  ·  Kalan ~22.9 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **96.36$** (-3.64%) |
| BTC al-tut (karşılaştırma) | 96.36$ (-3.64%) |
| BTC/ETH/SOL sepet al-tut | 97.41$ (-2.59%) |
| Nakit | 0.00$ |
| Kapanan işlem / kârlı | 3 / 0/3 |
| Ödenen komisyon | 0.295$ |
| Son tarama | 04.12 10:50 · 84 coin · 14. tarama |
| Son taramada sinyal | yok |
| 24s en çok yükselenler | ZEC +25.1%, STRK +14.2%, INIT +12.2%, ALGO +12.0%, ZAMA +10.0% |

Şu an bot, BTC'yi alıp tutmaktan **daha kötü**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Giriş | Şimdi | K/Z | Stop | Hedef |
|---|---|---|---|---|---|
| TRUMPUSDT | 0.824824 | 0.825 | -0.06$ | 0.805204 | 0.864063 |
| ZAMAUSDT | 0.0531631 | 0.05312 | -0.09$ | 0.0522193 | 0.0550507 |
| INITUSDT | 0.113944 | 0.11098 | -0.90$ | 0.109943 | 0.121946 |

## Son işlemler

| Zaman | Coin | İşlem | Fiyat | USD | Sebep | K/Z |
|---|---|---|---|---|---|---|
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
