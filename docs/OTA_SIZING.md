# Sizing study of the self-biased inverter OTA (pre-layout, schematic level, 15 Dec 2026)

Question: can the inverter OTA of the tile be made smaller to save power? Widths of the core NMOS/PMOS and of the enable header/footer are scaled by `OTA_SCALE` at fixed L = 2 um (`common/amp_core.py`, default 1.0 = the design in the tile; the tile flow is not affected). The vcm replica follows the same scale because it is built from the same widths.

## Open loop (`OTA_SCALE=k python3 analog/ota_ac.py inverter`, 4 pF load, unity-feedback bench)

| k | tt gain / GBW / PM / current | ss 125 C 3.0 V current | ff -40 C 3.6 V current |
|---|---|---|---|
| 1 (tile) | 42.9 dB / 96 MHz / 87 deg / 487 uA | 276 uA | 896 uA |
| 0.5 | 42.9 / 48 / 89 / 243 uA | 138 uA | 448 uA |
| 0.25 | 42.9 / 24 / 90 / 122 uA | 69 uA | 224 uA |
| 0.125 | 41.4 / 12 / 90 / 61 uA | 35 uA | 113 uA |

Gain does not change with width (same inversion level); current and GBW scale with width.

## Closed loop, tt 27 C 3.3 V, 4096 samples, -6 dBFS, 4 kHz band (same bench as `docs/OTA_SWAP.md`; ideal clocks and comparator, 10 GOhm leak)

SNDR in dB by tone M (signal frequency = M x 250 Hz), one run per cell. Solver `method=gear trtol=3`, retried with `itl4=100 gmin=1e-11` after an abort. Runs that aborted at both settings are missing.

| k | M3 | M5 | M7 | M9 | M11 | M13 | runs | mean | SD |
|---|---|---|---|---|---|---|---|---|---|
| 1 (tile) | 45.3 | 45.1 | 59.1 | 56.0 | 63.6 | 63.7 | 6 | 55.5 | 8.5 |
| 0.5 | 51.7 | 50.2 | 52.5 | 51.3 | 56.5 | 66.0 | 6 | 54.7 | 5.9 |
| 0.25 | 53.0 | abort | 51.5 | abort | abort | abort | 2 of 6 | 52.3 | n/a |
| 0.125 | - | 45.6 | 47.7 | - | - | - | 2 | 46.7 | n/a |

Reading
- k = 0.5 against k = 1, paired by tone: differences +6.4, +5.1, -6.6, -4.7, -7.1, +2.3 dB, mean -0.8 dB. The loop at k = 1 itself spreads from 45 to 64 dB, so this is indistinguishable at 6 tones.
- k = 0.25: ngspice aborted in 4 of 6 tones at both solver settings (k = 1 and 0.5 also aborted some runs but completed on retry). The two completed runs (53.0, 51.5 dB) are not enough, and the failures may be numerical, but the size is not shown to work.
- k = 0.125 is lower in both runs (45.6, 47.7 dB) and its integrator output swing is wider (0.68 to 2.59 V against 0.99 to 2.26 V at k = 1).
- The default ngspice solver aborts more often than the Gear settings; results are not interchangeable between solver settings (single runs of a first-order loop are chaotic).

## OTA noise and corner checks (15 Dec 2026)

Small-signal `.noise` of the OTA alone, `OTA_SCALE=2 python3 layout/ota/noise/ota_noise.py <corner> <temp>` for the full-size core (the schematic `ota_core_sch.spice` is now the half-size core, so the default run is k = 0.5). Input-referred rms, 1 Hz to 4 kHz, in uV; the "limit" is a 0.4 V sine over this noise at the OTA input (the modulator input sees about 3x the noise, 9.5 dB less).

| corner | k = 1 | k = 0.5 | k = 0.5 limit |
|---|---|---|---|
| tt 27 C | 6.13 | 8.68 | 90.3 dB |
| ss 27 C | 6.47 | 9.15 | 89.8 dB |
| ss 125 C 3.0 V | 7.12 | 10.06 | 89.0 dB |
| ff -40 C 3.6 V | 5.17 | 7.31 | 91.7 dB |
| tt 110 C | 6.70 | 9.47 | 89.5 dB |

