# Aggregate evidence

These are de-identified aggregate excerpts from the completed study, not synthetic research results. No record-level workload, account identifier, individual prediction, model weights or raw dataset is redistributed.

| Public file | Archived source |
|---|---|
| monthly-coverage.csv / overall-coverage.csv | R5-B aggregate/ranking.csv |
| paired-comparisons.csv | R5-B aggregate/gate.json (selected fields) |
| prediction-errors.csv | R5-B aggregate/calibration_pooled.csv (selected fields) |
| measurement-sensitivity.csv | R5-B aggregate/measurement.csv |
| concentration-sensitivity.csv | R5-B aggregate/tail.csv |
| development-grid.csv | R3-D pooled.csv (24h lag, model/coverage columns) |

Source SHA-256 fingerprints (of complete archived source files, not the selected CSVs):

- ranking.csv: 22deebd3528c2ca9304c55cc0e187b00fc4657eab06d671b2c77118d409ea68f
- gate.json: 3716051b47f213604a1687515d4eb1345c432fb02321b55da51e7dffe28f4646
- calibration_pooled.csv: 0fc016c3b90b0ffaacfe69f57d63e7934afca163fd6d46c2a7ffcafcc5b3111e
- measurement.csv: f7935cc808c8008f2749749f882bb9cd8958f057e5e5623f5a725d070df7a3eb
- tail.csv: bded0bfaa9552a8c8d46f80a6e72b9e983e7523b9babcd858662b2ced4bff4ab
- R3-D pooled.csv: c1650ccb31d9c1287d1a49764a93f1ed0fcb15d85d75bc53e86bc43d50734f5e

Coverage fractions in monthly-coverage.csv and development-grid.csv use the 0–1 scale; overall-coverage.csv and paired differences use percent / percentage points. Node-hour quantities use the source study definition. Model names: anchor = main shrinkage score; nodes = requested-node ranking; p_nodes = historical nonzero-exit probability times requested nodes; raw = shrunk historical raw burden; incoming = one-hour candidate horizon; fast = 15-minute ticks, five reviews per tick.

The original dataset is available from its [publisher](https://doi.org/10.5281/zenodo.11467483). Obtain it under its own terms; it is not included here. The formal experiment is complete, not rerun by these public extracts.
