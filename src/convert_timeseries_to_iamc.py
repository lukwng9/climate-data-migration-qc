from pathlib import Path

import pandas as pd

# Paths
project_dir = Path(__file__).resolve().parents[1]
data_dir = project_dir / "data" / "raw"
output_dir = project_dir / "outputs" / "tables"

output_dir.mkdir(parents=True, exist_ok=True)


# Input files and scenario names
files = {
    "2020 climate policies": "timeseries_vienna_2020_climate_policies.csv",
    "Delayed climate action": "timeseries_vienna_delayed_climate_action.csv",
    "Shifting pathways": "timeseries_vienna_shifting_pathways.csv",
}

scenario_order = list(files.keys())
statistic_order = ["min", "mean", "max"]


# Load and combine input data
dataframes = []

for scenario, filename in files.items():
    df = pd.read_csv(data_dir / filename)

    df = df.drop(columns=["Unnamed: 0"])
    df["scenario"] = scenario

    dataframes.append(df)

combined_df = pd.concat(dataframes, ignore_index=True)


# Reshape min/mean/max columns to long format
long_df = combined_df.melt(
    id_vars = ["scenario", "year"],
    value_vars = [
        "urbclim-heatwave-days_min",
        "urbclim-heatwave-days_mean",
        "urbclim-heatwave-days_max",
    ],
    var_name = "statistic",
    value_name = "value"
)

long_df["statistic"] = long_df["statistic"].str.replace(
    "urbclim-heatwave-days_", "",
    regex=False
)


# Add metadata
long_df["model"] = "UrbClim"
long_df["region"] = "Vienna"
long_df["variable"] = "Heatwave days per year"
long_df["unit"] = "days/year"

long_df = long_df[
    [
        "model",
        "scenario",
        "region",
        "variable",
        "unit",
        "statistic",
        "year",
        "value"
    ]
]


# Sort scenarios and statistics
long_df["scenario"] = pd.Categorical(
    long_df["scenario"],
    categories=scenario_order,
    ordered=True
)

long_df["statistic"] = pd.Categorical(
    long_df["statistic"],
    categories=statistic_order,
    ordered=True
)

long_df = long_df.sort_values(
    by=["scenario", "statistic", "year"]
).reset_index(drop=True)

# print(long_df.head(10))

# Quality control
print("Missing values:")
print(long_df.isna().sum())

duplicates = long_df.duplicated(
    subset=[
        "model",
        "scenario",
        "region",
        "variable",
        "unit",
        "statistic",
        "year"
    ]
)

print("Duplicate rows:", duplicates.sum())

negative_values = (long_df["value"] < 0).sum()
print("Negative values:", negative_values)

qc_table = long_df.pivot_table(
    index=["scenario", "year"],
    columns="statistic",
    values="value",
    observed=True
).reset_index()

invalid_ranges = qc_table[
    (qc_table["min"] > qc_table["mean"]) |
    (qc_table["mean"] > qc_table["max"])
]

print("Invalid min/mean/max combinations:", len(invalid_ranges))

if not invalid_ranges.empty:
    print(invalid_ranges)


# Check temporal coverage
expected_years = set(range(2020, 2101, 10))

for scenario in scenario_order:
    scenario_data = long_df[long_df["scenario"] == scenario]
    actual_years = set(scenario_data["year"].unique())

    print(f"\n{scenario}")
    print("Missing years:", expected_years - actual_years)
    print("Unexpected years:", actual_years - expected_years)
    print("Number of rows:", len(scenario_data))


# Convert to IAMC-style format
iamc_df = long_df.copy()

statistic_labels = {
    "min": "Min",
    "mean": "Mean",
    "max": "Max"
} 

iamc_df["variable"] = (
    iamc_df["variable"]
    + "|"
    + iamc_df["statistic"].astype(str).map(statistic_labels)
)

iamc_df = iamc_df.drop(columns=["statistic"])

# print(iamc_df.head(10))


# Create IAMC wide format
iamc_wide = iamc_df.pivot(
    index=[
        "model",
        "scenario",
        "region",
        "variable",
        "unit"
    ],
    columns="year",
    values="value"
).reset_index()

iamc_wide.columns.name = None

variable_order = [
    "Heatwave days per year|Min",
    "Heatwave days per year|Mean",
    "Heatwave days per year|Max"
]

iamc_wide["scenario"] = pd.Categorical(
    iamc_wide["scenario"],
    categories=scenario_order,
    ordered=True
)

iamc_wide["variable"] = pd.Categorical(
    iamc_wide["variable"],
    categories=variable_order,
    ordered=True
)

iamc_wide = iamc_wide.sort_values(
    ["scenario", "variable"]
).reset_index(drop=True)

# print(iamc_wide)


# Export
iamc_df.to_csv(
    output_dir / "vienna_heatwave_days_iamc_long.csv",
    index=False
)

iamc_wide.to_csv(
    output_dir / "vienna_heatwave_days_iamc_wide.csv",
    index=False
)

print("\nIAMC conversion completed successfully.")

