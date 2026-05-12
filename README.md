# 📈 StockVision — Streamlit Stock Market Dashboard

A beautiful, fully interactive stock market dashboard built with **Streamlit** and **100% free APIs**. No paid subscriptions. No API keys required for core features.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-red?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Data](https://img.shields.io/badge/Data-Yahoo%20Finance-purple?style=flat-square)

---

## ✨ Features

| Feature | Description |
|---|---|
| 📊 Candlestick Chart | Interactive OHLC chart with volume bars |
| 📉 Moving Averages | SMA 20 / 50 / 200 overlay toggle |
| 🏷️ Company Logo | Auto-fetched logo in the sidebar |
| 💡 Fundamentals | P/E, EPS, Market Cap, Dividend Yield, Beta |
| 🔬 Technical Indicators | RSI-14, MACD, Bollinger Bands |
| 🚦 Signal Summary | Bullish / Neutral / Bearish badge |
| 🆚 Stock Comparison | Compare up to 5 tickers side by side |
| 📤 CSV Export | Download comparison data instantly |
| 🌙 Dark Theme | Sleek dark UI out of the box |

---

## 🖥️ Screenshots

```
Sidebar          │  Main Panel
─────────────────┼──────────────────────────────
🖼️  Company Logo  │  💰 Price   📈 Change   🏢 Cap
📌  Ticker Input  │  ─────────────────────────────
📅  Time Period   │  [Candlestick + Volume Chart]
📊  SMA Toggle    │  ─────────────────────────────
                 │  Fundamentals │ Technical │ Compare
```

---

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/stockvision.git
cd stockvision
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the app

```bash
streamlit run stock_app.py
```

The app opens automatically at `http://localhost:8501`

---

## 📦 Dependencies

```txt
streamlit>=1.30.0
yfinance>=0.2.36
pandas>=2.0.0
plotly>=5.18.0
requests>=2.31.0
```

Install all at once:

```bash
pip install streamlit yfinance pandas plotly requests
```

---

## 🗂️ Project Structure

```
stockvision/
│
├── stock_app.py              # 🏠 Main Streamlit app entry point
│
├── utils/
│   ├── __init__.py
│   ├── data.py               # 📡 yfinance data fetching helpers
│   ├── indicators.py         # 📐 RSI, MACD, Bollinger Bands (pure pandas)
│   └── logo.py               # 🖼️  Company logo fetching logic
│
├── .streamlit/
│   └── config.toml           # 🎨 Dark theme configuration
│
├── requirements.txt          # 📦 Python dependencies
├── README.md                 # 📖 This file
└── LICENSE                   # ⚖️  MIT License
```

---

## 🔌 Free APIs Used

| API | Library / URL | Key Required | Rate Limit |
|---|---|---|---|
| Yahoo Finance | `yfinance` | ❌ None | Generous |
| Clearbit Logo | `logo.clearbit.com` | ❌ None | Generous |
| Google Favicon | `google.com/s2/favicons` | ❌ None | Unlimited |
| Alpha Vantage *(optional)* | `alphavantage.co` | ✅ Free key | 25 calls/day |
| Finnhub *(optional)* | `finnhub.io` | ✅ Free key | 60 calls/min |

> Core features work entirely without any API key via `yfinance`.

---

## 📱 App Tabs

### 🕯️ Chart Tab
- Candlestick OHLC chart powered by Plotly
- Volume bar chart on shared x-axis
- SMA 20, SMA 50, SMA 200 toggleable overlays
- Interactive date range slider

### 📋 Fundamentals Tab
- 6 KPI metric cards in a 3-column grid
- Last 8 quarters of EPS (actual vs estimate) as grouped bar chart
- Sector, industry, and business summary

### 🔬 Technical Analysis Tab
- RSI-14 with overbought (70) / oversold (30) bands
- MACD line, signal line, and histogram
- Bollinger Bands (20-day SMA ± 2 std dev)
- Buy signals: green ▲ triangles (RSI crossover up from <30)
- Sell signals: red ▼ triangles (RSI crossover down from >70)
- Color-coded signal summary badge

### 🆚 Compare Tab
- Enter up to 5 tickers (comma-separated)
- Normalized cumulative returns chart (base = 100)
- Summary table: Price · 1Y Return % · Volatility · Sharpe Ratio
- One-click CSV export via `st.download_button`

---

## 🧮 Technical Indicators (Pure Pandas)

All indicators are calculated without TA-Lib or any paid library.

```python
# RSI-14
delta = df['Close'].diff()
gain  = delta.clip(lower=0).rolling(14).mean()
loss  = -delta.clip(upper=0).rolling(14).mean()
rsi   = 100 - (100 / (1 + gain / loss))

# MACD (12 / 26 / 9)
ema12  = df['Close'].ewm(span=12).mean()
ema26  = df['Close'].ewm(span=26).mean()
macd   = ema12 - ema26
signal = macd.ewm(span=9).mean()

# Bollinger Bands (20-day)
sma20       = df['Close'].rolling(20).mean()
std20       = df['Close'].rolling(20).std()
upper_band  = sma20 + 2 * std20
lower_band  = sma20 - 2 * std20
```

---

## 🖼️ Company Logo Fetch Logic

Logos are fetched automatically using a 3-tier fallback system:

```
User types ticker
      │
      ▼
1. yfinance  →  info['logo_url']              ✅ Works for most US stocks
      │ (if empty)
      ▼
2. Clearbit  →  logo.clearbit.com/{domain}   ✅ Free, no key needed
      │ (if 404)
      ▼
3. Google    →  favicon from company site    ✅ Always available
      │ (if all fail)
      ▼
4. No image shown — app never crashes
```

---

## 🎨 Dark Theme Setup

The dark theme is auto-applied via `.streamlit/config.toml`:

```toml
[theme]
base                = "dark"
primaryColor        = "#00D4AA"
backgroundColor     = "#0E1117"
secondaryBackgroundColor = "#1A1D23"
textColor           = "#FAFAFA"
```

---

## 🌍 Supported Stock Exchanges

| Exchange | Ticker Format | Example |
|---|---|---|
| NASDAQ / NYSE | `TICKER` | `AAPL`, `TSLA` |
| NSE India | `TICKER.NS` | `RELIANCE.NS` |
| BSE India | `TICKER.BO` | `RELIANCE.BO` |
| London Stock Exchange | `TICKER.L` | `BP.L` |
| Frankfurt | `TICKER.DE` | `SAP.DE` |
| Tokyo | `TICKER.T` | `7203.T` |

---

## ⚠️ Disclaimer

> This application is for **educational and personal use only**.
> It does not constitute financial advice. Always do your own research before making investment decisions.
> Stock data is sourced from Yahoo Finance via `yfinance` and may be delayed.

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 🙌 Acknowledgements

- [yfinance](https://github.com/ranaroussi/yfinance) — Yahoo Finance data wrapper
- [Streamlit](https://streamlit.io) — The app framework
- [Plotly](https://plotly.com) — Interactive charting library
- [Clearbit](https://clearbit.com/logo) — Free company logo API

---

*Made with ❤️ using Streamlit · Data via Yahoo Finance*
