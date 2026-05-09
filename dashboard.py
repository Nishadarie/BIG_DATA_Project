import streamlit as st
import pandas as pd
import os
import glob
import plotly.express as px

st.set_page_config(
    page_title="Smart Traffic Monitoring",
    layout="wide"
)

st.title("🚦 Real-Time Smart Traffic Monitoring System")

DATA_PATH = "reports/traffic_data"

# Load latest CSV files
files = glob.glob(os.path.join(DATA_PATH, "*.csv"))

if not files:
    st.warning("No traffic data found yet.")
    st.stop()

df_list = []

for file in files:
    try:
        temp_df = pd.read_csv(file)
        df_list.append(temp_df)
    except:
        pass

if not df_list:
    st.warning("Waiting for streaming data...")
    st.stop()

df = pd.concat(df_list, ignore_index=True)

# Metrics
total_vehicles = df["vehicle_count"].sum()
avg_speed = round(df["avg_speed"].mean(), 2)
high_congestion = len(df[df["avg_speed"] < 10])

col1, col2, col3 = st.columns(3)

col1.metric("🚗 Total Vehicles", total_vehicles)
col2.metric("⚡ Average Speed", avg_speed)
col3.metric("🚨 Congested Roads", high_congestion)

st.divider()

# Vehicle Count Chart
st.subheader("Vehicle Count by Junction")

vehicle_chart = px.bar(
    df,
    x="sensor_id",
    y="vehicle_count",
    color="sensor_id",
    title="Live Vehicle Count"
)

st.plotly_chart(vehicle_chart, use_container_width=True)

# Speed Chart
st.subheader("Average Speed Analysis")

speed_chart = px.line(
    df,
    x=df.index,
    y="avg_speed",
    color="sensor_id",
    title="Traffic Speed Monitoring"
)

st.plotly_chart(speed_chart, use_container_width=True)

# Congestion Alerts
st.subheader("Critical Traffic Alerts")

alerts = df[df["avg_speed"] < 10]

if alerts.empty:
    st.success("✅ No critical congestion detected.")
else:
    st.error("🚨 Critical congestion detected!")
    st.dataframe(alerts)

st.divider()

st.subheader("Live Traffic Data")

st.dataframe(df.tail(20))