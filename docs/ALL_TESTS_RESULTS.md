# Results of the `all-tests` run (schematic level, 1.8 V modulator)

Source: workflow `all-tests` (artifact `all-collected`), 22 Dec 2026. Transistor-level ngspice of the **schematic** (no extracted layout) unless a row says otherwise. All numbers are single runs of a chaotic loop; `aux_spread` below says how much spread to expect. SNDR/SFDR in dB, 4096 points, 1.024 MHz clock, 0.2 V input, vref 0.4 V unless stated.

## Corners, supply, temperature (ideal comparator and clock; bins 5/7/9/11)

| run | bin 5 | bin 7 | bin 9 | bin 11 |
|---|---|---|---|---|
| ss 125 C 1.62 V | 51.6 | 54.4 | 53.7 | 52.6 |
| ff -40 C 1.98 V | 60.1 | 57.3 | 58.0 | 62.0 |
| sf 27 C | 48.1 | 48.8 | 60.6 | 61.4 |
| fs 27 C | 46.0 | 44.1 | 49.0 | 42.1 |
| tt 110 C | 58.7 | 56.0 | 59.5 | 62.7 |
| tt -40 C | 43.9 | 44.0 | 57.6 | 58.5 |
| tt 1.62 V | 58.8 | 57.6 | 62.3 | 62.1 |
| tt 1.98 V | 58.2 | 60.6 | 63.3 | 60.7 |

**fs, tt -40 C and sf have bins at 42-49 dB.** The Gear-solver retests of fs and tt -40 C (bins 4-13) show how much of that is reproducible:

| run | bin 4 | bin 5 | bin 6 | bin 7 | bin 8 | bin 9 | bin 10 | bin 11 | bin 12 | bin 13 |
|---|---|---|---|---|---|---|---|---|---|---|
| fs 27 C | 46.4 | 58.3 | 54.6 | 46.2 | 58.6 | 47.3 | 50.0 | 53.1 | 57.2 | 47.6 |
| tt -40 C | 45.4 | 45.6 | 45.5 | 46.7 | 45.8 | 58.4 | 57.5 | 56.9 | 64.5 | 60.7 |
| tt 27 C (bins 4,6,8,10,12,13) | 57.0 |  | 61.6 |  | 60.5 |  | 61.4 |  | 63.5 | 50.6 |

* **tt -40 C is systematic**: bins 5, 7 and 9 agree between the default-solver run and the Gear retest (43.9/44.0/57.6 against 45.6/46.7/58.4 dB), and bins 4-8 are all 45-47 dB with SFDR within 1-3 dB of SNDR, i.e. a discrete spur, not noise. Not explained yet. At -40 C the OTA draws 13 uA against 45 uA at 27 C (see 'Supply current').
* **fs is not reproducible bin by bin**: bin 5 gave 46.0 dB and then 58.3 dB, bin 11 42.1 and then 53.1 dB, while bins 7 and 9 stayed at 44-49 dB. Several bins are low in both runs (4, 7, 9, 13), so the corner looks worse than tt, but single runs cannot say by how much.
* sf was not retested.

## Real comparator and clock generator (bin 9 unless stated)

| run | SNDR | SFDR |
|---|---|---|
| custom clock + StrongARM, tt bin 7 | 55.3 | 58.3 |
| custom clock, tt | 60.4 | 65.3 |
| custom clock, ss | 61.4 | 66.0 |
| custom clock, ff | 58.8 | 63.5 |
| custom clock, sf | 57.6 | 59.8 |
| custom clock, fs | 61.2 | 64.1 |
| standard-cell clock (clkgen_sc), tt | 58.5 | 63.6 |
| standard-cell clock (clkgen_sc), ff | 60.4 | 66.2 |
| custom clock, 1.5 MHz, tt | 59.7 | 64.2 |
| custom clock, 2.0 MHz, tt | 62.3 | 65.8 |

`std_ss_9`, `std_sf_9` and `std_fs_9` produced **no result** (empty logs: the jobs did not finish within the runner limit). The standard-cell clock generator is therefore covered at tt and ff only at modulator level.

