import io
import csv
import json
import uuid
from decimal import Decimal
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from fastapi.responses import Response
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.models.user import User
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.dependencies import get_current_user
from app.services.audit_service import AuditService

router = APIRouter(prefix="/products", tags=["Product Catalogue"])


@router.get("", response_model=List[ProductResponse])
def list_products(
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    stock_status: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Product).filter(Product.organization_id == current_user.organization_id)
    if is_active is not None:
        query = query.filter(Product.is_active == is_active)
    if category:
        query = query.filter(Product.category == category)
    if stock_status:
        query = query.filter(Product.stock_status == stock_status)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Product.name.ilike(pattern),
                Product.sku.ilike(pattern),
                Product.description.ilike(pattern)
            )
        )
    return query.order_by(Product.category.asc(), Product.name.asc()).all()


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check duplicate SKU in organization
    existing = db.query(Product).filter(
        Product.organization_id == current_user.organization_id,
        Product.sku == data.sku
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Product with SKU '{data.sku}' already exists.")

    product = Product(
        organization_id=current_user.organization_id,
        **data.model_dump()
    )
    db.add(product)
    db.commit()
    db.refresh(product)

    AuditService.log(
        db,
        organization_id=current_user.organization_id,
        user_id=current_user.id,
        action="create_product",
        entity_type="product",
        entity_id=str(product.id),
        change_summary=f"Created catalogue product {product.sku} ({product.name})"
    )
    return product


@router.get("/export-csv")
def export_products_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    products = db.query(Product).filter(
        Product.organization_id == current_user.organization_id
    ).order_by(Product.sku.asc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "sku", "name", "category", "description", "unit_of_measurement",
        "base_selling_price", "currency", "hsn_code", "tax_rate_percent",
        "stock_status", "stock_quantity", "lead_time_days", "specifications_json"
    ])

    for p in products:
        writer.writerow([
            p.sku,
            p.name,
            p.category,
            p.description or "",
            p.unit_of_measurement,
            str(p.base_selling_price),
            p.currency,
            p.hsn_code or "",
            str(p.tax_rate_percent),
            p.stock_status,
            p.stock_quantity,
            p.lead_time_days,
            json.dumps(p.technical_specifications)
        ])

    csv_data = output.getvalue()
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="product_catalogue.csv"'}
    )


@router.post("/import-csv")
async def import_products_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    content = await file.read()
    try:
        decoded = content.decode("utf-8")
    except UnicodeDecodeError:
        decoded = content.decode("latin-1")

    reader = csv.DictReader(io.StringIO(decoded))
    imported_count = 0
    updated_count = 0

    for row in reader:
        sku = row.get("sku", "").strip()
        if not sku:
            continue

        existing = db.query(Product).filter(
            Product.organization_id == current_user.organization_id,
            Product.sku == sku
        ).first()

        specs = {}
        if "specifications_json" in row and row["specifications_json"]:
            try:
                specs = json.loads(row["specifications_json"])
            except Exception:
                specs = {}

        if existing:
            existing.name = row.get("name", existing.name)
            existing.category = row.get("category", existing.category)
            existing.description = row.get("description", existing.description)
            existing.base_selling_price = Decimal(str(row.get("base_selling_price", existing.base_selling_price)))
            existing.unit_of_measurement = row.get("unit_of_measurement", existing.unit_of_measurement)
            existing.tax_rate_percent = Decimal(str(row.get("tax_rate_percent", existing.tax_rate_percent)))
            if specs:
                existing.technical_specifications = specs
            updated_count += 1
        else:
            new_prod = Product(
                organization_id=current_user.organization_id,
                sku=sku,
                name=row.get("name", sku),
                category=row.get("category", "General Industrial"),
                description=row.get("description", ""),
                technical_specifications=specs,
                unit_of_measurement=row.get("unit_of_measurement", "PCS"),
                base_selling_price=Decimal(str(row.get("base_selling_price", "1000.00"))),
                currency=row.get("currency", "INR"),
                hsn_code=row.get("hsn_code", "8481"),
                tax_rate_percent=Decimal(str(row.get("tax_rate_percent", "18.00"))),
                stock_status=row.get("stock_status", "in_stock"),
                stock_quantity=int(row.get("stock_quantity", 50)),
                lead_time_days=int(row.get("lead_time_days", 7)),
                is_demo_data=False
            )
            db.add(new_prod)
            imported_count += 1

    db.commit()
    return {"imported": imported_count, "updated": updated_count}


@router.get("/{id}", response_model=ProductResponse)
def get_product(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(
        Product.id == id,
        Product.organization_id == current_user.organization_id
    ).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


@router.put("/{id}", response_model=ProductResponse)
def update_product(
    id: uuid.UUID,
    data: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(
        Product.id == id,
        Product.organization_id == current_user.organization_id
    ).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    update_dict = data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(product, field, val)

    db.commit()
    db.refresh(product)

    AuditService.log(
        db,
        organization_id=current_user.organization_id,
        user_id=current_user.id,
        action="update_product",
        entity_type="product",
        entity_id=str(product.id),
        change_summary=f"Updated catalogue product {product.sku}"
    )
    return product


@router.delete("/{id}")
def archive_product(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(
        Product.id == id,
        Product.organization_id == current_user.organization_id
    ).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    # Soft archive
    product.is_active = False
    db.commit()

    AuditService.log(
        db,
        organization_id=current_user.organization_id,
        user_id=current_user.id,
        action="archive_product",
        entity_type="product",
        entity_id=str(product.id),
        change_summary=f"Archived product {product.sku}"
    )
    return {"message": f"Product {product.sku} archived successfully"}
