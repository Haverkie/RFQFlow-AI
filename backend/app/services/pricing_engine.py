from decimal import Decimal, ROUND_HALF_UP
from typing import List, Dict, Any, Tuple


def to_decimal(val: Any) -> Decimal:
    if val is None:
        return Decimal("0.00")
    if isinstance(val, Decimal):
        return val
    return Decimal(str(val))


def round_money(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class PricingEngine:
    @staticmethod
    def calculate_line_item(
        quantity: Any,
        unit_price: Any,
        discount_percent: Any = 0.0,
        tax_rate_percent: Any = 18.0,
        is_interstate: bool = False
    ) -> Dict[str, Decimal]:
        """
        Calculates all financial components for a line item using Python Decimal.
        No floating point arithmetic is used.
        """
        qty = to_decimal(quantity)
        price = to_decimal(unit_price)
        disc_pct = to_decimal(discount_percent)
        tax_pct = to_decimal(tax_rate_percent)

        line_subtotal = round_money(qty * price)
        line_discount = round_money(line_subtotal * (disc_pct / Decimal("100.00")))
        taxable_amount = line_subtotal - line_discount

        if is_interstate:
            cgst_rate = Decimal("0.00")
            cgst_amount = Decimal("0.00")
            sgst_rate = Decimal("0.00")
            sgst_amount = Decimal("0.00")
            igst_rate = tax_pct
            igst_amount = round_money(taxable_amount * (igst_rate / Decimal("100.00")))
        else:
            half_tax = tax_pct / Decimal("2.00")
            cgst_rate = half_tax
            cgst_amount = round_money(taxable_amount * (cgst_rate / Decimal("100.00")))
            sgst_rate = half_tax
            sgst_amount = round_money(taxable_amount * (sgst_rate / Decimal("100.00")))
            igst_rate = Decimal("0.00")
            igst_amount = Decimal("0.00")

        line_total = taxable_amount + cgst_amount + sgst_amount + igst_amount

        return {
            "quantity": qty,
            "unit_price": price,
            "discount_percent": disc_pct,
            "line_subtotal": line_subtotal,
            "line_discount": line_discount,
            "taxable_amount": taxable_amount,
            "tax_rate_percent": tax_pct,
            "cgst_rate": cgst_rate,
            "cgst_amount": cgst_amount,
            "sgst_rate": sgst_rate,
            "sgst_amount": sgst_amount,
            "igst_rate": igst_rate,
            "igst_amount": igst_amount,
            "line_total": line_total,
        }

    @staticmethod
    def calculate_quotation_totals(
        line_items: List[Dict[str, Any]],
        shipping_amount: Any = 0.0,
        supplier_state_code: str = "27",
        place_of_supply_state_code: str = "27",
        is_interstate_override: bool = False
    ) -> Dict[str, Any]:
        """
        Deterministically sums all line items and calculates overall quotation totals.
        """
        is_interstate = is_interstate_override or (
            bool(supplier_state_code and place_of_supply_state_code)
            and supplier_state_code.strip() != place_of_supply_state_code.strip()
        )

        total_subtotal = Decimal("0.00")
        total_discount = Decimal("0.00")
        total_taxable = Decimal("0.00")
        total_cgst = Decimal("0.00")
        total_sgst = Decimal("0.00")
        total_igst = Decimal("0.00")
        
        calculated_lines = []

        for item in line_items:
            calc = PricingEngine.calculate_line_item(
                quantity=item.get("quantity", 1),
                unit_price=item.get("unit_price", 0),
                discount_percent=item.get("discount_percent", 0),
                tax_rate_percent=item.get("tax_rate_percent", 18),
                is_interstate=is_interstate
            )
            # preserve original fields
            merged = {**item, **calc}
            calculated_lines.append(merged)

            total_subtotal += calc["line_subtotal"]
            total_discount += calc["line_discount"]
            total_taxable += calc["taxable_amount"]
            total_cgst += calc["cgst_amount"]
            total_sgst += calc["sgst_amount"]
            total_igst += calc["igst_amount"]

        shipping = round_money(to_decimal(shipping_amount))
        total_tax = total_cgst + total_sgst + total_igst
        grand_total = total_taxable + total_tax + shipping

        return {
            "is_interstate": is_interstate,
            "calculated_line_items": calculated_lines,
            "subtotal_amount": round_money(total_subtotal),
            "discount_amount": round_money(total_discount),
            "taxable_amount": round_money(total_taxable),
            "cgst_amount": round_money(total_cgst),
            "sgst_amount": round_money(total_sgst),
            "igst_amount": round_money(total_igst),
            "total_tax_amount": round_money(total_tax),
            "shipping_amount": shipping,
            "grand_total_amount": round_money(grand_total),
        }
