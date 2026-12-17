
# Raw Material Procurement Cost Calculator

A Python-based engineering and cost-estimation tool that automates raw material procurement calculations by integrating Excel order data with a MySQL material reference database.

The application computes part volumes, material weights (accounting for scrap allowance), applies dynamic volume-based discounts using linear interpolation, and exports both a structured Excel report and a cost-distribution visualization.

---

## Key Features

- **Database Integration:** Retrieves material specifications (density, price per kg) from a MySQL database (`dpp.materials`) using `PyMySQL` and `pandas`.
- **Automated Calculations:** Reads customer order specifications from Excel (`input_order.xlsx`) and computes unit weight, total weight (including a 5% scrap/waste factor), and base cost via `NumPy`.
- **Dynamic Volume Discounting:** Uses `SciPy` linear interpolation (`scipy.interpolate.interp1d`) to calculate progressive wholesale discounts based on total order weight:
  - `0 kg` — 0% discount (multiplier `1.00`)
  - `1,000 kg` — 5% discount (multiplier `0.95`)
  - `5,000 kg` — 15% discount (multiplier `0.85`)
  - `10,000+ kg` — capped at 20% discount (multiplier `0.80`)
- **Automated Reporting & Visualization:**
  - Exports a multi-sheet Excel report (`output_calculation.xlsx`) containing a summary sheet (`Итоги`) and a detailed item-level breakdown (`Детализация`).
  - Generates a pie chart (`cost_distribution.png`) illustrating the final cost distribution by material type.

---

## Tech Stack

- **Language:** Python 3
- **Data Processing & Math:** `pandas`, `numpy`, `scipy`
- **Database:** MySQL, `PyMySQL`
- **Visualization:** `matplotlib`
- **Excel I/O:** `openpyxl`

---

## Project Structure

```text
├── dz.py                   # Main calculation script
├── dpp.sql                 # MySQL schema and sample material data
├── input_order.xlsx        # Sample input order file
├── output_calculation.xlsx # Generated Excel report (example output)
├── cost_distribution.png   # Generated cost distribution chart (example output)
└── requirements.txt        # Python dependencies
```

---

## Output Preview

![Cost Distribution](cost_distribution.png)

---

## How to Run Locally

### 1. Prerequisites
- Python 3.8+
- A running local MySQL server

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Database Setup
1. Create a MySQL database named `dpp`.
2. Import the `materials` table from `dpp.sql` (or create it manually with the columns `material_id`, `material_name`, `density_kg_m3`, `price_per_kg`).
3. Update the `DB_CONFIG` dictionary in `dz.py` if your local MySQL credentials differ from the defaults (`host='localhost'`, `user='root'`, `password=''`).

### 4. Execute the Script
```bash
python dz.py
```

After execution, the script will generate `output_calculation.xlsx` and `cost_distribution.png` in the project directory.