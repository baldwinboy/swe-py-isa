import datetime as dt

from ..service.dateutils import get_tax_year_from_date


def test_get_tax_year_from_date_before_tax_year_start() -> None:
    assert get_tax_year_from_date(dt.date(2025, 3, 10)) == 2024
    assert get_tax_year_from_date(dt.date(2025, 4, 5)) == 2024
    assert get_tax_year_from_date(dt.date(2025, 4, 6)) == 2025
