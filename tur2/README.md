# Tur 2 — 15 dakikalık mumlar, long + short, en fazla 5x

> **Sonuç (04.12 11:00 – 05.12 11:00):** bot **101,16$** (+%1,2), BTC al-tut 88,34$ (-%11,7). 33 işlem, %39 kârlı, komisyon 3,94$, en büyük düşüş %12. Sonraki 90 ve 365 günlük backtest'ler bu stratejinin uzun vadede zarar ettiğini gösterdi; Tur 3'te 4 saatlik trend takibine geçildi.

**Durum:** ✅ Test bitti  ·  Başlangıç 04.12 11:00  ·  Bitiş 05.12 11:00 (TR saati)

| | Değer |
|---|---|
| **Bot bakiyesi** | **101.16$** (+1.16%) |
| BTC al-tut (karşılaştırma) | 88.34$ (-11.66%) |
| BTC/ETH/SOL sepet al-tut | 88.19$ (-11.81%) |
| Açık pozisyon büyüklüğü | 0.00$ (bakiyenin 0.0 katı) |
| En büyük düşüş (zirveden) | -%12.1 |
| Kapanan işlem / kârlı | 33 / 13/33 · likidasyon: 0 |
| Komisyon / funding | 3.936$ / -0.000$ |
| Son tarama | 05.12 11:12 · 87 coin · 208. tarama |
| Son taramada sinyal | MSTRB:SHORT |
| 24s yükselenler / düşenler | STRK +25.4%, CKB +21.6%, MEME +16.8% / XPL -36.5%, COMP -27.4%, WLFI -26.0% |

Şu an bot, BTC'yi alıp tutmaktan **daha iyi**.

![Bakiye grafiği](equity.svg)

## Açık pozisyonlar

Yok — bot nakitte bekliyor.

## Son işlemler

| Zaman | Coin | İşlem | Yön | Kaldıraç | Fiyat | Pozisyon $ | Sebep | Net K/Z |
|---|---|---|---|---|---|---|---|---|
| 05.12 11:00 | INITUSDT | KAPAT | LONG | 2.9x | 0.110559 | 98.86 | test sonu | -1.91$ |
| 05.12 11:00 | PARTIUSDT | KAPAT | LONG | 1.9x | 0.0297702 | 58.93 | test sonu | +0.82$ |
| 05.12 07:30 | STRKUSDT | KAPAT | LONG | 1.8x | 0.038478 | 61.49 | take-profit | +6.01$ |
| 05.12 07:18 | INITUSDT | AÇ | LONG | 2.9x | 0.112623 | 98.86 | EMA9↑EMA21, trend↑, RSI 63, stop %3.1 |  |
| 05.12 06:48 | RWUSDUSDT | KAPAT | LONG | 5.0x | 0.9991 | 165.52 | trend döndü | -0.50$ |
| 05.12 05:13 | RWUSDUSDT | AÇ | LONG | 5.0x | 1.0011 | 165.52 | EMA9↑EMA21, trend↑, RSI 52, stop %1.5 |  |
| 05.12 05:00 | CKBUSDT | KAPAT | SHORT | 1.8x | 0.000927149 | 58.27 | stop-loss | -3.03$ |
| 05.12 04:33 | PARTIUSDT | AÇ | LONG | 1.9x | 0.0293293 | 58.93 | EMA9↑EMA21, trend↑, RSI 60, stop %5.0 |  |
| 05.12 04:03 | CKBUSDT | AÇ | SHORT | 1.8x | 0.000882117 | 58.27 | EMA9↓EMA21, trend↓, RSI 42, stop %5.0 |  |
| 05.12 04:00 | SOXLBUSDT | KAPAT | SHORT | 2.6x | 35.86 | 77.05 | take-profit | +5.22$ |
| 05.12 03:45 | ACTUSDT | KAPAT | SHORT | 1.8x | 0.00733949 | 61.39 | stop-loss | -3.20$ |
| 05.12 03:33 | STRKUSDT | AÇ | LONG | 1.8x | 0.035015 | 61.49 | EMA9↑EMA21, trend↑, RSI 67, stop %5.0 |  |
| 05.12 03:33 | RWUSDUSDT | KAPAT | SHORT | 5.0x | 1.001 | 145.09 | trend döndü | -0.41$ |
| 05.12 02:38 | ACTUSDT | AÇ | SHORT | 1.8x | 0.00698301 | 61.39 | EMA9↓EMA21, trend↓, RSI 33, stop %5.0 |  |
| 05.12 02:30 | ALGOUSDT | KAPAT | SHORT | 2.2x | 0.0981572 | 76.98 | stop-loss | -3.31$ |
| 05.12 02:03 | ALGOUSDT | AÇ | SHORT | 2.2x | 0.0942057 | 76.98 | EMA9↓EMA21, trend↓, RSI 42, stop %4.1 |  |
| 05.12 02:00 | KORUBUSDT | KAPAT | SHORT | 4.0x | 6.78303 | 132.75 | take-profit | +5.67$ |
| 05.12 01:58 | KORUBUSDT | AÇ | SHORT | 4.0x | 7.0929 | 132.75 | EMA9↓EMA21, trend↓, RSI 40, stop %2.2 |  |
| 05.12 01:45 | MEMEUSDT | KAPAT | SHORT | 2.3x | 0.000343459 | 70.16 | take-profit | +5.43$ |
| 04.12 23:34 | SOXLBUSDT | AÇ | SHORT | 2.6x | 38.5015 | 77.05 | EMA9↓EMA21, trend↓, RSI 39, stop %3.5 |  |

## Strateji

- **Piyasa:** Binance USDT vadeli simülasyonu · 24s hacmi 5M$ üstü tüm coinler · 15 dakikalık mumlar · 5 dakikada bir tarama
- **LONG:** EMA9, EMA21'i yukarı keser + fiyat EMA100 üstünde + RSI 50–70
- **SHORT:** EMA9, EMA21'i aşağı keser + fiyat EMA100 altında + RSI 30–50
- **Kaldıraç:** Her işlemde stop olursa bakiyenin ~%3'ü gidecek büyüklük, pozisyon başına ve toplamda en fazla 5x · en fazla 3 pozisyon
- **Çıkış:** Oynaklığa göre stop (1.5×ATR, %1.5–%5) · hedef 2× stop · stop mesafesi kadar kâra geçince stop başabaşa · trend dönerse çık · çıkılan coine 60 dk girilmez
- **Maliyetler:** komisyon %0.05 · kayma %0.1 · funding: sabit %0.01/8s · stop'un ötesinde açılan mumda kötü fiyattan dolum · likidasyon simülasyonu
- **Gerçek emir yok.** Tüm işlemler sanaldır.

Ayrıntılar: [trades.csv](trades.csv) · [equity.csv](equity.csv) · Önceki test: [Tur 1 — sadece long, kaldıraçsız](tur1/README.md)
