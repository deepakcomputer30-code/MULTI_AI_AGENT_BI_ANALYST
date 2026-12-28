
import pandas as pd
from pathlib import Path


def business_intelligence_agent(file_path):

    """
    Business Intelligence Agent:
    Calculates business KPIs and identifies
    sales performance trends.
    """

    print("\n===== BUSINESS INTELLIGENCE AGENT =====")

    # Load dataset
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    df = pd.read_csv(path)

    # Validate required columns
    required_columns = [
        "order_id",
        "product",
        "quantity",
        "price",
        "cost",
        "region"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Convert numeric columns safely
    numeric_columns = ["quantity", "price", "cost"]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=numeric_columns)

    # Use existing discounted revenue when available
    if "revenue" not in df.columns:
        df["revenue"] = df["quantity"] * df["price"]
    else:
        df["revenue"] = pd.to_numeric(
            df["revenue"], errors="coerce"
        )
        df = df.dropna(subset=["revenue"])

    # Calculate total cost without changing original cost
    df["total_cost"] = df["quantity"] * df["cost"]

    # Calculate profit
    df["profit"] = df["revenue"] - df["total_cost"]

    # Exclude cancelled orders from business KPIs
    if "order_status" in df.columns:
        df = df[
            df["order_status"].str.lower() != "cancelled"
        ].copy()

    # Calculate KPIs
    total_revenue = df["revenue"].sum()
    total_cost = df["total_cost"].sum()
    total_profit = df["profit"].sum()

    total_orders = df["order_id"].nunique()
    units_sold = df["quantity"].sum()

    profit_margin = (
        (total_profit / total_revenue) * 100
        if total_revenue else 0
    )

    average_order_value = (
        total_revenue / total_orders
        if total_orders else 0
    )

    # Product performance
    product_performance = (
        df.groupby("product")["revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    # Regional performance
    regional_performance = (
        df.groupby("region")["revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    # Print KPI results
    print("\n===== BUSINESS KPIs =====")

    print(f"Total Revenue: Rs. {total_revenue:,.2f}")
    print(f"Total Cost: Rs. {total_cost:,.2f}")
    print(f"Total Profit: Rs. {total_profit:,.2f}")
    print(f"Profit Margin: {profit_margin:.2f}%")
    print(f"Total Orders: {total_orders}")
    print(f"Units Sold: {units_sold}")
    print(f"Average Order Value: Rs. {average_order_value:,.2f}")

    print("\n===== PRODUCT PERFORMANCE =====")
    print(product_performance)

    print("\n===== REGIONAL PERFORMANCE =====")
    print(regional_performance)

    return {
        "total_revenue": float(total_revenue),
        "total_cost": float(total_cost),
        "total_profit": float(total_profit),
        "profit_margin": float(profit_margin),
        "total_orders": int(total_orders),
        "units_sold": int(units_sold),
        "average_order_value": float(average_order_value),
        "product_performance": product_performance.to_dict(),
        "regional_performance": regional_performance.to_dict()
    }


if __name__ == "__main__":

    result = business_intelligence_agent(
        "data/sample_sales.csv"
    )

    print("\nBI Agent executed successfully!")
