# Climate Data Migration & Quality Control

A small Python project demonstrating the harmonization and quality control of climate scenario time-series data from the **IIASA Climate Risk Dashboard**.

The project uses the indicator **“Heatwave days per year” for Vienna** and converts three scenario-specific CSV files into a standardized **IAMC-style time-series structure**.

## Data

The input data were downloaded from the IIASA Climate Risk Dashboard for Vienna.

Three climate-policy scenarios are included:

* 2020 climate policies
* Delayed climate action
* Shifting pathways

Each source file contains projections from **2020 to 2100** in ten-year intervals, including minimum, mean and maximum values for the indicator *Heatwave days per year*.

## Workflow

The Python workflow performs the following steps:

1. Loads the three scenario-specific CSV files.
2. Removes redundant index information.
3. Adds explicit scenario metadata.
4. Combines the individual datasets into one table.
5. Reshapes the minimum, mean and maximum values into a harmonized long format.
6. Adds metadata for:

   * model
   * scenario
   * region
   * variable
   * unit
7. Performs several quality-control checks.
8. Converts the harmonized dataset into an IAMC-style structure.
9. Exports both long and wide versions of the processed data.

## Quality Control

The workflow checks for:

* missing values
* duplicate observations
* negative values
* consistency of minimum, mean and maximum values
* expected temporal coverage across scenarios

For every scenario and year, the following condition is verified:

`minimum <= mean <= maximum`

## IAMC-style output

The final time series are identified through the dimensions:

`model | scenario | region | variable | unit`

Minimum, mean and maximum estimates are represented within the variable hierarchy, for example:

`Heatwave days per year|Mean`

The wide output contains individual years as columns:

`model | scenario | region | variable | unit | 2020 | 2030 | ... | 2100`

## Project Structure

```text
climate-data-migration-qc/
├── data/
│   └── raw/
│       ├── timeseries_vienna_2020_climate_policies.csv
│       ├── timeseries_vienna_delayed_climate_action.csv
│       └── timeseries_vienna_shifting_pathways.csv
├── outputs/
│   └── tables/
│       ├── vienna_heatwave_days_iamc_long.csv
│       └── vienna_heatwave_days_iamc_wide.csv
├── src/
│   └── convert_timeseries_to_iamc.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Requirements

* Python 3
* pandas

Install the required package with:

```bash
pip install -r requirements.txt
```

## Running the workflow

From the project root directory:

```bash
python src/convert_timeseries_to_iamc.py
```

The processed datasets are written to:

```text
outputs/tables/
```

## Tools

* Python
* pandas

## Data source

IIASA Climate Risk Dashboard
Indicator: **Heatwave days per year**
Location: **Vienna, Austria**
