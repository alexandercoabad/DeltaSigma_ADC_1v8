# 1.8 V version: schematic go/no-go (single runs, ngspice, Sky130 01v8 devices, VDD 1.8 V, no level shifters)

Setting `DEVSET=1v8` switches `common/amp_core.py` (and everything that imports it) from the thick-oxide g5v0d10v5 devices to the core 01v8 devices:
supply 1.8 V, minimum length 0.15 um, same modulator netlist (`dsm1/sim/dsm1.py`). Default `DEVSET=5v0` reproduces the 3.3 V tile.

## Sizes used
| block | 3.3 V half-size tile | 1.8 V |
|---|---|---|
| OTA core W_n / W_p / L | 16 / 64 / 2 um (thick oxide) | 20 / 60 / 0.5 um (01v8) |
| header / footer | 150 / 50 um | 60 / 20 um |
| Vcm replica | 1/4 of the OTA | 1/4 of the OTA, self-bias vcm = 0.72 V |
| switches (transmission gates) | 4 / 12 um, L 0.5 | 0.5 / 1.5 um, L 0.15 |
| Cs / Ci | 2 / 4 pF | 2 / 4 pF |
| DAC levels, input | vcm +- 0.8 V, 0.4 V amplitude | vcm +- 0.4 V, 0.2 V amplitude (-6 dBFS) |

OTA, unity-feedback bench, 2 pF load, TT (`analog/ota_sweep18.py`): L = 0.5 um, 20/60 um gives 41.5 dB gain, 130 MHz GBW, 88 deg phase margin, 64 uA
(3.3 V half-size OTA: 42.9 dB, 48 MHz, 88.5 deg, 243 uA). Longer L raises the gain (48 dB at 1 um) but did not improve the closed-loop result.

## What limits the loop: switch charge injection
Same loop with ideal switches (2 kOhm): 56.7 dB (SFDR 63.4). With 2/6 um transmission gates the SNDR was 33 to 38 dB at bin 5 (second harmonic at -40 dBc), and with 8/24 um gates 13.6 dB. 0.5/1.5 um gates (this version) recover it.
The in-band second harmonic is still the main limit for tones below bin 8. Equal n and p gate widths, a cancellation idea, did not help in single runs (35.5 to 56.5 dB, `results/1v8/e_*.json`).

## Results (4096 points, OSR 128, 1.024 MHz, single runs; this loop is chaotic, runs differ by several dB)
Ideal clock and comparator, TT 27 C: bin 5 / 7 / 9 / 11 = 54.7 / 55.7 / 59.9 / 63.6 dB.
Ideal blocks, bins 7 / 9 (SNDR, dB): SS 125 C 51.9 / 59.6, FF -40 C 61.9 / 56.7, SF 56.7 / 58.8, FS 42.7 / 60.2, TT 110 C 64.1 / 61.3, TT -40 C 50.5 / 62.2.
Transistor-level comparator and clock generator (Gear solver), TT, bin 9: 57.5 dB (SFDR 61.5 dB). The 3.3 V half-size tile at TT bin 7, extracted layout: 56.1 dB.

## Verdict
Go for layout at schematic level: the SNDR is the same as the 3.3 V half-size modulator within the loop's spread, the OTA draws 64 uA (0.12 mW) instead of 243 uA, and the 1.8 V
logic drives the decimator directly, so the level shifters and the 3.3 V rail go away.
Two weak points to watch: the in-band second harmonic for tones below bin 8 (FS corner bin 7: 42.7 dB, TT -40 C bin 7: 50.5 dB) and the self-biased vcm of 0.72 V, so vin, vrp and vrn must be supplied around 0.72 V (vcm +- 0.4 V) instead of mid-supply.