## Amplitude, capacitor mismatch

| run | bin 7 | bin 9 |
|---|---|---|
| 0.1 V (-12 dBFS) | 52.1 | 42.2 |
| 0.3 V (-2.5 dBFS) | 61.3 | 64.2 |
| Cs -1 %, Ci -1 % | 58.5 | 59.8 |
| Cs -1 %, Ci +1 % | 57.3 | 60.3 |
| Cs +1 %, Ci -1 % | 57.1 | 59.4 |
| Cs +1 %, Ci +1 % | 58.0 | 61.7 |

## Clock frequency (tt, ideal comparator and clock; the input tone scales with the clock)

| fclk | bin 5 | bin 7 | bin 9 | bin 11 |
|---|---|---|---|---|
| 500 kHz | 59.7 | 60.8 | 62.9 | 60.9 |
| 1000 kHz | 59.9 | 59.1 | 60.6 | 62.5 |
| 1500 kHz | 56.0 | 57.1 | 55.9 | 56.8 |
| 2000 kHz | 55.3 | 46.7 | 58.4 | 62.1 |
| 2500 kHz | 46.0 | 46.2 | 53.2 | 59.2 |

Up to 1.5 MHz the SNDR stays within 56-63 dB; at 2.0 and 2.5 MHz some bins drop to 46 dB. The real-clock runs at 1.5 and 2.0 MHz (bin 9) gave 59.7 and 62.3 dB.

## Sensitivity of tt bin 9 to a tiny change of the stimulus

| change | SNDR |
|---|---|
| amplitude 0.1990 V | 56.0 |
| amplitude 0.1995 V | 57.9 |
| amplitude 0.2000 V (reference) | 61.5 |
| amplitude 0.2005 V | 58.1 |
| amplitude 0.2010 V | 55.3 |
| vref 0.3990 V | 62.2 |
| vref 0.4010 V | 57.0 |

A 0.25 % change of amplitude or vref moves the SNDR by up to 6 dB (55.3 to 62.2 dB over seven runs), so single-run differences of that size mean nothing.

## Spread of an ideal first-order loop (`aux_spread`, 300 random starts, no ngspice)

| bin | mean | sd | 5 % | 95 % | min | max |
|---|---|---|---|---|---|---|
| 5 | 58.1 | 2.3 | 54.5 | 62.0 | 53.5 | 63.3 |
| 7 | 57.1 | 3.0 | 53.2 | 61.7 | 52.2 | 68.8 |
| 9 | 62.0 | 2.2 | 58.3 | 65.9 | 55.8 | 67.7 |
| 11 | 61.7 | 3.4 | 57.1 | 67.8 | 56.3 | 71.3 |

No ideal-loop run was below 52 dB. The extracted tile at tt bin 9 (41.6 dB) is 20 dB under the mean and 14 dB under the minimum of 300 ideal runs, and 14 dB under the lowest of the seven schematic stimulus-sensitivity runs; it is therefore not just loop chaos. Schematic runs at 42-49 dB do occur (fs corner, tt -40 C bins 4-8, 0.1 V input at bin 9: 42.2 dB), so the extracted result is unusual in size, not unique in kind.

## Linearity

* DC sweep (17 levels, +-0.39 V), bit density: gain error -0.42 %, offset 9.6 mV, max |INL| 0.82 LSB (10 bit).
* The same sweep through the bit-exact CIC2 model (output code): gain -0.36 % against ideal, max |INL| 0.69 LSB.
* Two tones (bins 7 and 9, 0.1 V each): IM3 -71.4 dBc (bin 5) and -63.1 dBc (bin 11); IM2 -63.6 dBc (bin 2) and -51.5 dBc (bin 16, near the noise floor).