Halving the width raises the noise by 41 % at every corner (1/sqrt(width), flicker and thermal alike). At the modulator input that is about 26 uV, a limit near 81 dB, well above the 60 dB set by quantization, so the OTA noise does not set the SNDR; it is the price of the lower current. **Correction:** an earlier version of this section and of my chat summary said +24 % (7.58 uV at tt). That came from a script bug that left the NMOS at full width (WN 32 / WP 64 um, 341 uA, a different circuit that does not self-bias at the replica's trip point); the table above is from the fixed script, which scales all four devices.

Closed loop at the corners, k = 0.5 (schematic bench, M = 7, 1.75 kHz): ss 125 C 3.0 V 47.8 dB, ff -40 C 3.6 V 55.7 dB. Runs of k = 1 on this bench aborted in ngspice at both corners with both solver settings, so there is no same-bench pair. For reference only (extracted tile, different bench, k = 1, same tone): ss 51.68 dB, ff 58.60 dB. The two corner results for k = 0.5 are 3 to 4 dB below those, which a single run cannot attribute to the size.

## Transmission-gate size at k = 0.5 (15 Dec 2026)

`tg_scale` multiplies every switch of the loop (default 8/24 um, L = 0.5 um, the size inherited from the amplifier in `common/amp_core.py`; it also scales the comparator latch gate). **The tile's laid-out gate is already 0.5x (4/12 um, `layout/tg/tg_x0p5`), and the README rows 'all transmission gates x0.5' use it.** So the 1x row below is the old switch size, not the tile, and 0.5x is the tile's size. Everything above this section (the k sweeps, noise excepted) was run at tg_scale 1, i.e. not at the tile's switch size. Same bench as above (schematic, tt, 4096 samples, `OTA_SCALE=0.5`, Gear solver), SNDR in dB:

| TG size | M3 | M5 | M7 | M9 | M11 | M13 | mean | SD |
|---|---|---|---|---|---|---|---|---|
| 1x (8/24, old size) | 51.7 | 50.2 | 52.5 | 51.3 | 56.5 | 66.0 | 54.7 | 5.9 |
| 0.5x (4/12, the tile) | 54.6 | 56.1 | 55.7 | 57.6 | 62.4 | 64.4 | 58.5 | 4.0 |
| 2x | abort | abort | abort | - | - | - | none | n/a |

- This repeats the known result that the 0.5x gates are better than the original size (README: 45.9 -> 54.7 dB at k = 1), now with the half-size OTA. It is not a new improvement over the tile. Paired by tone, 0.5x minus 1x: +2.9, +5.9, +3.2, +6.3, +5.9, -1.6 dB, mean +3.8 dB (SD 3.0, standard error 1.2). Five of six tones are better. The single-run spread of this loop is about 2 to 3 dB, so this is suggestive, not proven.
- Corners (M7, one run each, k = 0.5): ss 125 C 3.0 V 47.8 -> 53.2 dB; ff -40 C 3.6 V 55.7 -> 54.4 dB. One tone each cannot separate a 1 dB change from run-to-run chaos.
- A plausible cause is less charge injection (signal-dependent) from smaller switches. This was not isolated by a separate simulation.
- 2x: ngspice aborted on M7 and M5 with both solver settings (and again with tighter tolerances, at cycle 8), so no 2x number exists. No size below 0.5x was simulated, so whether going further down helps is open.
- Not checked for 0.5x: switch on-resistance and settling margin in the extracted loop, noise of the switches, clock feedthrough on the real clock generator, mismatch.

## Like-for-like: k = 1 against k = 0.5 at the tile's switch size (TG 0.5x, 15 Dec 2026)

Same bench (schematic, tt, 4096 samples, Gear solver), SNDR in dB:

| OTA | M3 | M5 | M7 | M9 | M11 | M13 | mean | SD |
|---|---|---|---|---|---|---|---|---|
| k = 1 (487 uA) | 57.5 | 51.9 | 60.2 | 60.2 | 51.3 | 63.8 | 57.5 | 5.0 |
| k = 0.5 (243 uA) | 54.6 | 56.1 | 55.7 | 57.6 | 62.4 | 64.4 | 58.5 | 4.0 |

Paired differences (k = 0.5 minus k = 1): -2.9, +4.2, -4.6, -2.6, +11.1, +0.6 dB, mean +1.0 dB, SD 5.9, standard error 2.4. This is no difference at 6 tones. The half-size OTA gives the same SNDR (within the run-to-run spread of this loop) at half the OTA current. This is the comparison to quote; the k sweeps above used the old 8/24 um switches.

Why the half-size OTA is the better choice, in what was measured: half the OTA current (243 against 487 uA at tt; ff -40 C peak 448 against 896 uA), the same open-loop gain (42.9 dB) and phase margin (about 90 degrees), the same SNDR at tt, and OTA noise that is 41 % higher but still leaves a limit near 81 dB at the modulator input. What it does not improve: gain, ENOB, or noise. It is a power and supply-drop improvement, not an accuracy one.

## Switch size below 0.5x (half-size OTA, tt, 6 tones, 15 Dec 2026)

| TG size | M3 | M5 | M7 | M9 | M11 | M13 | mean | SD |
|---|---|---|---|---|---|---|---|---|
| 1x (8/24 um) | 51.7 | 50.2 | 52.5 | 51.3 | 56.5 | 66.0 | 54.7 | 5.9 |
| 0.5x (4/12 um, tile) | 54.6 | 56.1 | 55.7 | 57.6 | 62.4 | 64.4 | 58.5 | 4.0 |
| 0.25x (2/6 um) | 53.1 | 55.1 | 48.5 | 56.1 | 54.3 | 48.9 | 52.7 | 3.2 |

0.25x minus 0.5x, paired: -1.5, -1.0, -7.1, -1.5, -8.1, -15.6 dB, mean -5.8 dB (standard error 2.3), all six tones lower. So the switch size has an optimum near 0.5x in this range: larger gates inject more charge, smaller ones are lower again (the probable cause is their on-resistance and the larger distortion of the switch resistance with signal level, not isolated here). 2x does not run in ngspice. This supports keeping the tile's 0.5x switches and gives no reason to shrink them further. Corners and the extracted loop were not run for 0.25x.

## Not done
a same-bench k = 1 pair at ss/ff, more tones at the corners, k = 0.25 with a working solver setting, mismatch, slew in the real loop, layout, DRC/LVS, extraction, tile re-route and precheck. The tile in the repository uses k = 1 and TG 0.5x. A like-for-like k = 1 against k = 0.5 comparison at TG 0.5x (the tile's switch size) has not been run.
