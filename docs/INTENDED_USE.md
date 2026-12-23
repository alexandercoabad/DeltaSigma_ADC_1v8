# Intended use and limits of the 1.8 V ADC tile

Status 22 Dec 2026. Nothing here is measured on silicon: every number is from simulation (schematic or extracted netlist, single runs). The figures below will change if the open runs (`docs/REMAINING_TESTS.md`) change them; update this file then.

## What it is
A first-order, single-bit switched-capacitor delta-sigma modulator (OSR 128, 1.024 MHz clock, 4 kHz band) followed by a 2nd-order CIC decimator, on one 1.8 V supply. Output: 10-bit words at 8 kS/s. The 10-bit word is a format, not a resolution claim.

## What to expect (simulation)
| Property | Value | Source |
|---|---|---|
| Ideal first-order limit at -6 dBFS | about 60 dB (about 9.7 ENOB) | the loop's own quantization limit; ideal-loop runs 58 to 62 dB (`aux_spread`) |
| SNDR, schematic, TT 27 C | about 60 dB at tones 5 to 11; some corners 42 to 54 dB (SS, SF, FS, -40 C) | `docs/ALL_TESTS_RESULTS.md` |
| SNDR, extracted tile, TT | with the standard-cell clock stand-in: 40.8 to 65.1 dB depending on the tone, mean 51.2 dB (about 8.2 ENOB); with the hardened clock generator's gate-level netlist (nine tones, no macro wiring): 43.2 to 68.4 dB, mean 57.0 dB, SD 7.1 (about 9.2 ENOB); the low tone moves to bin 10; 28 hardened-clock runs incl. repeats with amplitude or Vref changed by 0.25 %: 40.6 to 68.4 dB, median 56.8, SD 7.8 (a 0.25 % change moves a run by up to 24 dB) | `layout/tile1x2/pex/RESULTS.md` |
| DC accuracy, extracted | max INL 0.99 LSB (10 bit) at +0.05 V, which is ripple-limited (SEM 0.5 LSB); all others within +-0.53 LSB; the first sweep's 1.93 LSB at 0 V was a short-record artifact (long hold and dither: code 497.0, INL -0.03); gain error -0.3 %; input offset about -11 mV | `layout/tile1x2/pex/TESTS_RESULTS.md` |
| Supply current, schematic, OTA + bias + switches | 45 uA at TT 27 C (13 uA at -40 C, 101 uA at 110 C) | `all-tests`, `power_*` |
| Supply current with comparator and clock generator | about 49.5 uA (89 uW), TT 27 C | `all-tests`, `power_tt_real` |
| Input range | +-0.4 V around the common mode (about 0.68 to 0.70 V) | design |

## Good fits
Slowly varying signals where DC accuracy matters more than resolution, with gain and offset calibrated in software and a simple RC filter in front:
- temperature (thermistor, RTD, PTAT or bandgap sensor), battery or supply monitoring, potentiometer or position sensing;
- light, humidity, soil-moisture and similar slow sensors (averaging several outputs lowers the noise);
- teaching, and as a measurement chip: the silicon data this design does not have yet.

## Telephone-band voice: marginal, simulated once
Test `speech_<L>` (`pex-tests`): eight equal tones at 500 to 3250 Hz, fixed random phases, crest factor 7.7 dB (real speech is nearer 12 dB), L dB below the RMS of a full-scale sine. One run per level, extracted tile, TT. Ideal first-order loop for the same stimulus: median of 40 runs.

| Level (L) | Meaning | Extracted, 4 kHz | Extracted, 1 to 3.5 kHz | Ideal loop, 4 kHz |
|---|---|---|---|---|
| 12 | loud | 44.3 dB | 48.2 dB | 55.4 dB |
| 20 | normal | 31.3 dB | 32.2 dB | 42.0 dB |
| 30 | quiet | 20.6 dB | 22.3 dB | 28.2 dB |

The extracted tile is 8 to 11 dB below the ideal loop at every level. Normal speech at about 31 dB would be understandable but audibly noisy, and quiet passages at about 21 dB are poor. This is one phase set and one run per level (single runs spread by several dB), distortion that lands on a tone bin counts as signal, there is no preamp, gain control or anti-alias filter, and nothing was listened to. This run used the standard-cell clock stand-in, which gave the lower SNDR at bins 9 and 11; it has not been repeated with the hardened clock netlist and could come out better. It is not a claim that the tile is suitable for voice.

## Poor fits
- Hi-fi audio: 4 kHz band and well under 60 dB.
- Vibration with content above a few kHz, ECG, EEG: 8 ENOB is marginal or too low, and there is no low-noise front end.
- Anything with a guaranteed accuracy or temperature range: the simulated SNDR depends on the tone and on temperature, and the supply current of the self-biased OTA changes by a factor of 8 from -40 C to 110 C.

## What a real system needs around it
- **Anti-alias filter** at the input: the CIC2 gives only about 26 dB at its first alias lobe.
- **Input conditioning** to the +-0.4 V range around the common mode, and a buffer if the source is high impedance.
- **Calibration** of gain and offset (about -0.3 % and -11 mV in simulation).
- **Averaging or a longer decimation** in software if more than about 8 ENOB is needed; the loop's own limit at -6 dBFS is about 9.7 ENOB.

## Not yet known
Whole-loop thermal noise, device mismatch, supply bounce, wire resistance, the hardened clock generator and its coupling in the loop, and, above all, whether the extracted capacitance causes the low runs (the runs without it lie at 56.9 to 63.8 dB, but each is a single chaotic run) and, if so, which capacitor (`pex-capsearch`; the with-capacitor bin-9 runs alone span 41.6 to 63.0 dB). The silicon may behave differently from every number above.
