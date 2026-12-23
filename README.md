# Inventory & Supplier Performance Monitoring

End-to-end data cleaning and monitoring workflow for incoming inventory and supplier Quality Control (QC) performance in the manufacturing sector (Jan–Nov 2026). Built with **Python (`pandas`)** and visualized as an executive **BI Dashboard** using Tableau.

![Inventory & Supplier Performance Monitoring Dashboard](dashboard/inventory_supplier_performance_monitoring.png)

**Read the full case study explanation on Medium: (...)**

## 📌 Project Background & Objectives
The high volume of incoming goods can impact the performance of the Raw Material Warehouse, sometimes making it difficult for the warehouse team to manage or analyze the inventory on hand. The objectives of this data analysis include:
1. Evaluating the quantity of incoming goods.
2. See the trend of fail goods that we receive.
3. Assessing the performance of the goods received from all suppliers.

## 🗂️ Repository Structure
```text
inventory_supplier_performance/
├── README.md
├── requirements.txt
├── data/                  
│   └── raw/ 
│   │   └── inventory_in.csv 
│   └── processed/ 
│   │   └── inventory_in_clean.csv
├── src/
│   ├── clean_inventory.py
├── notebook/
│   ├── Inventory_Performance_simple.ipynb
└── dashboard/
    └── inventory_supplier_performance_monitoring.png            
```

---

## 🗃️ Data Sources and Analysis Assumptions
* **Tools:** Jupyter Notebook (Python/pandas)
* **Analysis Cut-Off Date:** `2026-11-30`

## Data Pipeline (`src/clean_inventory.py`)

1. **Ingestion & Parsing:** Reads `data/raw/inventory_in.csv` using `pathlib.Path` relative paths, `encoding="cp1252"`, `decimal=","`, and auto-detected delimiter; coerces `Qty`, `Qty Pass`, `Qty Fail` to numeric and parses `Date`.
2. **Scope Filtering & Column Selection:** Excludes `Production`, `Sub Contract`, and `Return` (in `In Type`) as well as `Leather` (covering `Finish Leather`) and `DataCenter` (in `Type`), retaining core operational columns (`In Type`, `In#`, `Date`, `Supplier`, `Warehouse`, `Type`, `Group`, `ID`, `Unit`, `Qty`, `Qty Pass`, `Qty Fail`).
3. **QC Integrity Check:** Calculates `Qty QC = Qty Pass + Qty Fail` and `Qty Balance = Qty QC - Qty`, removing **11 anomalous rows** where `Qty Balance > 0` (`13,683` → `13,672` rows).
4. **Feature Engineering & Export:** Generates `Year-Month`, `Fail Rate %`, and `Progress QC %`, formats percentage strings for reporting, and saves the result to `data/processed/inventory_in_clean.csv` (`utf-8`).

## How to Run

1. Place your input file at `data/raw/inventory_in.csv`.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the cleaning script from the repository root:
   ```bash
   python src/clean_inventory.py
   ```
   The cleaned output will be created automatically at `data/processed/inventory_in_clean.csv`.

## Executive Summary

Starting from **57,866 raw incoming records** (`inventory_in.csv`), the pipeline removes excluded internal/non-procurement categories, validates QC balance integrity, and outputs **13,672 clean records** across **186 active suppliers** to track material inflows and defect trends.

- **Material In Records (Clean):** `13,672` transactions (`2026-01-02` to `2026-11-21`)
- **Active Suppliers:** `186`
- **Average Fail Rate (Dashboard KPI):** `2.55%` (The average fail rate is calculated based on the mean fail rate per item, rather than by dividing the total quantity of failed items by the total quantity received. This is because each item has a different unit of measurement, making it inappropriate to sum all failed quantities and divide that figure by the total quantity received.) 
- **Progress QC Total (Dashboard KPI):** `72.11%` (We have to make sure that all Incoming Goods have to be Quality Checked)

## Key Insights from the Dashboard

- **Volume vs. Defect Timing:** Monthly material inflows peaked in **June 2026 (1,654)** and **October 2026 (1,505)**, while monthly fail rates peaked at **3.77% in July 2026** before declining to **1.70% (September)** and **2.03% (November)**.
- **Supplier Risk Concentration:** A small group of suppliers drives disproportionately high defect rates (led by **Cahaya Berdikari** and **Kencana Plastik** in the top-10 chart), highlighting clear candidates for stricter incoming inspection or Corrective Action Requests (CAR).
- **Material Category Exposure:** **Synthetic** (`4.66%`) and **Accessories** (`4.18%`, alongside `Accessories Packing` at `2.43%` and `Accessories Glove` at `1.87%`) show higher fail rates than **Chemical** (`0.23%`) and **Production Tools** (`0.00%`).
- **Option to Change Supplier:** Let's say this is a Yearly Evaluation for our Supplier, there are many Suppliers with high Fail Rate this Year such as **Cahaya Berdikari** or **Kencana Plastik**, if we can't negotiate with them to Produce better Quality Product, I think it's time to think about another Supplier.
- **Quality Performance for Incoming Goods:** As we can see on the Dashboard that Total Percentage for Quality Checking Progress is only **72.11%** from every Material that we received along this Year, that's because the accumulation of our received Material that we can't handle for the Quality Checking Process. So, we have to improve our Quality Checking Process to be more faster.  
- **Quality Performance for Production Tools Type:** We have to investigate more about **Production Tools** in `In Type` Column because almost every Material we Received are not Quality Checked (The Qty QC is Zero).
