from stat_form_task.preprocess import load_survey_data
from stat_form_task.plots import generate_all_plots
from stat_form_task.stats import compute_all_stats, print_stats_report


if __name__ == "__main__":
    df = load_survey_data(verbose=True)
    print(df.iloc[7])
    generate_all_plots(df, output_dir="figures")
    results = compute_all_stats(df)
    print_stats_report(results)
