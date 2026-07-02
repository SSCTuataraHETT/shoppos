from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from database import engine, Base
from routers import auth, sales, inventory, customers, reports, ai
from auth import get_password_hash
import os

app = FastAPI(title="ShopPOS API", version="1.0")

@app.middleware("http")
async def cors_handler(request: Request, call_next):
    if request.method == "OPTIONS":
        response = JSONResponse(content={})
        origin = request.headers.get("origin", "*")
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
        response.headers["Access-Control-Allow-Headers"] = "*"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        return response
    response = await call_next(request)
    origin = request.headers.get("origin", "*")
    response.headers["Access-Control-Allow-Origin"] = origin
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
    response.headers["Access-Control-Allow-Headers"] = "*"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    return response

Base.metadata.create_all(bind=engine)

def seed():
    from database import SessionLocal
    from models import User, Product, Customer
    db = SessionLocal()
    if db.query(User).first():
        db.close()
        return
    db.add_all([
        User(username="admin", password_hash=get_password_hash("admin123"), name="Администратор", role="admin"),
        User(username="cashier", password_hash=get_password_hash("cashier123"), name="Кассир", role="cashier"),
    ])
    db.add_all([
        Product(name="Футболка белая", barcode="123456789", category="Одежда", sell_price=150000, cost_price=80000, stock=12, min_stock=5),
        Product(name="Джинсы синие", barcode="987654321", category="Одежда", sell_price=320000, cost_price=180000, stock=3, min_stock=5),
        Product(name="Кроссовки Nike", barcode="555666777", category="Обувь", sell_price=650000, cost_price=400000, stock=8, min_stock=3),
        Product(name="Куртка зимняя", barcode="111222333", category="Одежда", sell_price=890000, cost_price=550000, stock=0, min_stock=2),
        Product(name="Шапка вязаная", barcode="444555666", category="Аксессуары", sell_price=85000, cost_price=40000, stock=45, min_stock=10),
        Product(name="Ремень кожаный", barcode="777888999", category="Аксессуары", sell_price=120000, cost_price=60000, stock=2, min_stock=5),
    ])
    db.add_all([
        Customer(name="Азиз Каримов", phone="+998 90 123 45 67", email="aziz@mail.uz", tier="VIP", loyalty_points=2450, total_spent=4500000),
        Customer(name="Мария Иванова", phone="+998 91 234 56 78", email="maria@gmail.com", tier="Gold", loyalty_points=1200, total_spent=2100000),
        Customer(name="Бекзод Тошев", phone="+998 93 345 67 89", tier="Silver", loyalty_points=450, total_spent=800000),
        Customer(name="Нодира Ахмедова", phone="+998 94 456 78 90", email="nodira@ya.ru", tier="Base", loyalty_points=0, total_spent=150000),
    ])
    db.commit(); db.close()

seed()

# API routes
app.include_router(auth.router)
app.include_router(sales.router)
app.include_router(inventory.router)
app.include_router(customers.router)
app.include_router(reports.router)
app.include_router(ai.router)

@app.get("/api/health")
def health(): return {"status": "ok"}

# Static files (assets, css, js)
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/assets", StaticFiles(directory=os.path.join(static_dir, "assets")), name="assets")

# SPA fallback — отдаём index.html для всех остальных путей
static_index = os.path.join(static_dir, "index.html")

@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    if full_path.startswith("api/"):
        return JSONResponse({"detail": "Not found"}, status_code=404)
    if os.path.exists(static_index):
        return FileResponse(static_index)
    return JSONResponse({"detail": "Not found"}, status_code=404)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
