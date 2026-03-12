# Background: Black-Scholes

## Model assumptions (high-level)

Black-Scholes is a model for European options where the underlying price is assumed to follow a geometric Brownian motion (lognormal dynamics) with constant volatility.

Common assumptions:

- No arbitrage
- Continuous trading
- Constant `r`, `q`, and `sigma`
- Frictionless markets (no transaction costs)
- European exercise (only at maturity)

## Pricing formula

We use continuous discounting with rates `r` and `q`.

Define:

- `d1 = (ln(S/K) + (r - q + 0.5 sigma^2) T) / (sigma sqrt(T))`
- `d2 = d1 - sigma sqrt(T)`

Call:

- `C = S e^{-qT} Phi(d1) - K e^{-rT} Phi(d2)`

Put:

- `P = K e^{-rT} Phi(-d2) - S e^{-qT} Phi(-d1)`

Where `Phi(.)` is the standard Normal CDF.

## Why `q` matters

`q` represents a continuous dividend yield (or convenience yield). It effectively reduces the forward price.

## Vega

Vega measures sensitivity of option price to volatility.

In Black-Scholes:

- `Vega = S e^{-qT} sqrt(T) phi(d1)`

where `phi(.)` is the standard Normal PDF.

Vega is largest near ATM and for longer maturities.

## In this repository

The code lives in:

- `bs_price(...)`
- `bs_vega(...)`

and uses `math.erf` for the Normal CDF.
