# Remaining tests and how to run them on GitHub Actions

All workflows are manual (Actions > name > Run workflow). They need `layout/` next to the rest of the repo (the repo was split: put `layout/` back, or adjust the paths). Status 23 Dec: `pex-hardclk` (tt bins 5 to 13, ss/t110/tm40 at bin 9, without capacitors, amplitude +-0.25 % at bins 9 and 11, and amplitude/Vref +-0.25 % and amplitude +-0.5 % at bins 6 and 10), `pex-corners`, `pex-capsearch` stage 1 and `slow-tests` (14 of 15 cases hit the time limit) have run; their results are in `layout/tile1x2/pex/results_*` and summarised in `layout/tile1x2/pex/RESULTS_RUN3.md`. Still without a result: `ff_9_h` (345 minute limit), hardened clock at fs and sf, `std_ss/sf/fs`, the `hards_*` schematic cases. The table below is the original plan.

| Open item | Workflow (file) | Default cases | Time per job |
|---|---|---|---|
| `std_ss_9`, `std_sf_9`, `std_fs_9` had no result (empty logs) | `slow-tests` (`tools/slow_1v8.sh`) | the three at 4096 points, the three again at 2048 points (bin 5), `std_tm40_5_2048`, `std_t110_9` | up to 340 min (default solver 200 min, then Gear); the 2048-point cases about half |
| Hardened clock generator in the loop (schematic loop) | `slow-tests`, cases `hards_<corner>_<bin>[_<N>]` | tt 9 and 7, ss, ff, sf, fs at 9, tm40 at 5 (2048) | as above |
| Hardened clock generator in the loop (extracted tile) | `pex-hardclk` (`run_pex.sh <corner>_<bin>_h`) | tt 5/7/9/11, tt 9 and 11 without the capacitors, ss 9, ff 9, tm40 9, t110 9 | about 2 h |
| Extracted tile at other corners | `pex-corners` (`run_pex.sh`) | tm40 and t110 at 5/7/9/11; ss, ff, sf, fs at 5/7/11 | about 2 h |
| Same for the power / two-tone / INL tests | `pex-tests`, case `<case>@<corner>` | e.g. `["power@tm40","power@t110","power@ss","power@ff","twotone@ss","inl_3@ff"]` | power 6 min, others 1 to 2 h |
| Which capacitors cause the loss | `pex-capsearch` (`layout/tile1x2/pex/capsearch.py`, `capsearch_run.sh`) | stage 1: remove one group at a time at bin 9 (18 groups) plus two no-capacitor baselines | about 2 h |

## What the hardened clock generator is
`layout/tile1x2/pex/hardened_clk.py` builds the fan-in cone of the seven clock outputs from `layout/dec_clk/tt_um_cic2_decimator.nl.v`: 94 sky130_fd_sc_hd cells, i.e. the 86 cells of `clkgen_sc` plus the input delay buffer and 7 output buffers added by the hardening flow. Gate-level cell models, **no wire capacitance or resistance of the macro and no macro supply network** (the SDF-based edge timing in `layout/dec_clk/sdf_timing` includes the wiring and gives larger dead times, 4.67 ns at tt against 3.17 ns here). `CLK=hard` selects it in `run_sndr_pex.py`; `run_sndr_hard.py` does the same for the schematic loop. Local check (tt, 27 C, 1.8 V): `python3 layout/tile1x2/pex/hardened_clk.py timing tt 27 1.8`.

## Cap search: how to read it
1. Stage 1 removes one group at a time (bin 9, 0.2 V). References: all 303 capacitors 41.64 dB, none 56.87 dB.
2. One extracted run is one draw from a wide distribution (bin 9: 41.6 to 63.0 dB for a 0.25 % stimulus change). A group is only a suspect if its removal lifts the result clearly above that spread; the two `rm|all` baselines at 0.1995 V and 0.2005 V show the no-capacitor netlist's own spread.
3. Stage 2: set `groups` to the halves of the best group (`python3 layout/tile1x2/pex/capsearch.py tree net_out` lists them, suffix `.h1` / `.h2`), `bins` `[9,11]`, `amps` `[0.1995,0.2,0.2005]`. Repeat on the half that carries the effect. `mode` `only` keeps just the group and removes all others.
4. Groups: `python3 layout/tile1x2/pex/capsearch.py list` (net_*, pair_*, blk_*, clock, supply, sig, big10/mid/small, rank_<i>of_<K>, top_<k>).
