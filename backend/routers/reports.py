from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Sale, SaleItem, Product

router = APIRouter(prefix="/api/reports", tags=["reports"])

@router.get("/summary")
def summary(period: str = "month", db: Session = Depends(get_db)):
    sales = db.query(Sale).all()
    total_revenue = sum(s.total for s in sales)
    total_cost = 0
    for s in sales:
        for i in s.items:
            p = db.query(Product).filter(Product.id == i.product_id).first()
            if p: total_cost += i.quantity * p.cost_price
    profit = total_revenue - total_cost
    margin = round((profit / total_revenue) * 100, 1) if total_revenue else 0
    return {"net_profit": profit, "margin_pct": margin, "daily": []}

@router.get("/top-products")
def top_products(period: str = "month", db: Session = Depends(get_db)):
    items = db.query(SaleItem).all()
    stats = {}
    for i in items:
        if i.product_id not in stats: stats[i.product_id] = {"qty": 0, "rev": 0}
        stats[i.product_id]["qty"] += i.quantity
        stats[i.product_id]["rev"] += i.quantity * i.price
    result = []
    for pid, s in sorted(stats.items(), key=lambda x: x[1]["rev"], reverse=True)[:10]:
        p = db.query(Product).filter(Product.id == pid).first()
        result.append({"name": p.name if p else "?", "qty_sold": s["qty"], "revenue": s["rev"]})
    return result

@router.get("/payment-methods")
def payment_methods(db: Session = Depends(get_db)):
    sales = db.query(Sale).all()
    methods = {}
    for s in sales:
        m = s.payment_method or "cash"
        if m not in methods: methods[m] = {"total": 0, "count": 0}
        methods[m]["total"] += s.total; methods[m]["count"] += 1
    return [{"method": k, "total": v["total"], "count": v["count"]} for k, v in methods.items()]
