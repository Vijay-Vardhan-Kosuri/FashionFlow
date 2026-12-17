import pytest

@pytest.mark.django_db
def test_profit_margin_and_markup(catalog):
    p = catalog["product"]
    assert float(p.profit_margin) == pytest.approx(53.33, 0.1)
    assert float(p.markup_percentage) == pytest.approx(114.29, 0.1)
