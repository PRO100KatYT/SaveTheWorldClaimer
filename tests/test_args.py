import pytest
from cli import args


def test_default_args():
    parsed = args.parse_args([])
    assert parsed.loop == 0.0
    assert parsed.skip_to_claimer is False
    assert parsed.disable_ssl is False


def test_short_flags_claimer():
    parsed = args.parse_args(["-l", "30", "-sc", "-dssl"])
    assert parsed.loop == 30.0
    assert parsed.skip_to_claimer is True
    assert parsed.disable_ssl is True


def test_float_loop_value():
    parsed = args.parse_args(["-l", "1.5"])
    assert parsed.loop == 1.5
    assert parsed.skip_to_claimer is False
    assert parsed.disable_ssl is False


def test_long_flags():
    parsed = args.parse_args(["--loop", "45", "--skip-to-claimer", "--disable-ssl"])
    assert parsed.loop == 45.0
    assert parsed.skip_to_claimer is True
    assert parsed.disable_ssl is True


def test_invalid_loop_values():
    for value in ["-5", "abc"]:
        with pytest.raises(SystemExit):
            args.parse_args(["-l", value])
