from pathlib import Path
import pandas as pd

# Relative paths (assuming script is located at src/clean_inventory.py)
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_PATH = BASE_DIR / "data" / "raw" / "inventory_in.csv"
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "inventory_in_clean.csv"

QTY_COLS = ["Qty", "Qty Pass", "Qty Fail"]
SELECTED_COLS = [
    "In Type", "In#", "Date", "Supplier", "Warehouse",
    "Type", "Group", "ID", "Unit", *QTY_COLS,
]


def inspect_data(df: pd.DataFrame, label: str = "Dataset") -> None:
    """Print quick data quality and scope checks."""
    print(f"=== {label} ===")
    print(f"Rows         : {len(df):,}")
    print(f"In Type      : {df['In Type'].unique()}")
    print(f"Type         : {df['Type'].unique()}")
    print(f"Date Range   : {df['Date'].min()} to {df['Date'].max()}")
    print(f"Missing Qty  : {df[QTY_COLS].isna().sum().to_dict()}\n")


def clean_inventory(input_path: Path = INPUT_PATH, output_path: Path = OUTPUT_PATH) -> pd.DataFrame:
    """Load, filter, validate QC integrity, compute metrics, and export clean CSV."""
    # 1. Load raw data
    df = pd.read_csv(input_path, sep=None, engine="python", decimal=",", encoding="cp1252")
    df[QTY_COLS] = df[QTY_COLS].apply(pd.to_numeric, errors="coerce")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # 2. Filter out excluded transaction types and material categories
    exclude_mask = (
        df["In Type"].str.contains("Production|Sub Contract|Return", case=False, na=False)
        | df["Type"].str.contains("Leather|DataCenter", case=False, na=False)  # includes "Finish Leather"
    )
    df = df.loc[~exclude_mask, SELECTED_COLS].dropna(subset=["In Type"]).reset_index(drop=True)
    inspect_data(df, label="After Filtering")

    # 3. QC integrity check & feature engineering
    df["Qty QC"] = df["Qty Pass"] + df["Qty Fail"]
    df["Qty Balance"] = df["Qty QC"] - df["Qty"]

    over_qc_count = int((df["Qty Balance"] > 0).sum())
    print(f"Rows removed (Qty QC > Qty): {over_qc_count}\n")

    df_clean = df.loc[~(df["Qty Balance"] > 0)].reset_index(drop=True)
    df_clean["Year-Month"] = df_clean["Date"].dt.to_period("M")
    df_clean["Fail Rate %"] = df_clean["Qty Fail"] / df_clean["Qty QC"].where(df_clean["Qty QC"] > 0)
    df_clean["Progress QC %"] = df_clean["Qty QC"] / df_clean["Qty"]

    inspect_data(df_clean, label="Clean Output")
    print(df_clean[["Fail Rate %", "Progress QC %"]].describe())

    # 4. Format percentage columns and export
    export_df = df_clean.copy()
    for col in ["Fail Rate %", "Progress QC %"]:
        export_df[col] = export_df[col].map("{:.2%}".format, na_action="ignore")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    export_df.to_csv(output_path, index=False, encoding="utf-8")
    print(f"\nSaved cleaned dataset to: {output_path}")
    return df_clean


if __name__ == "__main__":
    clean_inventory()
