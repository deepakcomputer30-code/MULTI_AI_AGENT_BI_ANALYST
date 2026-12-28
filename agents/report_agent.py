
import os
import json
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL")

if not API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env")

if not MODEL:
    raise ValueError("GROQ_MODEL is missing from .env")

client = Groq(api_key=API_KEY)


def report_writer_agent(file_path):

    """
    Report Writer Agent:
    Generates a professional business report
    using verified sales data and Groq AI.
    """

    print("\n===== REPORT WRITER AGENT =====")

    # --------------------------------
    # LOAD DATASET
    # --------------------------------

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    df = pd.read_csv(path)

    # --------------------------------
    # VALIDATE DATA
    # --------------------------------

    required_columns = [
        "order_id",
        "order_date",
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

    # --------------------------------
    # CLEAN NUMERIC DATA
    # --------------------------------

    for col in ["quantity", "price", "cost"]:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    df = df.dropna(
        subset=["quantity", "price", "cost"]
    ).copy()

    # --------------------------------
    # REVENUE CALCULATION
    # --------------------------------

    if "revenue" in df.columns:

        df["revenue"] = pd.to_numeric(
            df["revenue"], errors="coerce"
        )

    else:

        gross_revenue = df["quantity"] * df["price"]

        if "discount_pct" in df.columns:

            discount_pct = pd.to_numeric(
                df["discount_pct"], errors="coerce"
            ).fillna(0)

            df["revenue"] = (
                gross_revenue * (1 - discount_pct)
            )

        else:

            df["revenue"] = gross_revenue

    df = df.dropna(subset=["revenue"]).copy()

    # --------------------------------
    # ORDER STATUS HANDLING
    # --------------------------------

    excluded_cancelled = 0

    if "order_status" in df.columns:

        cancelled_mask = (
            df["order_status"]
            .astype(str)
            .str.lower()
            .eq("cancelled")
        )

        excluded_cancelled = int(cancelled_mask.sum())

        df = df[~cancelled_mask].copy()

    # Returned orders remain included.
    # Refund treatment needs a separate business rule.

    # --------------------------------
    # COST AND PROFIT
    # --------------------------------

    df["total_cost"] = df["quantity"] * df["cost"]

    df["profit"] = (
        df["revenue"] - df["total_cost"]
    )

    # --------------------------------
    # BUSINESS KPIs
    # --------------------------------

    total_revenue = df["revenue"].sum()
    total_cost = df["total_cost"].sum()
    total_profit = df["profit"].sum()

    total_orders = df["order_id"].nunique()
    total_units = df["quantity"].sum()

    profit_margin = (
        (total_profit / total_revenue) * 100
        if total_revenue else 0
    )

    average_order_value = (
        total_revenue / total_orders
        if total_orders else 0
    )

    # --------------------------------
    # REPORTING PERIOD
    # --------------------------------

    df["order_date"] = pd.to_datetime(
        df["order_date"], errors="coerce"
    )

    valid_dates = df["order_date"].dropna()

    if not valid_dates.empty:

        start_date = valid_dates.min().strftime("%d %b %Y")
        end_date = valid_dates.max().strftime("%d %b %Y")

        reporting_period = (
            f"{start_date} to {end_date}"
        )

    else:

        reporting_period = "Date information unavailable"

    # --------------------------------
    # DISCOUNT ANALYSIS
    # --------------------------------

    gross_revenue = (
        df["quantity"] * df["price"]
    ).sum()

    discount_amount = (
        gross_revenue - total_revenue
    )

    discount_percentage = (
        discount_amount / gross_revenue * 100
        if gross_revenue else 0
    )

    discount_data_available = (
        "discount_pct" in df.columns
        or "revenue" in pd.read_csv(path, nrows=0).columns
    )

    # --------------------------------
    # PRODUCT PERFORMANCE
    # --------------------------------

    product_performance = (
        df.groupby("product")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .to_dict()
    )

    # --------------------------------
    # REGIONAL PERFORMANCE
    # --------------------------------

    regional_performance = (
        df.groupby("region")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .to_dict()
    )

    # --------------------------------
    # BUSINESS DATA
    # --------------------------------

    business_data = {

        "report_scope": (
            "Full uploaded dataset, excluding cancelled orders. "
            "Returned orders are included because refund treatment "
            "has not yet been defined."
        ),

        "reporting_period": reporting_period,

        "total_revenue": float(total_revenue),

        "total_cost": float(total_cost),

        "total_profit": float(total_profit),

        "profit_margin": float(profit_margin),

        "total_orders": int(total_orders),

        "total_units": int(total_units),

        "average_order_value": float(average_order_value),

        "excluded_cancelled_orders": excluded_cancelled,

        "discount_analysis": {
            "available": bool(discount_data_available),
            "gross_revenue_before_discount": float(gross_revenue),
            "discount_amount": float(discount_amount),
            "effective_discount_percentage": float(
                discount_percentage
            )
        },

        "product_performance": product_performance,

        "regional_performance": regional_performance,

        "available_columns": list(df.columns)
    }

    # --------------------------------
    # GROQ REPORT GENERATION
    # --------------------------------

    prompt = f"""
You are a senior Business Intelligence Analyst.

Generate a professional management report using ONLY
the verified business data provided below.

VERIFIED BUSINESS DATA:

{json.dumps(business_data, indent=4, default=str)}

REPORT SECTIONS:

1. Executive Summary
2. Reporting Period and Data Scope
3. Business KPI Overview
4. Product Performance
5. Regional Performance
6. Discount Analysis
7. Key Business Insights
8. Business Recommendations
9. Data Limitations
10. Conclusion

STRICT REPORTING RULES:

- Use the exact reporting period supplied.
- Never invent FY2024, FY2025 or any other financial year.
- Use only the supplied financial figures.
- Do not invent growth percentages or comparisons.
- Use Indian Rupee formatting.
- Explain that cancelled orders are excluded.
- Explain that returned orders are included.
- Discuss discount information only when available.
- Do not claim discount information is unavailable when supplied.
- Clearly distinguish verified facts from recommendations.
- Do not claim that the dataset proves causation.
- If information is missing, explicitly mention it.
- Keep the report professional and suitable for management.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a careful financial and business "
                    "intelligence reporting analyst. Never fabricate "
                    "data, dates, KPIs or financial conclusions."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1
    )

    report = response.choices[0].message.content

    # --------------------------------
    # SAVE REPORT
    # --------------------------------

    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)

    report_path = report_dir / "business_report.md"

    report_path.write_text(
        report,
        encoding="utf-8"
    )

    print("\nReport generated successfully!")

    print("\n===== BUSINESS REPORT =====\n")

    print(report)

    print(f"\nReport saved at: {report_path}")

    return {
        "business_data": business_data,
        "report": report,
        "report_path": str(report_path)
    }


if __name__ == "__main__":

    result = report_writer_agent(
        "data/sample_sales.csv"
    )

    print("\nReport Writer Agent completed!")
