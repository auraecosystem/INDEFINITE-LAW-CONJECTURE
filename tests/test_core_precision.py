from indefinite_law import information_gain_bits


def test_information_gain_preserves_subnormal_ratio_for_huge_counts():
    before = 10**324 + 2
    after = 10**324
    assert information_gain_bits(before, after) > 0.0
