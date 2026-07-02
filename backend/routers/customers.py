from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Customer, Sale
from schemas import CustomerCreate, CustomerOut, CustomerDetail
from typing import List

router = APIRouter(prefix="/api/customers", tags=["customers"])

@router.get("/", response_model=List[CustomerOut])
def list_customers(search: str = "", db: Session = Depends(get_db)):
    q = db.query(Customer)
    if search:
        q = q.filter((Customer.name.ilike(f"%{search}%")) | (Customer.phone.ilike(f"%{search}%")))
    return q.all()

@router.post("/", response_model=CustomerOut)
def create(data: CustomerCreate, db: Session = Depends(get_db)):
    c = Customer(**data.model_dump()); db.add(c); db.commit(); db.refresh(c); return c

@router.get("/{id}", response_model=CustomerDetail)
def get_customer(id: int, db: Session = Depends(get_db)):
    c = db.query(Customer).filter(Customer.id == id).first()
    if not c: raise HTTPException(404, "Not found")
    recent = db.query(Sale).filter(Sale.customer_id == id).order_by(Sale.created_at.desc()).limit(10).all()
    return {**{k: v for k, v in c.__dict__.items() if not k.startswith("_")},
            "recent_sales": [{"id": s.id, "date": s.created_at, "total": s.total, "payment": s.payment_method} for s in recent]}

@router.put("/{id}", response_model=CustomerOut)
def update(id: int, data: CustomerCreate, db: Session = Depends(get_db)):
    c = db.query(Customer).filter(Customer.id == id).first()
    if not c: raise HTTPException(404, "Not found")
    for k, v in data.model_dump().items(): setattr(c, k, v)
    db.commit(); db.refresh(c); return c

@router.get("/stats/tiers")
def tiers(db: Session = Depends(get_db)):
    customers = db.query(Customer).all()
    t = {"VIP": 0, "Gold": 0, "Silver": 0, "Base": 0}
    for c in customers: t[c.tier] = t.get(c.tier, 0) + 1
    return {"total": len(customers), "tiers": t}
