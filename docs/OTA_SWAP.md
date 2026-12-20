# Integrator opamp alternatives to the self-biased inverter (pre-layout, schematic level)

> Comparison basis: the full-size inverter OTA (OTA_SCALE=1). The tile of this repository uses the half-size inverter OTA; the Miller and folded-cascode alternatives are not laid out.

Three integrator OTAs can be selected in the pre-layout modulator netlist with the environment variable `OTA` (`dsm1/sim/dsm1.py`):
`inverter` (default, the existing self-biased inverter), `miller` (`common/ota_miller.py`) and `thesis` (`common/ota_thesis.py`).
Example: `OTA=miller python3 dsm1/sim/run_sndr.py tt 27 3.3 4096 out.json M=7`. Open-loop corners: `python3 analog/ota_ac.py miller|thesis`.

## Candidates

* **Two-stage Miller (`miller`).** Textbook topology (Allen, *CMOS Analog Circuit Design*, section 6.3; it is not the thesis opamp, which is the folded cascode below). nch pair M1/M2 with pch mirror load M3/M4, nch tail M5, pch common-source second stage M6, nch sink M7, Miller capacitor 1.5 pF with a 1 kOhm nulling resistor, resistor-less M12/M13 bias pair. Sky130 `g5v0d10v5` devices, all L = 1 um except the bias pair.
* **Folded cascode with second-stage booster (`thesis`).** The opamp of the 2011 thesis (Fig. 5.5, after R. Yap), re-sized for 3.3 V.

## Open loop (4 pF load, unity-feedback bench, input common mode VDD/2)

| corner | inverter | folded cascode | two-stage Miller |
|---|---|---|---|
| tt 27 C 3.3 V | 43 dB, about 95 MHz, 0.49 mA | 66.9 dB, 26.2 MHz, PM 48, 0.52 mA | 78.4 dB, 28.2 MHz, PM 69, 0.45 mA |
| ss 125 C 3.0 V | not run | 64.8, 11.7, PM 57, 0.27 mA | 76.7, 12.6, PM 70, 0.24 mA |
| ff -40 C 3.6 V | not run | 68.1, 50.2, PM 41, 0.98 mA | 79.2, 58.6, PM 76, 0.85 mA |
| sf 27 C | not run | 68.5, 23.3, PM 46, 0.43 mA | 79.3, 25.2, PM 66, 0.37 mA |
| fs 27 C | not run | 65.5, 27.2, PM 51, 0.62 mA | 77.5, 30.5, PM 73, 0.53 mA |

The inverter is measured only at tt (same bench, no phase margin taken). The supply current of the two candidates varies 3.5x over the corners because the resistor-less bias pair sets it.

## Closed loop (same bench as the other pre-layout runs: ideal clocks and comparator, 10 GOhm leak, 4096 samples, 1.75 kHz, -6 dBFS, one run each, tt)

| integrator OTA | SNDR | SFDR |
|---|---|---|
| inverter | 55.69 dB | 62.2 dB |
| folded cascode, first sizing (14 um pair, Cc 2.5 pF) | 54.80 dB | 57.9 dB |
| two-stage Miller (M = 7, tt) | 55.58 dB | ss 125 C 3.0 V: 43.16 dB (no same-bench inverter pair) |

Single runs spread by several dB (an ideal first-order loop spreads 53.1 to 61.3 dB, 5 to 95 %), so these runs do not separate the OTAs.

## Outcome (15 Dec 2026)

The Miller branch is dropped. At tt on the same bench it equals the inverter (55.58 against 55.69 dB, within run-to-run spread) and it was lower at ss. The open-loop gain is not what limits this first-order loop, quantization is (`dsm1/finite_gain_check.py`), so a higher-gain opamp does not raise SNDR here. The study continued with the inverter OTA sizing instead: `docs/OTA_SIZING.md`.

## Not done

Closed-loop runs for the final folded-cascode sizing and for the Miller opamp at tt and ss/125 C, noise, mismatch, input-referred offset (the Miller first stage has a systematic offset of about 2 mV from M3/M4 against M6), PSRR, settling in the loop, layout of any opamp, DRC/LVS, extraction, tile re-route and Tiny Tapeout precheck. The tile in the repository still uses the inverter. The nulling resistor is ideal in the simulations (a poly resistor in layout).
