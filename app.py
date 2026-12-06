import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Online Retail Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Online Retail Sales & Customer Analytics")

st.caption(
    "Interactive analysis of online retail transactions "
    "from December 2010 to December 2011."
)


# --------------------------------------------------
# LOAD AND CLEAN DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    df = pd.read_excel("Online Retail.xlsx")

    # Remove duplicate transactions
    df = df.drop_duplicates()

    # Remove cancellations
    df = df[
        ~df["InvoiceNo"]
        .astype(str)
        .str.startswith("C")
    ]

    # Keep valid sales
    df = df[
        (df["Quantity"] > 0) &
        (df["UnitPrice"] > 0)
    ]

    # Product analysis requires descriptions
    df = df.dropna(
        subset=["Description"]
    )

    # Date
    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"]
    )

    # Revenue
    df["Revenue"] = (
        df["Quantity"] *
        df["UnitPrice"]
    )

    return df


df = load_data()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Filters")

min_date = df["InvoiceDate"].min().date()
max_date = df["InvoiceDate"].max().date()

date_range = st.sidebar.date_input(
    "Transaction Date",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

countries = sorted(
    df["Country"]
    .dropna()
    .unique()
)

selected_countries = st.sidebar.multiselect(
    "Country",
    options=countries,
    default=[]
)

products = sorted(
    df["Description"]
    .dropna()
    .unique()
)

selected_products = st.sidebar.multiselect(
    "Product",
    options=products,
    default=[]
)


# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered_df = df.copy()

if len(date_range) == 2:

    start_date = pd.Timestamp(date_range[0])
    end_date = (
        pd.Timestamp(date_range[1])
        + pd.Timedelta(days=1)
    )

    filtered_df = filtered_df[
        (filtered_df["InvoiceDate"] >= start_date) &
        (filtered_df["InvoiceDate"] < end_date)
    ]


if selected_countries:

    filtered_df = filtered_df[
        filtered_df["Country"]
        .isin(selected_countries)
    ]


if selected_products:

    filtered_df = filtered_df[
        filtered_df["Description"]
        .isin(selected_products)
    ]


# --------------------------------------------------
# NO-DATA CHECK
# --------------------------------------------------

if filtered_df.empty:

    st.warning(
        "No transactions match the selected filters."
    )

    st.stop()


# --------------------------------------------------
# KPIs
# --------------------------------------------------

total_revenue = filtered_df["Revenue"].sum()

total_orders = (
    filtered_df["InvoiceNo"].nunique()
)

total_customers = (
    filtered_df["CustomerID"].nunique()
)

average_order_value = (
    total_revenue / total_orders
    if total_orders > 0
    else 0
)


st.subheader("Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"£{total_revenue:,.2f}"
)

col2.metric(
    "Orders",
    f"{total_orders:,}"
)

col3.metric(
    "Customers",
    f"{total_customers:,}"
)

col4.metric(
    "Average Order Value",
    f"£{average_order_value:,.2f}"
)


# --------------------------------------------------
# MONTHLY REVENUE
# --------------------------------------------------

monthly_df = filtered_df.copy()

monthly_df["Month"] = (
    monthly_df["InvoiceDate"]
    .dt.to_period("M")
    .astype(str)
)

monthly_revenue = (
    monthly_df
    .groupby(
        "Month",
        as_index=False
    )["Revenue"]
    .sum()
)

fig_month = px.line(
    monthly_revenue,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly Revenue Trend",
    labels={
        "Month": "Month",
        "Revenue": "Revenue (£)"
    }
)

st.plotly_chart(
    fig_month,
    use_container_width=True
)


# --------------------------------------------------
# COUNTRY ANALYSIS
# --------------------------------------------------

country_revenue = (
    filtered_df
    .groupby(
        "Country",
        as_index=False
    )["Revenue"]
    .sum()
    .sort_values(
        "Revenue",
        ascending=False
    )
    .head(10)
)


fig_country = px.bar(
    country_revenue,
    x="Revenue",
    y="Country",
    orientation="h",
    title="Top 10 Countries by Revenue",
    labels={
        "Revenue": "Revenue (£)",
        "Country": "Country"
    }
)

fig_country.update_layout(
    yaxis={
        "categoryorder": "total ascending"
    }
)


# --------------------------------------------------
# PRODUCT ANALYSIS
# --------------------------------------------------

product_revenue = (
    filtered_df
    .groupby(
        "Description",
        as_index=False
    )["Revenue"]
    .sum()
    .sort_values(
        "Revenue",
        ascending=False
    )
    .head(10)
)

fig_product = px.bar(
    product_revenue,
    x="Revenue",
    y="Description",
    orientation="h",
    title="Top 10 Products by Revenue",
    labels={
        "Revenue": "Revenue (£)",
        "Description": "Product"
    }
)

fig_product.update_layout(
    yaxis={
        "categoryorder": "total ascending"
    }
)


# --------------------------------------------------
# DISPLAY COMPARISON CHARTS
# --------------------------------------------------

chart1, chart2 = st.columns(2)

with chart1:

    st.plotly_chart(
        fig_country,
        use_container_width=True
    )

with chart2:

    st.plotly_chart(
        fig_product,
        use_container_width=True
    )


# --------------------------------------------------
# BUSINESS INSIGHTS
# --------------------------------------------------

st.subheader("Key Insights")

top_country = (
    country_revenue.iloc[0]["Country"]
)

top_product = (
    product_revenue.iloc[0]["Description"]
)

best_month_row = (
    monthly_revenue
    .sort_values(
        "Revenue",
        ascending=False
    )
    .iloc[0]
)

best_month = best_month_row["Month"]

best_month_revenue = (
    best_month_row["Revenue"]
)


insight1, insight2, insight3 = st.columns(3)

insight1.info(
    f"🌍 Top Market\n\n{top_country}"
)

insight2.info(
    f"🏆 Top Product\n\n{top_product}"
)

insight3.info(
    f"📈 Best Revenue Month\n\n"
    f"{best_month}\n\n"
    f"£{best_month_revenue:,.2f}"
)


# --------------------------------------------------
# DATA PREVIEW
# --------------------------------------------------

with st.expander("View Filtered Transaction Data"):

    st.dataframe(
        filtered_df[
            [
                "InvoiceNo",
                "InvoiceDate",
                "Description",
                "Quantity",
                "UnitPrice",
                "Revenue",
                "CustomerID",
                "Country"
            ]
        ],
        use_container_width=True
    )