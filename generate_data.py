# generate_data.py
# This script creates the file sales.csv with dummy orders of an online shop.
# We only run it once. The dashboard later reads the finished CSV file.

import random
from datetime import date, timedelta

import pandas as pd


# --- 1. Settings ---------------------------------------------------------

# A fixed seed means: the "random" numbers are the same every time we run
# the script, so everybody gets exactly the same sales.csv.
random.seed(42)

# How many days of data we want (the last 90 days up to yesterday)
number_of_days = 90

# The four sales regions
regions = ["North", "South", "East", "West"]

# The five product categories and their price range (lowest, highest price in EUR).
# A dictionary stores pairs of "key: value", here "category: [min price, max price]".
price_ranges = {
    "Electronics": [50, 500],
    "Fashion": [15, 120],
    "Home & Garden": [10, 200],
    "Sports": [20, 250],
    "Books": [5, 40],
}


# --- 2. Calculate the date range -----------------------------------------

# date.today() gives today's date. timedelta(days=1) is a time span of one day.
yesterday = date.today() - timedelta(days=1)

# The first day is 89 days before yesterday, so we get 90 days in total.
first_day = yesterday - timedelta(days=number_of_days - 1)


# --- 3. Create the orders ------------------------------------------------

# An empty list. We will add one dictionary (= one order) per loop step.
orders = []

# The order number starts at 1001 and goes up by 1 for every order.
order_id = 1001

# Loop over every single day: day_number is 0, 1, 2, ... 89
for day_number in range(number_of_days):
    order_date = first_day + timedelta(days=day_number)

    # Every day gets between 7 and 9 orders.
    # So every day (also yesterday) has orders, and in total we get at least 630.
    orders_on_this_day = random.randint(7, 9)

    for i in range(orders_on_this_day):
        # Pick a random region and a random category
        region = random.choice(regions)
        category = random.choice(list(price_ranges.keys()))

        # Random quantity between 1 and 5 pieces
        quantity = random.randint(1, 5)

        # Random unit price inside the price range of the category,
        # rounded to 2 decimal places (cents)
        lowest_price = price_ranges[category][0]
        highest_price = price_ranges[category][1]
        unit_price = round(random.uniform(lowest_price, highest_price), 2)

        # Revenue of the order = quantity * unit price
        revenue = round(quantity * unit_price, 2)

        # Save the order as a dictionary and add it to the list
        order = {
            "order_id": order_id,
            "order_date": order_date,
            "region": region,
            "category": category,
            "quantity": quantity,
            "unit_price": unit_price,
            "revenue": revenue,
        }
        orders.append(order)

        order_id = order_id + 1


# --- 4. Save everything as a CSV file ------------------------------------

# A DataFrame is a table in pandas (like an Excel sheet with rows and columns).
sales = pd.DataFrame(orders)

# index=False: do not write pandas' own row numbers into the file
sales.to_csv("sales.csv", index=False)

print("sales.csv created with", len(sales), "orders")
print("From", first_day, "to", yesterday)
