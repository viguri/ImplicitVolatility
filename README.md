# Implicit Volatility (Educational)

This repository contains a small, dependency-free implementation of:

- Black–Scholes option pricing (European calls/puts)
- Implied volatility solved via the Brent root-finding method

The goal is **educational clarity**: the code is heavily documented and aims to be easy to read and modify.

## Model

We assume the standard Black–Scholes framework with continuous rates:

- `S`: spot price
- `K`: strike
- `T`: time to maturity (in **years**)
- `r`: continuously-compounded risk-free rate
- `q`: continuously-compounded dividend yield
- `sigma`: volatility

## Quick start

Run the CLI:

```bash
python3 implied_volatility.py call 100 110 0.5 0.02 0.00 3.7416717106945043
```

Arguments:

- `option_type`: `call` or `put`
- `S K T r q market_price`

Optional flags:

- `--sigma-min` (default: `1e-8`)
- `--sigma-max` (default: `5.0`)
- `--tol` (default: `1e-10`)
- `--max-iter` (default: `200`)

## Using as a module

```python
from implied_volatility import bs_price, implied_volatility_brent

S = 100.0
K = 110.0
T = 0.5
r = 0.02
q = 0.0

market_price = 3.7416717106945043

result = implied_volatility_brent('call', S, K, T, r, q, market_price)
print(result.sigma)
```

## Notes

- This implementation is for **European** options.
- The implied-volatility solver checks basic **no-arbitrage bounds** before attempting to solve.
- The Brent method is used because it is robust: it combines bisection (guaranteed convergence when bracketed) with faster interpolation steps.
