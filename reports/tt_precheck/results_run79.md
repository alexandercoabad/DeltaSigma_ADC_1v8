# Tiny Tapeout precheck, half-size OTA tile (repository DeltaSigma_ADC)

GitHub Actions `gds` run #79, commit 9b57cd7, 20 Dec 2026, trigger: push "Add files via upload". All tests passed: 19 tests passed. Total duration 3 min 6 s (gds 48 s, precheck 2 min 12 s, viewer 24 s). Artifacts: 4.
Transcribed by hand from the run's job summary page (https://github.com/alexandercoabad/DeltaSigma_ADC/actions/runs/50539859602).

Same checks as `results_run102.md` (full-size repository): Magic DRC, Magic LEF read, KLayout FEOL, BEOL, offgrid, pin label overlapping drawing, zero area, KLayout Checks, Pin, Boundary, Power pin, Layer, Cell name, urpm/nwell, hvtp/nwell, lvtn/nwell, Special CL, Analog pin, Verilog syntax: all passed.

Same commit, GitHub Actions `ci` run #74 (https://github.com/alexandercoabad/DeltaSigma_ADC/actions/runs/50539859550): reproduce 51 s, layout-signoff 8 min 6 s, tile 7 min 55 s, container 2 min 48 s; all four jobs green, total 8 min 10 s.
