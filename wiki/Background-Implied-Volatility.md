# Background: Implied Volatility

## What is implied volatility?

Implied volatility (IV) is the value of `sigma` that makes a model price match an observed market price:

- `BS_price(sigma) = market_price`

It is **not** directly observed; it is computed by solving an inverse problem.

## The inverse problem

Define an objective function:

- `f(sigma) = BS_price(sigma) - market_price`

We want a root:

- `f(sigma*) = 0`

For standard European options under Black-Scholes, `BS_price(sigma)` is typically monotone increasing in `sigma` (holding other parameters fixed), which makes the root well-defined when the market price is valid.

## No-arbitrage bounds

Before solving, you should verify the market price is reasonable.

Call bounds:

- `lower = max(0, S e^{-qT} - K e^{-rT})`
- `upper = S e^{-qT}`

Put bounds:

- `lower = max(0, K e^{-rT} - S e^{-qT})`
- `upper = K e^{-rT}`

If the market price is outside these bounds, the implied volatility is not defined under the model (or the input data is inconsistent).

## Numerical considerations

- **Near expiry (T ~ 0)**
  - Vega can be very small
  - prices become less sensitive to sigma
  - IV becomes numerically ill-conditioned

- **Deep ITM/OTM**
  - same issue: Vega may be tiny

These cases are where robust bracketing methods (like Brent) shine.

## In this repository

- Bounds: `no_arbitrage_bounds(...)`
- Solver: `implied_volatility_brent(...)`
