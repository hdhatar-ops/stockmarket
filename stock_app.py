import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import datetime

# --- Page Configuration ---
st.set_page_config(page_title="Stock Market App", page_icon="📈", layout="wide")

# --- Sidebar & Setup ---
st.sidebar.title("📈 Stock Market App")
ticker_input = st.sidebar.text_input("Enter Ticker", value="AAPL").upper().strip()
@st.cache_data(ttl=3600)
def fetch_data(ticker, period):
    try:
        df = yf.download(ticker, period=period, progress=False)
        return df
    except Exception as e:
        return pd.DataFrame()

@st.cache_data(ttl=3600)
def fetch_info(ticker):
    try:
        return yf.Ticker(ticker).info
    except Exception:
        return {}

def get_company_logo(ticker: str, info: dict):
    try:
        # Priority 1: yfinance logo_url
        logo = info.get("logo_url", "")
        if logo:
            return logo
        # Priority 2: Clearbit from domain
        website = info.get("website", "")
        if website:
            domain = website.replace("https://", "").replace("http://", "").replace("www.", "").split("/")[0]
            return f"https://logo.clearbit.com/{domain}"
        # Priority 3: Indian stocks fallback
        if ticker.endswith(".NS"):
            return "https://logo.clearbit.com/nseindia.com"
        elif ticker.endswith(".BO"):
            return "https://logo.clearbit.com/bseindia.com"
        # Priority 4: Google favicon
        if website:
            return f"https://www.google.com/s2/favicons?domain={website}&sz=128"
    except:
        pass
    return None

info = fetch_info(ticker_input)

# Sidebar Logo & Name
logo_url = get_company_logo(ticker_input, info)
if logo_url:
    try:
        st.sidebar.image(logo_url, width=80)
    except:
        pass
st.sidebar.markdown(f"**{info.get('longName', info.get('shortName', ticker_input))}**")
st.sidebar.caption(info.get('sector', ''))
st.sidebar.markdown("---")

time_period = st.sidebar.selectbox("Select Time Period", ("1mo", "3mo", "6mo", "1y", "2y", "5y"))

# --- Data Fetching ---
df = fetch_data(ticker_input, time_period)

if df.empty:
    st.error(f"Invalid Ticker '{ticker_input}' or no data available. Please try another symbol.")
