from datetime import datetime, timezone, timedelta
import utils


def test_is_past_iso_date():
    assert utils.is_past_iso_date("2020-01-01T12:00:00Z") == True
    assert utils.is_past_iso_date("2099-01-01T12:00:00+00:00") == False

    hour_ago = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    assert utils.is_past_iso_date(hour_ago, timedelta(hours=2)) == False
    assert utils.is_past_iso_date(hour_ago, timedelta(minutes=30)) == True


def test_calculate_loop_sleep():
    assert utils.calculate_loop_sleep(60, 10) == 3590.0
    assert utils.calculate_loop_sleep(1, 120) == 1.0


def test_format_loop_minutes():
    result_int = utils.format_loop_minutes(60.0)
    assert result_int == 60
    assert isinstance(result_int, int)

    assert utils.format_loop_minutes(1.5) == 1.5


def test_format_next_run():
    base = datetime(2026, 1, 1, 12, 0, 0)
    assert utils.format_next_run(90, now=base) == "2026/01/01 12:01:30"
