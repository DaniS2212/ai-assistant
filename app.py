# app.py
# KPI dashboard for an online shop PLUS an AI assistant (Task 2).
# Start it with:  streamlit run app.py

import streamlit as st
import pandas as pd
from google import genai
from google.genai import types


# --- 1. Page setup -------------------------------------------------------

# Browser tab title and a wide layout, so the charts have more space
st.set_page_config(page_title="KPI Dashboard + AI Assistant", layout="wide")
st.title("Online Shop – KPI Dashboard + AI Assistant")


# --- 2. Load the data ----------------------------------------------------

# @st.cache_data stores the result of this function in memory.
# Streamlit runs the whole script again after every click, but thanks to the
# cache the CSV file is only read once and not after every click.
@st.cache_data
def load_data():
    data = pd.read_csv("sales.csv")
    # Turn the text "2026-12-08" into a real date, so we can compare and
    # calculate with dates
    data["order_date"] = pd.to_datetime(data["order_date"])
    return data


sales = load_data()


# --- 3. Sidebar filter: Region -------------------------------------------

region_options = ["All", "North", "South", "East", "West"]
selected_region = st.sidebar.selectbox("Region", region_options)

# Keep only the rows of the chosen region.
# sales["region"] == selected_region gives True/False for every row,
# and sales[...] keeps only the rows with True.
if selected_region == "All":
    filtered = sales
else:
    filtered = sales[sales["region"] == selected_region]

# Everything below uses "filtered", so the filter changes ALL KPIs, charts
# and also the numbers the AI assistant gets.


# --- 4. KPIs for yesterday -----------------------------------------------

# "Yesterday" is the latest date in the data. The CSV was created up to
# yesterday, and this way the KPIs never show 0, even days after we created it.
yesterday = sales["order_date"].max()

# Only the orders of yesterday (in the chosen region)
yesterday_orders = filtered[filtered["order_date"] == yesterday]

total_revenue = yesterday_orders["revenue"].sum()
number_of_orders = len(yesterday_orders)

# Average order value = revenue / orders.
# The if-check avoids a division by zero if there were no orders.
if number_of_orders > 0:
    average_order_value = total_revenue / number_of_orders
else:
    average_order_value = 0

st.subheader("KPIs for yesterday (" + str(yesterday.date()) + ")")

# Three columns next to each other, one KPI in each
col1, col2, col3 = st.columns(3)
col1.metric("Total revenue", str(round(total_revenue, 2)) + " €")
col2.metric("Number of orders", number_of_orders)
col3.metric("Average order value", str(round(average_order_value, 2)) + " €")


# --- 5. Line chart: daily revenue over the last 30 days -------------------

# 30 days including yesterday = yesterday and the 29 days before it
start_date = yesterday - pd.Timedelta(days=29)
last_30_days = filtered[filtered["order_date"] >= start_date]

# groupby puts all rows with the same date into one group,
# then .sum() adds up the revenue of each group -> one value per day
daily_revenue = last_30_days.groupby("order_date")["revenue"].sum()

st.subheader("Daily revenue – last 30 days")
st.line_chart(daily_revenue, x_label="Date", y_label="Revenue (€)")


# --- 6. Bar chart: revenue by product category ----------------------------

# Same idea: one group per category, revenue added up (all 90 days)
category_revenue = filtered.groupby("category")["revenue"].sum()

st.subheader("Revenue by product category – last 90 days")
st.bar_chart(category_revenue, x_label="Category", y_label="Revenue (€)")


# --- 7. Calculate the numbers for the AI assistant ------------------------

# Important idea: pandas calculates all totals, the AI only writes the answer
# (it may compare the given numbers, but never invents new data).
# So the AI cannot get the totals wrong.

