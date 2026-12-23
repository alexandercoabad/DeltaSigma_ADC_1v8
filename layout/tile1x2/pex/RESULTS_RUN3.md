# Extracted 1x2 tile: hardened clock, corners, capacitor-group search, INL re-measure (23 Dec 2026)

Raw files: `results_hardclk/`, `results_corners/`, `results_capsearch/`, `results_slow/`, `results_tests/` (single runs, N = 4096 unless stated, capacitance only, 10 GOhm leak). Statistics below are computed from those files.

## Hardened clock generator in the loop (`pex-hardclk`; gate-level netlist of the macro, 94 cells, no wire parasitics)
| case | SNDR (dB) |
|---|---|
| tt bin 5 / 6 / 7 / 8 / 9 | 57.32 / 51.78 / 55.96 / 54.70 / 60.33 |
| tt bin 10 / 11 / 12 / 13 | **43.23** / 57.87 / 63.47 / 68.35 |
| ss (125 C, 1.62 V) bin 9 | 62.39 |
| 110 C bin 9 | 56.01 |
| -40 C bin 9 | 58.63 |
| no extracted caps, bin 9 / 11 | 58.05 / 63.82 |

Bins 6, 8, 10, 12, 13 were added on 23 Dec. Nine TT tones: 43.23 to 68.35 dB, median 57.3, mean 57.0, SD 7.1 (schematic clock generator, same bins: 40.8 to 65.1, mean 51.2, SD 8.2). All twelve runs with the capacitors (nine tones plus ss, 110 C, -40 C at bin 9): mean 57.5, SD 6.3 (ideal first-order loop: SD 2.2 to 3.4). So the earlier statement that the spread disappears with the hardened clock does not hold: the mean is higher (57.0 against 51.2), but bin 10 is now low (43.2, against 59.0 with the stand-in) and bin 13 high (68.4). Which tones are low depends on the clock model; why is not shown.

The first attempt at amplitude cases (`tt_9_h_a0.1995` and three more) ran at the nominal 0.2 V because of a bug in `run_pex.sh` (the `a*)` and `v*)` branches had been commented out; fixed 23 Dec) and gave exactly the nominal results, which confirms the runs are deterministic. **Rerun with the fixed script (23 Dec, hardened clock, tt):**

| bin | amplitude 0.1995 V (-0.25 %) | nominal 0.2 V | amplitude 0.2005 V (+0.25 %) |
|---|---|---|---|
| 9 | 43.29 dB (SFDR 51.33) | 60.33 | 61.63 (SFDR 64.32) |
| 11 | 57.00 dB (SFDR 59.79) | 57.87 | 58.61 (SFDR 61.95) |

With the hardened clock generator bin 9 is still sensitive (a 0.25 % amplitude change moves it by 17 dB) while bin 11 is not (under 1 dB). The `collect` job of `pex-hardclk` and `pex-corners` failed because it used numpy without installing it; fixed. The result artifacts were fine. With the schematic clock generator the same bin-9 conditions gave 41.6 (tt), 60.1 (ss), 45.2 (110 C), 45.7 (-40 C). ff, fs, sf were not run with the hardened clock. The netlist has no wire parasitics (dead time 3.17 ns at tt in the bench test, 4.67 ns in the macro's SDF).

## Extracted tile, schematic clock generator, other conditions (`pex-corners`, bins 5/7/9/11)
ss 48.7/49.1/(60.05)/61.8; fs 53.2/43.9/(60.09)/46.7; sf 45.6/48.6/(57.85)/60.7; 110 C 56.6/57.5/45.2/61.6; -40 C 48.4/47.2/45.7/59.6 (bin 9 of ss/fs/sf from `pex-1x2`). 20 runs: 43.9 to 61.8 dB, mean 52.9.

## Capacitor-group search (`pex-capsearch`, bin 9, tt, one run per group; the unchanged tile gives 41.6, five unchanged runs mean 48.4 SD 9.0)
18 groups removed: 36.9 to 65.6 dB, mean 55.9, SD 9.4. Highest: mid 65.6, pair g-out (the 194 fF, 1 cap) 64.0, net g 63.9, net b 63.3, comp18 63.0. Lowest: net q 36.9, pair t-b (the 96 fF across Cs, 1 cap) 39.3, net qb 41.5, ota_core 44.4, big10 51.4, net out 51.4. All 303 removed: 56.9 (nominal), 58.9 (amp 0.1995 V), 60.5 (0.2005 V). The group results lie inside the spread of the unchanged tile, so the search does not identify a capacitor.

## INL re-measure (`inlhold_7..9`, `inldith_7..9`)
Levels 7, 8, 9 with a 3072-clock hold (22 codes). Merged with `pex_merge.py` (inldith replaces inlhold replaces the short sweep): gain error -0.28 %, max |INL| 0.99 LSB at +0.049 V (SD 2.5 codes, SEM 0.53), the 0 V point is now -0.03 LSB (code 497.0, SD 0). The earlier 1.93 LSB at 0 V was a measurement artifact of the 4-code average. Others within -0.53 to +0.32 LSB.

## Slow schematic runs (`slow-tests`)
Only `std_tm40_5_2048` finished: 65.24 dB (N = 2048, -40 C, bin 5). std_ss/sf/fs_9, std_t110_9, std_*_5_2048 and all `hards_*` had no result in the 340 min budget.
