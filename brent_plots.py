"""brent_plots.py

Educational plotting utilities for Brent's method.

This script generates visuals that explain:

- How the objective function looks (here: implied-volatility objective)
- Which points Brent evaluates at each iteration
- How the bracketing interval shrinks over time

Outputs are written as PNG files into the current working directory.

Requirements:
    - matplotlib

Example:
    python3 brent_plots.py
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import matplotlib.pyplot as plt

from implied_volatility import bs_price, brent_root


@dataclass(frozen=True)
class DemoParams:
    option_type: str
    S: float
    K: float
    T: float
    r: float
    q: float
    true_sigma: float


def implied_vol_objective(params: DemoParams, market_price: float):
    def f(sig: float) -> float:
        return bs_price(
            option_type=params.option_type,
            S=params.S,
            K=params.K,
            T=params.T,
            r=params.r,
            q=params.q,
            sigma=sig,
        ) - market_price

    return f


def plot_objective_with_evaluations(
    sig_grid: list[float],
    f_values: list[float],
    trace: list[dict],
    out_path: str,
) -> None:
    xs = [row['s'] for row in trace]
    ys = [row['fs'] for row in trace]
    methods = [row['method'] for row in trace]

    colors = {
        'iqi': '#1f77b4',
        'secant': '#ff7f0e',
        'bisection': '#2ca02c',
    }

    plt.figure(figsize=(10, 6))
    plt.axhline(0.0, color='black', linewidth=1)
    plt.plot(sig_grid, f_values, color='#444444', linewidth=2, label='objective f(sigma)')

    for x, y, method in zip(xs, ys, methods, strict=True):
        plt.scatter([x], [y], color=colors.get(method, '#d62728'), s=30)

    plt.title("Brent's method: objective function and evaluated points")
    plt.xlabel('sigma')
    plt.ylabel('f(sigma)')

    handles = [
        plt.Line2D([0], [0], marker='o', linestyle='', color=colors['iqi'], label='IQI step'),
        plt.Line2D([0], [0], marker='o', linestyle='', color=colors['secant'], label='Secant step'),
        plt.Line2D([0], [0], marker='o', linestyle='', color=colors['bisection'], label='Bisection step'),
    ]
    plt.legend(handles=handles, loc='best')
    plt.tight_layout()
    plt.savefig(out_path, dpi=160)
    plt.close()


def plot_bracket_width(trace: list[dict], out_path: str) -> None:
    iters = [row['iter'] for row in trace]
    widths = [row['bracket_width'] for row in trace]

    plt.figure(figsize=(10, 6))
    plt.plot(iters, widths, marker='o', linewidth=2)
    plt.yscale('log')
    plt.title("Brent's method: bracketing interval width (log scale)")
    plt.xlabel('iteration')
    plt.ylabel('|b - a|')
    plt.tight_layout()
    plt.savefig(out_path, dpi=160)
    plt.close()


def plot_bracket_endpoints(trace: list[dict], out_path: str) -> None:
    iters = [row['iter'] for row in trace]
    a_vals = [row['a'] for row in trace]
    b_vals = [row['b'] for row in trace]

    plt.figure(figsize=(10, 6))
    plt.plot(iters, a_vals, marker='o', linewidth=2, label='a (left bracket)')
    plt.plot(iters, b_vals, marker='o', linewidth=2, label='b (right bracket)')
    plt.title("Brent's method: bracket endpoints over iterations")
    plt.xlabel('iteration')
    plt.ylabel('sigma')
    plt.legend(loc='best')
    plt.tight_layout()
    plt.savefig(out_path, dpi=160)
    plt.close()


def main() -> None:
    params = DemoParams(
        option_type='call',
        S=100.0,
        K=110.0,
        T=0.5,
        r=0.02,
        q=0.0,
        true_sigma=0.25,
    )

    market_price = bs_price(
        option_type=params.option_type,
        S=params.S,
        K=params.K,
        T=params.T,
        r=params.r,
        q=params.q,
        sigma=params.true_sigma,
    )

    f = implied_vol_objective(params, market_price)

    trace: list[dict] = []
    result = brent_root(f, a=1e-8, b=5.0, tol=1e-10, max_iter=200, trace=trace)

    sig_grid = [1e-8 + (5.0 - 1e-8) * (i / 600.0) for i in range(601)]
    f_values = [f(sig) for sig in sig_grid]

    plot_objective_with_evaluations(
        sig_grid=sig_grid,
        f_values=f_values,
        trace=trace,
        out_path='brent_objective_and_points.png',
    )
    plot_bracket_width(trace=trace, out_path='brent_bracket_width.png')
    plot_bracket_endpoints(trace=trace, out_path='brent_bracket_endpoints.png')

    print('Generated: brent_objective_and_points.png')
    print('Generated: brent_bracket_width.png')
    print('Generated: brent_bracket_endpoints.png')
    print(f"Root (sigma) = {result.root:.15f} in {result.iterations} iterations")
    print(f"True sigma    = {params.true_sigma:.15f}")
    print(f"Market price  = {market_price:.12f}")


if __name__ == '__main__':
    main()
