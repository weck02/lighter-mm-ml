# lighter_mm_ml

ML analysis and tuning toolkit for the LIGHTER_Market_Making bots (Python and Rust). Runs offline on logged data; it never touches the bot hot path.

## Modules
- data.py: load trades_*.csv and market_state_*.csv, join with merge_asof
- features.py: 5/30/60 s markout, toxic-fill label
- regimes.py: Gaussian mixture regimes, Isolation Forest anomalies
- toxicity.py: adverse-selection classifier, walk-forward validation, rule tree, spread/size multipliers
- tuning.py: Gaussian-process surrogate over grid results, Expected Improvement suggestions
- report.py: Markdown + PNG report
- rust/market_state.rs: 1 Hz cold-path state logger sketch (untested)

## Usage
```bash
pip install -r requirements.txt
python gen_synthetic.py
python run_analysis.py --trades data/trades_BTC.csv --market data/market_state_BTC.csv --out reports
python run_tuning.py --grid data/grid_results.csv --out reports
pytest -q
```

## Notes
- market_state_*.csv must be logged by the bot; without it markouts cannot be computed.
- simulated=true fills are optimistic (no queue model); prefer live fills.
- Model outputs are suggestions: keep bounded multipliers (spread 1.0-1.5, size 0.55-1.0) and validate with dry-run / small-size A/B tests.
