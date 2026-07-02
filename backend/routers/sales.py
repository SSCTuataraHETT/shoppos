from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Sale, SaleItem, Product, Customer
from schemas import SaleCreate, SaleOut
from typing import List
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/sales", tags=["sales"])

@router.post("/", response_model=SaleOut)
def create_sale(data: SaleCreate, db: Session = Depends(get_db)):
    total = sum(i.price * i.quantity for i in data.items) - data.discount
    sale = Sale(customer_id=data.customer_id, total=total, discount=data.discount,
                payment_method=data.payment_method, cashier=data.cashier)
    db.add(sale); db.commit(); db.refresh(sale)
    for i in data.items:
        si = SaleItem(sale_id=sale.id, product_id=i.product_id, quantity=i.quantity, price=i.price)
        db.add(si)
        p = db.query(Product).filter(Product.id == i.product_id).first()
        if p: p.stock -= i.quantity
    if data.customer_id:
        c = db.query(Customer).filter(Customer.id == data.customer_id).first()
        if c:
            c.total_spent = (c.total_spent or 0) + total
            c.last_visit = datetime.utcnow()
            c.loyalty_points = (c.loyalty_points or 0) + int(total * 0.01)
    db.commit(); db.refresh(sale); return sale

@router.get("/")
def list_sales(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return db.query(Sale).order_by(Sale.created_at.desc()).offset(skip).limit(limit).all()

@router.get("/today")
def today_stats(db: Session = Depends(get_db)):
    today = datetime.utcnow().date()
    start = datetime.combine(today, datetime.min.time())
    end = datetime.combine(today + timedelta(days=1), datetime.min.time())
    sales = db.query(Sale).filter(Sale.created_at >= start, Sale.created_at < end).all()
    total = sum(s.total for s in sales); count = len(sales)
    avg = total / count if count else 0
    y_start = start - timedelta(days=1); y_end = start
    y_sales = db.query(Sale).filter(Sale.created_at >= y_start, Sale.created_at < y_end).all()
    y_total = sum(s.total for s in y_sales)
    growth = round(((total - y_total) / y_total) * 100, 1) if y_total else 0
    return {"total": total, "count": count, "avg_check": round(avg, 0), "growth_percent": growth}

@router.get("/weekly")
def weekly(db: Session = Depends(get_db)):
    days = []
    for i in range(6, -1, -1):
        d = datetime.utcnow().date() - timedelta(days=i)
        start = datetime.combine(d, datetime.min.time())
        end = datetime.combine(d + timedelta(days=1), datetime.min.time())
        sales = db.query(Sale).filter(Sale.created_at >= start, Sale.created_at < end).all()
        total = sum(s.total for s in sales)
        days.append({"date": d.strftime("%d %b"), "total": total})
    return days
