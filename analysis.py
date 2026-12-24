import pandas as pd

# Read the actual orders dataset
df = pd.read_csv("orders.csv")

print("===== ZIPTO NIGHT OWL ANALYSIS =====")

print("\nFirst 5 records:")
print(df.head())

print("\nDataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nDataset Information:")
df.info()

print("\n===== DATA QUALITY CHECK =====")

# 1. Check duplicate orders
print("\nDuplicate order IDs:")
print(df["order_id"].duplicated().sum())

# 2. Check test orders
print("\nTest orders:")
print(df["is_test"].sum())

# 3. Check missing values
print("\nMissing values:")
print(df.isnull().sum())

# 4. Check order statuses
print("\nOrder statuses:")
print(df["status"].value_counts())

# 5. Check cities
print("\nCities:")
print(df["city"].value_counts())


print("\n===== DUPLICATE ORDER INVESTIGATION =====")

# Display duplicate order records
duplicates = df[df["order_id"].duplicated(keep=False)]

print("\nTotal duplicate records:")
print(len(duplicates))

print("\nFirst 10 duplicate records:")
print(duplicates.sort_values("order_id").head(10))

# Check whether duplicate rows are completely identical
print("\nCompletely identical rows:")
print(df.duplicated().sum())

# Count how many order IDs are repeated
print("\nRepeated order IDs:")
print(df["order_id"].value_counts()[lambda x: x > 1].head(10))



print("\n===== NON-IDENTICAL DUPLICATE ANALYSIS =====")

# Find duplicate IDs where records are not completely identical
duplicate_rows = df[
    df["order_id"].duplicated(keep=False)
].copy()

# Count unique versions of each repeated order
unique_versions = duplicate_rows.drop_duplicates()

print("\nUnique records among repeated order IDs:")
print(len(unique_versions))

# Find order IDs with different records
different_duplicates = (
    unique_versions.groupby("order_id").size()
)

different_duplicates = different_duplicates[
    different_duplicates > 1
]

print("\nOrder IDs having different records:")
print(len(different_duplicates))

# Display examples
print("\nExamples of different duplicate records:")
print(
    unique_versions[
        unique_versions["order_id"].isin(
            different_duplicates.head(10).index
        )
    ].sort_values("order_id").to_string(index=False)
)



print("\n===== SOURCE SYSTEM INVESTIGATION =====")

# Count records from each source
print("\nSource system counts:")
print(df["source_system"].value_counts())

# Examine source systems for repeated order IDs
duplicate_source = df[
    df["order_id"].duplicated(keep=False)
]

print("\nSource combinations for repeated orders:")
print(
    duplicate_source.groupby("order_id")["source_system"]
    .agg(lambda x: " + ".join(sorted(set(x))))
    .value_counts()
)

# Check whether repeated records have matching business values
check_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "gmv",
    "discount",
    "delivery_fee",
    "status"
]

print("\nRepeated IDs with conflicting business values:")
conflicts = (
    duplicate_source.groupby("order_id")[check_columns]
    .nunique()
    .gt(1)
    .any(axis=1)
)

print(conflicts.sum())





print("\n===== FINAL DUPLICATE VERIFICATION =====")

duplicate_rows = df[
    df["order_id"].duplicated(keep=False)
]

