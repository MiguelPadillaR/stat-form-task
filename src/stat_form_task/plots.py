from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from structlog import get_logger

from stat_form_task.config import CLI_OPTIONS, SHORT_CLI_LABELS, SHORT_UI_LABELS, UI_OPTIONS

logger = get_logger()


def _setup_style() -> None:
    """Configure clean matplotlib/seaborn theme for academic plots."""
    sns.set_theme(style="whitegrid", font_scale=1.05)
    plt.rcParams["figure.dpi"] = 150
    plt.rcParams["savefig.bbox"] = "tight"


def _load_valid_dataframe(data: pd.DataFrame | str | Path, min_non_null: int = 10) -> pd.DataFrame:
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


def _count_known_options(series: pd.Series, options: list[str]) -> pd.Series:
    """Count exact occurrences of multiselect options that may contain commas."""
    s = series.dropna()
    counts = {opt: int(s.str.contains(opt, regex=False).sum()) for opt in options}
    return pd.Series(counts).sort_values(ascending=True)


def plot_likert_distributions(
    df: pd.DataFrame, output_path: str | Path = "fig_likert_distributions.png"
) -> None:
    """Plot distributions, mean, and median for all Likert-scale (1-5) columns."""
    likert_labels = {
        "container_experience_level": "Nivel de experiencia\ncon contenedores",
        "ui_helps_understanding": "La UI ayuda a entender\nrelaciones entre recursos",
        "cli_risk_destructive_errors": "La CLI aumenta el riesgo\nde errores destructivos",
    }

    fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
    for ax, (col, title) in zip(axes, likert_labels.items()):
        vals = df[col].value_counts().reindex([1, 2, 3, 4, 5], fill_value=0)
        bars = ax.bar(vals.index, vals.values, color="#3b82f6", edgecolor="white")
        mean_val = df[col].mean()
        med_val = df[col].median()

        ax.axvline(mean_val, color="#ef4444", linestyle="--", linewidth=1.6, label=f"Media: {mean_val:.2f}")
        ax.axvline(med_val, color="#10b981", linestyle=":", linewidth=1.8, label=f"Mediana: {med_val:.1f}")
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("Puntuación (1–5)")
        ax.set_xticks([1, 2, 3, 4, 5])
        ax.set_ylim(0, 8.5)

        for bar in bars:
            h = bar.get_height()
            if h > 0:
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    h + 0.15,
                    f"{int(h)}",
                    ha="center",
                    va="bottom",
                    fontsize=9,
                )
        ax.legend(fontsize=8.5, loc="upper left")

    axes[0].set_ylabel(f"Número de respuestas (n={len(df)})")
    fig.suptitle(
        "Distribución de las escalas Likert (1 = Muy bajo / Totalmente en desacuerdo, "
        "5 = Muy alto / Totalmente de acuerdo)",
        fontsize=12,
        y=1.03,
    )
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()
    logger.info("Saved plot", path=str(output_path))

def plot_students_vs_devs_likert(
    df: pd.DataFrame, output_path: str | Path = "fig_students_vs_devs_likert.png"
) -> None:
    """Plot grouped bar chart comparing Likert means between students and software developers."""
    students = df[
        df["current_situation"] == "Cursando estudios relacionados con desarrollo software"
    ]
    devs = df[
        df["current_situation"] == "Trabajando en una profesión de desarrollo software"
    ]

    likert_cols = [
        "container_experience_level",
        "ui_helps_understanding",
        "cli_risk_destructive_errors",
    ]
    labels = [
        "Nivel de experiencia\ncon contenedores",
        "La UI ayuda a entender\nrelaciones entre recursos",
        "La CLI aumenta el riesgo\nde errores destructivos",
    ]

    student_means = [students[c].mean() for c in likert_cols]
    dev_means = [devs[c].mean() for c in likert_cols]

    x = range(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    bars1 = ax.bar(
        [i - width / 2 for i in x],
        student_means,
        width,
        label=f"Estudiantes (n={len(students)})",
        color="#38bdf8",
        edgecolor="white",
    )
    bars2 = ax.bar(
        [i + width / 2 for i in x],
        dev_means,
        width,
        label=f"Profesionales dev. (n={len(devs)})",
        color="#1e293b",
        edgecolor="white",
    )

    ax.set_ylabel("Puntuación media (escala 1–5)")
    ax.set_title(
        "Comparativa de escalas Likert: Estudiantes vs. Profesionales de desarrollo",
        fontsize=12,
        fontweight="bold",
    )
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 5.3)
    ax.legend()

    ax.bar_label(bars1, fmt="%.2f", padding=3, fontsize=9)
    ax.bar_label(bars2, fmt="%.2f", padding=3, fontsize=9)

    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()
    logger.info("Saved plot", path=str(output_path))

