from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Product, Customer, Sale
import os

router = APIRouter(prefix="/api/ai", tags=["ai"])

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

try:
    import openai
    if OPENAI_API_KEY: openai.api_key = OPENAI_API_KEY
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

def _build_context(db: Session):
    products = db.query(Product).all()
    customers = db.query(Customer).all()
    sales = db.query(Sale).all()
    total_revenue = sum(s.total for s in sales)
    low_stock = [p for p in products if p.stock <= p.min_stock]
    return {"products": products, "customers": customers, "sales": sales, "total_revenue": total_revenue, "low_stock": low_stock}

@router.get("/insights")
def insights(db: Session = Depends(get_db)):
    ctx = _build_context(db)
    if not OPENAI_API_KEY or not HAS_OPENAI:
        restock = [{"name": p.name, "stock": p.stock} for p in ctx["low_stock"][:5]]
        stale = [{"name": p.name, "days": 30} for p in ctx["products"] if p.stock > 20][:5]
        churn = [{"name": c.name, "days_since": 30} for c in ctx["customers"] if not c.last_visit][:5]
        return {"restock": restock, "seasonal": [{"trend": "Демо-режим", "recommendation": "Пока без ии :( купи апи ключ бич ебучий"}], "churn": churn, "stale": stale}
    prompt = (
        "Ты — аналитик розничного магазина.\n"
        f"Товаров: {len(ctx['products'])}, Продаж: {len(ctx['sales'])}, Выручка: {ctx['total_revenue']}, Критично мало: {len(ctx['low_stock'])}\n"
        "Дай 4 короткие рекомендации в JSON: 1.Что закупить 2.Сезонные тренды 3.Клиенты риск оттока 4.Застой"
    )
    try:
        resp = openai.ChatCompletion.create(model="gpt-3.5-turbo", messages=[{"role": "user", "content": prompt}], temperature=0.7)
        text = resp.choices[0].message.content
        return {"restock": [], "seasonal": [{"trend": "AI-анализ", "recommendation": text}], "churn": [], "stale": []}
    except Exception as e:
        return {"restock": [], "seasonal": [{"trend": "Ошибка", "recommendation": str(e)}], "churn": [], "stale": []}

@router.get("/chat")
def chat(q: str, db: Session = Depends(get_db)):
    if not OPENAI_API_KEY or not HAS_OPENAI:
        return {"answer": f"Далбаёб с ботом переписывается:("}
    try:
        resp = openai.ChatCompletion.create(model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": "Ты аналитик магазина. Отвечай кратко на русском."},
                        {"role": "user", "content": q}], temperature=0.7)
        return {"answer": resp.choices[0].message.content}
    except Exception as e:
        return {"answer": f"Ошибка: {str(e)}"}
