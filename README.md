# Stock Portfolio Analyzer

## Overview

The Stock Portfolio Analyzer helps users compare different stock portfolio strategies using historical market data from Yahoo Finance. It analyzes selected stocks, compares portfolio performance with the S&P 500, and provides investment recommendations.

## Features

- Accepts 2 to 5 stock ticker symbols
- Accepts a user-defined investment amount
- Downloads two years of historical stock data
- Creates three portfolio strategies:
  - Equal Weight Portfolio
  - Minimum Variance Portfolio
  - Tangency Portfolio
- Calculates expected return, volatility, and Sharpe ratio
- Compares each portfolio with the S&P 500
- Calculates suggested dollar allocations and whole shares
- Provides Strong Buy, Buy, Hold, or Avoid recommendations

## API

The program uses Yahoo Finance market data through the `yfinance` Python library.

## Requirements

- Python 3
- Internet connection

Required packages:

```bash
pip install yfinance pandas numpy scipy
```

## How to Run

Open Terminal or Command Prompt and run:

```bash
python3 -u "/path/to/Badal_assignment1.py"
```

Example:

```bash
python3 -u "/Users/b.badal04/Desktop/DATA /Badal_assignment1.py"
```

## User Input

Enter between 2 and 5 stock ticker symbols separated by commas.

Example:

```text
AAPL, MSFT, IBM, TSLA
```

Then enter the investment amount.

Example:

```text
1000
```

## Output

The program displays:

- Portfolio weights
- Dollar allocation for each stock
- Estimated number of whole shares
- Unspent cash
- Expected annual return
- Volatility
- Sharpe ratio
- Projected portfolio value
- S&P 500 comparison
- Investment recommendations

## Assumptions

- The annual risk-free rate is 3%.
- The program assumes 252 trading days per year.
- Historical performance is used to estimate future return and risk.
- Short selling is not allowed.
- Portfolio weights must total 100%.

## Limitations

The program only uses historical price data. It does not consider current news, earnings announcements, taxes, transaction costs, liquidity, or future company performance.

## Author

Badal Biswa
