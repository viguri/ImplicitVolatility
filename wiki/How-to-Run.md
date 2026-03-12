# How to Run (CLI and as a Module)

## 1) CLI usage

From the repository root:

```bash
python3 implied_volatility.py call 100 110 0.5 0.02 0.00 3.7416717106945043
```

Arguments (positional):

- `option_type`: `call` or `put`
- `S`: spot
- `K`: strike
- `T`: time to maturity (years)
- `r`: continuous risk-free rate
- `q`: continuous dividend yield
- `market_price`: observed option price

Optional flags:

- `--sigma-min` lower bound for the search (default: `1e-8`)
- `--sigma-max` upper bound for the search (default: `5.0`)
- `--tol` absolute tolerance (default: `1e-10`)
- `--max-iter` iteration cap (default: `200`)

Output:

- `sigma=<...>`
- `iterations=<...>`
- `vega=<...>`

## 2) Import as a module

```python
from implied_volatility import bs_price, implied_volatility_brent

S = 100.0
K = 110.0
T = 0.5
r = 0.02
q = 0.0
market_price = 3.7416717106945043

res = implied_volatility_brent('call', S, K, T, r, q, market_price)
print(res.sigma)
```

## 3) Generate educational Brent plots

```bash
python3 brent_plots.py
```

This produces (in the repo root):

- `brent_objective_and_points.png`
- `brent_bracket_width.png`
- `brent_bracket_endpoints.png`

## Interpreting the plots

- `objective_and_points`:
  - the curve is `f(sigma) = BS_price(sigma) - market_price`
  - points are where Brent evaluated `f(sigma)`

- `bracket_width`:
  - shows how the interval `[a, b]` shrinks (log-scale)

- `bracket_endpoints`:
  - shows how left/right bracket endpoints move over iterations
