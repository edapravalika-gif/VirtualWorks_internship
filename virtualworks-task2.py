
import os
import pandas as pd
import matplotlib.pyplot as plt

# 1. Load Dataset

df = pd.read_csv("telecom_customers.csv")

print("First five rows:")
print(df.head())

print("\nDataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns)

print("\nDataset Information:")
df.info()

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Rows:", df.duplicated().sum())


# 2. Overall Churn Analysis

total_customers = len(df)
churned_customers = (df["churn"] == "Yes").sum()

overall_churn_rate = (churned_customers / total_customers) * 100

print("\nOverall Churn Analysis")
print("Total Customers:", total_customers)
print("Churned Customers:", churned_customers)
print("Overall Churn Rate:", round(overall_churn_rate, 2), "%")

print("\nChurn Distribution:")
print(df["churn"].value_counts())


# 3. Create Tenure Groups

def tenure_group(months):
    if months <= 12:
        return "New"
    elif months <= 36:
        return "Medium"
    else:
        return "Long-term"


df["tenure_group"] = df["tenure_months"].apply(tenure_group)


# 4. Create Monthly Charges Groups

def charge_group(amount):
    if amount < 500:
        return "Low"
    elif amount <= 1000:
        return "Medium"
    else:
        return "High"


df["charge_group"] = df["monthly_charges_inr"].apply(charge_group)


# 5. Function to Calculate Churn Rate

def analyse_churn(column):

    total = df.groupby(column).size()

    churned = (
        df[df["churn"] == "Yes"]
        .groupby(column)
        .size()
    )

    result = pd.DataFrame({
        "Customers": total,
        "Churned": churned
    })

    result["Churned"] = result["Churned"].fillna(0).astype(int)

    result["Churn Rate (%)"] = (
        result["Churned"] / result["Customers"] * 100
    )

    return result


# 6. Churn by Contract Type

contract_churn = analyse_churn("contract")

print("\nChurn by Contract Type:")
print(contract_churn.round(2))


# 7. Churn by Tenure Group

tenure_churn = analyse_churn("tenure_group")

print("\nChurn by Tenure Group:")
print(tenure_churn.round(2))


# 8. Churn by Payment Method

payment_churn = analyse_churn("payment_method")

print("\nChurn by Payment Method:")
print(payment_churn.round(2))


# 9. Churn by Monthly Charges

charges_churn = analyse_churn("charge_group")

print("\nChurn by Monthly Charges:")
print(charges_churn.round(2))


# 10. Top Three Churn Factors
# Compare churn inside a group with churn outside it.

def group_vs_rest(column, category, factor_name):

    group = df[df[column] == category]
    rest = df[df[column] != category]

    group_rate = (group["churn"] == "Yes").mean() * 100
    rest_rate = (rest["churn"] == "Yes").mean() * 100

    difference = group_rate - rest_rate

    return {
        "Factor": factor_name,
        "Churn in this group (%)": group_rate,
        "Churn in the rest (%)": rest_rate,
        "Difference (percentage points)": difference
    }


factor_results = [
    group_vs_rest(
        "contract",
        "Month-to-month",
        "Month-to-month contract"
    ),

    group_vs_rest(
        "tenure_group",
        "New",
        "New customers (0-12 months)"
    ),

    group_vs_rest(
        "charge_group",
        "High",
        "High monthly charges (above Rs. 1000)"
    )
]

top_factors = pd.DataFrame(factor_results)

top_factors = top_factors.sort_values(
    by="Difference (percentage points)",
    ascending=False
)

print("\nTop Three Churn Factors:")
print(top_factors.round(2).to_string(index=False))


# 11. Create and Save Charts

os.makedirs("churn_output", exist_ok=True)


def create_chart(result, title, xlabel, filename):

    rates = result["Churn Rate (%)"]

    plt.figure(figsize=(9, 5))

    bars = plt.bar(rates.index.astype(str), rates.values)

    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel("Churn Rate (%)")

    plt.xticks(rotation=15)

    for bar, value in zip(bars, rates.values):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5,
            f"{value:.2f}%",
            ha="center"
        )

    plt.tight_layout()

    plt.savefig(
        "churn_output/" + filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()
    plt.close()


# Chart 1: Contract Type

create_chart(
    contract_churn,
    "Customer Churn by Contract Type",
    "Contract Type",
    "contract_churn.png"
)


# Chart 2: Tenure Group

create_chart(
    tenure_churn,
    "Customer Churn by Tenure Group",
    "Tenure Group",
    "tenure_churn.png"
)


# Chart 3: Payment Method

create_chart(
    payment_churn,
    "Customer Churn by Payment Method",
    "Payment Method",
    "payment_churn.png"
)


# Chart 4: Monthly Charges

create_chart(
    charges_churn,
    "Customer Churn by Monthly Charges",
    "Monthly Charges Band",
    "monthly_charges_churn.png"
)


# 12. Export Analysis Tables

contract_churn.to_csv(
    "churn_output/contract_churn_summary.csv"
)

tenure_churn.to_csv(
    "churn_output/tenure_churn_summary.csv"
)

payment_churn.to_csv(
    "churn_output/payment_churn_summary.csv"
)

charges_churn.to_csv(
    "churn_output/monthly_charges_churn_summary.csv"
)

top_factors.to_csv(
    "churn_output/top_three_churn_factors.csv",
    index=False
)


# 13. Data Quality Notes

print("\nData Quality Notes")

print(
    "Missing total charges:",
    df["total_charges_inr"].isnull().sum()
)

print(
    "Missing internet service:",
    df["internet_service"].isnull().sum()
)

print(
    "The 13 missing total charges values are retained as missing "
    "because they belong to new customers."
)

print(
    "Missing internet service values are not used in this analysis."
)


# 14. Completion Message

print("\nCustomer Churn Analysis Completed Successfully!")

print(
    "Charts and analysis tables are saved "
    "inside the churn_output folder."
)
