import pytest

from depot import rates


def test_quote_scales_with_weight():
    assert rates.quote("RDX", 2.0) == 840


def test_quote_has_a_floor_of_one_kg():
    assert rates.quote("RDX", 0.1) == 420


def test_unknown_carrier_raises():
    with pytest.raises(KeyError):
        rates.quote("ZZZ", 1.0)


def test_cheapest_is_northline():
    assert rates.cheapest(3.0) == "NLS"
