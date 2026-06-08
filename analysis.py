import pandas as pd
import numpy as np
import os


def load_data(usd=True):
    path = 'data_usd.csv' if usd else 'data_local.csv'
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"{path} not found. Run 'python data.py' first to download market data."
        )
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    df = df.apply(pd.to_numeric, errors='coerce')
    df = df.dropna(how='all')
    df = df.ffill().dropna()
    return df


def filter_period(df, period_label):
    period_map = {'6 Months': 126, '1 Year': 252, '2 Years': 504}
    days = period_map.get(period_label, 252)
    return df.iloc[-days:] if len(df) >= days else df


def compute_returns(df):
    return df.pct_change().dropna()


def compute_cumulative_growth(df, investment=1000):
    returns = compute_returns(df)
    return (1 + returns).cumprod() * investment


def compute_rolling_volatility(df, window=30):
    returns = compute_returns(df)
    vol = returns.rolling(window).std() * np.sqrt(252) * 100
    return vol.dropna()


def compute_correlation(df):
    returns = compute_returns(df)
    return returns.corr()


def compute_benchmark_relative(df, benchmark='USA (S&P 500)'):
    returns = compute_returns(df)
    cumulative = (1 + returns).cumprod() - 1
    if benchmark not in cumulative.columns:
        return cumulative
    rel = cumulative.subtract(cumulative[benchmark], axis=0) * 100
    return rel


def compute_summary_stats(df):
    returns = compute_returns(df)
    total_return = ((df.iloc[-1] / df.iloc[0]) - 1) * 100
    days_1m = min(21, len(df) - 1)
    return_1m = ((df.iloc[-1] / df.iloc[-days_1m]) - 1) * 100
    avg_daily = returns.mean() * 100
    ann_vol = returns.std() * np.sqrt(252) * 100
    sharpe = (returns.mean() / returns.std()) * np.sqrt(252)
    stats = pd.DataFrame({
        'Total Return (%)': total_return,
        '1M Return (%)': return_1m,
        'Avg Daily Return (%)': avg_daily,
        'Ann. Volatility (%)': ann_vol,
        'Sharpe Ratio': sharpe
    })
    return stats.round(2)