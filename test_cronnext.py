from datetime import datetime
import pytest
from cronnext import next_runs, parse

D = datetime(2026, 12, 9, 8, 14)


def test_every_15_minutes():
    r = next_runs("*/15 * * * *", D, 3)
    assert [x.strftime("%H:%M") for x in r] == ["08:15", "08:30", "08:45"]


def test_daily_at_nine():
    assert next_runs("0 9 * * *", D)[0] == datetime(2026, 12, 9, 9, 0)


def test_weekday_names():
    # Dec 9 2026 is a Wednesday; next Monday is Dec 14.
    assert next_runs("30 6 * * mon", D)[0] == datetime(2026, 12, 14, 6, 30)


def test_dom_or_dow_rule():
    r = next_runs("0 0 13 * fri", D, 2)
    assert r[0] == datetime(2026, 12, 11, 0, 0)  # Friday
    assert r[1] == datetime(2026, 12, 13, 0, 0)  # the 13th


def test_month_names_and_ranges():
    assert next_runs("0 12 1 jan-mar *", D)[0] == datetime(2027, 1, 1, 12, 0)


def test_step_on_range():
    assert parse("10-30/10 * * * *")[0][0] == {10, 20, 30}


def test_bad_input():
    with pytest.raises(ValueError):
        parse("* * * *")
    with pytest.raises(ValueError):
        parse("61 * * * *")
