# Background: Root Finding and Brent's Method

## Root finding in one sentence

Root finding solves:

- Find `x` such that `f(x) = 0`.

For implied volatility:

- `x = sigma`
- `f(sigma) = BS_price(sigma) - market_price`

## Bracketing (the key idea)

If you find `a < b` such that:

- `f(a)` and `f(b)` have opposite signs

then, assuming continuity, there is at least one root in `[a, b]`.

This sign change is what makes bisection (and Brent) robust.

## Bisection

Algorithm:

1. Let `m = (a + b) / 2`.
2. Decide whether the sign change is in `[a, m]` or `[m, b]`.
3. Replace the interval with the half that still brackets the root.

Pros:

- Guaranteed convergence (if the root is bracketed)

Cons:

- Linear convergence (can be slow)

## Secant method

Uses a line through `(a, f(a))` and `(b, f(b))` to propose a new point.

Pros:

- Faster than bisection

Cons:

- Not guaranteed to converge (can step outside the bracket)

## Inverse Quadratic Interpolation (IQI)

If you have three points, you can fit an inverse quadratic model and propose a new `s`.

Pros:

- Often even faster

Cons:

- Can be unstable if used without safeguards

## Brent's method

Brent is essentially:

- Try IQI (or secant)
- If the proposed step is suspicious, fall back to bisection
- Always maintain a valid bracket

So you get:

- robustness of bisection
- speed close to interpolation-based methods

This is why Brent has become a default choice in many numerical libraries.

## In this repository

- Implementation: `brent_root(...)`
- Optional `trace` list:
  - if you pass `trace=[]`, each iteration logs points and method used
  - `brent_plots.py` uses this to generate plots
