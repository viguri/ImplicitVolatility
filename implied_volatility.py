"""implied_volatility.py

Educational, dependency-free implementation of:

- Black-Scholes pricing for European calls/puts (with continuous rates r and q)
- Implied volatility solved via the Brent root-finding method

Why Brent?
    Newton's method can be fast but needs derivatives (Vega) and may diverge.
    Bisection is robust but can be slow.
    Brent combines the robustness of bracketing (bisection) with faster
    interpolation steps (secant / inverse quadratic interpolation).

Units and conventions:
    - T is time to maturity expressed in YEARS (e.g. 30 days ~ 30/365)
    - r and q are continuously-compounded annualized rates
    - sigma is annualized volatility
"""

import argparse
import math
from dataclasses import dataclass
import sys
from typing import Callable, Optional


_SQRT_2PI = math.sqrt(2.0 * math.pi)


def norm_pdf(x: float) -> float:
    """Standard Normal probability density function phi(x)."""
    return math.exp(-0.5 * x * x) / _SQRT_2PI


def norm_cdf(x: float) -> float:
    """Standard Normal cumulative distribution function Phi(x)."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _validate_market_inputs(S: float, K: float, T: float, r: float, q: float) -> None:
    """Validate basic numeric constraints used throughout the module."""
    if not (S > 0.0):
        raise ValueError('S must be > 0')
    if not (K > 0.0):
        raise ValueError('K must be > 0')
    if not (T > 0.0):
        raise ValueError('T must be > 0 (years)')
    if not math.isfinite(r):
        raise ValueError('r must be finite')
    if not math.isfinite(q):
        raise ValueError('q must be finite')


def bs_price(option_type: str, S: float, K: float, T: float, r: float, q: float, sigma: float) -> float:
    """Black-Scholes price for a European option.

    Args:
        option_type:
            'call' or 'put'.
        S:
            Spot price.
        K:
            Strike.
        T:
            Time to maturity in years.
        r:
            Continuously-compounded risk-free rate.
        q:
            Continuously-compounded dividend yield.
        sigma:
            Volatility.

    Returns:
        Theoretical Black-Scholes price.
    """
    _validate_market_inputs(S, K, T, r, q)
    if option_type not in ('call', 'put'):
        raise ValueError("option_type must be 'call' or 'put'")
    if not (sigma > 0.0):
        raise ValueError('sigma must be > 0')

    sqrtT = math.sqrt(T)

    # Black-Scholes d1 and d2.
    # These are the standardized (z-score) values under the lognormal model.
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / (sigma * sqrtT)
    d2 = d1 - sigma * sqrtT

    # Discount factors under continuous compounding.
    df_r = math.exp(-r * T)
    df_q = math.exp(-q * T)

    if option_type == 'call':
        return S * df_q * norm_cdf(d1) - K * df_r * norm_cdf(d2)

    return K * df_r * norm_cdf(-d2) - S * df_q * norm_cdf(-d1)


def bs_vega(S: float, K: float, T: float, r: float, q: float, sigma: float) -> float:
    """Black-Scholes Vega (derivative of price w.r.t. volatility).

    Vega is useful for Newton iterations, but in this repo we compute implied
    volatility via Brent; Vega is still returned by the CLI as a sensitivity.
    """
    _validate_market_inputs(S, K, T, r, q)
    if not (sigma > 0.0):
        raise ValueError('sigma must be > 0')

    sqrtT = math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / (sigma * sqrtT)
    df_q = math.exp(-q * T)

    return S * df_q * sqrtT * norm_pdf(d1)


def no_arbitrage_bounds(option_type: str, S: float, K: float, T: float, r: float, q: float) -> tuple[float, float]:
    """Compute simple no-arbitrage bounds for a European option.

    These bounds are *necessary* conditions for a valid market price.

    - Call:
        lower = max(0, S e^{-qT} - K e^{-rT})
        upper = S e^{-qT}
    - Put:
        lower = max(0, K e^{-rT} - S e^{-qT})
        upper = K e^{-rT}
    """
    _validate_market_inputs(S, K, T, r, q)
    if option_type not in ('call', 'put'):
        raise ValueError("option_type must be 'call' or 'put'")

    df_r = math.exp(-r * T)
    df_q = math.exp(-q * T)

    if option_type == 'call':
        lower = max(0.0, S * df_q - K * df_r)
        upper = S * df_q
        return lower, upper

    lower = max(0.0, K * df_r - S * df_q)
    upper = K * df_r
    return lower, upper


@dataclass(frozen=True)
class BrentResult:
    """Return type for the Brent root solver."""

    root: float
    iterations: int


def brent_root(
    f: Callable[[float], float],
    a: float,
    b: float,
    tol: float = 1e-10,
    max_iter: int = 200,
    trace: Optional[list[dict]] = None,
) -> BrentResult:
    """Find a root of f(x)=0 on the bracket [a, b] using Brent's method.

    Preconditions:
        f(a) and f(b) must have opposite signs (the root is bracketed).

    Notes:
        This implementation follows the common Brent-Dekker style:
        - Keep a bracket [a, b]
        - Try an interpolation step (secant / inverse quadratic interpolation)
        - Fall back to bisection if the interpolation step looks unsafe

    Args:
        f: Scalar function.
        a: Lower bracket endpoint.
        b: Upper bracket endpoint.
        tol: Absolute tolerance for convergence.
        max_iter: Maximum iterations.
        trace:
            Optional list that will be appended with per-iteration diagnostics.
            Intended for educational plotting and debugging. When provided,
            each iteration appends a dict with keys like:
            'iter', 'a', 'b', 'c', 's', 'fa', 'fb', 'fc', 'fs', 'method'.

    Returns:
        BrentResult(root=<approximate root>, iterations=<iterations used>).
    """
    if not (b > a):
        raise ValueError('b must be > a')
    if not (tol > 0.0):
        raise ValueError('tol must be > 0')
    if max_iter <= 0:
        raise ValueError('max_iter must be > 0')

    fa = f(a)
    fb = f(b)

    if not (math.isfinite(fa) and math.isfinite(fb)):
        raise ValueError('f(a) and f(b) must be finite')
    if fa == 0.0:
        return BrentResult(root=a, iterations=0)
    if fb == 0.0:
        return BrentResult(root=b, iterations=0)
    if fa * fb > 0.0:
        raise ValueError('Root not bracketed: f(a) and f(b) must have opposite signs')

    if abs(fa) < abs(fb):
        # Make sure |f(a)| >= |f(b)| to improve numerical behavior.
        a, b = b, a
        fa, fb = fb, fa

    c = a
    fc = fa
    d = b - a
    s = b
    fs = fb
    mflag = True

    for it in range(1, max_iter + 1):
        # Choose the next trial point s.
        # If we have three distinct points with distinct function values,
        # try inverse quadratic interpolation; otherwise, fall back to secant.
        method = 'iqi'
        if fb != fc and fa != fc:
            s = (
                (a * fb * fc) / ((fa - fb) * (fa - fc))
                + (b * fa * fc) / ((fb - fa) * (fb - fc))
                + (c * fa * fb) / ((fc - fa) * (fc - fb))
            )
        else:
            method = 'secant'
            s = b - (fb * (b - a)) / (fb - fa)

        # Safety checks: if the interpolation step is not acceptable, use
        # bisection instead. This preserves convergence even for difficult
        # functions.
        cond1 = not ((3.0 * a + b) / 4.0 < s < b) if a < b else not (b < s < (3.0 * a + b) / 4.0)
        cond2 = mflag and abs(s - b) >= abs(b - c) / 2.0
        cond3 = (not mflag) and abs(s - b) >= abs(c - d) / 2.0
        cond4 = mflag and abs(b - c) < tol
        cond5 = (not mflag) and abs(c - d) < tol

        if cond1 or cond2 or cond3 or cond4 or cond5:
            s = (a + b) / 2.0
            mflag = True
            method = 'bisection'
        else:
            mflag = False

        fs = f(s)
        if not math.isfinite(fs):
            raise ValueError('f(x) became non-finite during iteration')

        if trace is not None:
            trace.append(
                {
                    'iter': it,
                    'a': a,
                    'b': b,
                    'c': c,
                    's': s,
                    'fa': fa,
                    'fb': fb,
                    'fc': fc,
                    'fs': fs,
                    'method': method,
                    'bracket_width': abs(b - a),
                }
            )

        d = c
        c = b
        fc = fb

        if fa * fs < 0.0:
            # Root is in [a, s].
            b = s
            fb = fs
        else:
            # Root is in [s, b].
            a = s
            fa = fs

        if abs(fa) < abs(fb):
            # Keep |f(a)| >= |f(b)|.
            a, b = b, a
            fa, fb = fb, fa

        if abs(b - a) <= tol or fb == 0.0:
            return BrentResult(root=b, iterations=it)

    raise RuntimeError('Brent: max_iter reached without convergence')


@dataclass(frozen=True)
class ImpliedVolResult:
    """Return type for implied volatility computation."""

    sigma: float
    iterations: int


def implied_volatility_brent(
    option_type: str,
    S: float,
    K: float,
    T: float,
    r: float,
    q: float,
    market_price: float,
    sigma_min: float = 1e-8,
    sigma_max: float = 5.0,
    tol: float = 1e-10,
    max_iter: int = 200,
) -> ImpliedVolResult:
    """Solve implied volatility by matching Black-Scholes price to a market price.

    We solve for sigma in:
        bs_price(sigma) - market_price = 0

    The solver:
        1) Validates no-arbitrage bounds
        2) Attempts to bracket the root between sigma_min and sigma_max
        3) Uses Brent on the bracketed objective
    """
    _validate_market_inputs(S, K, T, r, q)
    if option_type not in ('call', 'put'):
        raise ValueError("option_type must be 'call' or 'put'")
    if market_price < 0.0:
        raise ValueError('market_price must be >= 0')
    if not (sigma_min > 0.0):
        raise ValueError('sigma_min must be > 0')
    if not (sigma_max > sigma_min):
        raise ValueError('sigma_max must be > sigma_min')

    lower, upper = no_arbitrage_bounds(option_type, S, K, T, r, q)
    eps = 1e-12
    if market_price < lower - eps or market_price > upper + eps:
        raise ValueError('market_price violates no-arbitrage bounds')

    def objective(sig: float) -> float:
        # Objective function for root finding.
        # When objective(sig) == 0, sig is the implied volatility.
        return bs_price(option_type, S, K, T, r, q, sig) - market_price

    a = sigma_min
    b = sigma_max
    fa = objective(a)
    fb = objective(b)

    if fa == 0.0:
        return ImpliedVolResult(sigma=a, iterations=0)
    if fb == 0.0:
        return ImpliedVolResult(sigma=b, iterations=0)

    if fa * fb > 0.0:
        # If the user-provided bounds do not bracket the root,
        # expand sigma_max progressively until we do.
        bb = b
        bracketed = False
        for _ in range(30):
            bb *= 1.6
            fbb = objective(bb)
            if math.isfinite(fbb) and fa * fbb <= 0.0:
                b = bb
                bracketed = True
                break
        if not bracketed:
            raise ValueError('Failed to bracket implied volatility within sigma bounds')

    result = brent_root(objective, a, b, tol=tol, max_iter=max_iter)
    return ImpliedVolResult(sigma=result.root, iterations=result.iterations)


def _build_arg_parser() -> argparse.ArgumentParser:
    """CLI parser for the educational script."""
    p = argparse.ArgumentParser(description='Implied volatility via Black-Scholes + Brent')
    p.add_argument('option_type', choices=['call', 'put'])
    p.add_argument('S', type=float)
    p.add_argument('K', type=float)
    p.add_argument('T', type=float, help='Time to maturity in years')
    p.add_argument('r', type=float, help='Continuously-compounded risk-free rate')
    p.add_argument('q', type=float, help='Continuously-compounded dividend yield')
    p.add_argument('market_price', type=float)
    p.add_argument('--sigma-min', type=float, default=1e-8)
    p.add_argument('--sigma-max', type=float, default=5.0)
    p.add_argument('--tol', type=float, default=1e-10)
    p.add_argument('--max-iter', type=int, default=200)
    return p


def main() -> None:
    """CLI entrypoint.

    Prints:
        - implied volatility (sigma)
        - number of Brent iterations
        - Vega at the implied volatility
    """
    parser = _build_arg_parser()
    args = parser.parse_args()

    iv = implied_volatility_brent(
        option_type=args.option_type,
        S=args.S,
        K=args.K,
        T=args.T,
        r=args.r,
        q=args.q,
        market_price=args.market_price,
        sigma_min=args.sigma_min,
        sigma_max=args.sigma_max,
        tol=args.tol,
        max_iter=args.max_iter,
    )

    vega = bs_vega(args.S, args.K, args.T, args.r, args.q, iv.sigma)
    print(f'sigma={iv.sigma:.12f} iterations={iv.iterations} vega={vega:.12f}')


if __name__ == '__main__':
    main()
