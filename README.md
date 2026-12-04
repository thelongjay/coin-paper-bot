# 🤖 Coin Paper Bot — sanal 100$, tüm piyasa

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 09:45  ·  Bitiş 05.12 09:45 (TR saati)  ·  Kalan ~23.8 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **98.28$** (-1.72%) |
| BTC al-tut (karşılaştırma) | 97.45$ (-2.55%) |
| BTC/ETH/SOL sepet al-tut | 98.22$ (-1.78%) |
| Nakit | 0.00$ |
| Kapanan işlem / kârlı | 1 / 0/1 |
| Ödenen komisyon | 0.165$ |
| Son tarama | 04.12 10:00 · 83 coin · 4. tarama |
| Son taramada sinyal | TRUMP |
| 24s en çok yükselenler | STRK +25.4%, ZEC +23.8%, ALGO +22.4%, INIT +15.9%, CKB +12.3% |

Şu an bot, BTC'yi alıp tutmaktan **daha iyi**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

| Coin | Giriş | Şimdi | K/Z | Stop | Hedef |
|---|---|---|---|---|---|
| ALGOUSDT | 0.1006 | 0.0995 | -0.43$ | 0.0973102 | 0.107181 |
| ZAMAUSDT | 0.0539038 | 0.05328 | -0.45$ | 0.0529983 | 0.0557149 |
| TRUMPUSDT | 0.824824 | 0.824 | -0.10$ | 0.805204 | 0.864063 |

## Son işlemler

| Zaman | Coin | İşlem | Fiyat | USD | Sebep | K/Z |
|---|---|---|---|---|---|---|
| 04.12 10:00 | TRUMPUSDT | AL | 0.824824 | 32.54 | EMA9↑EMA21, trend↑, RSI 54, stop -%2.4 |  |
| 04.12 10:00 | TRUMPUSDT | SAT | 0.824175 | 32.47 | stop-loss | -0.84$ |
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
