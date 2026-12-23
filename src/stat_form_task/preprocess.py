from pathlib import Path

import pandas as pd
from structlog import get_logger

from stat_form_task.config import (
    COLUMN_MAPPING,
    EXCEL_FORM_FILEPATH,
    ORDINAL_ORDERS,
    PROCESSED_FORM_FILEPATH,
)

logger = get_logger()


def parse_column_mapping(
    mapping: dict[str, tuple[str, str]],
) -> tuple[dict[str, str], dict[str, str]]:
    """Split the configuration mapping into {original_name: clean_name} and {clean_name: semantic_type}."""
    rename_map = {orig: new_name for orig, (new_name, _) in mapping.items()}
    col_types = {new_name: col_type for _, (new_name, col_type) in mapping.items()}
    return rename_map, col_types


def apply_column_types(
    df: pd.DataFrame,
    col_types: dict[str, str],
    ordinal_orders: dict[str, list[str]],
    verbose: bool = False,
) -> pd.DataFrame:
    """Cast DataFrame columns to the appropriate pandas dtype based on their semantic statistical type."""
    df = df.copy()

    for col in df.columns:
        semantic_type = col_types.get(col, "unknown")

        if semantic_type == "datetime":
            df[col] = pd.to_datetime(df[col], errors="coerce")
        elif semantic_type == "numeric_likert":
            df[col] = pd.to_numeric(df[col], errors="coerce")
        elif semantic_type == "categorical_ordinal":
            df[col] = pd.Categorical(
                df[col], categories=ordinal_orders[col], ordered=True
            )
        elif semantic_type in ("categorical_nominal", "categorical_grid"):
            df[col] = df[col].astype("category")
        elif semantic_type in ("categorical_multiselect", "free_text"):
            df[col] = df[col].astype("string")

        if verbose:
            logger.info(
                "Column info",
                column=col,
                semantic_type=semantic_type,
                pandas_dtype=str(df[col].dtype),
            )

    return df


def load_survey_data(
    filepath: str | Path = EXCEL_FORM_FILEPATH,
    mapping: dict[str, tuple[str, str]] = COLUMN_MAPPING,
    ordinal_orders: dict[str, list[str]] = ORDINAL_ORDERS,
    verbose: bool = False,
    save_to_csv: bool = True,
) -> pd.DataFrame:
    """Load the survey Excel file, rename columns, and apply statistical dtypes."""
    df = pd.read_excel(filepath)
    rename_map, col_types = parse_column_mapping(mapping)

    df = df.rename(columns=rename_map)
    df = apply_column_types(df, col_types, ordinal_orders, verbose=verbose)

    logger.info("Survey loaded", rows=len(df), cols=len(df.columns))

    processed_filepath = str(PROCESSED_FORM_FILEPATH) + ".csv"
    if save_to_csv and not Path.exists(Path(processed_filepath)):
        df.to_csv(str(PROCESSED_FORM_FILEPATH) + ".csv")
        logger.info("Processed survey data saved to", filepath=processed_filepath)
    return df


if __name__ == "__main__":
    df = load_survey_data(verbose=True)
    print(df.iloc[7])
