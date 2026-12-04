# 🤖 Coin Paper Bot — sanal 100$ testi

**Durum:** 🟢 Çalışıyor  ·  Başlangıç 04.12 09:38  ·  Bitiş 05.12 09:38 (TR saati)  ·  Kalan ~24.0 saat

| | Değer |
|---|---|
| **Bot bakiyesi** | **100.00$** (+0.00%) |
| BTC al-tut (karşılaştırma) | 99.90$ (-0.10%) |
| BTC/ETH/SOL sepet al-tut | 99.90$ (-0.10%) |
| Nakit | 100.00$ |
| Kapanan işlem / kârlı | 0 / — |
| Ödenen komisyon | 0.000$ |
| Son kontrol | 04.12 09:38 · 1. çalıştırma · veri: binance |

Şu an bot, BTC'yi alıp tutmaktan **daha iyi**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

Yok — bot nakitte bekliyor.

## Son işlemler

Henüz işlem yok. Bot sinyal bekliyor.

## Strateji

- Coinler: BTCUSDT, ETHUSDT, SOLUSDT · 15 dakikalık mumlar · canlı Binance fiyatı
- **Alış:** EMA9, EMA21'i yukarı kesiyor + fiyat EMA100 üstünde (yükseliş trendi) + RSI 50–70 arası
- **Satış:** -%2 stop-loss · +%3.5 kâr al · +%1.5 kâra geçince stop başabaşa çekilir · EMA9 aşağı keserse çık
- Pozisyon başına bakiyenin 1/3'ü · komisyon %0.1 + kayma %0.05
- **Gerçek emir yok.** Tüm işlemler sanaldır.

Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv)
