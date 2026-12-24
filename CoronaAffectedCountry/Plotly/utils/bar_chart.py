DATASET_COLORS = {
    "Recovered": "limegreen",
    "Confirmed": "darkorange",
    "Death": "crimson",
}


def get_color(df_type):
    """Return the chart color associated with a dataset type."""
    return DATASET_COLORS.get(df_type)


def format_df(df):
    """Use the final counts, ignoring trailing zeros after recovery reporting stopped."""
    result = df.iloc[:, -1].to_frame(name="Value").copy()
    recovery = df.index.get_level_values("Dataset") == "Recovered"
    rows = df.loc[recovery]
    result.loc[recovery, "Value"] = (
        rows.where(rows.ne(0)).ffill(axis=1).iloc[:, -1].fillna(0)
    )
    return result
