# Exercise Brief

## Goal

Build an educational, dependency-free implementation that computes **implied volatility** for European options by solving an inverse problem:

> Find `sigma` such that `BS_price(sigma) = market_price`.

In this repository the inverse problem is solved using the **Brent** root-finding method.

## What is provided

- A Black-Scholes pricer for European calls/puts
- A no-arbitrage bound check for market prices
- A general Brent root solver (`brent_root`)
- An implied volatility solver (`implied_volatility_brent`) that applies Brent to the pricing error
- A plotting script that visualizes how Brent iterates

## What you should implement / explore (learning tasks)

- **Understand the objective function**
  - Define `f(sigma) = BS_price(sigma) - market_price`.
  - Show that for typical inputs, `f(sigma)` is monotone increasing in `sigma`.

- **Study bracketing**
  - Why you need two points `[a, b]` with `f(a)` and `f(b)` of opposite signs.
  - How to expand the upper bound if the bracket does not contain the root.

- **Compare methods**
  - Bisection: robust but slower.
  - Newton: fast but can fail if Vega is tiny or the guess is poor.
  - Brent: robust + often fast without requiring derivatives.

## Suggested experiments

- Change `K` (ITM/ATM/OTM) and observe how:
  - Vega changes
  - Number of Brent iterations changes
  - Implied vol becomes harder near deep ITM/OTM or near expiry

- Try unrealistic market prices (outside no-arbitrage bounds) and confirm the solver rejects them.

## Deliverables

- A working CLI that computes implied volatility
- Plots illustrating Brent iterations (optional but recommended)
- Short write-up explaining your choices and numerical caveats
