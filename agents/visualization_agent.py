
import pandas as pd
import plotly.express as px
from pathlib import Path


def visualization_agent(file_path):

    """
    Visualization Agent:
    Creates interactive business charts
    from sales data.
    """

    print("\n===== VISUALIZATION AGENT =====")

    # Load dataset
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    df = pd.read_csv(path)

    # Validate columns
    required_columns = [
        "order_date",
        "product",
        "region",
        "quantity",
        "price",
        "cost"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Missing required column: {column}"
            )

    # Convert numeric columns
    for column in ["quantity", "price", "cost"]:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    df = df.dropna(
        subset=["quantity", "price", "cost"]
    ).copy()

    # Use existing discounted revenue if available
    if "revenue" not in df.columns:
        df["revenue"] = df["quantity"] * df["price"]
    else:
        df["revenue"] = pd.to_numeric(
            df["revenue"], errors="coerce"
        )

    df = df.dropna(subset=["revenue"]).copy()

    # Calculate total cost and profit
    df["total_cost"] = df["quantity"] * df["cost"]
    df["profit"] = df["revenue"] - df["total_cost"]

    # Exclude cancelled orders
    if "order_status" in df.columns:
        df = df[
            df["order_status"].str.lower() != "cancelled"
        ].copy()

    # Convert order date
    df["order_date"] = pd.to_datetime(
        df["order_date"], errors="coerce"
    )

    df = df.dropna(subset=["order_date"]).copy()

    # Create output directory
    output_dir = Path("reports")
    output_dir.mkdir(exist_ok=True)

    # 1. Revenue by Product
    product_revenue = (
        df.groupby("product", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
    )

    fig1 = px.bar(
        product_revenue,
        x="product",
        y="revenue",
        title="Revenue by Product",
        text_auto=True
    )

    fig1.write_html(
        output_dir / "revenue_by_product.html"
    )

    # 2. Profit by Product
    product_profit = (
        df.groupby("product", as_index=False)["profit"]
        .sum()
        .sort_values("profit", ascending=False)
    )

    fig2 = px.bar(
        product_profit,
        x="product",
        y="profit",
        title="Profit by Product",
        text_auto=True
    )

    fig2.write_html(
        output_dir / "profit_by_product.html"
    )

    # 3. Sales by Region
    regional_sales = (
        df.groupby("region", as_index=False)["revenue"]
        .sum()
        .sort_values("revenue", ascending=False)
    )

    fig3 = px.pie(
        regional_sales,
        names="region",
        values="revenue",
        title="Sales Distribution by Region"
    )

    fig3.write_html(
        output_dir / "sales_by_region.html"
    )

    # 4. Monthly Revenue Trend
    df["month"] = (
        df["order_date"].dt.to_period("M").astype(str)
    )

    monthly_sales = (
        df.groupby("month", as_index=False)["revenue"]
        .sum()
        .sort_values("month")
    )

    fig4 = px.line(
        monthly_sales,
        x="month",
        y="revenue",
        title="Monthly Revenue Trend",
        markers=True
    )

    fig4.write_html(
        output_dir / "monthly_revenue.html"
    )

    print("\nCharts generated successfully!")

    print("\nFiles created:")

    for file in output_dir.glob("*.html"):
        print(file)

    return {
        "charts": [
            "reports/revenue_by_product.html",
            "reports/profit_by_product.html",
            "reports/sales_by_region.html",
            "reports/monthly_revenue.html"
        ]
    }


if __name__ == "__main__":

    result = visualization_agent(
        "data/sample_sales.csv"
    )

    print("\nVisualization Agent completed!")
