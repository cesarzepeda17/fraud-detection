from risk_rules import label_risk, score_transaction


def _base_tx(**overrides):
    tx = {
        "device_risk_score": 0,
        "is_international": 0,
        "amount_usd": 0,
        "velocity_24h": 0,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }
    tx.update(overrides)
    return tx


def test_label_risk_thresholds():
    assert label_risk(10) == "low"
    assert label_risk(35) == "medium"
    assert label_risk(75) == "high"


def test_label_risk_boundaries():
    assert label_risk(29) == "low"
    assert label_risk(30) == "medium"
    assert label_risk(59) == "medium"
    assert label_risk(60) == "high"


def test_large_amount_adds_risk():
    tx = _base_tx(amount_usd=1200)
    assert score_transaction(tx) >= 25


def test_high_device_risk_adds_score():
    assert score_transaction(_base_tx(device_risk_score=75)) == 25


def test_medium_device_risk_adds_score():
    assert score_transaction(_base_tx(device_risk_score=50)) == 10


def test_international_adds_score():
    assert score_transaction(_base_tx(is_international=1)) == 15


def test_high_velocity_adds_score():
    assert score_transaction(_base_tx(velocity_24h=8)) == 20


def test_medium_velocity_adds_score():
    assert score_transaction(_base_tx(velocity_24h=4)) == 5


def test_two_prior_chargebacks_adds_score():
    assert score_transaction(_base_tx(prior_chargebacks=2)) == 20


def test_one_prior_chargeback_adds_score():
    assert score_transaction(_base_tx(prior_chargebacks=1)) == 5


def test_all_flags_active_clamps_to_100():
    # device>=70(+25) + international(+15) + amount>=1000(+25) + velocity>=6(+20)
    # + failed_logins>=5(+20) + chargebacks>=2(+20) = 125, clamped to 100
    tx = _base_tx(
        device_risk_score=80,
        is_international=1,
        amount_usd=1500,
        velocity_24h=10,
        failed_logins_24h=6,
        prior_chargebacks=3,
    )
    assert score_transaction(tx) == 100


def test_all_flags_zero_scores_zero():
    assert score_transaction(_base_tx()) == 0