def plot_troubleshooting_grid(
    df: pd.DataFrame, output_path: str | Path = "fig_troubleshooting_cli_vs_ui.png"
) -> None:
    """Plot perceived troubleshooting difficulty comparing CLI vs UI."""
    grid_cols = {
        "troubleshooting_very_easy": "Muy Fácil",
        "troubleshooting_easy": "Fácil",
        "troubleshooting_medium": "Media",
        "troubleshooting_hard": "Difícil",
        "troubleshooting_very_hard": "Muy Difícil",
    }

    melted = (
        df[list(grid_cols.keys())]
        .rename(columns=grid_cols)
        .melt(var_name="Dificultad", value_name="Herramienta")
        .dropna()
    )
    ct = pd.crosstab(melted["Dificultad"], melted["Herramienta"]).reindex(
        grid_cols.values(), fill_value=0
    )

    ax = ct.plot(
        kind="bar",
        figsize=(8, 4.5),
        color=["#1e293b", "#38bdf8"],
        edgecolor="white",
        width=0.72,
    )
    ax.set_title("Dificultad percibida en troubleshooting: CLI vs UI", fontsize=12, fontweight="bold")
    ax.set_xlabel("Nivel de dificultad")
    ax.set_ylabel("Número de respuestas")
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    ax.set_ylim(0, 8.5)
    ax.legend(title="Herramienta")
    for container in ax.containers:
        ax.bar_label(container, padding=2, fontsize=9)

    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()
    logger.info("Saved plot", path=str(output_path))


def plot_frustrations(
    df: pd.DataFrame, output_path: str | Path = "fig_frustrations_cli_vs_ui.png"
) -> None:
    """Plot side-by-side horizontal bar charts of CLI and UI frustrations."""
    cli_counts = _count_known_options(df["cli_frustrations"], CLI_OPTIONS)
    ui_counts = _count_known_options(df["ui_frustrations"], UI_OPTIONS)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.8))

    b1 = ax1.barh(SHORT_CLI_LABELS, cli_counts.values, color="#1e293b", edgecolor="white")
    ax1.set_title(f"Frustraciones con CLI (n={len(df)})", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Menciones")
    ax1.set_xlim(0, 11)
    ax1.bar_label(b1, padding=3, fontsize=9)

    b2 = ax2.barh(SHORT_UI_LABELS, ui_counts.values, color="#0284c7", edgecolor="white")
    ax2.set_title(f"Frustraciones con UI (n={len(df)})", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Menciones")
    ax2.set_xlim(0, 11)
    ax2.bar_label(b2, padding=3, fontsize=9)

    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()
    logger.info("Saved plot", path=str(output_path))


def generate_all_plots(
    data: pd.DataFrame | str | Path, output_dir: str | Path = "."
) -> None:
    """Generate all survey charts from a DataFrame or a processed CSV file."""
    _setup_style()
    df_valid = _load_valid_dataframe(data)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    plot_likert_distributions(df_valid, out / "fig_likert_distributions.png")
    plot_students_vs_devs_likert(df_valid, out / "fig_students_vs_devs_likert.png")
    plot_troubleshooting_grid(df_valid, out / "fig_troubleshooting_cli_vs_ui.png")
    plot_frustrations(df_valid, out / "fig_frustrations_cli_vs_ui.png")


if __name__ == "__main__":
    # Opción 1: desde CSV procesado
    generate_all_plots("processed_form.csv", output_dir="figures")

    # Opción 2: directamente desde tu preprocess.py (DataFrame en memoria)
    # from stat_form_task.preprocess import load_survey_data
    # df = load_survey_data()
    # generate_all_plots(df, output_dir="figures")