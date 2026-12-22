"""Transit boarding summaries for all stops and a configured stop subset."""

import pandas as pd


def _pivot_boardings(data, group_by, pivot_index):
    """Aggregate link boardings and return one flat column per time period."""
    grouped = (
        data.groupby(group_by, dropna=False, as_index=False)["Boardings"]
        .sum()
    )
    period_column = next(column for column in group_by if column not in pivot_index)
    result = grouped.pivot(
        index=pivot_index, columns=period_column, values="Boardings"
    ).fillna(0).reset_index()
    result.columns.name = None
    period_columns = [column for column in result.columns if column not in pivot_index]
    result["Daily"] = result[period_columns].sum(axis=1)
    return result

def _pivot_stop_boardings(data, group_by):
    """Aggregate boardings at the stop level and return one flat column per time period."""
    pivot_index = [column for column in group_by if column != "timeperiod"]

    grouped = (
        data.groupby(group_by, dropna=False, as_index=False)["Boardings"]
        .sum()
    )

    result = (
        grouped.pivot(
            index=pivot_index,
            columns="timeperiod",
            values="Boardings"
        )
        .fillna(0)
        .reset_index()
    )

    result.columns.name = None

    period_columns = [
        column for column in result.columns
        if column not in pivot_index
    ]

    result["Daily"] = result[period_columns].sum(axis=1)

    return result

def calculate_boarding_summaries(data, group_by, stop_groups, pivot_index, selected_stops):
    """Return boarding summaries for all links and links at selected A nodes."""
    required = set(group_by) | set(pivot_index) | {"A", "Boardings"}
    missing = sorted(required.difference(data.columns))
    if missing:
        raise ValueError(f"Transit boarding data is missing columns: {missing}")

    all_boardings = _pivot_boardings(data, group_by, pivot_index)
    selected_stops=selected_stops.rename(columns={ 'type':'stop type', 'name':'stop name'})
    selected = data.loc[data["A"].isin(selected_stops['node_id'].unique())]
    for col in selected_stops:
        selected[col]=selected['A'].map(dict(zip(selected_stops['node_id'], selected_stops[col])))
    selected_boardings = _pivot_stop_boardings(selected, stop_groups)
    return all_boardings, selected_boardings
