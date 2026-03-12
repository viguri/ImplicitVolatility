# Troubleshooting and Common Pitfalls

## 1) "market_price violates no-arbitrage bounds"

Cause:

- The input market price is outside the theoretical bounds for a European option.

Fix:

- Check `S`, `K`, `T`, `r`, `q` inputs
- Ensure you are using the correct option type (call/put)
- Check the market price source (bid/ask, mid, currency, contract multiplier)

## 2) "Failed to bracket implied volatility within sigma bounds"

Cause:

- Your `[sigma_min, sigma_max]` did not contain the solution.
- This can happen if `sigma_max` is too small.

Fix:

- Increase `--sigma-max`
- Or rely on the built-in expansion (it expands sigma_max progressively)

## 3) Very small Vega

Symptoms:

- Solver converges slowly
- Result becomes unstable under small market-price changes

Typical scenarios:

- very short maturities
- deep ITM or deep OTM options

Fix:

- Make sure you understand that IV is ill-conditioned there
- Use robust methods (Brent) and consider tighter data filters

## 4) Units mismatch

Common mistakes:

- Using `T` in days instead of years
- Using rates in percent (e.g. `2` instead of `0.02`)

Fix:

- Convert: `T = days / 365`
- Convert: `r = r_percent / 100`

## 5) European vs American

This repository uses Black-Scholes, which is European.

If you feed American option prices (especially puts), the implied vol may be biased.

## 6) Why do I see ~35 iterations?

Brent uses a combination of interpolation and bisection. The iteration count depends on:

- tolerance `tol`
- how quickly the bracket shrinks
- how often it falls back to bisection

For educational clarity, the code uses a strict tolerance by default (`1e-10`).
