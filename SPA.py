# Badal Biswa.

# Stock Portfolio Analyzer
# Business Problem: Retail investors lack tools to optimize stock allocations.
# across multiple stocks while balancing risk and return.

# This program uses Modern Portfolio Theory to compare three portfolio strategies
# and benchmarks them against the S&P 500

# API: Yahoo Finance via the yfinance library (public-apis list - Finance)

# Output:
# - Portfolio returns, volatility, and Sharpe ratios
# - S&P 500 comparison
# - Buy/Hold/Avoid recommendations

# Install: pip install yfinance pandas numpy scipy
# Run: python portfolio_analyzer.py
# The input must be a comma-separated list of 2-5 stock tickers (e.g., AAPL, MSFT, IBM) and an investment amount in dollars.

import sys
import numpy as np
import pandas as pd
import yfinance as yf
from scipy.optimize import minimize

RISK_FREE = 0.03   # Annual risk-free rate
DAYS = 252         # Trading days in a year

# User Input: tickers
stock = input("Enter stock tickers separated by commas (max 5) example AAPL, MSFT, IBM, TSLA: ")
tickers = [t.strip().upper() for t in stock.split(",") if t.strip()]
if not 2 <= len(tickers) <= 5:
    print("ERROR: Enter between 2 and 5 tickers.")
    sys.exit(1)

#User Input: investment amount
invest_amount = input("How much do you want to invest? $").replace("$", "").replace(",", "")
try:
    investment = float(invest_amount)
    if investment <= 0:
        raise ValueError
except ValueError:
    print("ERROR: Enter a valid positive $ amount.")
    sys.exit(1)

# the historical prices from Yahoo Finance
print(f"\nFetching data for {tickers} + S&P 500 benchmark...")
try:
    all_tickers = tickers + ["^GSPC"]
    raw_data = yf.download(all_tickers, period="2y", auto_adjust=True, progress=False)
    all_prices = raw_data["Close"] if isinstance(raw_data.columns, pd.MultiIndex) else raw_data[["Close"]]
    all_prices = all_prices.dropna()
except Exception as e:
    print(f"ERROR fetching data: {e}")
    sys.exit(1)

if all_prices.empty:
    print("ERROR: No price data returned. Check your tickers.")
    sys.exit(1)

# Separate S&P 500 from user stocks
sp500_prices = all_prices["^GSPC"]
prices = all_prices[[t for t in tickers if t in all_prices.columns]]
tickers = list(prices.columns)

# the price of the stocks.
current_prices = {}
for t in tickers:
    try:
        current_prices[t] = round(float(yf.Ticker(t).fast_info.last_price), 2)
    except Exception:
        current_prices[t] = None

# --- Calculation
rets = prices.pct_change().dropna()
mu  = rets.mean().values * DAYS   # Expected annual return
cov = rets.cov().values  * DAYS   # covariance

# S&P 500 benchmark
sp500_rets           = sp500_prices.pct_change().dropna()
sp500_annual_return  = float(sp500_rets.mean() * DAYS)
sp500_annual_vol     = float(sp500_rets.std() * np.sqrt(DAYS))
sp500_sharpe         = (sp500_annual_return - RISK_FREE) / sp500_annual_vol
sp500_proj           = investment * (1 + sp500_annual_return)

# calculate return, volatility, and Sharpe ratio for a given weight vector
def stats(w):
    r = float(w @ mu)
    v = float(np.sqrt(w @ cov @ w))
    s = (r - RISK_FREE) / v if v > 0 else 0
    return r, v, s

# general portfolio optimizer
def optimize(objective):
    n = len(tickers)
    cons = [{"type": "eq", "fun": lambda w: w.sum() - 1}]
    res = minimize(objective, np.ones(n)/n, method="SLSQP",
                   bounds=[(0, 1)]*n, constraints=cons)
    w = res.x.copy()
    w[w < 1e-8] = 0
    return w / w.sum()

# Build portfolios
w_equal = np.ones(len(tickers)) / len(tickers)                  # Equal weight baseline
w_mvp   = optimize(lambda w: w @ cov @ w)                       # Minimum Variance Portfolio
w_tan   = optimize(lambda w: -((w @ mu - RISK_FREE) /           # Tangency: max Sharpe ratio
           np.sqrt(w @ cov @ w)) if np.sqrt(w @ cov @ w) > 0 else 1e9)

# recommendation based on tangency
def recommend(w):
    if w > 0.25: return "STRONG BUY"
    if w > 0.15: return "BUY"
    if w > 0.05: return "HOLD"
    return "AVOID"

# our portfolio vs S&P 500
def beat_sp500(r, v, s):
    wins = sum([r > sp500_annual_return, v < sp500_annual_vol, s > sp500_sharpe])
    if wins == 3: return "Beats S&P 500 on all metrics"
    if wins == 2: return "Beats S&P 500 on most metrics"
    if wins == 1: return "Beats S&P 500 on one metric"
    return "Does not beat S&P 500"

print("\n")
print(f"** PORTFOLIO ANALYSIS  |  Investment: ${investment:,.2f} **")

portfolio_results = []
for label, w in [("Equal Weight", w_equal), ("Min Variance", w_mvp), ("Tangency (Optimal)", w_tan)]:
    r, v, s = stats(w)
    proj = investment * (1 + r)
    portfolio_results.append((label, r, v, s, proj))
    print(f"\n  [{label}]")
    print(f"  {'Ticker':<8} {'Weight':>7}  {'$ Amount':>10}  {'Shares':>7}")
    print(f"  {'------':<8} {'------':>7}  {'--------':>10}  {'------':>7}")
    leftover = 0.0
    for t, wt in zip(tickers, w):
        dollars = wt * investment
        p = current_prices.get(t)
        if p:
            shares = int(dollars // p)
            leftover += dollars - shares * p
        else:
            shares = "N/A"
        print(f"  {t:<8} {wt*100:>6.1f}%  ${dollars:>9,.2f}  {str(shares):>7}")
    print(f"  Unspent: ${leftover:,.2f}  |  Return: {r*100:.1f}%  "
          f"Volatility: {v*100:.1f}%  Sharpe: {s:.2f}  "
          f"Proj. Value: ${proj:,.2f}")

# S&P 500 comparison
print("\n")
print("** S&P 500 BENCHMARK COMPARISON **")
print(f"  S&P 500  |  Return: {sp500_annual_return*100:.1f}%  "
      f"Volatility: {sp500_annual_vol*100:.1f}%  "
      f"Sharpe: {sp500_sharpe:.2f}  Proj. Value: ${sp500_proj:,.2f}")
print()
print(f"  {'Portfolio':<22} {'Return':>8}  {'vs S&P':>7}  {'Vol':>6}  {'vs S&P':>7}  {'Sharpe':>7}  {'vs S&P':>7}  Verdict")
print(f"  {'-'*110}")
for label, r, v, s, proj in portfolio_results:
    rd = r - sp500_annual_return
    vd = v - sp500_annual_vol
    sd = s - sp500_sharpe
    print(f"  {label:<22} {r*100:>7.1f}%  {rd*100:>+6.1f}%  {v*100:>5.1f}%  {vd*100:>+6.1f}%  "
          f"{s:>7.2f}  {sd:>+6.2f}   {beat_sp500(r, v, s)}")

# Recommendations based on tangency
print("\n")
print("** RECOMMENDATIONS (based on Tangency Portfolio) **")
for t, w in zip(tickers, w_tan):
    print(f"  {t:<8} {w*100:>5.1f}%  ${w*investment:>9,.2f}  {recommend(w)}")
