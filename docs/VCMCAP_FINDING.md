# Decoupling capacitor on vcm in the extracted 1.8 V tile (Actions `pex-vcmcap`, 25 Dec)

The capacitor is added in the netlist only (case suffix `cNNp`, from vcm to ground); it is not in the layout. Extracted tile (capacitance-only extraction), schematic clock generator, N = 4096, tones at bins 7, 9, 11 at each of four corners, single runs. Baselines are `results_corners/` and RESULTS.md.

| SNDR (dB), bins 7 / 9 / 11 | no capacitor | 10 pF | 20 pF | 50 pF |
|---|---|---|---|---|
| tt | 55.5 / 41.6 / 40.8 | 46.3 / 40.8 / 47.7 | 50.7 / 63.6 / 61.7 | 61.4 / 64.1 / 58.1 |
| tm40 (-40 C) | 47.2 / 45.7 / 59.6 | 46.5 / 61.4 / 60.8 | 52.0 / 59.5 / 62.2 | 50.7 / 40.8 / 66.4 |
| t110 | 57.5 / 45.2 / 61.6 | 62.4 / 58.6 / 65.2 | 60.9 / 58.7 / 60.4 | 59.7 / 60.1 / 64.7 |
| ss | 49.1 / 60.1 / 61.8 | 59.1 / 62.4 / 64.0 | 57.7 / 59.6 / 60.4 | 56.0 / 63.3 / 62.8 |
| **mean of 12** | **52.1** | **56.3** | **59.0** | **59.0** |
| lowest of 12 | 40.8 | 40.8 | **50.7** | 40.8 |
| mean by corner tt / tm40 / t110 / ss | 46.0 / 50.8 / 54.8 / 57.0 | 44.9 / 56.2 / 62.1 / 61.8 | 58.6 / 57.9 / 60.0 / 59.2 | 61.2 / 52.6 / 61.5 / 60.7 |

* 20 pF gives the mean of 50 pF (59.0 dB, +6.9 dB over no capacitor), narrows the corner means to 57.9 to 60.0 dB and has no case below 50 dB; 10 pF is only partly effective and does nothing at tt.
* 59 dB is the schematic mean (60.0 dB over nine tones, bins 5 to 13), so 20 pF brings the extracted tile back to its schematic level in this test.
* Paired against no capacitor, 20 pF improves 8 of 12 cases (median +4.1 dB); the four that fall (-4.8, -1.4, -1.2, -0.4 dB) were already at 55 to 62 dB. These are single runs of a loop that varies by 10 to 20 dB from tone to tone, so the corner means, not single tones, carry the result.
* Size: MOS capacitor at about 8 fF/um2: 20 pF is about 2500 um2 (about 7 % of the 161 x 225.76 um tile), 50 pF about 6000 um2 (about 16 %). No layout change has been made and the paper is unchanged.
