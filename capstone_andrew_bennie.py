"""
ISM2411 Capstone — [Your Dataset] Analysis
Author: [Your Name]
Date:   [Submission Date]

Business Questions:
  1. Which product category drove the most revenue, and was that consistent across all four regions?
  2. Is there a seaonal trend in the sales? Which months are the strongest and weakest?
  3. How does the Corporate customer segment differ from Consumers in average order size?

AI Disclosure: [What, if anything, you used AI for]
I used claude to help me get rid of and understand how to fix problems in my terminal.
The main one I had was removing duplicates and changing the column names. Everything else was pretty much through vscode suggestion and trial and error"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = "data/capstone_ticket_sales.csv"   # ← your dataset's file
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# ── 2. CLEAN ──────────────────────────────────────────────────

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Drop rows missing essential identifiers
# Reason: cannot attribute revenue without a purchase date
df = df.dropna(subset=["purchase_date"])

# Parse purchase_date — coerce bad dates to NaT
# Parse purchase_date — coerce bad dates to NaT
df["purchase_date"] = pd.to_datetime(df["purchase_date"], errors="coerce")

# Reason: rows whose dates couldn't be parsed can't be placed in a month
df = df.dropna(subset=["purchase_date"])

# Fix ticket_price: strip "$" and ",", convert to float
df["ticket_price"] = df["ticket_price"].str.replace("$", "", regex=False)
df["ticket_price"] = df["ticket_price"].str.replace(",", "", regex=False).astype(float)

# Exclude returns (negative ticket_price)
# Reason: question focuses on forward sales; returns analyzed separately
df = df[df["ticket_price"] >= 0]

# Remove impossible values that describe() reveals
# Reason: a quantity of 9999 is a placeholder someone typed, not a real order
df = df[df["tickets"] != 9999]

# Fill missing tickets with median (low %, aggregate impact minimal)
df["tickets"] = df["tickets"].fillna(df["tickets"].median())

# Fix event_type typos — Reason: "Concrt" and "Family  Show" (two spaces)
# were splitting revenue into extra categories
df["event_type"] = df["event_type"].str.strip().str.replace(r"\s+", " ", regex=True).str.title()
df["event_type"] = df["event_type"].replace({"Concrt": "Concert"})
print(df["event_type"].value_counts())

# Remove duplicates
# Fill missing sales_channel — Reason: keep the revenue, label it as unknown
df["sales_channel"] = df["sales_channel"].fillna("Unknown")
df = df.drop_duplicates()
print("Clean shape:", df.shape)

# ── 3. DERIVED COLUMNS ────────────────────────────────────────
df["revenue"] = df["ticket_price"] * df["tickets"]
df["month"] = df["purchase_date"].dt.month
df["quarter"] = df["purchase_date"].dt.quarter

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nRevenue by sales channel:")
print(df.groupby("sales_channel")["revenue"].sum().sort_values(ascending=False))

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# Which event type drove the most revenue, and was that consistent across all four regions?

event_revenue_by_channel = df.groupby(["sales_channel", "event_type"])["revenue"].sum().unstack()
print(event_revenue_by_channel)

fig, ax = plt.subplots(figsize=(12, 6))
event_revenue_by_channel.plot(kind="bar", ax=ax)

plt.title("Revenue by Event Type and Sales Channel")
plt.xlabel("Sales Channel")
plt.ylabel("Revenue($)")
plt.tight_layout()
plt.savefig("Charts/revenue_by_event_type_region.png")
plt.show()

# [The concerts were far and away the most lucrative event type, and that was consistent across all four regions. The other event types were much less lucrative, with the exception of Family Shows in the East region.]

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Is there a seasonal trend in the sales? Which months are the strongest and weakest?
monthly_revenue = df.groupby("month")["revenue"].sum()
print(monthly_revenue)
print("Strongest month:", monthly_revenue.idxmax(), "| Weakest month:", monthly_revenue.idxmin())

fig, ax = plt.subplots(figsize=(10, 5))
ax.bar(monthly_revenue.index, monthly_revenue.values)

plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue($)")
plt.xticks(range(1, 13), ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
plt.tight_layout()
plt.savefig("Charts/monthly_revenue_trend.png", dpi=150, bbox_inches="tight")
plt.show()
# The revenue mostly peaked during summer months (June, July, August) and dipped during the winter months (December, January, February). This suggests a seasonal trend in ticket sales, likely influenced by weather and holiday schedules.

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# How does the Corporate customer segment differ from Consumers in average order size?

avg_tickets_by_fan = df.groupby("fan_type")["tickets"].mean().sort_values(ascending=False)
print(avg_tickets_by_fan)

fig, ax = plt.subplots(figsize=(8, 5))
avg_tickets_by_fan.plot(kind="bar", ax=ax)
plt.title("Average Tickets per Order by Fan Type")
plt.xlabel("Fan Type")
plt.ylabel("Average Tickets per Order")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("charts/tickets_by_fan_type.png", dpi=150, bbox_inches="tight")
plt.show() 

#Groups by fan type show that Corporate customers 
# purchase significantly more tickets per order than Consumers, indicating 
# that Corporate clients likely buy in bulk for events, while Consumers tend to 
# purchase fewer tickets per transaction.
# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")