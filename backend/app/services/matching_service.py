from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from app.models.product import Product
from app.models.rfq import RFQLineItem, ProductMatch
from app.services.gemini_service import GeminiService


class MatchingService:
    def __init__(self, db: Session, gemini_service: Optional[GeminiService] = None):
        self.db = db
        self.gemini = gemini_service or GeminiService()

    def search_candidates(self, org_id, query_text: str, limit: int = 10) -> List[Product]:
        """
        Retrieves candidate catalogue products using token relevance scoring against SKU, name, and description.
        """
        stop_words = {'standard', 'high', 'series', 'industrial', 'type', 'duty', 'single', 'piece', 'way', 'inch'}
        words = [
            w.strip().lower() 
            for w in query_text.replace('-', ' ').replace('/', ' ').replace('"', ' ').replace("'", ' ').split() 
            if len(w.strip()) >= 2 and w.strip().lower() not in stop_words
        ]
        
        base_query = self.db.query(Product).filter(
            Product.organization_id == org_id,
            Product.is_active == True
        )
        all_prods = base_query.all()
        if not words or not all_prods:
            return all_prods[:limit]

        scored = []
        for p in all_prods:
            target_str = f"{p.sku} {p.name} {p.category} {p.description}".lower()
            score = 0
            for w in words:
                if w in target_str:
                    score += 3 if w in p.sku.lower() else (2 if w in p.name.lower() else 1)
            if score > 0:
                scored.append((score, p))

        scored.sort(key=lambda x: x[0], reverse=True)
        results = [p for _, p in scored[:limit]]
        return results if results else all_prods[:limit]

    def match_rfq_line_item(self, line_item: RFQLineItem, org_id) -> List[ProductMatch]:
        """
        Executes AI & catalogue matching for a single RFQLineItem and persists matches.
        """
        # 1. Search candidate products
        search_query = f"{line_item.requested_product_name} {line_item.requested_description or ''}"
        candidates = self.search_candidates(org_id, search_query, limit=10)

        candidate_dicts = [
            {
                "sku": p.sku,
                "name": p.name,
                "category": p.category,
                "description": p.description,
                "specifications": p.technical_specifications,
                "price": str(p.base_selling_price),
                "stock_status": p.stock_status
            }
            for p in candidates
        ]

        item_dict = {
            "item_number": line_item.item_number,
            "requested_product_name": line_item.requested_product_name,
            "requested_description": line_item.requested_description,
            "specifications": line_item.specifications,
            "quantity": float(line_item.quantity),
            "unit": line_item.unit
        }

        # 2. Compare technical compatibility via Gemini
        match_result = self.gemini.match_line_item(item_dict, candidate_dicts)

        # 3. Clear existing auto-matches if not manually overridden
        existing_matches = self.db.query(ProductMatch).filter(
            ProductMatch.rfq_line_item_id == line_item.id
        ).all()
        has_manual_override = any(m.is_manually_overridden for m in existing_matches)

        if not has_manual_override:
            for em in existing_matches:
                self.db.delete(em)
            self.db.flush()

        persisted_matches = []
        sku_to_product = {p.sku: p for p in candidates}

        # Select top match by default if high confidence
        is_first = True
        for m in match_result.matches:
            matched_prod = sku_to_product.get(m.product_sku)
            if not matched_prod and m.product_sku:
                matched_prod = self.db.query(Product).filter(
                    Product.organization_id == org_id,
                    Product.sku == m.product_sku
                ).first()

            prod_id = matched_prod.id if matched_prod else (candidates[0].id if candidates else None)

            match_record = ProductMatch(
                rfq_line_item_id=line_item.id,
                product_id=prod_id,
                match_type=m.match_type,
                confidence_score=m.confidence_score,
                compatibility_notes=m.compatibility_explanation,
                missing_specifications=m.missing_specifications,
                suggested_substitute=m.suggested_substitute,
                is_selected=is_first and m.match_type in ["exact_match", "possible_equivalent"],
                is_manually_overridden=False
            )
            self.db.add(match_record)
            persisted_matches.append(match_record)
            if match_record.is_selected:
                is_first = False

        self.db.commit()
        return persisted_matches
