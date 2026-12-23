from pathlib import Path
from typing import Any

import pandas as pd
from scipy.stats import spearmanr
from structlog import get_logger

from stat_form_task.config import (
    CLI_OPTIONS,
    DEMOGRAPHIC_COLS,
    DEMOGRAPHIC_NORMALIZE_MAP,
    EXPERIENCE_ORDINAL_MAP,
    LIKERT_COLS,
    OUTCOME_CAT_COLS,
    SINGLE_CHOICE_COLS,
    TOOLS_NORMALIZE_MAP,
    TROUBLESHOOTING_GRID,
    UI_OPTIONS,
)

logger = get_logger()

def normalize_demographics(df: pd.DataFrame) -> pd.DataFrame:
    """Fix minor typos and casing inconsistencies in demographic columns."""
    df = df.copy()
    for col, mapping in DEMOGRAPHIC_NORMALIZE_MAP.items():
        if col in df.columns:
            was_categorical = isinstance(df[col].dtype, pd.CategoricalDtype)
            df[col] = df[col].astype("string").replace(mapping)
            if was_categorical:
                df[col] = df[col].astype("category")
    return df


def compute_demographic_analysis(
    df: pd.DataFrame,
    demo_cols: list[str] = DEMOGRAPHIC_COLS,
    likert_cols: list[str] = LIKERT_COLS,
    outcome_cols: list[str] = OUTCOME_CAT_COLS,
) -> dict[str, Any]:
    """Cross demographic variables against Likert scales and categorical outcomes."""
    df = normalize_demographics(df)

    likert_by_demo = {}
    for demo in demo_cols:
        grouped = df.groupby(demo, observed=True)[likert_cols].agg(
            ["count", "mean", "median"]
        )
        likert_by_demo[demo] = grouped.round(2)

    crosstabs = {}
    for demo in demo_cols:
        for outcome in outcome_cols:
            key = f"{demo}_vs_{outcome}"
            crosstabs[key] = pd.crosstab(df[demo], df[outcome])

    # Spearman correlation between ordinal software experience and Likert variables
    exp_num = df["software_dev_experience"].map(EXPERIENCE_ORDINAL_MAP)
    exp_corr_rows = []
    for col in likert_cols:
        rho, p_val = spearmanr(exp_num, df[col], nan_policy="omit")
        exp_corr_rows.append(
            {
                "demographic": "software_dev_experience",
                "likert_var": col,
                "spearman_rho": round(float(rho), 3),
                "p_value": round(float(p_val), 3),
                "significant_0.05": bool(p_val < 0.05),
            }
        )

    return {
        "likert_by_demographic": likert_by_demo,
        "crosstabs": crosstabs,
        "experience_spearman": pd.DataFrame(exp_corr_rows),
    }


def load_valid_dataframe(
    data: pd.DataFrame | str | Path, min_non_null: int = 10
) -> pd.DataFrame:
    """Load survey data from a DataFrame or CSV path and drop nearly empty rows."""
    if isinstance(data, pd.DataFrame):
        df = data.copy()
    elif isinstance(data, (str, Path)):
        df = pd.read_csv(data)
        if "Unnamed: 0" in df.columns:
            df = df.drop(columns=["Unnamed: 0"])
    else:
        raise TypeError("`data` must be a pandas DataFrame or a path to a CSV file.")

    return df.dropna(thresh=min_non_null).copy()


def compute_likert_summary(
    df: pd.DataFrame, cols: list[str] = LIKERT_COLS
) -> pd.DataFrame:
    """Compute descriptive statistics for Likert columns."""
    summary = df[cols].describe().T[
        ["count", "mean", "std", "min", "25%", "50%", "75%", "max"]
    ]
    summary = summary.rename(columns={"50%": "median"})
    return summary.round(2)


def compute_spearman_correlations(
    df: pd.DataFrame, cols: list[str] = LIKERT_COLS
) -> pd.DataFrame:
    """Compute pairwise Spearman rank correlations and p-values."""
    rows = []
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            c1, c2 = cols[i], cols[j]
            rho, p_val = spearmanr(df[c1], df[c2], nan_policy="omit")
            rows.append(
                {
                    "var_1": c1,
                    "var_2": c2,
                    "spearman_rho": round(float(rho), 3),
                    "p_value": round(float(p_val), 3),
                    "significant_0.05": bool(p_val < 0.05),
                }
            )
    return pd.DataFrame(rows)


