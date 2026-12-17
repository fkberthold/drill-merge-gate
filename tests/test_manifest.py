from depot import manifest


def test_pallets_splits_into_threes():
    assert manifest.pallets(["a", "b", "c", "d"]) == [["a", "b", "c"], ["d"]]


def test_pallets_of_nothing_is_nothing():
    assert manifest.pallets([]) == []
