# Implicit Volatility with Brent (Educational Wiki)

This wiki accompanies the code in this repository and is written to be used as an educational exercise.

## Pages

- [Exercise Brief](./Exercise-Brief.md)
- [How to Run (CLI and as a Module)](./How-to-Run.md)
- [Background: Black-Scholes](./Background-Black-Scholes.md)
- [Background: Implied Volatility](./Background-Implied-Volatility.md)
- [Background: Root Finding and Brent](./Background-Brent-Method.md)
- [Historical Notes: How practitioners have solved IV over the years](./Historical-Approaches.md)
- [Troubleshooting and Common Pitfalls](./Troubleshooting.md)

## Repository entry points

- `implied_volatility.py`
  - Black-Scholes price and Vega
  - No-arbitrage bounds
  - Brent root finder
  - Implied volatility solver (Brent on the pricing error)

- `brent_plots.py`
  - Generates plots that visualize Brent's iterations and bracketing behavior.

## What you should learn

- How a *pricing model* becomes an *inverse problem* (solve for sigma)
- Why **bracketing** matters for robustness
- How Brent safely mixes:
  - **bisection** (guaranteed convergence when bracketed)
  - **secant / inverse quadratic interpolation** (faster convergence)

## Minimal command

```bash
python3 implied_volatility.py call 100 110 0.5 0.02 0.00 3.7416717106945043
```
