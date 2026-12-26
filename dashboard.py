
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Zipto NightOwl Dashboard",
    page_icon="🌙",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

# --------------------------------------------------
# LOAD AND CLEAN DATA
# --------------------------------------------------

@st.cache_data
def load_data(uploaded_file):

    df = pd.read_csv(uploaded_file)

    # Remove duplicate order IDs
    df = df.drop_duplicates(
        subset="order_id",
        keep="first"
    ).copy()

    # Remove test orders
    df["is_test"] = (
        df["is_test"]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin(["true", "1", "yes"])
    )

    df = df[df["is_test"] == False].copy()

    # Create timezone-aware IST timestamp column
    df["created_at_ist"] = pd.Series(
        pd.NaT,
        index=df.index,
        dtype="datetime64[ns, Asia/Kolkata]"
    )

    # APP timestamps are already in IST
    app_mask = (
        df["source_system"]
        .astype(str)
        .str.lower()
        .eq("app")
    )

    app_dates = pd.to_datetime(
        df.loc[app_mask, "created_at"],
        errors="coerce"
    )

    df.loc[app_mask, "created_at_ist"] = (
        app_dates.dt.tz_localize(
            "Asia/Kolkata",
            ambiguous="NaT",
            nonexistent="NaT"
        )
    )

    # LEGACY POS timestamps are UTC
    legacy_mask = (
        df["source_system"]
        .astype(str)
        .str.lower()
        .eq("legacy_pos")
    )

    legacy_dates = pd.to_datetime(
        df.loc[legacy_mask, "created_at"],
        utc=True,
        errors="coerce"
    )

    df.loc[legacy_mask, "created_at_ist"] = (
        legacy_dates.dt.tz_convert("Asia/Kolkata")
    )

    # Remove invalid timestamps
    df = df.dropna(
        subset=["created_at_ist"]
    ).copy()

    # Extract date and hour
    df["order_date"] = df["created_at_ist"].dt.date
    df["order_hour"] = df["created_at_ist"].dt.hour

    # Day and Night classification
    # Day and Night classification
    df["time_period"] = df["order_hour"].apply(
    lambda hour: "Night" if hour < 4 else "Day"
)
    

    # Standardize city names
    df["city"] = (
    df["city"]
    .astype(str)
    .str.strip()
    .str.lower()
    .replace({
        "bengaluru": "Bengaluru",
        "bangalore": "Bengaluru",
        "blr": "Bengaluru",

        "mumbai": "Mumbai",
        "bombay": "Mumbai",

        "gurugram": "Gurugram",
        "gurgaon": "Gurugram",

        "hyderabad": "Hyderabad",
        "hyd": "Hyderabad"
    })
    )
    # Convert numerical columns safely
    numeric_columns = [
        "gmv",
        "discount",
        "delivery_fee",
        "promised_minutes",
        "delivered_minutes"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    return df


st.title("🌙 Zipto NightOwl Business Dashboard")

st.info("""
### Why is CSV upload required?

The Zipto NightOwl dashboard uses the original challenge
dataset to calculate business metrics, generate charts,
and analyse day-versus-night performance.

The dataset is kept separate from the dashboard application
and GitHub repository to keep deployment lightweight.

### How to use the dashboard

1. Download the original orders.csv dataset.
2. Upload the file using the option below.
3. Wait for the data to process.
4. Explore the interactive charts, filters and business insights.

**Dataset:** [Download orders.csv](https://drive.google.com/file/d/1Fh3ERyXX4IXI5-XT8Qx4qyo5lNaJOJ9b/view?usp=sharing)

""", icon="ℹ️")

uploaded_file = st.file_uploader(
    "Upload Zipto orders.csv",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Please upload the orders.csv file to view the dashboard.")
    st.stop()

df = load_data(uploaded_file)

# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("🌙 Zipto NightOwl Business Dashboard")

st.caption(
    "16-week business performance | "
    "Day vs Night analysis | Business insights"
)

st.divider()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("📊 Dashboard Filters")

st.sidebar.write(
    "Explore business performance by city and time period."
)

cities = ["All"] + sorted(
    df["city"].dropna().unique().tolist()
)

selected_city = st.sidebar.selectbox(
    "Select City",
    cities
)

period = st.sidebar.selectbox(
    "Select Period",
    ["All", "Day", "Night"]
)

filtered = df.copy()

if selected_city != "All":
    filtered = filtered[
        filtered["city"] == selected_city
    ]

if period != "All":
    filtered = filtered[
        filtered["time_period"] == period
    ]

# --------------------------------------------------
# KEY BUSINESS METRICS
# --------------------------------------------------

st.subheader("📌 Key Business Metrics")

delivered = filtered[
    filtered["status"] == "DELIVERED"
].copy()

total_orders = len(filtered)

delivered_count = len(delivered)

total_gmv = delivered["gmv"].sum()

average_order_value = delivered["gmv"].mean()

# On-time delivery percentage
valid_delivery = delivered.dropna(
    subset=["delivered_minutes", "promised_minutes"]
)

if len(valid_delivery) > 0:
    on_time_count = (
        valid_delivery["delivered_minutes"]
        <= valid_delivery["promised_minutes"]
    ).sum()

    on_time_percentage = (
        on_time_count / len(valid_delivery)
    ) * 100
else:
    on_time_percentage = 0

# Night order share among all filtered original orders
night_orders = filtered[
    filtered["time_period"] == "Night"
]

night_order_share = (
    len(night_orders) / total_orders * 100
    if total_orders > 0
    else 0
)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Orders",
    f"{total_orders:,}"
)

c2.metric(
    "Delivered Orders",
    f"{delivered_count:,}"
)

c3.metric(
    "Delivered GMV",
    f"₹{total_gmv:,.0f}"
)

c4.metric(
    "Average Order Value",
    f"₹{average_order_value:,.2f}"
    if pd.notna(average_order_value)
    else "₹0.00"
)

c5, c6 = st.columns(2)

c5.metric(
    "On-Time Delivery",
    f"{on_time_percentage:.2f}%"
)

c6.metric(
    "Night Order Share",
    f"{night_order_share:.2f}%"
)

st.divider()

# --------------------------------------------------
# CITY PERFORMANCE
# --------------------------------------------------

st.subheader("🏙️ City Performance")

city_data = (
    delivered.groupby("city")
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum")
    )
    .reset_index()
)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        city_data,
        x="city",
        y="orders",
        title="Delivered Orders by City",
        text_auto=True,
        color="city"
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title="City",
        yaxis_title="Delivered Orders"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with col2:

    fig = px.bar(
        city_data,
        x="city",
        y="gmv",
        title="Delivered GMV by City",
        text_auto=".2s",
        color="city"
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title="City",
        yaxis_title="GMV (₹)"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# --------------------------------------------------
# DAY VS NIGHT PERFORMANCE
# --------------------------------------------------

st.subheader("🌞 Day vs 🌙 Night Performance")

period_data = (
    delivered.groupby("time_period")
    .agg(
        orders=("order_id", "count"),
        average_gmv=("gmv", "mean"),
        average_delivery=("delivered_minutes", "mean")
    )
    .reindex(["Day", "Night"])
    .reset_index()
)

col3, col4 = st.columns(2)

with col3:

    fig = px.bar(
        period_data,
        x="time_period",
        y="orders",
        title="Delivered Orders: Day vs Night",
        text_auto=True,
        color="time_period",
        color_discrete_map={
            "Day": "#E69F00",
            "Night": "#2878B5"
        }
    )

    fig.update_layout(
        xaxis_title="Time Period",
        yaxis_title="Delivered Orders",
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with col4:

    fig = px.bar(
        period_data,
        x="time_period",
        y="average_delivery",
        title="Average Delivery Time",
        text_auto=".2f",
        color="time_period",
        color_discrete_map={
            "Day": "#E69F00",
            "Night": "#2878B5"
        }
    )

    fig.update_layout(
        xaxis_title="Time Period",
        yaxis_title="Minutes",
        showlegend=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# --------------------------------------------------
# HOURLY ORDER TREND
# --------------------------------------------------

st.subheader("⏰ Hourly Order Trend")

hourly = (
    filtered.groupby("order_hour")
    .size()
    .reindex(range(24), fill_value=0)
    .reset_index(name="orders")
)

hourly.columns = ["order_hour", "orders"]

fig = px.line(
    hourly,
    x="order_hour",
    y="orders",
    markers=True,
    title="Order Volume Across 24 Hours",
    labels={
        "order_hour": "Hour of Day (IST)",
        "orders": "Number of Orders"
    }
)

fig.update_layout(
    xaxis=dict(
        tickmode="linear",
        dtick=1
    )
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# --------------------------------------------------
# ORDER STATUS DISTRIBUTION
# --------------------------------------------------

st.subheader("📦 Order Status Distribution")

status_data = (
    filtered["status"]
    .value_counts()
    .reset_index()
)

status_data.columns = [
    "status",
    "orders"
]

fig = px.pie(
    status_data,
    names="status",
    values="orders",
    hole=0.4,
    title="Order Status Breakdown"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# --------------------------------------------------
# DETAILED ORDER DATA
# --------------------------------------------------

st.subheader("📋 Detailed Order Data")

st.caption(
    f"Showing up to 500 records out of "
    f"{len(filtered):,} filtered orders."
)

st.dataframe(
    filtered.head(500),
    use_container_width=True
)

# Download filtered data
csv_data = filtered.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Data",
    data=csv_data,
    file_name="zipto_filtered_orders.csv",
    mime="text/csv"
)

st.divider()

st.caption(
    "Zipto NightOwl | Data Analytics Project | "
    "Prepared for Business Decision-Making"
)
