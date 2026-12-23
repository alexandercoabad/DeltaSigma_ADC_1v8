# DNL of the decimated code, ideal first-order loop + CIC2 (23 Dec 2026)
Ramp histogram, `tools/dnl_ideal.py` / `tools/dnl_ideal.c`: ideal loop, bit-exact CIC2 (checked against the RTL, 28 of 28 codes equal), ramp +-0.975 Vref, 64 output samples per code, 3 seeds, codes 20..1000.

| case | DNL max / min (LSB) | DNL SD | missing codes | INL max (LSB) |
|---|---|---|---|---|
| ideal | +1.18..+1.42 / -0.63..-0.77 | 0.09..0.10 | 0 | 0.95..0.98 |
| comparator offset 6.25 mV | +1.26..+1.44 / -0.62..-0.74 | 0.10 | 0 | 0.96..1.01 |
| offset + 5 mV dither at 0.1875 fclk | +1.18..+1.39 / -0.62..-0.68 | 0.09..0.10 | 0 | 0.89..0.96 |

The large DNL is structural, not counting noise: with 256 hits per code the worst codes stay the same (512: +1.3, 511: -0.7, 682/341: +0.6, 767/255: -0.6), i.e. the codes at rational bit densities 1/2, 1/3, 2/3, 1/4, 3/4 where a first-order loop falls into short periodic patterns. No code is missing. This is the architecture, not the layout: nothing here is the OTA, the switches or extracted parasitics, and **no DNL has been measured on the extracted tile or the schematic circuit** (a histogram test would need about 8 million clocks).
