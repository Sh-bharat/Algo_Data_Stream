import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, timedelta

# ------------------------
# Django API endpoint
# ------------------------
API_URL = "http://127.0.0.1:8000/ohlcv/get_ohlcv/"

st.set_page_config(page_title="BTC-USD Dashboard", layout="wide")

st.title("$BTC-USD Analytics Dashboard")

# ------------------------
# About BTC/USD
# ------------------------
st.markdown(
    """
    <div style="background-color:#0e1117; padding:20px; border-radius:10px;">
        <h2 style="color:#00ffff;">💰 About BTC/USD</h2>
        <p style="color:#c0c0c0; font-size:16px;">
            BTC/USD represents the exchange rate between Bitcoin (BTC) and the US Dollar (USD). 
            It is one of the most traded cryptocurrency pairs in the world. 
        </p>
        <p style="color:#c0c0c0; font-size:16px;">
            The price reflects the market value of one Bitcoin in US Dollars and is used 
            by traders, investors, and analysts to track Bitcoin’s performance over time.
        </p>
        <p style="color:#c0c0c0; font-size:16px;">
            On trading platforms, BTC/USD data is displayed with candlestick charts, volume bars, 
            and technical indicators for smarter decisions.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# ------------------------
# Sidebar Filters
# ------------------------
st.sidebar.header("Filter Data")
start_date = st.sidebar.date_input("Start Date")
end_date = st.sidebar.date_input("End Date")
sma_window = st.sidebar.slider("SMA Window", 5, 50, 20)
bb_window = st.sidebar.slider("Bollinger Bands Window", 10, 50, 20)
bb_std = st.sidebar.slider("Bollinger Bands StdDev", 1.0, 3.0, 2.0)
rsi_window = st.sidebar.slider("RSI Window", 5, 30, 14)
macd_fast = st.sidebar.slider("MACD Fast EMA", 5, 20, 12)
macd_slow = st.sidebar.slider("MACD Slow EMA", 20, 50, 26)
macd_signal = st.sidebar.slider("MACD Signal EMA", 5, 20, 9)

# ------------------------
# Fetch data
# ------------------------
params = {"start": str(start_date), "end": str(end_date)} if start_date and end_date else {}
response = requests.get(API_URL, params=params)

if response.status_code == 200:
    data = response.json()
    df = pd.DataFrame(data)
    
    if not df.empty:
        df.rename(columns={
            "Datetime": "datetime",
            "Date": "date",
            "Time": "time",
            "Time_block": "time_block",
            "Open": "Open",
            "High": "High",
            "Low": "Low",
            "Close": "Close",
            "Volume": "Volume"
        }, inplace=True)
        df["datetime"] = pd.to_datetime(df["datetime"])

        # ------------------------
        # Compute indicators
        # ------------------------
        df["SMA"] = df["Close"].rolling(sma_window).mean()
        df["BB_upper"] = df["SMA"] + (df["Close"].rolling(bb_window).std() * bb_std)
        df["BB_lower"] = df["SMA"] - (df["Close"].rolling(bb_window).std() * bb_std)

        delta = df["Close"].diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        avg_gain = gain.rolling(rsi_window).mean()
        avg_loss = loss.rolling(rsi_window).mean()
        rs = avg_gain / avg_loss
        df["RSI"] = 100 - (100 / (1 + rs))

        df["EMA_fast"] = df["Close"].ewm(span=macd_fast, adjust=False).mean()
        df["EMA_slow"] = df["Close"].ewm(span=macd_slow, adjust=False).mean()
        df["MACD"] = df["EMA_fast"] - df["EMA_slow"]
        df["MACD_signal"] = df["MACD"].ewm(span=macd_signal, adjust=False).mean()

        # ------------------------
        # Candlestick + Volume chart only
        # ------------------------
        fig_candle = go.Figure()
        fig_candle.add_trace(go.Candlestick(
            x=df["datetime"], open=df["Open"], high=df["High"],
            low=df["Low"], close=df["Close"],
            increasing_line_color="green", decreasing_line_color="red",
            name="OHLC"
        ))
        colors = np.where(df["Close"] >= df["Open"], "green", "red")
        fig_candle.add_trace(go.Bar(x=df["datetime"], y=df["Volume"], marker_color=colors,
                                    opacity=0.4, yaxis="y2", showlegend=False))
        fig_candle.update_layout(template="plotly_dark",
                                 xaxis=dict(rangeslider=dict(visible=True), type="date"),
                                 yaxis=dict(title="Price"),
                                 yaxis2=dict(title="Volume", overlaying="y", side="right"),
                                 height=700)
        st.plotly_chart(fig_candle, use_container_width=True)

        # ------------------------
        # Separate indicator charts
        # ------------------------
        # SMA + Bollinger Bands
        fig_sma_bb = go.Figure()
        fig_sma_bb.add_trace(go.Scatter(x=df["datetime"], y=df["SMA"], line=dict(color="orange"), name=f"SMA {sma_window}"))
        fig_sma_bb.add_trace(go.Scatter(x=df["datetime"], y=df["BB_upper"], line=dict(color="yellow"), name="BB Upper"))
        fig_sma_bb.add_trace(go.Scatter(x=df["datetime"], y=df["BB_lower"], line=dict(color="yellow"), name="BB Lower"))
        fig_sma_bb.update_layout(template="plotly_dark", height=300, title="SMA & Bollinger Bands")
        st.plotly_chart(fig_sma_bb, use_container_width=True)

        # RSI
        fig_rsi = go.Figure()
        fig_rsi.add_trace(go.Scatter(x=df["datetime"], y=df["RSI"], line=dict(color="purple"), name="RSI"))
        fig_rsi.update_layout(template="plotly_dark", height=250, yaxis=dict(range=[0,100]), title="RSI")
        st.plotly_chart(fig_rsi, use_container_width=True)

        # MACD
        fig_macd = go.Figure()
        fig_macd.add_trace(go.Scatter(x=df["datetime"], y=df["MACD"], line=dict(color="cyan"), name="MACD"))
        fig_macd.add_trace(go.Scatter(x=df["datetime"], y=df["MACD_signal"], line=dict(color="orange"), name="Signal"))
        fig_macd.update_layout(template="plotly_dark", height=250, title="MACD")
        st.plotly_chart(fig_macd, use_container_width=True)

        # ------------------------
        # Table
        # ------------------------
        st.subheader("📋 OHLCV Table")
        st.dataframe(df[["datetime","Open","High","Low","Close","Volume","SMA","RSI","MACD","MACD_signal"]])

        # ------------------------
        # Insights
        # ------------------------
        st.subheader("🔎 Insights")
        latest_close = df["Close"].iloc[-1]
        start_close = df["Close"].iloc[0]
        pct_change = ((latest_close - start_close) / start_close) * 100
        avg_volume = df["Volume"].mean()
        max_high = df["High"].max()
        min_low = df["Low"].min()
        volatility = np.std(df["Close"])

        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("Latest Close", f"${latest_close:,.2f}")
        col2.metric("Change %", f"{pct_change:.2f}%", delta=f"{latest_close - start_close:.2f}")
        col3.metric("Avg Volume", f"{avg_volume:,.0f}")
        col4.metric("Max High", f"${max_high:,.2f}")
        col5.metric("Min Low", f"${min_low:,.2f}")
        st.info(f"📌 Volatility (std dev of Close): {volatility:.2f}")

    else:
        st.warning("No data found for selected range.")
else:
    st.error("Failed to fetch data from Django API.")