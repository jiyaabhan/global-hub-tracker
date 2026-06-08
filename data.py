import yfinance as yf
import pandas as pd
import warnings
warnings.filterwarnings('ignore')

INDICES = {
    'Hong Kong (HSI)': '^HSI',
    'Singapore (STI)': '^STI',
    'India (NIFTY 50)': '^NSEI',
    'USA (S&P 500)': '^GSPC'
}

FX = {
    'Hong Kong (HSI)': 'HKDUSD=X',
    'Singapore (STI)': 'SGDUSD=X',
    'India (NIFTY 50)': 'INRUSD=X',
    'USA (S&P 500)': None  # already in USD
}

def fetch_data(period='1y'):
    prices = {}
    fx_rates = {}

    for name, ticker in INDICES.items():
        try:
            df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
            if not df.empty:
                prices[name] = df['Close'].squeeze()
            else:
                print(f"Warning: no data for {name}")
        except Exception as e:
            print(f"Error fetching {name}: {e}")

    for name, fx_ticker in FX.items():
        if fx_ticker:
            try:
                df = yf.download(fx_ticker, period=period, auto_adjust=True, progress=False)
                if not df.empty:
                    fx_rates[name] = df['Close'].squeeze()
                else:
                    fx_rates[name] = None
            except Exception as e:
                print(f"Error fetching FX for {name}: {e}")
                fx_rates[name] = None
        else:
            fx_rates[name] = None

    return pd.DataFrame(prices), fx_rates


def to_usd(prices_df, fx_rates):
    usd_df = prices_df.copy()
    for name, fx in fx_rates.items():
        if fx is not None and name in usd_df.columns:
            fx_aligned = fx.reindex(usd_df.index).ffill()
            usd_df[name] = usd_df[name] * fx_aligned
    return usd_df


def save_data(period='1y'):
    print(f"Fetching market data for period: {period}...")
    prices, fx = fetch_data(period=period)

    if prices.empty:
        print("ERROR: No data fetched. Check your internet connection.")
        return

    usd_prices = to_usd(prices, fx)

    prices.to_csv('data_local.csv')
    usd_prices.to_csv('data_usd.csv')
    print(f"Saved data_local.csv ({len(prices)} rows) and data_usd.csv ({len(usd_prices)} rows)")


if __name__ == '__main__':
    save_data()