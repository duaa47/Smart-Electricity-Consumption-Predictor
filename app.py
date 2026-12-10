
import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Smart Electricity Predictor",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ Smart Electricity Consumption Predictor")
st.write("Forecast household electricity consumption using Machine Learning.")

# Load trained model
model_path = "models/electricity_model.joblib"

if not os.path.exists(model_path):
    st.error("Model file not found!")
    st.stop()

artifact = joblib.load(model_path)
rf_model = artifact["model"]
feature_cols = artifact["feature_cols"]

st.success("Random Forest model loaded successfully!")

# Upload CSV
st.subheader("Upload Historical Electricity Data")

uploaded_file = st.file_uploader(
    "Upload your CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    data = pd.read_csv(uploaded_file)

    required_cols = ["Date", "Daily_Consumption_kWh"]

    if not all(col in data.columns for col in required_cols):
        st.error("CSV must contain Date and Daily_Consumption_kWh columns.")
        st.stop()

    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data["Daily_Consumption_kWh"] = pd.to_numeric(
        data["Daily_Consumption_kWh"], errors="coerce"
    )

    data = data.dropna(subset=required_cols)
    data = data.groupby("Date", as_index=False)[
        "Daily_Consumption_kWh"
    ].sum()

    data = data.sort_values("Date").reset_index(drop=True)

    if len(data) < 31:
        st.error("Please upload at least 31 days of historical data.")
        st.stop()

    if (data["Daily_Consumption_kWh"] < 0).any():
        st.error("Consumption values cannot be negative.")
        st.stop()

    st.success("Data uploaded successfully!")

    st.subheader("Historical Consumption")
    st.dataframe(data.tail(10), use_container_width=True)

    # Prepare historical values
    history = list(data["Daily_Consumption_kWh"].values)
    last_date = data["Date"].iloc[-1]

    def make_features(history, feature_date):

        row = {
            "Daily_Consumption_kWh": history[-1],
            "Day": feature_date.day,
            "Month": feature_date.month,
            "Year": feature_date.year,
            "DayOfWeek": feature_date.dayofweek,
            "Lag_1": history[-2],
            "Lag_7": history[-8],
            "Rolling_Mean_7": np.mean(history[-7:-0] if False else history[-8:-1]),
            "Rolling_Mean_30": np.mean(history[-30:-1])
        }

        return pd.DataFrame(
            [[row[col] for col in feature_cols]],
            columns=feature_cols
        )

    # Next-day prediction
    next_day_features = make_features(history, last_date)
    next_day_prediction = rf_model.predict(next_day_features)[0]

    st.subheader("Next-Day Prediction")

    st.metric(
        "Predicted Electricity Consumption",
        f"{max(0, next_day_prediction):.2f} kWh"
    )

    # Seven-day recursive forecast
    forecast = []
    future_history = history.copy()

    for i in range(7):

        feature_date = last_date + pd.Timedelta(days=i)

        features = make_features(future_history, feature_date)

        prediction = rf_model.predict(features)[0]
        prediction = max(0, prediction)

        forecast_date = feature_date + pd.Timedelta(days=1)

        forecast.append({
            "Date": forecast_date,
            "Predicted_Consumption_kWh": prediction
        })

        future_history.append(prediction)

    forecast_df = pd.DataFrame(forecast)

    st.subheader("Next 7 Days Forecast")
    st.dataframe(forecast_df, use_container_width=True)

    st.metric(
        "Total Predicted Weekly Consumption",
        f"{forecast_df['Predicted_Consumption_kWh'].sum():.2f} kWh"
    )

    # Forecast chart
    st.subheader("Weekly Consumption Forecast")

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(
        forecast_df["Date"],
        forecast_df["Predicted_Consumption_kWh"],
        marker="o"
    )

    ax.set_xlabel("Date")
    ax.set_ylabel("Consumption (kWh)")
    ax.set_title("Predicted Electricity Consumption - Next 7 Days")
    ax.grid(True)

    st.pyplot(fig)

    # Bill estimate
    st.subheader("Estimated Electricity Bill")

    tariff = st.number_input(
        "Enter your electricity tariff (PKR per kWh)",
        min_value=0.0,
        value=50.0,
        step=1.0
    )

    weekly_bill = (
        forecast_df["Predicted_Consumption_kWh"].sum() * tariff
    )

    st.metric(
        "Estimated 7-Day Electricity Cost",
        f"PKR {weekly_bill:,.2f}"
    )