# Check all columns except source_system,
# city and created_at
columns_to_check = [
    "customer_id",
    "store_id",
    "rider_id",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promo_code",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

column_conflicts = (
    duplicate_rows.groupby("order_id")[columns_to_check]
    .nunique(dropna=False)
)

print("\nConflicts by column:")
print(column_conflicts.gt(1).sum())

print("\nTotal order IDs with any conflict:")
print(column_conflicts.gt(1).any(axis=1).sum())



print("\n===== STEP 1: DUPLICATE CLEANING =====")

# Keep original data unchanged
df_clean = df.copy()

# Give app records priority
df_clean["source_priority"] = (
    df_clean["source_system"].map({
        "app": 1,
        "legacy_pos": 2
    })
)

# Sort so app records come first
df_clean = df_clean.sort_values(
    "source_priority"
)

# Keep one record per order ID
df_clean = df_clean.drop_duplicates(
    subset="order_id",
    keep="first"
)

# Remove temporary column
df_clean = df_clean.drop(
    columns=["source_priority"]
)

print("\nOriginal rows:", len(df))
print("Cleaned rows:", len(df_clean))
print("Removed rows:", len(df) - len(df_clean))

print("\nRemaining duplicate order IDs:")
print(df_clean["order_id"].duplicated().sum())


print("\n===== STEP 2: REMOVE TEST ORDERS =====")

# Count test orders before removal
print("Test orders before cleaning:", df_clean["is_test"].sum())

# Keep only real orders
df_clean = df_clean[df_clean["is_test"] == False].copy()

print("Records after removing test orders:", len(df_clean))

print("Remaining test orders:", df_clean["is_test"].sum())



print("\n===== STEP 3: CITY NAME STANDARDIZATION =====")

# Convert city names to lowercase and remove extra spaces
df_clean["city"] = df_clean["city"].str.strip().str.lower()

# Standardize city names
city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",

    "mumbai": "Mumbai",
    "bombay": "Mumbai",

    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",

    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

df_clean["city"] = df_clean["city"].map(city_mapping)

print("\nStandardized city counts:")
print(df_clean["city"].value_counts())

print("\nUnique city names:")
print(df_clean["city"].unique())




print("\n===== STEP 4: TIMESTAMP INVESTIGATION =====")

print("\nTimestamp examples by source system:")

for source in df_clean["source_system"].unique():
    print(f"\nSource: {source}")

    sample = df_clean.loc[
        df_clean["source_system"] == source,
        "created_at"
    ].head(5)

    print(sample.to_string(index=False))

print("\nTimestamp format counts:")
print(df_clean.groupby("source_system")["created_at"].count())

print("\n===== STEP 4: TIMESTAMP INVESTIGATION =====")

for source in df_clean["source_system"].unique():

    print(f"\nSource system: {source}")

    sample = df_clean.loc[
        df_clean["source_system"] == source,
        "created_at"
    ].head(10)

    print(sample.to_string(index=False))

print("\n===== TIMESTAMP SUMMARY =====")

print(
    df_clean.groupby("source_system")["created_at"].count()
)



print("\n===== STEP 5: TIMESTAMP CONVERSION =====")

# Remove extra spaces
df_clean["created_at"] = df_clean["created_at"].str.strip()

# Separate records by source
app_mask = df_clean["source_system"] == "app"
legacy_mask = df_clean["source_system"] == "legacy_pos"

# Convert app timestamps (already in IST)
app_time = pd.to_datetime(
    df_clean.loc[app_mask, "created_at"],
    format="%m/%d/%Y %H:%M",
    errors="coerce"
).dt.tz_localize("Asia/Kolkata")

# Convert legacy timestamps from UTC to IST
legacy_time = pd.to_datetime(
    df_clean.loc[legacy_mask, "created_at"],
    utc=True,
    errors="coerce"
).dt.tz_convert("Asia/Kolkata")

# Create timezone-aware destination column
df_clean["created_at_ist"] = pd.Series(
    pd.NaT,
    index=df_clean.index,
    dtype="datetime64[ns, Asia/Kolkata]"
)

# Assign converted timestamps
df_clean.loc[app_mask, "created_at_ist"] = app_time
df_clean.loc[legacy_mask, "created_at_ist"] = legacy_time

# Verify conversion
print("\nConverted timestamp examples:")
print(
    df_clean[
        ["source_system", "created_at", "created_at_ist"]
    ].head(10)
)

print("\nMissing converted timestamps:")
print(df_clean["created_at_ist"].isna().sum())

print("\nTimestamp data type:")
print(df_clean["created_at_ist"].dtype)


print("\n===== STEP 6: TIME FEATURE EXTRACTION =====")

# Extract date
df_clean["order_date"] = df_clean["created_at_ist"].dt.date

# Extract hour
df_clean["order_hour"] = df_clean["created_at_ist"].dt.hour

# Extract day name
df_clean["order_day"] = df_clean["created_at_ist"].dt.day_name()

# Extract month
df_clean["order_month"] = df_clean["created_at_ist"].dt.month

# Display sample records
print("\nTime feature examples:")
print(
    df_clean[
        ["created_at_ist", "order_date", "order_hour",
         "order_day", "order_month"]
    ].head(10)
)

# Orders by hour
print("\nOrders by hour:")
print(df_clean["order_hour"].value_counts().sort_index())

# Orders by day
print("\nOrders by day:")
print(df_clean["order_day"].value_counts())

# Total records
print("\nTotal cleaned records:", len(df_clean))



print("\n===== STEP 7: MISSING VALUE INVESTIGATION =====")

# Check missing values
print("\nMissing values:")
print(df_clean.isnull().sum())

# Check missing delivery times by status
print("\nMissing delivery times by status:")
print(
    df_clean.groupby("status")["delivered_minutes"]
    .apply(lambda x: x.isnull().sum())
)

# Check order status counts
print("\nOrder status counts:")
print(df_clean["status"].value_counts())

# Check missing percentage
print("\nMissing value percentage:")
print((df_clean.isnull().sum() / len(df_clean) * 100).round(2))


print("\n===== STEP 8: BUSINESS METRICS =====")

# Calculate net order value after discount
df_clean["net_order_value"] = (
    df_clean["gmv"] - df_clean["discount"]
)

# Calculate delivery delay
df_clean["delivery_delay"] = (
    df_clean["delivered_minutes"] -
    df_clean["promised_minutes"]
)

# Identify late deliveries
df_clean["is_late"] = (
    df_clean["delivery_delay"] > 0
)

# Calculate delivery performance
delivered_orders = df_clean[
    df_clean["status"] == "DELIVERED"
]

print("\nTotal orders:", len(df_clean))

print("\nDelivered orders:", len(delivered_orders))

print(
    "Late deliveries:",
    delivered_orders["is_late"].sum()
)

print(
    "On-time delivery percentage:",
    round(
        (delivered_orders["delivery_delay"] <= 0).mean() * 100,
        2
    ), "%"
)

print(
    "Average delivery time:",
    round(delivered_orders["delivered_minutes"].mean(), 2),
    "minutes"
)

print(
    "Average promised time:",
    round(delivered_orders["promised_minutes"].mean(), 2),
    "minutes"
)

print(
    "\nTotal GMV:",
    round(df_clean["gmv"].sum(), 2)
)

print(
    "Total discounts:",
    round(df_clean["discount"].sum(), 2)
)

print(
    "Total net order value:",
    round(df_clean["net_order_value"].sum(), 2)
)




print("\n===== STEP 9: LATE-NIGHT OPERATIONS ANALYSIS =====")

# Official challenge definition:
# Night = 12:00 AM to 03:59 AM
# Day   = 04:00 AM to 11:59 PM

df["time_period"] = df["order_hour"].apply(
    lambda hour: "Night" if hour < 4 else "Day"
)

# Compare order volume
print("\nOrders by time period:")
print(df_clean["time_period"].value_counts())

# Analyze delivered orders only
delivered_df = df_clean[
    df_clean["status"] == "DELIVERED"
].copy()

# Group delivery metrics by time period
night_analysis = delivered_df.groupby("time_period").agg(
    total_delivered=("order_id", "count"),
    late_deliveries=("is_late", "sum"),
    average_delivery_time=("delivered_minutes", "mean"),
    average_promised_time=("promised_minutes", "mean"),
    total_gmv=("gmv", "sum"),
    total_discount=("discount", "sum")
)

# Calculate late delivery percentage
night_analysis["late_delivery_percentage"] = (
    night_analysis["late_deliveries"] /
    night_analysis["total_delivered"] * 100
)

print("\nDay vs Night delivery performance:")
print(night_analysis.round(2))

print("\nNight-time order percentage:")
print(
    round(
        (df_clean["time_period"] == "Night").mean() * 100,
        2
    ), "%"
)



print("\n===== STEP 10: CITY-WISE PERFORMANCE ANALYSIS =====")

# Analyze delivered orders only
city_df = df_clean[
    df_clean["status"] == "DELIVERED"
].copy()

# Group data city-wise
city_analysis = city_df.groupby("city").agg(
    total_delivered=("order_id", "count"),
    late_deliveries=("is_late", "sum"),
    average_delivery_time=("delivered_minutes", "mean"),
    average_promised_time=("promised_minutes", "mean"),
    total_gmv=("gmv", "sum"),
    total_discount=("discount", "sum")
)

# Calculate late delivery percentage
city_analysis["late_delivery_percentage"] = (
    city_analysis["late_deliveries"] /
    city_analysis["total_delivered"] * 100
)

# Display results
print("\nCity-wise delivery performance:")
print(city_analysis.round(2))

# Find city with highest and lowest late delivery percentage
print("\nCity with highest late delivery percentage:")
print(city_analysis["late_delivery_percentage"].idxmax())

print("\nCity with lowest late delivery percentage:")
print(city_analysis["late_delivery_percentage"].idxmin())

# Find city with maximum delivered orders
print("\nCity with maximum delivered orders:")
print(city_analysis["total_delivered"].idxmax())


print("\n===== OFFICIAL QUESTION 2: NET GMV BY CITY SINCE LAUNCH =====")

# Official night delivery launch date
launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# Select delivered original orders since launch
delivered_since_launch = df_clean[
    (df_clean["status"] == "DELIVERED") &
    (df_clean["created_at_ist"] >= launch_date)
].copy()

# Select refund records
refund_df = df_clean[
    df_clean["status"] == "REFUNDED"
].copy()

# Connect each refund to its original order
refund_df["original_id"] = refund_df["order_id"].str.replace(
    r"-R$", "", regex=True
)

# Calculate total refund GMV for each original order
refund_totals = refund_df.groupby("original_id").agg(
    refund_gmv=("gmv", "sum")
).reset_index()

# Merge refunds with original delivered orders
q2_df = delivered_since_launch.merge(
    refund_totals,
    left_on="order_id",
    right_on="original_id",
    how="left"
)

# Orders without refunds get zero refund value
q2_df["refund_gmv"] = q2_df["refund_gmv"].fillna(0)

# Refund GMV is already negative, so add it to original GMV
q2_df["net_gmv"] = q2_df["gmv"] + q2_df["refund_gmv"]

# Calculate city-wise Net GMV
q2_city_analysis = q2_df.groupby("city").agg(
    delivered_orders=("order_id", "count"),
    original_gmv=("gmv", "sum"),
    refund_gmv=("refund_gmv", "sum"),
    net_gmv=("net_gmv", "sum")
).sort_values("net_gmv", ascending=False)

print("\nQuestion 2: City-wise Net GMV since launch")
print(q2_city_analysis.round(2))

print("\nTotal Net GMV since launch:")
print(round(q2_df["net_gmv"].sum(), 2))



print("\n===== OFFICIAL QUESTION 3: NIGHT ORDER SHARE SINCE LAUNCH =====")

launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# Exclude refund adjustment rows because they are not new orders
orders_since_launch = df_clean[
    (df_clean["created_at_ist"] >= launch_date) &
    (df_clean["status"] != "REFUNDED")
].copy()

# Count total orders and night orders
total_orders_since_launch = len(orders_since_launch)

night_orders_since_launch = (
    orders_since_launch["time_period"] == "Night"
).sum()

# Calculate night order percentage
night_order_percentage = (
    night_orders_since_launch /
    total_orders_since_launch * 100
)

print("Total orders since launch:", total_orders_since_launch)
print("Night orders since launch:", night_orders_since_launch)
print("Day orders since launch:",
      total_orders_since_launch - night_orders_since_launch)

print("Night order percentage:",
      round(night_order_percentage, 2), "%")



print("\n===== OFFICIAL QUESTION 4: AVERAGE ORDER VALUE - NIGHT VS DAY =====")

launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# Select original orders since launch
q4_df = df_clean[
    (df_clean["created_at_ist"] >= launch_date) &
    (df_clean["status"] != "REFUNDED")
].copy()

# Calculate average GMV and order count by time period
q4_analysis = q4_df.groupby("time_period").agg(
    total_orders=("order_id", "count"),
    total_gmv=("gmv", "sum"),
    average_order_value=("gmv", "mean")
)

print("\nQuestion 4: Average Order Value - Night vs Day")
print(q4_analysis.round(2))

print("\nNight AOV:",
      round(q4_analysis.loc["Night", "average_order_value"], 2))

print("Day AOV:",
      round(q4_analysis.loc["Day", "average_order_value"], 2))



print("\n===== OFFICIAL QUESTION 5: ON-TIME DELIVERY % - NIGHT VS DAY =====")

launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

q5_df = df_clean[
    (df_clean["created_at_ist"] >= launch_date) &
    (df_clean["status"] == "DELIVERED")
].copy()

q5_df["is_on_time"] = (
    q5_df["delivered_minutes"] <= q5_df["promised_minutes"]
)

q5_analysis = q5_df.groupby("time_period").agg(
    total_delivered=("order_id", "count"),
    on_time_deliveries=("is_on_time", "sum")
)

q5_analysis["on_time_percentage"] = (
    q5_analysis["on_time_deliveries"] /
    q5_analysis["total_delivered"] * 100
).round(2)

print("\nQuestion 5: On-time delivery percentage")
print(q5_analysis)

print("\nNight on-time percentage:",
      q5_analysis.loc["Night", "on_time_percentage"], "%")

print("Day on-time percentage:",
      q5_analysis.loc["Day", "on_time_percentage"], "%")




print("\n===== STEP 11: RIDER PERFORMANCE ANALYSIS =====")

# Select delivered orders
rider_df = df_clean[
    df_clean["status"] == "DELIVERED"
].copy()

# Group delivery performance by rider
rider_analysis = rider_df.groupby("rider_id").agg(
    total_deliveries=("order_id", "count"),
    late_deliveries=("is_late", "sum"),
    average_delivery_time=("delivered_minutes", "mean"),
    average_promised_time=("promised_minutes", "mean")
)

# Calculate late delivery percentage
rider_analysis["late_delivery_percentage"] = (
    rider_analysis["late_deliveries"] /
    rider_analysis["total_deliveries"] * 100
)

print("\nTop 10 riders by delivery volume:")
print(
    rider_analysis.sort_values(
        by="total_deliveries",
        ascending=False
    ).head(10).round(2)
)

print("\nTop 10 riders with highest late delivery percentage:")
print(
    rider_analysis[
        rider_analysis["total_deliveries"] >= 30
    ].sort_values(
        by="late_delivery_percentage",
        ascending=False
    ).head(10).round(2)
)


print("\n===== STEP 12: STORE-WISE PERFORMANCE ANALYSIS =====")

# Select delivered orders
store_df = df_clean[
    df_clean["status"] == "DELIVERED"
].copy()

# Group by store
store_analysis = store_df.groupby("store_id").agg(
    total_deliveries=("order_id", "count"),
    late_deliveries=("is_late", "sum"),
    average_delivery_time=("delivered_minutes", "mean"),
    average_promised_time=("promised_minutes", "mean")
)

# Calculate late delivery percentage
store_analysis["late_delivery_percentage"] = (
    store_analysis["late_deliveries"] /
    store_analysis["total_deliveries"] * 100
)

print("\nTop 10 stores by delivery volume:")
print(
    store_analysis.sort_values(
        by="total_deliveries",
        ascending=False
    ).head(10).round(2)
)

print("\nTop 10 stores with highest late delivery percentage:")
print(
    store_analysis[
        store_analysis["total_deliveries"] >= 30
    ].sort_values(
        by="late_delivery_percentage",
        ascending=False
    ).head(10).round(2)
)



print("\n===== STEP 13: PEAK-HOUR PERFORMANCE ANALYSIS =====")

# Select delivered orders
hour_df = df_clean[
    df_clean["status"] == "DELIVERED"
].copy()

# Group by order hour
hour_analysis = hour_df.groupby("order_hour").agg(
    total_deliveries=("order_id", "count"),
    late_deliveries=("is_late", "sum"),
    average_delivery_time=("delivered_minutes", "mean"),
    average_promised_time=("promised_minutes", "mean")
)

# Calculate late delivery percentage
hour_analysis["late_delivery_percentage"] = (
    hour_analysis["late_deliveries"] /
    hour_analysis["total_deliveries"] * 100
)

print("\nHourly delivery performance:")
print(hour_analysis.round(2))

print("\nTop 5 busiest delivery hours:")
print(
    hour_analysis.sort_values(
        by="total_deliveries",
        ascending=False
    ).head(5).round(2)
)

print("\nTop 5 hours with highest late delivery percentage:")
print(
    hour_analysis.sort_values(
        by="late_delivery_percentage",
        ascending=False
    ).head(5).round(2)
)

print("\n===== STEP 14: DELIVERY DELAY ANALYSIS =====")

# Select delivered orders
delay_df = df_clean[
    df_clean["status"] == "DELIVERED"
].copy()

# Calculate delivery delay
delay_df["delivery_delay"] = (
    delay_df["delivered_minutes"] -
    delay_df["promised_minutes"]
)

# Categorize delivery delays
def categorize_delay(delay):
    if delay <= 0:
        return "On Time"
    elif delay <= 5:
        return "1-5 Minutes Late"
    elif delay <= 10:
        return "6-10 Minutes Late"
    else:
        return "More than 10 Minutes Late"

delay_df["delay_category"] = (
    delay_df["delivery_delay"].apply(categorize_delay)
)

# Count orders in each category
print("\nDelivery delay categories:")
print(
    delay_df["delay_category"].value_counts()
)

# Calculate delay percentages
print("\nDelivery delay percentages:")
print(
    (delay_df["delay_category"].value_counts(normalize=True) * 100)
    .round(2)
)

# Average delay among late deliveries only
late_df = delay_df[delay_df["delivery_delay"] > 0]

print("\nAverage delay among late deliveries:")
print(round(late_df["delivery_delay"].mean(), 2), "minutes")

print("\nMaximum delivery delay:")
print(round(delay_df["delivery_delay"].max(), 2), "minutes")


print("\n===== STEP 15: CUSTOMER BEHAVIOUR ANALYSIS =====")

# Consider delivered orders only
customer_df = df_clean[
    df_clean["status"] == "DELIVERED"
].copy()

# Count orders placed by each customer
customer_analysis = customer_df.groupby("customer_id").agg(
    total_orders=("order_id", "count"),
    total_spending=("net_order_value", "sum"),
    average_order_value=("net_order_value", "mean")
)

# Total unique customers
print("\nTotal unique customers:")
print(customer_analysis.shape[0])

# Top 10 customers by order volume
print("\nTop 10 customers by order volume:")
print(
    customer_analysis.sort_values(
        by="total_orders",
        ascending=False
    ).head(10).round(2)
)

# Identify repeat customers
repeat_customers = customer_analysis[
    customer_analysis["total_orders"] > 1
]

# Identify one-time customers
one_time_customers = customer_analysis[
    customer_analysis["total_orders"] == 1
]

print("\nTotal repeat customers:")
print(len(repeat_customers))

print("\nTotal one-time customers:")
print(len(one_time_customers))

# Repeat customer percentage
repeat_percentage = (
    len(repeat_customers) /
    len(customer_analysis) * 100
)

print("\nRepeat customer percentage:")
print(round(repeat_percentage, 2), "%")

# Average orders per customer
print("\nAverage orders per customer:")
print(round(customer_analysis["total_orders"].mean(), 2))


print("\n===== STEP 16: DISCOUNT AND PROMOTIONAL ANALYSIS =====")

# Consider delivered orders
promo_df = df_clean[
    df_clean["status"] == "DELIVERED"
].copy()

# Identify discounted and non-discounted orders
promo_df["discount_status"] = promo_df["discount"].apply(
    lambda x: "Discounted" if x > 0 else "No Discount"
)

# Count discounted and non-discounted orders
print("\nDiscount status:")
print(promo_df["discount_status"].value_counts())

# Calculate discount metrics
print("\nTotal discount amount:")
print(round(promo_df["discount"].sum(), 2))

print("\nAverage discount per delivered order:")
print(round(promo_df["discount"].mean(), 2))

print("\nAverage discount on discounted orders:")
print(
    round(
        promo_df.loc[
            promo_df["discount"] > 0, "discount"
        ].mean(),
        2
    )
)

# Calculate discount percentage of GMV
discount_percentage = (
    promo_df["discount"].sum() /
    promo_df["gmv"].sum() * 100
)

print("\nDiscount as percentage of GMV:")
print(round(discount_percentage, 2), "%")

# Compare order value
print("\nAverage order value comparison:")
print(
    promo_df.groupby("discount_status")["net_order_value"]
    .mean()
    .round(2)
)


print("\n===== STEP 17: ORDER STATUS ANALYSIS =====")

# Count orders by status
status_analysis = df_clean["status"].value_counts()

print("\nOrder status counts:")
print(status_analysis)

# Calculate status percentages
status_percentage = (
    df_clean["status"].value_counts(normalize=True) * 100
)

print("\nOrder status percentages:")
print(status_percentage.round(2))

# Calculate individual status totals
total_orders = len(df_clean)

delivered_count = (df_clean["status"] == "DELIVERED").sum()
cancelled_count = (df_clean["status"] == "CANCELLED").sum()
refunded_count = (df_clean["status"] == "REFUNDED").sum()

print("\nTotal orders:", total_orders)
print("Delivered orders:", delivered_count)
print("Cancelled orders:", cancelled_count)
print("Refunded orders:", refunded_count)

# Calculate cancellation and refund rates
print("\nCancellation rate:")
print(round(cancelled_count / total_orders * 100, 2), "%")

print("\nRefund rate:")
print(round(refunded_count / total_orders * 100, 2), "%")

print("\nSuccessful delivery rate:")
print(round(delivered_count / total_orders * 100, 2), "%")



print("\n===== STEP 18: BUSINESS RECOMMENDATIONS =====")

recommendations = [
    "1. Reduce late deliveries by investigating high-delay stores and improving rider handover.",
    "2. Increase rider availability during evening peak hours (5 PM to 9 PM).",
    "3. Review rider workload, delivery routes and store waiting times.",
    "4. Improve customer retention through loyalty rewards and personalized offers.",
    "5. Optimize promotional discounts using incremental sales and contribution margin analysis."
]

for recommendation in recommendations:
    print(recommendation)

print("\nBusiness recommendations generated successfully!")


import matplotlib.pyplot as plt
import os

print("\n===== STEP 19: DATA VISUALIZATION =====")

# Create folder for charts
os.makedirs("charts", exist_ok=True)

# 1. City-wise late delivery percentage
plt.figure(figsize=(9, 5))

city_analysis["late_delivery_percentage"].plot(
    kind="bar",
    title="City-wise Late Delivery Percentage"
)

plt.ylabel("Late Delivery (%)")
plt.xlabel("City")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("charts/01_city_performance.png")
plt.close()


# 2. Day vs Night performance
plt.figure(figsize=(7, 5))

night_analysis["late_delivery_percentage"].plot(
    kind="bar",
    title="Day vs Night Late Delivery Percentage"
)

plt.ylabel("Late Delivery (%)")
plt.xlabel("Time Period")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("charts/02_day_vs_night.png")
plt.close()


# 3. Hourly delivery performance
plt.figure(figsize=(10, 5))

hour_analysis["total_deliveries"].plot(
    kind="line",
    marker="o",
    title="Hourly Delivery Volume"
)

plt.ylabel("Total Deliveries")
plt.xlabel("Hour of Day")
plt.grid(True)
plt.tight_layout()
plt.savefig("charts/03_hourly_performance.png")
plt.close()


# 4. Customer behaviour
plt.figure(figsize=(7, 5))

plt.pie(
    [len(repeat_customers), len(one_time_customers)],
    labels=["Repeat Customers", "One-Time Customers"],
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Customer Behaviour")
plt.tight_layout()
plt.savefig("charts/04_customer_behaviour.png")
plt.close()


# 5. Order status distribution
plt.figure(figsize=(7, 5))

status_analysis.plot(
    kind="pie",
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Order Status Distribution")
plt.ylabel("")
plt.tight_layout()
plt.savefig("charts/05_order_status.png")
plt.close()


# 6. Discount analysis
plt.figure(figsize=(7, 5))

promo_df.groupby("discount_status")["net_order_value"].mean().plot(
    kind="bar",
    title="Average Net Order Value by Discount Status"
)

plt.ylabel("Average Net Order Value (₹)")
plt.xlabel("Discount Status")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("charts/06_discount_analysis.png")
plt.close()


print("\nAll 6 charts created successfully!")
print("Charts saved inside the charts folder.")

import pandas as pd
import json

print("\n===== COST FILE INSPECTION =====")

print("\n1. Rider cost by hour:")
rider_cost = pd.read_csv("cost_rider_by_hour.csv")
print(rider_cost.head(30))
print("\nColumns:", rider_cost.columns.tolist())

print("\n2. Cost sheet JSON:")
with open("cost_sheet.json", "r") as file:
    cost_data = json.load(file)

print(json.dumps(cost_data, indent=4))

print("\n3. Store details:")
stores = pd.read_csv("stores.csv")
print(stores.head(30))
print("\nColumns:", stores.columns.tolist())

print("\n===== OFFICIAL QUESTION 6: CONTRIBUTION MARGIN PER ORDER =====")

# 1. Launch date
launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# 2. Select delivered orders since launch
q6_orders = df_clean[
    (df_clean["status"] == "DELIVERED") &
    (df_clean["created_at_ist"] >= launch_date)
].copy()

# 3. Link refund adjustments to original orders
refund_df = df_clean[
    df_clean["status"] == "REFUNDED"
].copy()

refund_df["original_id"] = refund_df["order_id"].str.replace(
    r"-R$", "", regex=True
)

refund_totals = refund_df.groupby("original_id").agg(
    refund_gmv=("gmv", "sum")
).reset_index()

q6_orders = q6_orders.merge(
    refund_totals,
    left_on="order_id",
    right_on="original_id",
    how="left"
)

q6_orders["refund_gmv"] = q6_orders["refund_gmv"].fillna(0)

q6_orders["net_revenue"] = (
    0.22 * (
        q6_orders["gmv"] - q6_orders["discount"]
    )
    + q6_orders["delivery_fee"]
)

# 5. Add rider cost using the order hour
q6_orders = q6_orders.merge(
    rider_cost,
    left_on="order_hour",
    right_on="hour",
    how="left"
)

# 6. Calculate contribution before night store cost
q6_orders["contribution_before_store_cost"] = (
    q6_orders["net_revenue"]
    - q6_orders["rider_cost_per_order"]
    - 7.0
)

# 7. Calculate total night store cost
night_enabled_stores = stores[
    stores["night_enabled"] == True
]

last_order_date = q6_orders["created_at_ist"].max().date()

all_nights = pd.date_range(
    start="2026-09-28",
    end=last_order_date,
    freq="D"
)

total_night_store_cost = (
    len(night_enabled_stores)
    * len(all_nights)
    * 2300
)

# 8. Calculate contribution margin by time period
q6_analysis = q6_orders.groupby("time_period").agg(
    total_orders=("order_id", "count"),
    total_net_revenue=("net_revenue", "sum"),
    total_rider_cost=("rider_cost_per_order", "sum"),
    total_packaging_cost=("order_id", "count"),
    contribution_before_store_cost=(
        "contribution_before_store_cost", "sum"
    )
)

q6_analysis["total_packaging_cost"] *= 7.0
#STEP 9
q6_analysis["night_store_cost"] = 0.0
q6_analysis.loc["Night", "night_store_cost"] = (
    total_night_store_cost
)

q6_analysis["total_contribution_margin"] = (
    q6_analysis["contribution_before_store_cost"]
    - q6_analysis["night_store_cost"]
)

q6_analysis["contribution_margin_per_order"] = (
    q6_analysis["total_contribution_margin"]
    / q6_analysis["total_orders"]
).round(2)

print("\nQuestion 6: Contribution margin per order")
print(q6_analysis)

print("\nNight-enabled stores:", len(night_enabled_stores))
print("Total calendar nights:", len(all_nights))
print("Total night store cost: ₹", total_night_store_cost)

print(
    "\nNight contribution margin per order: ₹",
    q6_analysis.loc["Night", "contribution_margin_per_order"]
)

print(
    "Day contribution margin per order: ₹",
    q6_analysis.loc["Day", "contribution_margin_per_order"]
)

print("\n===== Q6 STORE VALIDATION =====")

q6_check = q6_orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

night_check = q6_check[
    q6_check["time_period"] == "Night"
]

print("\nNight orders by store availability:")
print(
    night_check.groupby("night_enabled")["order_id"].count()
)

print("\nNight orders from non-enabled stores:")
print(
    night_check[night_check["night_enabled"] == False]
    ["order_id"].count()
)


print("\n===== Q6 COLUMN CHECK =====")
print(q6_orders.columns.tolist())

# ==================================================
# QUESTION 7: CITY WITH MOST NEGATIVE NIGHT CONTRIBUTION
# ==================================================

print("\n===== QUESTION 7: CITY NIGHT CONTRIBUTION =====")

# Select night orders
city_night = q6_orders[
    q6_orders["time_period"] == "Night"
].copy()

# Calculate city-wise contribution before store cost
city_result = city_night.groupby("city").agg(
    total_orders=("order_id", "count"),
    contribution_before_store_cost=(
        "contribution_before_store_cost", "sum"
    )
)

# Count night-enabled stores in each city
night_stores = stores[
    stores["night_enabled"] == True
]

store_counts = night_stores.groupby("city")["store_id"].count()

# Calculate fixed store costs for 56 nights
city_result["night_store_cost"] = (
    store_counts.reindex(city_result.index, fill_value=0)
    * 56 * 2300
)

# Final contribution
city_result["total_contribution"] = (
    city_result["contribution_before_store_cost"]
    - city_result["night_store_cost"]
)

city_result["contribution_per_order"] = (
    city_result["total_contribution"]
    / city_result["total_orders"]
)

print("\nCity-wise night contribution margin:")
print(city_result.sort_values("contribution_per_order"))

print("\nCity with most negative contribution margin:")
print(city_result["contribution_per_order"].idxmin())

# QUESTION 8: NIGHT REPEAT RATE

print("\n===== QUESTION 8: NIGHT REPEAT RATE =====")

q8_orders = orders_since_launch[
    orders_since_launch["time_period"] == "Night"
].copy()

customer_night_orders = q8_orders.groupby(
    "customer_id"
).size()

total_night_customers = len(customer_night_orders)
repeat_night_customers = (customer_night_orders >= 2).sum()

repeat_rate = (
    repeat_night_customers / total_night_customers * 100
)

print("Customers with at least one night order:", total_night_customers)
print("Customers with 2 or more night orders:", repeat_night_customers)
print("Night repeat rate:", round(repeat_rate, 2), "%")

# ==================================================
# QUESTION 9: REFUND RATE - NIGHT VS DAY
# ==================================================

print("\n===== QUESTION 9: REFUND RATE =====")

# Use original orders since launch
q9_orders = orders_since_launch.copy()

# Connect refund amounts to original orders
refund_lookup = refund_totals.set_index(
    "original_id"
)["refund_gmv"]

q9_orders["refunded_gmv"] = (
    q9_orders["order_id"]
    .map(refund_lookup)
    .fillna(0)
    .abs()
)

# Calculate day and night refund rates
q9_result = q9_orders.groupby("time_period").agg(
    total_gmv=("gmv", "sum"),
    refunded_gmv=("refunded_gmv", "sum")
)

q9_result["refund_rate_percentage"] = (
    q9_result["refunded_gmv"]
    / q9_result["total_gmv"] * 100
)

print("\nDay vs Night Refund Analysis:")
print(q9_result.round(2))




# ==================================================
# QUESTION 10: DUPLICATE ORDER ROWS REMOVED
# ==================================================

print("\n===== QUESTION 10: DUPLICATE ORDER ROWS REMOVED =====")

# Count duplicate order IDs in the original dataset
duplicate_rows_removed = df.duplicated(
    subset=["order_id"]
).sum()

print("Original rows:", len(df))
print("Duplicate rows removed:", duplicate_rows_removed)
print("Unique order IDs:", df["order_id"].nunique())


# ==================================================
# QUESTION 11: RAW ROWS WITH UTC TIMESTAMPS
# ==================================================

print("\n===== QUESTION 11: RAW ROWS WITH UTC TIMESTAMPS =====")

utc_rows = (
    df["created_at"]
    .astype(str)
    .str.contains(r"Z$|[+]00:00$", regex=True)
    .sum()
)

print("Total raw rows:", len(df))
print("Rows with UTC timestamps:", utc_rows)



# ==================================================
# QUESTION 12: FREE DELIVERY EXPERIMENT ANALYSIS
# ==================================================

print("\n===== QUESTION 12: EXPERIMENT ANALYSIS =====")

# Load experiment assignment data
experiment = pd.read_csv("experiment_assignment.csv")

# Check available columns
print("\nExperiment columns:")
print(experiment.columns.tolist())

print("\nFirst 5 rows:")
print(experiment.head())



# ==================================================
# QUESTION 12: EXPERIMENT ANALYSIS
# ==================================================

print("\n===== QUESTION 12: EXPERIMENT ANALYSIS =====")

# Count night orders for each customer since launch
night_customer_orders = (
    orders_since_launch[
        orders_since_launch["time_period"] == "Night"
    ]
    .groupby("customer_id")
    .size()
    .reset_index(name="night_orders")
)

# Include every assigned customer, including customers with zero night orders
experiment_analysis = experiment.merge(
    night_customer_orders,
    on="customer_id",
    how="left"
)

experiment_analysis["night_orders"] = (
    experiment_analysis["night_orders"].fillna(0)
)

# Calculate average night orders per assigned user
experiment_result = experiment_analysis.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "count"),
    total_night_orders=("night_orders", "sum"),
    night_orders_per_user=("night_orders", "mean")
)

print("\nExperiment Results:")
print(experiment_result.round(4))

# Calculate percentage lift
free_delivery = experiment_result.loc[
    "free_delivery", "night_orders_per_user"
]

control = experiment_result.loc[
    "control", "night_orders_per_user"
]

lift = ((free_delivery - control) / control) * 100

print("\nPercentage Lift:", round(lift, 2), "%")
