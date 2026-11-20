import os
import pytest
from app.services.gemini_service import GeminiService
from app.schemas.ai import RFQExtractionResult, ProductMatchingResult


def test_fallback_rfq_extraction():
    gemini = GeminiService()
    text = (
        "Customer: Rajesh Sharma\nCompany: Apex Industrial Machinery Ltd.\n"
        "Please quote for 10 pneumatic cylinders (50mm bore) and 5 solenoid valves (24V DC)."
    )
    res = gemini.extract_rfq_data(text)
    assert isinstance(res, RFQExtractionResult)
    assert res.company_name == "Apex Industrial Machinery Ltd."
    assert len(res.requested_products) >= 2
    assert res.overall_confidence > 0.8


def test_fallback_product_matching():
    gemini = GeminiService()
    line_item = {
        "item_number": 1,
        "requested_product_name": "50mm bore x 100mm stroke pneumatic cylinder",
        "requested_description": "ISO 15552 standard pneumatic cylinder",
        "specifications": {"bore": 50, "stroke": 100},
        "quantity": 10,
        "unit": "PCS"
    }
    candidates = [
        {
            "sku": "CYL-PNE-50-100-DA",
            "name": "ISO 15552 Pneumatic Cylinder 50mm Bore x 100mm Stroke",
            "category": "Pneumatic Cylinders",
            "description": "Standard ISO 15552 double-acting cylinder",
            "base_selling_price": "3200.00"
        },
        {
            "sku": "VLV-SOL-52-24V",
            "name": "5/2 Way Solenoid Valve 24V DC",
            "category": "Industrial Valves",
            "description": "Solenoid valve",
            "base_selling_price": "2450.00"
        }
    ]
    res = gemini.match_line_item(line_item, candidates)
    assert isinstance(res, ProductMatchingResult)
    assert len(res.matches) > 0
    top_match = res.matches[0]
    assert top_match.product_sku == "CYL-PNE-50-100-DA"
    assert top_match.match_type in ["exact_match", "possible_equivalent"]


@pytest.mark.skipif(not os.getenv("GEMINI_API_KEY"), reason="Real Gemini API test runs only when GEMINI_API_KEY is configured")
def test_real_gemini_integration():
    gemini = GeminiService()
    assert gemini.is_available()
    res = gemini.extract_rfq_data("Please send quote for 5 units of 24V DC solenoid valves.")
    assert len(res.requested_products) > 0
