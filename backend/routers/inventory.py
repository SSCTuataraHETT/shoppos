from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models import Product
from schemas import ProductCreate, ProductOut
from typing import List

router = APIRouter(prefix="/api/inventory", tags=["inventory"])

def _status(p: Product):
    if p.stock == 0: return "critical"
    if p.stock <= p.min_stock: return "low"
    return "ok"

@router.get("/", response_model=List[ProductOut])
def list_products(search: str = "", category: str = "", db: Session = Depends(get_db)):
    q = db.query(Product)
    if search:
        q = q.filter((Product.name.ilike(f"%{search}%")) | (Product.barcode.ilike(f"%{search}%")))
    if category:
        q = q.filter(Product.category == category)
    items = q.all()
    for p in items: p.stock_status = _status(p)
    return items

@router.post("/", response_model=ProductOut)
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    p = Product(**data.model_dump())
    db.add(p); db.commit(); db.refresh(p)
    p.stock_status = _status(p); return p

@router.put("/{id}", response_model=ProductOut)
def update_product(id: int, data: ProductCreate, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id == id).first()
    if not p: raise HTTPException(404, "Not found")
    for k, v in data.model_dump().items(): setattr(p, k, v)
    db.commit(); db.refresh(p); p.stock_status = _status(p); return p

@router.delete("/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id == id).first()
    if not p: raise HTTPException(404, "Not found")
    db.delete(p); db.commit(); return {"ok": True}

@router.get("/alerts", response_model=List[ProductOut])
def alerts(db: Session = Depends(get_db)):
    items = db.query(Product).filter(Product.stock <= Product.min_stock).all()
    for p in items: p.stock_status = _status(p)
    return items

@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    products = db.query(Product).all()
    return {"total_sku": len(products), "total_value": sum(p.stock * p.cost_price for p in products)}

@router.get("/barcode/{bc}", response_model=ProductOut)
def by_barcode(bc: str, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.barcode == bc).first()
    if not p: raise HTTPException(404, "Not found")
    p.stock_status = _status(p); return p

@router.post("/{id}/restock")
def restock(id: int, qty: int = Query(...), db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id == id).first()
    if not p: raise HTTPException(404, "Not found")
    p.stock += qty; db.commit(); db.refresh(p); p.stock_status = _status(p); return p
