import streamlit as st
import pandas as pd
import mysql.connector

# ---------------- PAGE CONFIG ---------------- #

st.set_page_config(
    page_title="Bank Transaction Analysis",
    layout="wide"
)

# ---------------- SIDEBAR ---------------- #

st.sidebar.title("Navigation")

option = st.sidebar.radio(
    "Go to",
    ["Dashboard", "Fraud Analysis"]
)

# ---------------- TITLE ---------------- #

st.title("Bank Transaction Analysis System")

st.markdown(
    "Analyze customer transactions, spending patterns, and suspicious activities."
)

# ---------------- MYSQL CONNECTION ---------------- #

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Your_Password",
    database="bank_project"
)

# ---------------- LOAD DATA ---------------- #

query = "SELECT * FROM transactions_raw"

df = pd.read_sql(query, conn)

# ---------------- DATE CONVERSION ---------------- #

df["TransactionDate"] = pd.to_datetime(df["TransactionDate"])

# ---------------- DASHBOARD PAGE ---------------- #

if option == "Dashboard":

    # ---------- FILTERS ---------- #

    st.sidebar.subheader("Filters")

    transaction_type = st.sidebar.selectbox(
        "Select Transaction Type",
        ["All"] + list(df["TransactionType"].unique())
    )

    location = st.sidebar.selectbox(
        "Select Location",
        ["All"] + list(df["Location"].unique())
    )

    # ---------- APPLY FILTERS ---------- #

    filtered_df = df.copy()

    if transaction_type != "All":

        filtered_df = filtered_df[
            filtered_df["TransactionType"] == transaction_type
        ]

    if location != "All":

        filtered_df = filtered_df[
            filtered_df["Location"] == location
        ]

    # ---------- ACCOUNT SEARCH ---------- #

    st.sidebar.subheader("Search Account")

    account = st.sidebar.text_input(
        "Enter Account ID"
    )

    if account:

        filtered_df = filtered_df[
            filtered_df["AccountID"].str.contains(
                account,
                case=False
            )
        ]

    # ---------- EMPTY CHECK ---------- #

    if filtered_df.empty:

        st.error("No matching records found.")

    else:

        # ---------- DATASET ---------- #

        st.subheader("Transaction Dataset")

        show_cols = [
            "TransactionID",
            "AccountID",
            "TransactionAmount",
            "TransactionDate",
            "TransactionType",
            "Location"
        ]

        st.dataframe(
            filtered_df[show_cols].head(20),
            use_container_width=True
        )

        # ---------- SUMMARY ---------- #

        st.subheader("Summary Dashboard")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Transactions",
            filtered_df.shape[0]
        )

        col2.metric(
            "Total Amount",
            f"{filtered_df['TransactionAmount'].sum():,.2f}"
        )

        col3.metric(
            "Average Amount",
            f"{filtered_df['TransactionAmount'].mean():,.2f}"
        )

        # ---------- TRANSACTION TYPE ANALYSIS ---------- #

        st.subheader("Transaction Type Analysis")

        txn_type = (
            filtered_df.groupby("TransactionType")["TransactionAmount"]
            .sum()
        )

        st.bar_chart(txn_type)

        st.write(
            """
            Insight:
            Debit transactions contribute significantly more
            to the total transaction amount compared to credit
            transactions, indicating higher customer spending activity.
            """
        )

        # ---------- MONTHLY TREND ---------- #

        st.subheader("Monthly Transaction Trend")

        monthly = (
            filtered_df.groupby(
                filtered_df["TransactionDate"].dt.month
            )["TransactionAmount"]
            .sum()
        )

        st.line_chart(monthly)

        st.write(
            """
            Insight:
            Monthly transaction trends help identify peak customer
            activity periods and spending patterns.
            """
        )

        # ---------- LOCATION ANALYSIS ---------- #

        st.subheader("Top Locations by Transaction Amount")

        location_data = (
            filtered_df.groupby("Location")["TransactionAmount"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

        st.bar_chart(location_data)

        st.write(
            """
            Insight:
            Certain locations contribute more to transaction activity,
            indicating high customer engagement in those areas.
            """
        )

        # ---------- TOP ACCOUNTS ---------- #

        st.subheader("Top 10 Accounts by Spending")

        top_accounts = (
            filtered_df.groupby("AccountID")["TransactionAmount"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

        st.bar_chart(top_accounts)

        st.write(
            """
            Insight:
            A small number of accounts contribute to a large
            portion of transaction value, indicating high-value customers.
            """
        )

# ---------------- FRAUD PAGE ---------------- #

elif option == "Fraud Analysis":

    st.subheader("Fraud Detection Dashboard")

    st.warning(
        "Suspicious transactions detected based on amount and login attempts."
    )

    fraud = df[
        (df["TransactionAmount"] > 500) &
        (df["LoginAttempts"] > 3)
    ]

    # ---------- FRAUD METRICS ---------- #

    col1, col2 = st.columns(2)

    col1.metric(
        "Fraud-like Transactions",
        fraud.shape[0]
    )

    col2.metric(
        "Maximum Fraud Amount",
        f"{fraud['TransactionAmount'].max():,.2f}"
    )

    # ---------- FRAUD DATA ---------- #

    st.dataframe(
        fraud,
        use_container_width=True
    )

    # ---------- DOWNLOAD BUTTON ---------- #

    csv = fraud.to_csv(index=False).encode('utf-8')

    st.download_button(
        "Download Fraud Report",
        data=csv,
        file_name="fraud_report.csv",
        mime="text/csv"
    )

    # ---------- FRAUD GRAPH ---------- #

    st.subheader("Fraud Transaction Distribution")

    fraud_data = fraud["TransactionAmount"]

    st.bar_chart(fraud_data)

    st.write(
        """
        Insight:
        Transactions with high amounts and multiple login attempts
        may indicate suspicious or potentially fraudulent activity.
        """
    )

# ---------------- FOOTER ---------------- #

st.markdown("---")

st.markdown(
    "Developed using Python, SQL, Pandas, MySQL, and Streamlit"
)