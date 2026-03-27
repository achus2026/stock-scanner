import streamlit as st
import yfinance as yf
import pandas as pd
import ta

st.title("🚀 Stock Scanner Pro")

# Inputs
capital = st.number_input("Account Size (£)", value=10000)
risk_percent = st.slider("Risk per trade (%)", 0.5, 5.0, 1.0)

risk_amount = capital * (risk_percent / 100)

# Stocks list
stocks = ["HSBA.L", "BP.L", "AZN.L", "VOD.L", "BARC.L", "LLOY.L"]

def calculate_trade_levels(df):
    resistance = df['High'][-20:].max()
    support = df['Low'][-20:].min()

    entry = resistance
    stop_loss = support

    risk = entry - stop_loss
    target = entry + (2 * risk)

    return round(entry,2), round(stop_loss,2), round(target,2)

def position_size(entry, stop_loss, risk_amount):
    risk_per_share = entry - stop_loss
    if risk_per_share <= 0:
        return 0
    return int(risk_amount / risk_per_share)

results = []

for ticker in stocks:
    df = yf.download(ticker, period="6mo")
    df = df.dropna()

    if df.empty:
        continue

    if len(df) > 50:
        df['SMA20'] = ta.trend.sma_indicator(df['Close'], window=20)
        df['SMA50'] = ta.trend.sma_indicator(df['Close'], window=50)
        df['RSI'] = ta.momentum.rsi(df['Close'], window=14)

        latest = df.iloc[-1]
        score = 0

        if latest['Close'] > latest['SMA20']:
            score += 30

        if latest['Close'] >= df['High'][-20:].max():
            score += 30

        if latest['Volume'] > df['Volume'][-20:].mean():
            score += 20

        if 40 < latest['RSI'] < 65:
            score += 20

        entry, stop_loss, target = calculate_trade_levels(df)
        size = position_size(entry, stop_loss, risk_amount)

        if score >= 70:
            signal = "🟢 Strong Buy"
        elif score >= 50:
            signal = "🟡 Watch"
        else:
            signal = "🔴 Avoid"

        results.append({
            "Stock": ticker,
            "Price": round(latest['Close'],2),
            "Score": score,
            "Signal": signal,
            "Entry": entry,
            "Stop Loss": stop_loss,
            "Target": target,
            "Position Size": size
        })

# Display results
if results:
    df_results = pd.DataFrame(results)
    st.dataframe(df_results)
else:
    st.write("No stocks found")
