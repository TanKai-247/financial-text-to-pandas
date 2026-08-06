"""Resolve data years to preferred financial-report years."""

from __future__ import annotations

from collections.abc import Iterable


def resolve_report_year_map(
    data_years: Iterable[int],
) -> dict[int, int]:
    """
    Map each required data year to its preferred report year.

    A report for year Y commonly contains comparable data for Y - 1.

    Examples:
        [2021, 2022]
        -> {2021: 2022, 2022: 2022}

        [2017, 2018, 2021, 2022]
        -> {
            2017: 2018,
            2018: 2018,
            2021: 2022,
            2022: 2022,
        }

        [2020, 2023]
        -> {2020: 2020, 2023: 2023}
    """
    years = sorted(set(int(year) for year in data_years))
    mapping: dict[int, int] = {}

    index = 0

    while index < len(years):
        current_year = years[index]

        if (
            index + 1 < len(years)
            and years[index + 1] == current_year + 1
        ):
            report_year = years[index + 1]

            mapping[current_year] = report_year
            mapping[report_year] = report_year

            index += 2
        else:
            mapping[current_year] = current_year
            index += 1

    return mapping
