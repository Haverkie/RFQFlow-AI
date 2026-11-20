import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse
from app.dependencies import get_current_user
from app.services.audit_service import AuditService

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("", response_model=List[CustomerResponse])
def list_customers(
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Customer).filter(Customer.organization_id == current_user.organization_id)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (Customer.company_name.ilike(pattern)) |
            (Customer.email.ilike(pattern)) |
            (Customer.contact_person.ilike(pattern))
        )
    return query.order_by(Customer.company_name.asc()).all()


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_customer(
    data: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer = Customer(
        organization_id=current_user.organization_id,
        **data.model_dump()
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)

    AuditService.log(
        db,
        organization_id=current_user.organization_id,
        user_id=current_user.id,
        action="create_customer",
        entity_type="customer",
        entity_id=str(customer.id),
        change_summary=f"Created customer '{customer.company_name}'"
    )
    return customer


@router.get("/{id}", response_model=CustomerResponse)
def get_customer(
    id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer = db.query(Customer).filter(
        Customer.id == id,
        Customer.organization_id == current_user.organization_id
    ).first()
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    return customer


@router.put("/{id}", response_model=CustomerResponse)
def update_customer(
    id: uuid.UUID,
    data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    customer = db.query(Customer).filter(
        Customer.id == id,
        Customer.organization_id == current_user.organization_id
    ).first()
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")

    update_dict = data.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(customer, field, val)

    db.commit()
    db.refresh(customer)

    AuditService.log(
        db,
        organization_id=current_user.organization_id,
        user_id=current_user.id,
        action="update_customer",
        entity_type="customer",
        entity_id=str(customer.id),
        change_summary=f"Updated customer '{customer.company_name}'"
    )
    return customer
