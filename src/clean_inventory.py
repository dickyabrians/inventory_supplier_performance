from pathlib import Path

import pandas as pd

# Path relatif terhadap root repository (script ada di src/)
BASE_DIR = Path(__file__).resolve().parent.parent
PATH = BASE_DIR / "data" / "raw" / "inventory_in.csv"
OUTPUT = BASE_DIR / "data" / "processed" / "inventory_in_clean.csv"
QTY = ["Qty", "Qty Pass", "Qty Fail"]
KOLOM = ["In Type", "In#", "Date", "Supplier", "Warehouse", "Type", "Group", "ID", "Unit"] + QTY


def cek(data):
    """Semua pengecekan data cukup dipanggil lewat satu fungsi ini."""
    print("Jumlah baris :", len(data))
    print("In Type      :", data["In Type"].unique())
    print("Type         :", data["Type"].unique())
    print("Tanggal      :", data["Date"].min(), "s/d", data["Date"].max())
    print("Data kosong  :", data[QTY].isna().sum().to_dict())
    print(data.head(10))


# 1. Baca data
df = pd.read_csv(PATH, sep=None, engine="python", decimal=",", encoding="cp1252")
df[QTY] = df[QTY].apply(pd.to_numeric, errors="coerce")
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# 2. Filter baris dan pilih kolom
buang = (
    df["In Type"].str.contains("Production|Sub Contract|Return", case=False, na=False)
    | df["Type"].str.contains("Leather|DataCenter", case=False, na=False)  # "Finish Leather" sudah termasuk "Leather"
)
df = df.loc[~buang, KOLOM].dropna(subset=["In Type"]).reset_index(drop=True)

cek(df)

# 3. Hitung QC
df["Qty QC"] = df["Qty Pass"] + df["Qty Fail"]
df["Qty Balance"] = df["Qty QC"] - df["Qty"]
print("Baris dengan Qty QC > Qty:", (df["Qty Balance"] > 0).sum())

df_1 = df[~(df["Qty Balance"] > 0)].reset_index(drop=True)
df_1["Year-Month"] = df_1["Date"].dt.to_period("M")
df_1["Fail Rate %"] = df_1["Qty Fail"] / df_1["Qty QC"].where(df_1["Qty QC"] > 0)
df_1["Progress QC %"] = df_1["Qty QC"] / df_1["Qty"]

cek(df_1)
print(df_1[["Fail Rate %", "Progress QC %"]].describe())  # 1.0 = 100%

# 4. Simpan hasil (rasio diubah ke format persen hanya saat ekspor)
hasil = df_1.copy()
for kolom in ["Fail Rate %", "Progress QC %"]:
    hasil[kolom] = hasil[kolom].map("{:.2%}".format, na_action="ignore")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
hasil.to_csv(OUTPUT, index=False, encoding="utf-8")
print("Tersimpan di :", OUTPUT)