def compute_single_choice_stats(
    df: pd.DataFrame, cols: list[str] = SINGLE_CHOICE_COLS
) -> dict[str, pd.DataFrame]:
    """Compute absolute counts and percentages for single-choice categorical columns."""
    results = {}
    for col in cols:
        counts = df[col].value_counts(dropna=True)
        pcts = (counts / counts.sum() * 100).round(1)
        results[col] = pd.DataFrame({"count": counts, "percent": pcts})
    return results


def compute_multiselect_counts(
    df: pd.DataFrame,
    col: str,
    known_options: list[str] | None = None,
    normalize_map: dict[str, str] | None = None,
) -> pd.Series:
    """Count occurrences in a multiselect column."""
    s = df[col].dropna()
    if known_options is not None:
        counts = {
            opt: int(s.str.contains(opt, regex=False).sum()) for opt in known_options
        }
        return pd.Series(counts).sort_values(ascending=False)

    items = s.str.split(", ").explode().str.strip()
    if normalize_map:
        items = items.replace(normalize_map)
    return items.value_counts()


def compute_troubleshooting_crosstab(
    df: pd.DataFrame, grid_cols: dict[str, str] = TROUBLESHOOTING_GRID
) -> pd.DataFrame:
    """Melt and cross-tabulate the troubleshooting difficulty grid (Difficulty x Tool)."""
    melted = (
        df[list(grid_cols.keys())]
        .rename(columns=grid_cols)
        .melt(var_name="difficulty", value_name="tool")
        .dropna()
    )
    return pd.crosstab(melted["difficulty"], melted["tool"]).reindex(
        grid_cols.values(), fill_value=0
    )


def compute_all_stats(data: pd.DataFrame | str | Path) -> dict[str, Any]:
    """Run all descriptive and correlation analyses on a DataFrame or CSV path."""
    df_valid = load_valid_dataframe(data)
    logger.info("Computing statistics", valid_rows=len(df_valid))

    return {
        "n_valid": len(df_valid),
        "likert_summary": compute_likert_summary(df_valid),
        "spearman_correlations": compute_spearman_correlations(df_valid),
        "single_choice": compute_single_choice_stats(df_valid),
        "troubleshooting_crosstab": compute_troubleshooting_crosstab(df_valid),
        "tools_used": compute_multiselect_counts(
            df_valid, "tools_used", normalize_map=TOOLS_NORMALIZE_MAP
        ),
        "cli_frustrations": compute_multiselect_counts(
            df_valid, "cli_frustrations", known_options=CLI_OPTIONS
        ),
        "ui_frustrations": compute_multiselect_counts(
            df_valid, "ui_frustrations", known_options=UI_OPTIONS
        ),
        "missing_ui_functionality": compute_multiselect_counts(
            df_valid, "missing_ui_functionality"
        ),
        "demographics": compute_demographic_analysis(
            df_valid
        ),
    }


def print_stats_report(stats: dict[str, Any]) -> None:
    """Print a readable summary of all computed statistics to stdout."""
    print(f"=== SURVEY STATISTICS (n = {stats['n_valid']}) ===\n")
    print("--- Likert Summary ---")
    print(stats["likert_summary"], "\n")
    print("--- Spearman Correlations ---")
    print(stats["spearman_correlations"].to_string(index=False), "\n")
    print("--- Troubleshooting Grid (CLI vs UI) ---")
    print(stats["troubleshooting_crosstab"], "\n")
    print("--- Single-Choice Categorical ---")
    for col, table in stats["single_choice"].items():
        print(f"\n[{col}]")
        print(table)
    print("\n--- Multiselect Counts ---")
    for col in [
        "tools_used",
        "cli_frustrations",
        "ui_frustrations",
        "missing_ui_functionality",
    ]:
        print(f"\n[{col}]")
        print(stats[col])
    print("\n--- Demographic Analysis ---")
    demo = stats["demographics"]

    print("\n[Experience (ordinal) vs Likert - Spearman]")
    print(demo["experience_spearman"].to_string(index=False))

    for col, table in demo["likert_by_demographic"].items():
        print(f"\n[Likert grouped by {col}]")
        print(table)

    for key, ct in demo["crosstabs"].items():
        print(f"\n[Crosstab: {key}]")
        print(ct)

if __name__ == "__main__":
    # Option 1: from processed CSV
    results = compute_all_stats("processed_form.csv")
    print_stats_report(results)

    # Option 2: directly from your preprocess.py DataFrame
    # from stat_form_task.preprocess import load_survey_data
    # df = load_survey_data()
    # results = compute_all_stats(df)
    # print_stats_report(results)