else:
    # Handle multi-index columns for recent yfinance versions
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    # Make sure we have the required columns
    if 'Close' not in df.columns or len(df) == 0:
        st.error(f"Incomplete data for '{ticker_input}'. Please try another symbol.")
    else:
        # --- Header Metrics ---
        company_name = info.get('shortName', info.get('longName', ticker_input))
        
        current_price = df['Close'].iloc[-1]
        prev_price = df['Close'].iloc[-2] if len(df) > 1 else current_price
        pct_change = ((current_price - prev_price) / prev_price) * 100

        cols = st.columns(3)
        cols[0].metric("Company", company_name)
        cols[1].metric("Current Price", f"${current_price:.2f}")
        cols[2].metric("Today's Change", f"{pct_change:.2f}%", delta_color="normal" if pct_change >= 0 else "inverse")

        with st.expander("Show Raw Data"):
            st.dataframe(df.sort_index(ascending=False))

        # --- Tabs ---
        tab1, tab2, tab3, tab4 = st.tabs(["Interactive Chart", "Fundamentals", "Technical Analysis", "Compare Stocks"])

        # ==========================================
        # TAB 1: Interactive Chart
        # ==========================================
        with tab1:
            st.subheader(f"{ticker_input} Price Chart")
            
            smas = st.sidebar.multiselect("Overlay SMAs (Interactive Chart)", ["SMA 20", "SMA 50", "SMA 200"], default=[])
            
            fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.03, row_heights=[0.7, 0.3])
            
            # Candlestick
            fig.add_trace(go.Candlestick(x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'], name='Price'), row=1, col=1)
            
            # SMAs
            chart_df = df.copy()
            for sma in smas:
                period = int(sma.split()[1])
                chart_df[sma] = chart_df['Close'].rolling(window=period).mean()
                fig.add_trace(go.Scatter(x=chart_df.index, y=chart_df[sma], mode='lines', name=sma), row=1, col=1)
                
            # Volume
            colors = ['green' if close >= open_p else 'red' for close, open_p in zip(df['Close'], df['Open'])]
            fig.add_trace(go.Bar(x=df.index, y=df['Volume'], name='Volume', marker_color=colors), row=2, col=1)
            
            fig.update_layout(xaxis_rangeslider_visible=False, margin=dict(l=0, r=0, t=30, b=0))
            fig.update_xaxes(rangeslider_visible=True, row=2, col=1)
            
            st.plotly_chart(fig, use_container_width=True)

        # ==========================================
        # TAB 2: Fundamentals
        # ==========================================
        with tab2:
            st.subheader(f"{ticker_input} Fundamentals & Profile")
            
            f_cols = st.columns(3)
            
            # Format helpers
            def fmt_val(val, prefix="", suffix="", is_pct=False):
                if val is None or val == "N/A": return "N/A"
                try:
                    if is_pct: return f"{prefix}{val * 100:.2f}{suffix}"
                    if isinstance(val, (int, float)) and val > 1_000_000_000:
                        return f"{prefix}{val/1_000_000_000:.2f}B{suffix}"
                    if isinstance(val, (int, float)) and val > 1_000_000:
                        return f"{prefix}{val/1_000_000:.2f}M{suffix}"
                    return f"{prefix}{val:.2f}{suffix}"
                except:
                    return str(val)

            f_cols[0].metric("P/E Ratio", fmt_val(info.get('trailingPE')))
            f_cols[1].metric("EPS", fmt_val(info.get('trailingEps')))
            f_cols[2].metric("Market Cap", fmt_val(info.get('marketCap'), prefix="$"))
            f_cols[0].metric("52-Week High", fmt_val(info.get('fiftyTwoWeekHigh'), prefix="$"))
            f_cols[1].metric("52-Week Low", fmt_val(info.get('fiftyTwoWeekLow'), prefix="$"))
            f_cols[2].metric("Dividend Yield", fmt_val(info.get('dividendYield'), suffix="%", is_pct=True))
            f_cols[0].metric("Beta", fmt_val(info.get('beta')))
            
            st.markdown("---")
            st.markdown(f"**Sector:** {info.get('sector', 'N/A')}")
            st.markdown(f"**Industry:** {info.get('industry', 'N/A')}")
            st.markdown(f"**Business Summary:** {info.get('longBusinessSummary', 'N/A')}")

            st.markdown("---")
            st.subheader("Last 8 Quarters Earnings")
            try:
                t_obj = yf.Ticker(ticker_input)
                # Fallback to older or newer yfinance earnings properties
                earnings = getattr(t_obj, 'earnings_dates', None)
                
                if earnings is not None and not earnings.empty:
                    # Some versions return empty index or varied columns
                    if 'EPS Estimate' in earnings.columns and 'Reported EPS' in earnings.columns:
                        earnings = earnings.dropna(subset=['EPS Estimate', 'Reported EPS'])
                        earnings = earnings.head(8).sort_index()
                        
                        if not earnings.empty:
                            e_fig = go.Figure()
                            e_fig.add_trace(go.Bar(x=earnings.index.strftime('%Y-%m-%d'), y=earnings['EPS Estimate'], name='Estimate', marker_color='lightblue'))
                            e_fig.add_trace(go.Bar(x=earnings.index.strftime('%Y-%m-%d'), y=earnings['Reported EPS'], name='Actual', marker_color='blue'))
                            e_fig.update_layout(barmode='group', margin=dict(l=0, r=0, t=30, b=0))
                            st.plotly_chart(e_fig, use_container_width=True)
                        else:
                            st.info("No detailed EPS vs Estimate data available.")
                    else:
                        st.info("Earnings columns 'EPS Estimate' or 'Reported EPS' not found.")
                else:
                    st.info("No earnings data available from Yahoo Finance for this ticker.")
            except Exception as e:
                st.warning("Could not fetch earnings data.")

        # ==========================================
        # TAB 3: Technical Analysis
        # ==========================================
        with tab3:
            st.subheader(f"{ticker_input} Technical Indicators")
            
            ta_df = df.copy()
            
            # RSI-14
            delta = ta_df['Close'].diff()
            gain = delta.where(delta > 0, 0.0)
            loss = -delta.where(delta < 0, 0.0)
            avg_gain = gain.rolling(window=14, min_periods=1).mean()
            avg_loss = loss.rolling(window=14, min_periods=1).mean()
            rs = avg_gain / avg_loss
            ta_df['RSI'] = 100 - (100 / (1 + rs))
            
            # MACD
            exp1 = ta_df['Close'].ewm(span=12, adjust=False).mean()
            exp2 = ta_df['Close'].ewm(span=26, adjust=False).mean()
            ta_df['MACD'] = exp1 - exp2
            ta_df['Signal Line'] = ta_df['MACD'].ewm(span=9, adjust=False).mean()
            
            # Bollinger Bands
            ta_df['20 SMA'] = ta_df['Close'].rolling(window=20).mean()
            std_20 = ta_df['Close'].rolling(window=20).std()
            ta_df['Upper Band'] = ta_df['20 SMA'] + (2 * std_20)
            ta_df['Lower Band'] = ta_df['20 SMA'] - (2 * std_20)
            
            # Signals
            ta_df['Buy Signal'] = (ta_df['RSI'] < 30) & (ta_df['RSI'].shift(1) >= 30)
            ta_df['Sell Signal'] = (ta_df['RSI'] > 70) & (ta_df['RSI'].shift(1) <= 70)
            
            ta_fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.05, row_heights=[0.5, 0.25, 0.25])
            
            # Price & BB
            ta_fig.add_trace(go.Scatter(x=ta_df.index, y=ta_df['Close'], mode='lines', name='Price', line=dict(color='white')), row=1, col=1)
            ta_fig.add_trace(go.Scatter(x=ta_df.index, y=ta_df['Upper Band'], mode='lines', line=dict(dash='dash', color='gray'), name='Upper BB'), row=1, col=1)
            ta_fig.add_trace(go.Scatter(x=ta_df.index, y=ta_df['Lower Band'], mode='lines', line=dict(dash='dash', color='gray'), name='Lower BB'), row=1, col=1)
            ta_fig.add_trace(go.Scatter(x=ta_df.index, y=ta_df['20 SMA'], mode='lines', line=dict(dash='dot', color='blue'), name='SMA 20'), row=1, col=1)
            
            buy_signals = ta_df[ta_df['Buy Signal']]
            sell_signals = ta_df[ta_df['Sell Signal']]
            
            ta_fig.add_trace(go.Scatter(x=buy_signals.index, y=buy_signals['Close'], mode='markers', marker=dict(symbol='triangle-up', size=12, color='green'), name='Buy Signal'), row=1, col=1)
            ta_fig.add_trace(go.Scatter(x=sell_signals.index, y=sell_signals['Close'], mode='markers', marker=dict(symbol='triangle-down', size=12, color='red'), name='Sell Signal'), row=1, col=1)
            
            # RSI
            ta_fig.add_trace(go.Scatter(x=ta_df.index, y=ta_df['RSI'], mode='lines', name='RSI', line=dict(color='purple')), row=2, col=1)
            ta_fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
            ta_fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
            
            # MACD
            ta_fig.add_trace(go.Scatter(x=ta_df.index, y=ta_df['MACD'], mode='lines', name='MACD', line=dict(color='orange')), row=3, col=1)
            ta_fig.add_trace(go.Scatter(x=ta_df.index, y=ta_df['Signal Line'], mode='lines', name='Signal Line', line=dict(color='cyan')), row=3, col=1)
            
            ta_fig.update_layout(margin=dict(l=0, r=0, t=30, b=0), height=700)
            st.plotly_chart(ta_fig, use_container_width=True)
            
            # Signal Summary
            if len(ta_df) > 0:
                latest_rsi = ta_df['RSI'].iloc[-1]
                latest_macd = ta_df['MACD'].iloc[-1]
                latest_signal_line = ta_df['Signal Line'].iloc[-1]
                latest_price = ta_df['Close'].iloc[-1]
                lower_bb = ta_df['Lower Band'].iloc[-1]
                upper_bb = ta_df['Upper Band'].iloc[-1]
                
                signal = "Neutral"
                color = "gray"
                
                if latest_rsi < 40 and latest_macd > latest_signal_line and latest_price > lower_bb:
                    signal = "Bullish"
                    color = "#00ff00"
                elif latest_rsi > 60 and latest_macd < latest_signal_line and latest_price < upper_bb:
                    signal = "Bearish"
                    color = "#ff0000"
                    
                st.markdown(f"""
                <div style="padding:15px; border-radius:5px; background-color:rgba(255,255,255,0.05); text-align:center;">
                    <h3 style="margin:0;">Signal Summary: <span style="color:{color};">{signal}</span></h3>
                </div>
                """, unsafe_allow_html=True)

        # ==========================================
        # TAB 4: Compare Stocks
        # ==========================================
        with tab4:
            st.subheader("Compare Stocks (1Y Performance)")
            compare_tickers_input = st.text_input("Enter up to 5 comma-separated tickers", "AAPL, MSFT, GOOGL, AMZN, TSLA")
            compare_tickers = [t.strip().upper() for t in compare_tickers_input.split(",") if t.strip()][:5]
            
            if compare_tickers:
                with st.spinner("Fetching data for comparison..."):
                    comp_data_raw = yf.download(compare_tickers, period="1y", progress=False)
                    
                    if not comp_data_raw.empty:
                        # Handle multiindex depending on number of tickers
                        if 'Close' in comp_data_raw.columns.get_level_values(0):
                            if isinstance(comp_data_raw.columns, pd.MultiIndex):
                                comp_data = comp_data_raw['Close']
                            else:
                                comp_data = comp_data_raw[['Close']]
                                comp_data.columns = compare_tickers
                        else:
                            comp_data = pd.DataFrame()
                        
                        if not comp_data.empty:
                            comp_data = comp_data.dropna()
                            
                            # Normalized to base 100
                            norm_data = (comp_data / comp_data.iloc[0]) * 100
                            
                            comp_fig = go.Figure()
                            for t in norm_data.columns:
                                comp_fig.add_trace(go.Scatter(x=norm_data.index, y=norm_data[t], mode='lines', name=t))
                            
                            comp_fig.update_layout(
                                title="Normalized Cumulative Returns (Base 100)",
                                yaxis_title="Normalized Value",
                                margin=dict(l=0, r=0, t=40, b=0)
                            )
                            st.plotly_chart(comp_fig, use_container_width=True)
                            
                            # Summary Table
                            summary_data = []
                            for t in comp_data.columns:
                                current_p = comp_data[t].iloc[-1]
                                start_p = comp_data[t].iloc[0]
                                ret_1y = ((current_p - start_p) / start_p) * 100
                                daily_ret = comp_data[t].pct_change().dropna()
                                volatility = daily_ret.std() * np.sqrt(252) * 100 # Annualized
                                sharpe = (ret_1y) / volatility if volatility != 0 else 0
                                
                                summary_data.append({
                                    "Ticker": t,
                                    "Current Price": f"${current_p:.2f}",
                                    "1Y Return %": f"{ret_1y:.2f}%",
                                    "Volatility (std) %": f"{volatility:.2f}%",
                                    "Sharpe Ratio": f"{sharpe:.2f}"
                                })
                                
                            summary_df = pd.DataFrame(summary_data)
                            st.dataframe(summary_df, use_container_width=True)
                            
                            csv = summary_df.to_csv(index=False).encode('utf-8')
                            st.download_button(
                                label="Download Summary as CSV",
                                data=csv,
                                file_name='stock_comparison.csv',
                                mime='text/csv',
                            )
                        else:
                            st.warning("Could not parse comparison data.")
                    else:
                        st.warning("No data found for the provided comparison tickers.")

# --- Footer ---
st.markdown("<br><br><hr><p style='text-align: center; color: gray; font-size:14px;'>Data via Yahoo Finance (yfinance)</p>", unsafe_allow_html=True)
