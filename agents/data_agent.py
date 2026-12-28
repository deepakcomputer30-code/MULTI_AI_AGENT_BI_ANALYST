
import pandas as pd
from pathlib import Path


def load_dataset(file_path):

    """Load CSV or Excel dataset."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path)

    elif path.suffix.lower() in [".xlsx", ".xls"]:
        df = pd.read_excel(path)

    else:
        raise ValueError(
            "Only CSV and Excel files are supported."
        )

    return df


def data_analyst_agent(file_path):

    """
    Data Analyst Agent:
    Loads, inspects and profiles business datasets.
    """

    print("\n===== DATA ANALYST AGENT =====")

    # Load dataset
    df = load_dataset(file_path)

    # Basic dataset information
    rows, columns = df.shape

    print(f"\nTotal Rows: {rows}")
    print(f"Total Columns: {columns}")

    # Column information
    print("\n===== COLUMN INFORMATION =====")

    for column in df.columns:
        print(
            f"{column}: {df[column].dtype}"
        )

    # Missing values
    print("\n===== MISSING VALUES =====")

    missing = df.isnull().sum()

    print(missing)

    # Duplicate records
    duplicates = df.duplicated().sum()

    print("\nDuplicate Records:", duplicates)

    # Numeric statistics
    print("\n===== NUMERIC SUMMARY =====")

    print(df.describe())

    # Dataset preview
    print("\n===== DATASET PREVIEW =====")

    print(df.head())

    # Return structured results
    return {
        "rows": rows,
        "columns": columns,
        "column_names": df.columns.tolist(),
        "missing_values": missing.to_dict(),
        "duplicates": int(duplicates),
        "numeric_summary": df.describe().to_dict()
    }


if __name__ == "__main__":

    file_path = "data/sample_sales.csv"

    result = data_analyst_agent(file_path)

    print("\n===== ANALYSIS COMPLETED =====")

    print("Total Rows:", result["rows"])
    print("Total Columns:", result["columns"])
    print("Duplicates:", result["duplicates"])
