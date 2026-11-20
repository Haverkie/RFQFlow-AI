from decimal import Decimal
from app.services.pricing_engine import PricingEngine, to_decimal, round_money


def test_line_item_intrastate_gst():
    # 10 units @ 3200 each, 0% discount, 18% GST (Intrastate: 9% CGST + 9% SGST)
    calc = PricingEngine.calculate_line_item(
        quantity=10,
        unit_price=Decimal("3200.00"),
        discount_percent=Decimal("0.00"),
        tax_rate_percent=Decimal("18.00"),
        is_interstate=False
    )
    assert calc["line_subtotal"] == Decimal("32000.00")
    assert calc["line_discount"] == Decimal("0.00")
    assert calc["taxable_amount"] == Decimal("32000.00")
    assert calc["cgst_amount"] == Decimal("2880.00")
    assert calc["sgst_amount"] == Decimal("2880.00")
    assert calc["igst_amount"] == Decimal("0.00")
    assert calc["line_total"] == Decimal("37760.00")


def test_line_item_interstate_gst():
    # 5 units @ 2450 each, 5% discount, 18% GST (Interstate: 18% IGST)
    calc = PricingEngine.calculate_line_item(
        quantity=5,
        unit_price=Decimal("2450.00"),
        discount_percent=Decimal("5.00"),
        tax_rate_percent=Decimal("18.00"),
        is_interstate=True
    )
    # subtotal = 12250.00, discount = 612.50, taxable = 11637.50
    # igst = 11637.50 * 0.18 = 2094.75, total = 13732.25
    assert calc["line_subtotal"] == Decimal("12250.00")
    assert calc["line_discount"] == Decimal("612.50")
    assert calc["taxable_amount"] == Decimal("11637.50")
    assert calc["cgst_amount"] == Decimal("0.00")
    assert calc["sgst_amount"] == Decimal("0.00")
    assert calc["igst_amount"] == Decimal("2094.75")
    assert calc["line_total"] == Decimal("13732.25")


def test_quotation_totals_calculation():
    items = [
        {"quantity": 10, "unit_price": Decimal("3200.00"), "discount_percent": 0, "tax_rate_percent": 18},
        {"quantity": 5, "unit_price": Decimal("2450.00"), "discount_percent": 0, "tax_rate_percent": 18},
        {"quantity": 2, "unit_price": Decimal("4850.00"), "discount_percent": 0, "tax_rate_percent": 18},
    ]
    # Subtotals:
    # Item 1: 32000
    # Item 2: 12250
    # Item 3: 9700
    # Total Taxable = 53950
    # 18% GST = 9711.00
    # Shipping = 1500
    # Grand Total = 65161.00
    result = PricingEngine.calculate_quotation_totals(
        line_items=items,
        shipping_amount=Decimal("1500.00"),
        supplier_state_code="27",
        place_of_supply_state_code="27",
        is_interstate_override=False
    )
    assert result["is_interstate"] is False
    assert result["subtotal_amount"] == Decimal("53950.00")
    assert result["taxable_amount"] == Decimal("53950.00")
    assert result["cgst_amount"] == Decimal("4855.50")
    assert result["sgst_amount"] == Decimal("4855.50")
    assert result["total_tax_amount"] == Decimal("9711.00")
    assert result["shipping_amount"] == Decimal("1500.00")
    assert result["grand_total_amount"] == Decimal("65161.00")