| amplitude (V) | dBFS | SNDR | SFDR | HD2 dBc | HD3 dBc |
|---|---|---|---|---|---|
| 0.025 | -24.1 | 37.3 | 42.8 | -49.1 | -41.0 |
| 0.050 | -18.1 | 41.4 | 45.6 | -55.7 | -51.0 |
| 0.100 | -12.1 | 51.0 | 56.9 | -57.6 | -62.8 |
| 0.200 | -6.1 | 60.7 | 64.9 | -78.0 | -67.9 |
| 0.283 | -3.0 | 63.3 | 69.1 | -73.2 | -69.4 |
| 0.350 | -1.2 | 66.8 | 72.4 | -71.5 | -74.1 |

## Other schematic tests

* Level (bin 7): -3 dBFS 62.3 dB, -20 dBFS 38.6 dB, -40 dBFS 31.3 dB SNDR.
* Idle (zero input): bit density 0.488, last bits `0101010101010101` (alternating, a tone at fclk/2, outside the band); largest line below 10 kHz -65.4 dBFS (bin 38), in the 4 kHz band -69.2 dBFS.
* PSRR (50 mV ripple at 2.75 kHz): 37.2 dB; SNDR with the ripple in band 49.5 dB.
* Integrator leak: 1e10 / 1e12 / 1e14 ohm give 58.2 / 62.1 / 57.9 dB (not leak-limited; the differences are loop chaos).
* Power-up: with the integrator node g forced to 0 V or 1.8 V the loop recovers; bit density in the last 8 clocks of a 24-clock hold is 0.5 / 0.75 / 0.25 (g0 = 0) and 0.5 / 0.625 / 0.25 (g0 = 1.8 V) for inputs 0 / +0.15 / -0.2 V (ideal 0.5 / 0.69 / 0.25; 8 bits resolve 1/8).

## Supply current (average of Vdda over 128 clocks after 64 settling clocks, 192 clocks run)

| corner | I (uA) | P (uW) | mode |
|---|---|---|---|
| ff -40 C 1.98 V | 86.5 | 171.3 | OTA, bias and switches only |
| ss 125 C 1.62 V | 36.2 | 58.7 | OTA, bias and switches only |
| tt 110 C 1.80 V | 101.5 | 182.7 | OTA, bias and switches only |
| tt -40 C 1.80 V | 13.1 | 23.5 | OTA, bias and switches only |
| tt 27 C 1.80 V | 45.3 | 81.6 | OTA, bias and switches only |
| tt 27 C 1.80 V | 49.5 | 89.1 | with StrongARM and clock generator |

The OTA is self-biased, so the current follows temperature strongly (13 uA at -40 C, 45 uA at 27 C, 101 uA at 110 C, all tt). OTA-only AC check (`analog`): GBW 35 MHz at tt -40 C, 79 MHz at tt 27 C, 111 MHz at tt 110 C, 146 MHz at ff -40 C, 54 MHz at ss 125 C; phase margin 89 deg and open-loop gain 39-42 dB everywhere. The ideal-comparator power rows exclude the comparator and the clock generator; the one 'real' row (tt) includes them (about +4 uA, peak current 2.7 mA).

## Decimator and macro timing (post-layout data)

* `cic_rtl`: RTL equals the bit-exact CIC2 model (raw words and 10-bit code); decimated SNDR of an ideal loop 42.9 dB over the full 0-4 kHz band.
* `sta_summary` (hardened macro): no setup or hold violation at any of the 9 corners; worst setup slack 5.06 ns (max ss 100 C 1.60 V), worst hold slack 0.117 ns (min ff -40 C 1.95 V).
* `dec_pex` / `sfdr_pex`: see `layout/tile1x2/pex/RESULTS.md`.

## What this run did not cover

* The extracted tile (workflow `pex-tests`, `layout/tile1x2/pex/pex_tests.py`): INL, two-tone, amplitude sweep, power and the sensitivity runs for the extracted netlist are prepared but not run.
* `std_ss_9`, `std_sf_9`, `std_fs_9` (no result), the standard-cell clock generator at -40 C and 110 C, `sens_std_tt9`.
* Mismatch Monte Carlo (not supported by this PDK model set; `capmm` is the substitute), noise, supply bounce, wire resistance.