# This function takes a time period and returns its numbers as text:
# total revenue, number of orders, revenue by category and revenue by region.
def describe_period(data, period_name, first_date, last_date):
    # Keep only the rows between first_date and last_date (both included)
    rows = data[data["order_date"] >= first_date]
    rows = rows[rows["order_date"] <= last_date]

    text = period_name + " (" + str(first_date.date()) + " to " + str(last_date.date()) + "):\n"
    text = text + "- Total revenue: " + str(round(rows["revenue"].sum(), 2)) + " EUR\n"
    text = text + "- Number of orders: " + str(len(rows)) + "\n"

    # .items() gives us each category together with its revenue
    text = text + "- Revenue by category:\n"
    by_category = rows.groupby("category")["revenue"].sum()
    for category, revenue in by_category.items():
        text = text + "    " + category + ": " + str(round(revenue, 2)) + " EUR\n"

    text = text + "- Revenue by region:\n"
    by_region = rows.groupby("region")["revenue"].sum()
    for region, revenue in by_region.items():
        text = text + "    " + region + ": " + str(round(revenue, 2)) + " EUR\n"

    return text


# "Today" is the day after the latest date in the data
today = yesterday + pd.Timedelta(days=1)

# Previous calendar week = Monday to Sunday of the week before this week.
# .weekday() gives 0 for Monday, 1 for Tuesday, ... 6 for Sunday,
# so "today minus weekday" is the Monday of this week.
this_monday = today - pd.Timedelta(days=today.weekday())
last_monday = this_monday - pd.Timedelta(days=7)
last_sunday = this_monday - pd.Timedelta(days=1)

# Build one long text with the numbers of all periods
sales_numbers = ""
sales_numbers = sales_numbers + describe_period(filtered, "Yesterday", yesterday, yesterday)
sales_numbers = sales_numbers + describe_period(filtered, "Last 7 days", yesterday - pd.Timedelta(days=6), yesterday)
sales_numbers = sales_numbers + describe_period(filtered, "Last 30 days", yesterday - pd.Timedelta(days=29), yesterday)
sales_numbers = sales_numbers + describe_period(filtered, "Previous calendar week (Monday to Sunday)", last_monday, last_sunday)
sales_numbers = sales_numbers + describe_period(filtered, "Last 90 days (all data)", sales["order_date"].min(), yesterday)

# The system prompt tells the AI who it is and what it is allowed to use
system_prompt = (
    "You are a sales assistant for the manager of an online shop. "
    "Today is " + str(today.date()) + ". "
    "The region filter in the dashboard is set to: " + selected_region + ". "
    "Answer only based on the numbers below. "
    "You may compare these numbers with each other and give a short assessment, for example "
    "whether the last 7 days are above or below the average week of the last 30 days, "
    "or which category or region is strongest. "
    "Never invent numbers that are not listed below. "
    "If a question needs data you do not have, say so and list which periods you have. "
    "Keep answers short. Use a small table when you show revenue by category or region. "
    "All amounts are in EUR.\n\n"
    "SALES NUMBERS:\n" + sales_numbers
)


# --- 8. AI assistant chat -------------------------------------------------

st.subheader("AI Assistant")
st.caption("Ask e.g. 'What was revenue in the previous week?' or 'Show revenue by region for the last 30 days.'")

# Connect to Google Gemini. The API key is read from the secrets
# (locally: .streamlit/secrets.toml, online: the Streamlit Cloud settings).
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# st.session_state keeps values between the reruns of the script.
# Without it, the chat history would be deleted after every question.
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show all earlier messages of the chat.
# "with" means: everything indented below goes into this chat bubble.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# The input field at the bottom of the page.
# question is empty until the user sends something.
question = st.chat_input("Ask about the revenue ...")

if question:
    # 1) Save and show the question of the user
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    # 2) Put the whole chat history into one text, so the AI also
    #    understands follow-up questions like "and for the last 7 days?"
    conversation = ""
    for message in st.session_state.messages:
        conversation = conversation + message["role"] + ": " + message["content"] + "\n"

    # 3) Send the system prompt + the conversation to Gemini
    with st.chat_message("assistant"):
        with st.spinner("Thinking ..."):
            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=conversation,
                config=types.GenerateContentConfig(system_instruction=system_prompt),
            )
        answer = response.text
        st.markdown(answer)

    # 4) Save the answer in the chat history
    st.session_state.messages.append({"role": "assistant", "content": answer})
