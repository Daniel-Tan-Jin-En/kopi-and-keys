from features import lease_years, storey_mid


def test_lease_years_with_months():
    assert round(lease_years("61 years 04 months"), 2) == 61.33


def test_lease_years_without_months():
    assert lease_years("65 years") == 65.0


def test_storey_mid():
    assert storey_mid("07 TO 09") == 8

# TODO: months_since_2017, odd inputs, build_features returns no nulls
