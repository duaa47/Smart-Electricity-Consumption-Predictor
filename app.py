<<<<<<< HEAD
=======

>>>>>>> 5c7b714eabf858220481e454a52c1c5c78f90eab
import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import matplotlib.pyplot as plt

<<<<<<< HEAD
# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Smart Electricity Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
.stApp { background: #eef2f7; }
.block-container { padding: 1.5rem 2rem 2rem 2rem; max-width: 1600px; }
[data-testid="stSidebar"] { background: #17213f; }
[data-testid="stSidebar"] * { color: #ffffff; }
[data-testid="stSidebar"] [data-testid="stAlert"],
[data-testid="stSidebar"] [data-testid="stAlert"] p,
[data-testid="stSidebar"] [data-testid="stAlert"] span,
[data-testid="stSidebar"] [data-testid="stAlert"] div {
    color: #166534 !important;
    -webkit-text-fill-color: #166534 !important;
}
.model-status-card {
    background: #dcfce7 !important; border: 1px solid #bbf7d0 !important;
    border-radius: 10px !important; padding: 14px 16px !important;
    margin: 8px 0 14px 0 !important; color: #166534 !important;
    font-size: 15px !important; font-weight: 700 !important;
}
.model-status-card span { color: #166534 !important; -webkit-text-fill-color: #166534 !important; }
.sidebar-description { color: #cbd5e1 !important; font-size: 13px !important; line-height: 1.5 !important; margin: 5px 0 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { padding: 10px 12px; border-radius: 7px; }
[data-testid="stSidebar"] input, [data-testid="stSidebar"] input:focus {
    color: #17213f !important; -webkit-text-fill-color: #17213f !important;
}
[data-testid="stSidebar"] [data-testid="stNumberInput"] button,
[data-testid="stSidebar"] [data-testid="stNumberInput"] button svg {
    color: #17213f !important; fill: #17213f !important;
}
[data-testid="stSidebar"] [data-testid="stNumberInput"] button:hover { background-color: #e2e8f0 !important; }
.topbar {
    background: white; padding: 17px 22px; border-radius: 13px;
    margin-bottom: 18px; color: #17213f; font-size: 21px;
    font-weight: 700; border: 1px solid #e6eaf0;
}
.metric-card {
    background: white; padding: 20px; border-radius: 13px;
    min-height: 125px; border: 1px solid #e5eaf0;
    box-shadow: 0 2px 7px rgba(20,40,70,0.035);
}
.metric-label { color: #7b8794; font-size: 14px; margin-bottom: 12px; }
.metric-value { color: #17213f; font-size: 29px; font-weight: 750; }
.metric-note { color: #8a94a2; font-size: 12px; margin-top: 8px; }
.panel {
    background: white; padding: 20px; border-radius: 13px;
    border: 1px solid #e5eaf0; box-shadow: 0 2px 7px rgba(20,40,70,0.035);
    margin-bottom: 18px;
}
.panel-title { color: #17213f; font-size: 18px; font-weight: 700; margin-bottom: 15px; }
.small-note { color: #8a94a2; font-size: 12px; }
div[data-testid="stMetric"] { background: white; border: 1px solid #e5eaf0; padding: 15px; border-radius: 11px; }
div[data-testid="stMetricLabel"] { color: #7b8794; }
div[data-testid="stMetricValue"] { color: #17213f; }
.stButton button { border-radius: 8px; }
hr { border-color: #e5eaf0; }
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD MODEL ARTIFACTS ----------------
weekday_path = "models/electricity_model_weekday_gb.joblib"
legacy_path = "models/electricity_model.joblib"
direct_path = "models/direct_7day_model.joblib"

weekday_model = None
weekday_feature_cols = None
legacy_model = None
legacy_feature_cols = None
direct_model = None
direct_feature_cols = None
direct_target_cols = [f"Target_Day_{i}" for i in range(1, 8)]
load_messages = []

if os.path.exists(weekday_path):
    try:
        weekday_artifact = joblib.load(weekday_path)
        weekday_model = weekday_artifact["model"]
        weekday_feature_cols = list(weekday_artifact["feature_cols"])
        if len(weekday_feature_cols) != 29:
            raise ValueError(f"Expected 29 features, found {len(weekday_feature_cols)}.")
        load_messages.append("Weekday Gradient Boosting loaded")
    except Exception as e:
        load_messages.append(f"Weekday model error: {e}")
else:
    load_messages.append("Weekday model file not found")

if os.path.exists(legacy_path):
    try:
        legacy_artifact = joblib.load(legacy_path)
        legacy_model = legacy_artifact["model"]
        legacy_feature_cols = list(legacy_artifact["feature_cols"])
        load_messages.append("Legacy Random Forest loaded")
    except Exception as e:
        load_messages.append(f"Legacy Random Forest error: {e}")

if os.path.exists(direct_path):
    try:
        direct_artifact = joblib.load(direct_path)
        direct_model = direct_artifact["model"]
        direct_feature_cols = list(direct_artifact.get("feature_cols", []))
        direct_target_cols = direct_artifact.get("target_cols", direct_target_cols)
        if len(direct_target_cols) != 7:
            raise ValueError("Direct model must return seven forecast values.")
        load_messages.append("Direct 7-Day Random Forest loaded")
    except Exception as e:
        load_messages.append(f"Direct model error: {e}")

if weekday_model is None and legacy_model is None:
    st.error("No usable forecasting model was loaded. Check the files inside the models folder.")
    st.write(load_messages)
    st.stop()

# ---------------- FEATURE GENERATION ----------------
def make_weekday_features(history_values, feature_date):
    """Create the exact 29 features used to train Weekday Gradient Boosting."""
    values = [float(v) for v in history_values]
    if len(values) < 29:
        raise ValueError("At least 29 historical daily readings are required.")

    row = {
        "Daily_Consumption_kWh": values[-1],
        "Day": feature_date.day,
        "Month": feature_date.month,
        "Year": feature_date.year,
        "DayOfWeek": feature_date.dayofweek,
        "Month_sin": np.sin(2 * np.pi * feature_date.month / 12),
        "Month_cos": np.cos(2 * np.pi * feature_date.month / 12),
        "Weekday_sin": np.sin(2 * np.pi * feature_date.dayofweek / 7),
        "Weekday_cos": np.cos(2 * np.pi * feature_date.dayofweek / 7),
    }

    for lag in [1, 2, 3, 6, 7, 13, 14, 20, 21, 27, 28]:
        row[f"Lag_{lag}"] = values[-lag-1]

    past_values = values[:-1]
    for window in [3, 7, 14, 28]:
        window_values = past_values[-window:]
        row[f"Rolling_Mean_{window}"] = float(np.mean(window_values))
        row[f"Rolling_Std_{window}"] = float(np.std(window_values, ddof=1))

    row["Same_Weekday_Last_Week"] = values[-7]

    missing = [c for c in weekday_feature_cols if c not in row]
    extra = [c for c in row if c not in weekday_feature_cols]
    if missing or extra:
        raise ValueError(f"Feature mismatch. Missing: {missing}; unexpected: {extra}")

    return pd.DataFrame([[row[c] for c in weekday_feature_cols]], columns=weekday_feature_cols)


def make_legacy_features(history_values, feature_date, feature_cols):
    """Create the original nine features for the legacy/direct models."""
    values = [float(v) for v in history_values]
    if len(values) < 31:
        raise ValueError("At least 31 historical daily readings are required.")

    row = {
        "Daily_Consumption_kWh": values[-1],
        "Day": feature_date.day,
        "Month": feature_date.month,
        "Year": feature_date.year,
        "DayOfWeek": feature_date.dayofweek,
        "Lag_1": values[-2],
        "Lag_7": values[-8],
        "Rolling_Mean_7": float(np.mean(values[-8:-1])),
        "Rolling_Mean_30": float(np.mean(values[-31:-1]))
    }

    missing = [c for c in feature_cols if c not in row]
    if missing:
        raise ValueError(f"Legacy feature columns are not supported: {missing}")

    return pd.DataFrame([[row[c] for c in feature_cols]], columns=feature_cols)


# ---------------- FORECAST FUNCTIONS ----------------
def weekday_recursive_forecast(history_values, last_history_date):
    if weekday_model is None:
        raise ValueError("Weekday Gradient Boosting model is not available.")
    working = [float(x) for x in history_values]
    predictions = []
    for i in range(7):
        feature_date = last_history_date + pd.Timedelta(days=i)
        features = make_weekday_features(working, feature_date)
        prediction = max(0.0, float(weekday_model.predict(features)[0]))
        predictions.append(prediction)
        working.append(prediction)
    return predictions


def legacy_recursive_forecast(history_values, last_history_date):
    if legacy_model is None:
        raise ValueError("Legacy Random Forest model is not available.")
    working = [float(x) for x in history_values]
    predictions = []
    for i in range(7):
        feature_date = last_history_date + pd.Timedelta(days=i)
        features = make_legacy_features(working, feature_date, legacy_feature_cols)
        prediction = max(0.0, float(legacy_model.predict(features)[0]))
        predictions.append(prediction)
        working.append(prediction)
    return predictions


def direct_forecast(history_values, last_history_date):
    if direct_model is None:
        raise ValueError("Direct 7-Day Random Forest model is not available.")
    features = make_legacy_features(history_values, last_history_date, direct_feature_cols)
    predictions = np.asarray(direct_model.predict(features)).reshape(-1)
    if len(predictions) != 7:
        raise ValueError(f"Direct model returned {len(predictions)} predictions instead of 7.")
    return [max(0.0, float(v)) for v in predictions]


# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("# ⚡ POWER")
    st.caption("SMART ENERGY MANAGEMENT")
    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        ["Dashboard", "Historical Data", "Energy Forecast", "Bill Estimation", "Model Testing & Validation"],
        label_visibility="visible"
    )

    st.markdown("---")
    st.markdown("### Forecasting Method")

    available_methods = []
    if weekday_model is not None:
        available_methods.append("Weekday Gradient Boosting")
    if legacy_model is not None:
        available_methods.append("Recursive Random Forest (Legacy)")
    if direct_model is not None:
        available_methods.append("Direct 7-Day Random Forest (Legacy)")

    forecasting_method = st.selectbox(
        "Choose prediction approach",
        available_methods,
        index=0,
        key="forecasting_method"
    )

    st.markdown("---")
    st.markdown("### Model Status")
    st.markdown(
        f'<div class="model-status-card"><span>✓ {len(available_methods)} forecasting option(s) available</span></div>',
        unsafe_allow_html=True
    )
    for message in load_messages:
        st.markdown(f'<div class="sidebar-description">{message}</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(
        '<div class="sidebar-description">Smart Electricity Predictor</div>'
        '<div class="sidebar-description">Machine Learning Project</div>',
        unsafe_allow_html=True
    )
    st.markdown("---")
    tariff = st.number_input(
        "Electricity tariff (PKR/kWh)",
=======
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
>>>>>>> 5c7b714eabf858220481e454a52c1c5c78f90eab
        min_value=0.0,
        value=50.0,
        step=1.0
    )

<<<<<<< HEAD
# ---------------- SELECTED FORECAST ROUTER ----------------
def generate_forecast(history_values, last_date, method):
    if method == "Weekday Gradient Boosting":
        return weekday_recursive_forecast(history_values, last_date)
    if method == "Recursive Random Forest (Legacy)":
        return legacy_recursive_forecast(history_values, last_date)
    if method == "Direct 7-Day Random Forest (Legacy)":
        return direct_forecast(history_values, last_date)
    raise ValueError("Unknown forecasting method selected.")


# ---------------- HEADER ----------------
st.markdown(
    '<div class="topbar">⚡ &nbsp; Smart Electricity Dashboard</div>',
    unsafe_allow_html=True
)

# ---------------- MODEL TESTING & VALIDATION ----------------
if page == "Model Testing & Validation":
    st.markdown("### 🧪 Model Testing & Validation")
    st.write(
        "Upload 31 days of historical consumption and the following 7 days "
        "of actual readings. The selected model generates a seven-day forecast "
        "and compares it with the actual readings."
    )

    col1, col2 = st.columns(2)
    with col1:
        history_file = st.file_uploader(
            "Upload 31-day historical data", type=["csv"], key="validation_history"
        )
    with col2:
        actual_file = st.file_uploader(
            "Upload 7-day actual values", type=["csv"], key="validation_actual"
        )

    st.info("Both CSV files must contain: Date, Daily_Consumption_kWh")

    if history_file is not None and actual_file is not None:
        try:
            history_df = pd.read_csv(history_file)
            actual_df = pd.read_csv(actual_file)
            required = ["Date", "Daily_Consumption_kWh"]

            for frame, label in [(history_df, "History"), (actual_df, "Actual")]:
                if not all(c in frame.columns for c in required):
                    raise ValueError(f"{label} CSV must contain Date and Daily_Consumption_kWh.")

            history_df = history_df[required].copy()
            actual_df = actual_df[required].copy()

            for frame in [history_df, actual_df]:
                frame["Date"] = pd.to_datetime(frame["Date"], errors="coerce")
                frame["Daily_Consumption_kWh"] = pd.to_numeric(
                    frame["Daily_Consumption_kWh"], errors="coerce"
                )
                frame.replace([np.inf, -np.inf], np.nan, inplace=True)

            if history_df.isna().any().any() or actual_df.isna().any().any():
                raise ValueError("One or both CSV files contain invalid or missing values.")

            history_df = history_df.sort_values("Date").reset_index(drop=True)
            actual_df = actual_df.sort_values("Date").reset_index(drop=True)

            if len(history_df) != 31:
                raise ValueError("Please upload exactly 31 days of historical data.")
            if len(actual_df) != 7:
                raise ValueError("Please upload exactly 7 days of actual readings.")
            if history_df["Date"].duplicated().any() or actual_df["Date"].duplicated().any():
                raise ValueError("Duplicate dates found in one of the CSV files.")
            if (history_df["Daily_Consumption_kWh"] < 0).any() or (actual_df["Daily_Consumption_kWh"] < 0).any():
                raise ValueError("Consumption values cannot be negative.")

            expected_history = pd.date_range(history_df["Date"].iloc[0], periods=31, freq="D")
            if not np.array_equal(history_df["Date"].to_numpy(), expected_history.to_numpy()):
                raise ValueError("History file must contain 31 continuous daily dates.")

            expected_actual = pd.date_range(
                history_df["Date"].iloc[-1] + pd.Timedelta(days=1), periods=7, freq="D"
            )
            if not np.array_equal(actual_df["Date"].to_numpy(), expected_actual.to_numpy()):
                raise ValueError("Actual file must contain the 7 consecutive days immediately after the history file.")

            history_values = history_df["Daily_Consumption_kWh"].astype(float).tolist()
            last_history_date = history_df["Date"].iloc[-1]
            predictions = generate_forecast(history_values, last_history_date, forecasting_method)

            results = pd.DataFrame({
                "Date": actual_df["Date"],
                "Actual_kWh": actual_df["Daily_Consumption_kWh"].astype(float),
                "Predicted_kWh": predictions
            })
            results["Absolute_Error"] = (results["Actual_kWh"] - results["Predicted_kWh"]).abs()
            results["Percentage_Error"] = np.where(
                results["Actual_kWh"] != 0,
                results["Absolute_Error"] / results["Actual_kWh"] * 100,
                np.nan
            )

            mae = float(results["Absolute_Error"].mean())
            rmse = float(np.sqrt(np.mean((results["Actual_kWh"] - results["Predicted_kWh"]) ** 2)))
            mape = results["Percentage_Error"].mean()

            st.success(f"{forecasting_method} testing completed!")
            st.markdown("#### Model Performance")
            m1, m2, m3 = st.columns(3)
            m1.metric("MAE", f"{mae:.2f} kWh")
            m2.metric("RMSE", f"{rmse:.2f} kWh")
            m3.metric("MAPE", f"{mape:.2f}%" if pd.notna(mape) else "N/A")

            st.caption(
                "These metrics describe this particular seven-day forecast. "
                "They are not directly comparable with one-step-ahead Colab test metrics."
            )

            st.markdown("#### Actual vs Predicted Results")
            shown = results.copy()
            shown["Date"] = shown["Date"].dt.strftime("%Y-%m-%d")
            st.dataframe(shown.round(3), use_container_width=True, hide_index=True)

            st.markdown("#### Actual vs Predicted Graph")
            fig, ax = plt.subplots(figsize=(11, 4))
            ax.plot(results["Date"], results["Actual_kWh"], marker="o", linewidth=2, label="Actual Consumption")
            ax.plot(results["Date"], results["Predicted_kWh"], marker="o", linewidth=2, linestyle="--", label=f"{forecasting_method} Prediction")
            ax.set_xlabel("Date")
            ax.set_ylabel("Daily Consumption (kWh)")
            ax.grid(alpha=0.25)
            ax.legend()
            fig.autofmt_xdate()
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

            st.markdown("#### Daily Prediction Error")
            fig, ax = plt.subplots(figsize=(11, 3))
            ax.bar(results["Date"].dt.strftime("%d %b"), results["Absolute_Error"])
            ax.set_xlabel("Date")
            ax.set_ylabel("Absolute Error (kWh)")
            ax.grid(axis="y", alpha=0.2)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

            st.download_button(
                "⬇ Download Validation Results",
                data=results.to_csv(index=False).encode("utf-8"),
                file_name="model_validation_results.csv",
                mime="text/csv"
            )
        except Exception as e:
            st.error(f"Validation error: {e}")
    else:
        st.warning("Please upload both CSV files to start model validation.")
    st.stop()

# ---------------- NORMAL DASHBOARD UPLOAD ----------------
sample = pd.DataFrame({
    "Date": ["2020-01-01", "2020-01-02"],
    "Daily_Consumption_kWh": [12.5, 14.2]
})

col_upload, col_sample = st.columns([4, 1])
with col_upload:
    uploaded_file = st.file_uploader(
        "Upload historical daily consumption CSV",
        type=["csv"],
        label_visibility="collapsed",
        key="dashboard_upload"
    )
with col_sample:
    st.download_button(
        "⬇ Sample CSV",
        data=sample.to_csv(index=False),
        file_name="sample_data.csv",
        mime="text/csv",
        use_container_width=True
    )

if uploaded_file is None:
    st.info("Upload your CSV file to view the electricity dashboard.")
    st.markdown("#### Required CSV columns")
    st.code("Date, Daily_Consumption_kWh")
    st.stop()

# ---------------- PROCESS DATA ----------------
try:
    data = pd.read_csv(uploaded_file)
except Exception as e:
    st.error(f"Could not read CSV: {e}")
    st.stop()

required_cols = ["Date", "Daily_Consumption_kWh"]
if not all(c in data.columns for c in required_cols):
    st.error("CSV must contain Date and Daily_Consumption_kWh columns.")
    st.stop()

data = data[required_cols].copy()
data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
data["Daily_Consumption_kWh"] = pd.to_numeric(data["Daily_Consumption_kWh"], errors="coerce")
data = data.replace([np.inf, -np.inf], np.nan).dropna()
data = data.groupby("Date", as_index=False)["Daily_Consumption_kWh"].sum()
data = data.sort_values("Date").reset_index(drop=True)

if len(data) < 31:
    st.error("At least 31 days of historical data are required.")
    st.stop()
if (data["Daily_Consumption_kWh"] < 0).any():
    st.error("Consumption cannot be negative.")
    st.stop()

expected_dates = pd.date_range(data["Date"].min(), data["Date"].max(), freq="D")
if not np.array_equal(data["Date"].to_numpy(), expected_dates.to_numpy()):
    st.error("Your CSV has missing dates. Please upload continuous daily data.")
    st.stop()

# ---------------- GENERATE FORECAST ----------------
history = data["Daily_Consumption_kWh"].astype(float).tolist()
last_date = data["Date"].iloc[-1]

try:
    forecast_values = generate_forecast(history, last_date, forecasting_method)
    forecast_dates = pd.date_range(last_date + pd.Timedelta(days=1), periods=7, freq="D")
    forecast_df = pd.DataFrame({
        "Date": forecast_dates,
        "Predicted_Consumption_kWh": forecast_values
    })
    next_day = float(forecast_values[0])
except Exception as e:
    st.error(f"Prediction failed: {e}")
    st.stop()

weekly_total = float(forecast_df["Predicted_Consumption_kWh"].sum())
weekly_bill = weekly_total * tariff
daily_bill = next_day * tariff

# ---------------- TOP METRIC CARDS ----------------
st.markdown("### Dashboard Overview")
st.caption(f"Forecasting method: {forecasting_method}")

c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">⚡ Latest Consumption</div>
        <div class="metric-value">{history[-1]:.2f} <span style="font-size:15px">kWh</span></div>
        <div class="metric-note">Most recent uploaded day</div>
    </div>
    """, unsafe_allow_html=True)
with c2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">💡 Next-Day Prediction</div>
        <div class="metric-value">{next_day:.2f} <span style="font-size:15px">kWh</span></div>
        <div class="metric-note">{forecasting_method}</div>
    </div>
    """, unsafe_allow_html=True)
with c3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">🌱 Weekly Forecast</div>
        <div class="metric-value">{weekly_total:.2f} <span style="font-size:15px">kWh</span></div>
        <div class="metric-note">Upcoming 7 days</div>
    </div>
    """, unsafe_allow_html=True)

# ---------------- MAIN CHART ROW ----------------
left, right = st.columns([2.1, 1])
with left:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">📊 Total Electricity Consumption</div>', unsafe_allow_html=True)
    chart_data = data.tail(30)
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(chart_data["Date"].dt.strftime("%d %b"), chart_data["Daily_Consumption_kWh"], width=0.55)
    ax.set_ylabel("Consumption (kWh)")
    ax.set_xlabel("Date")
    ax.grid(axis="y", alpha=0.2)
    ax.tick_params(axis="x", rotation=45, labelsize=8)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">💰 Estimated Electricity Cost</div>', unsafe_allow_html=True)
    st.metric("Next-Day Cost", f"PKR {daily_bill:,.2f}")
    st.metric("7-Day Estimated Cost", f"PKR {weekly_bill:,.2f}")
    st.markdown("---")
    st.markdown("**Daily Forecast Cost**")
    for _, row in forecast_df.iterrows():
        cost = row["Predicted_Consumption_kWh"] * tariff
        st.write(f"{row['Date'].strftime('%d %b')} — PKR {cost:,.2f}")
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- BOTTOM CHART ROW ----------------
left2, right2 = st.columns([2.1, 1])
with left2:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">📈 Historical vs Forecast Consumption</div>', unsafe_allow_html=True)
    recent = data.tail(14)
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(recent["Date"], recent["Daily_Consumption_kWh"], marker="o", linewidth=2, label="Actual Consumption")
    ax.plot(forecast_df["Date"], forecast_df["Predicted_Consumption_kWh"], marker="o", linewidth=2, linestyle="--", label=f"{forecasting_method} Forecast")
    ax.axvline(last_date, linestyle=":", alpha=0.7)
    ax.set_ylabel("Consumption (kWh)")
    ax.set_xlabel("Date")
    ax.grid(alpha=0.2)
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.markdown('<div class="small-note">Actual values are historical; forecast values are model predictions.</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with right2:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">🔵 7-Day Consumption Distribution</div>', unsafe_allow_html=True)
    fig, ax = plt.subplots(figsize=(5, 4))
    values = forecast_df["Predicted_Consumption_kWh"]
    ax.pie(values, startangle=90, wedgeprops={"width": 0.38}, autopct="%1.0f%%", pctdistance=0.82)
    ax.text(0, 0, f"{weekly_total:.1f}\nkWh", ha="center", va="center", fontsize=15, fontweight="bold")
    ax.set_title("Forecast Share by Day")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- NAVIGATION CONTENT ----------------
st.divider()

if page == "Historical Data":
    st.markdown("### Historical Electricity Records")
    st.dataframe(data.sort_values("Date", ascending=False), use_container_width=True, hide_index=True)
    st.download_button(
        "Download Historical Data",
        data=data.to_csv(index=False),
        file_name="historical_consumption.csv",
        mime="text/csv"
    )

elif page == "Energy Forecast":
    st.markdown("### Next 7 Days Forecast")
    st.caption(f"Predictions generated using {forecasting_method}.")
    st.dataframe(forecast_df, use_container_width=True, hide_index=True)
    st.download_button(
        "Download Forecast",
        data=forecast_df.to_csv(index=False),
        file_name="electricity_forecast.csv",
        mime="text/csv"
    )

elif page == "Bill Estimation":
    st.markdown("### Electricity Bill Estimation")
    st.metric("Tariff", f"PKR {tariff:.2f} / kWh")
    st.metric("Next-Day Estimated Bill", f"PKR {daily_bill:,.2f}")
    st.metric("7-Day Estimated Bill", f"PKR {weekly_bill:,.2f}")
    st.info(
        "This is an indicative estimate. Actual electricity bills may include "
        "taxes, fixed charges and other adjustments."
    )

# ---------------- FOOTER ----------------
st.markdown("""
<hr>
<div style="text-align:center; color:#8491a2; padding:12px;">
    ⚡ Smart Electricity Consumption Predictor<br>
    Gradient Boosting & Random Forest Regression | Machine Learning Project
</div>
""", unsafe_allow_html=True)
=======
    weekly_bill = (
        forecast_df["Predicted_Consumption_kWh"].sum() * tariff
    )

    st.metric(
        "Estimated 7-Day Electricity Cost",
        f"PKR {weekly_bill:,.2f}"
    )
>>>>>>> 5c7b714eabf858220481e454a52c1c5c78f90eab
