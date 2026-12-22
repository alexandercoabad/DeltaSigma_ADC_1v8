# Intended use and limits of the 1.8 V ADC tile

Status 22 Dec 2026. Nothing here is measured on silicon: every number is from simulation (schematic or extracted netlist, single runs). The figures below will change if the open runs (`docs/REMAINING_TESTS.md`) change them; update this file then.

## What it is
A first-order, single-bit switched-capacitor delta-sigma modulator (OSR 128, 1.024 MHz clock, 4 kHz band) followed by a 2nd-order CIC decimator, on one 1.8 V supply. Output: 10-bit words at 8 kS/s. The 10-bit word is a format, not a resolution claim.

## What to expect (simulation)
| Property | Value | Source |
|---|---|---|
| Ideal first-order limit at -6 dBFS | about 60 dB (about 9.7 ENOB) | the loop's own quantization limit; ideal-loop runs 58 to 62 dB (`aux_spread`) |
| SNDR, schematic, TT 27 C | about 60 dB at tones 5 to 11; some corners 42 to 54 dB (SS, SF, FS, -40 C) | `docs/ALL_TESTS_RESULTS.md` |
| SNDR, extracted tile, TT | 40.8 to 65.1 dB depending on the tone, mean 51.2 dB (about 8.2 ENOB) | `layout/tile1x2/pex/RESULTS.md` |
| DC accuracy, extracted | INL within -0.59 to +0.28 LSB (10 bit) at 16 of 17 levels; the 0 V point (1.93 LSB) is possibly ripple-limited (not confirmed) and is to be re-measured; gain error -0.3 %; input offset about -11 mV | `layout/tile1x2/pex/TESTS_RESULTS.md` |
| Supply current, schematic, OTA + bias + switches | 45 uA at TT 27 C (13 uA at -40 C, 101 uA at 110 C) | `all-tests`, `power_*` |
| Supply current with comparator and clock generator | about 49.5 uA (89 uW), TT 27 C | `all-tests`, `power_tt_real` |
| Input range | +-0.4 V around the common mode (about 0.68 to 0.70 V) | design |

## Good fits
Slowly varying signals where DC accuracy matters more than resolution, with gain and offset calibrated in software and a simple RC filter in front:
- temperature (thermistor, RTD, PTAT or bandgap sensor), battery or supply monitoring, potentiometer or position sensing;
- light, humidity, soil-moisture and similar slow sensors (averaging several outputs lowers the noise);
- teaching, and as a measurement chip: the silicon data this design does not have yet.

## Poor fits
- Audio or hi-fi: 4 kHz band and well under 60 dB.
- Vibration with content above a few kHz, ECG, EEG: 8 ENOB is marginal or too low, and there is no low-noise front end.
- Anything with a guaranteed accuracy or temperature range: the simulated SNDR depends on the tone and on temperature, and the supply current of the self-biased OTA changes by a factor of 8 from -40 C to 110 C.

## What a real system needs around it
- **Anti-alias filter** at the input: the CIC2 gives only about 26 dB at its first alias lobe.
- **Input conditioning** to the +-0.4 V range around the common mode, and a buffer if the source is high impedance.
- **Calibration** of gain and offset (about -0.3 % and -11 mV in simulation).
- **Averaging or a longer decimation** in software if more than about 8 ENOB is needed; the loop's own limit at -6 dBFS is about 9.7 ENOB.

## Not yet known
Whole-loop thermal noise, device mismatch, supply bounce, wire resistance, the hardened clock generator and its coupling in the loop, and, above all, whether the extracted capacitance makes the low tones low and, if so, which capacitor (`pex-capsearch`; the with-capacitor bin-9 runs alone span 41.6 to 63.0 dB). The silicon may behave differently from every number above.
