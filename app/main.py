from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional

from . import models, schemas
from .database import get_db, engine

# Для автоматического создания таблиц (если Alembic еще не настроен)
# models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Chocolate Store API")


# 1. POST: Создать категорию
@app.post("/categories/", response_model=schemas.CategoryOut)
def create_category(category: schemas.CategoryCreate, db: Session = Depends(get_db)):
    db_category = models.Category(**category.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category


# 2. GET: Получить все категории
@app.get("/categories/", response_model=List[schemas.CategoryOut])
def read_categories(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return db.query(models.Category).offset(skip).limit(limit).all()


# 3. POST: Создать шоколад
@app.post("/chocolates/", response_model=schemas.ChocolateOut)
def create_chocolate(chocolate: schemas.ChocolateCreate, db: Session = Depends(get_db)):
    db_chocolate = models.Chocolate(**chocolate.model_dump())
    db.add(db_chocolate)
    db.commit()
    db.refresh(db_chocolate)
    return db_chocolate


# 4. GET: Получить список шоколада
@app.get("/chocolates/", response_model=List[schemas.ChocolateOut])
def read_chocolates(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return db.query(models.Chocolate).offset(skip).limit(limit).all()


# --- Analytics endpoints for chocolates (before {chocolate_id} routes) ---

# 5. GET: Средняя цена шоколада
@app.get("/chocolates/avg-price", response_model=schemas.ChocolateStatsOut)
def get_avg_price(
    category_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Получить среднюю цену шоколада, опционально по категории."""
    query = db.query(models.Chocolate)
    if category_id:
        query = query.filter(models.Chocolate.category_id == category_id)
    chocolates = query.all()

    if not chocolates:
        return schemas.ChocolateStatsOut(average_price=0.0, total_chocolates=0, category_id=category_id)

    avg_price = round(sum(c.price for c in chocolates) / len(chocolates), 2)
    return schemas.ChocolateStatsOut(
        average_price=avg_price,
        total_chocolates=len(chocolates),
        category_id=category_id
    )


# 6. GET: Общий остаток шоколада на складе
@app.get("/chocolates/total-stock", response_model=schemas.StockStatsOut)
def get_total_stock(db: Session = Depends(get_db)):
    """Получить суммарный остаток шоколада на складе."""
    chocolates = db.query(models.Chocolate).all()
    total_stock = sum(c.stock for c in chocolates)
    return schemas.StockStatsOut(total_stock=total_stock)


# 7. GET: Самый дорогой шоколад
@app.get("/chocolates/expensive", response_model=schemas.ChocolateStatsSingleOut)
def get_expensive_chocolate(db: Session = Depends(get_db)):
    """Получить самый дорогой шоколад по цене."""
    chocolate = db.query(models.Chocolate).order_by(models.Chocolate.price.desc()).first()
    if not chocolate:
        raise HTTPException(status_code=404, detail="No chocolates found")
    return schemas.ChocolateStatsSingleOut(
        id=chocolate.id,
        name=chocolate.name,
        price=chocolate.price
    )


# 8. GET: Самый дешёвый шоколад
@app.get("/chocolates/cheap", response_model=schemas.ChocolateStatsSingleOut)
def get_cheap_chocolate(db: Session = Depends(get_db)):
    """Получить самый дешёвый шоколад по цене."""
    chocolate = db.query(models.Chocolate).order_by(models.Chocolate.price.asc()).first()
    if not chocolate:
        raise HTTPException(status_code=404, detail="No chocolates found")
    return schemas.ChocolateStatsSingleOut(
        id=chocolate.id,
        name=chocolate.name,
        price=chocolate.price
    )


# 9. GET: Самый популярный шоколад
@app.get("/chocolates/popular", response_model=schemas.PopularChocolateOut)
def get_popular_chocolate(db: Session = Depends(get_db)):
    """Получить самый популярный шоколад по суммарному количеству продаж."""
    order_items = db.query(models.OrderItem).all()
    if not order_items:
        raise HTTPException(status_code=404, detail="No orders found")

    sales_count = {}
    for item in order_items:
        sales_count[item.chocolate_id] = sales_count.get(item.chocolate_id, 0) + item.quantity

    popular_id = max(sales_count.keys(), key=lambda cid: sales_count[cid])
    chocolate = db.query(models.Chocolate).filter(models.Chocolate.id == popular_id).first()

    if not chocolate:
        raise HTTPException(status_code=404, detail="Chocolate not found")

    return schemas.PopularChocolateOut(
        chocolate_id=chocolate.id,
        chocolate_name=chocolate.name,
        total_quantity_sold=sales_count[popular_id]
    )


# 10. GET: Получить конкретный шоколад по ID
@app.get("/chocolates/{chocolate_id}", response_model=schemas.ChocolateOut)
def read_chocolate(chocolate_id: int, db: Session = Depends(get_db)):
    db_chocolate = db.query(models.Chocolate).filter(models.Chocolate.id == chocolate_id).first()
    if db_chocolate is None:
        raise HTTPException(status_code=404, detail="Chocolate not found")
    return db_chocolate


# 11. PUT: Обновить данные о шоколаде
@app.put("/chocolates/{chocolate_id}", response_model=schemas.ChocolateOut)
def update_chocolate(chocolate_id: int, chocolate: schemas.ChocolateCreate, db: Session = Depends(get_db)):
    db_chocolate = db.query(models.Chocolate).filter(models.Chocolate.id == chocolate_id).first()
    if db_chocolate is None:
        raise HTTPException(status_code=404, detail="Chocolate not found")

    for key, value in chocolate.model_dump().items():
        setattr(db_chocolate, key, value)

    db.commit()
    db.refresh(db_chocolate)
    return db_chocolate


# 7. DELETE: Удалить шоколад
@app.delete("/chocolates/{chocolate_id}")
def delete_chocolate(chocolate_id: int, db: Session = Depends(get_db)):
    db_chocolate = db.query(models.Chocolate).filter(models.Chocolate.id == chocolate_id).first()
    if db_chocolate is None:
        raise HTTPException(status_code=404, detail="Chocolate not found")
    db.delete(db_chocolate)
    db.commit()
    return {"message": "Chocolate deleted successfully"}


# 8. POST: Создать покупателя
@app.post("/customers/", response_model=schemas.CustomerOut)
def create_customer(customer: schemas.CustomerCreate, db: Session = Depends(get_db)):
    db_customer = models.Customer(**customer.model_dump())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer


# 9. POST: Создать заказ
@app.post("/orders/", response_model=schemas.OrderOut)
def create_order(order: schemas.OrderCreate, db: Session = Depends(get_db)):
    db_order = models.Order(customer_id=order.customer_id)
    db.add(db_order)
    db.commit()
    db.refresh(db_order)

    for item in order.items:
        db_item = models.OrderItem(
            order_id=db_order.id,
            chocolate_id=item.chocolate_id,
            quantity=item.quantity
        )
        db.add(db_item)
    db.commit()
    return db_order


# 10. GET: Получить все заказы
@app.get("/orders/", response_model=List[schemas.OrderOut])
def read_orders(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return db.query(models.Order).offset(skip).limit(limit).all()


# ============================================================
# Analytics endpoints (continued)
# ============================================================

# 12. GET: Стоимость остатков в категории
@app.get("/categories/{category_id}/stock-value", response_model=schemas.CategoryStatsOut)
def get_category_stock_value(category_id: int, db: Session = Depends(get_db)):
    """Получить суммарную стоимость остатков шоколада в категории."""
    category = db.query(models.Category).filter(models.Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    chocolates = db.query(models.Chocolate).filter(models.Chocolate.category_id == category_id).all()
    total_value = round(sum(c.price * c.stock for c in chocolates), 2)
    return schemas.CategoryStatsOut(
        category_id=category_id,
        total_stock_value=total_value,
        chocolates_count=len(chocolates)
    )


# 13. GET: Сумма заказа
@app.get("/orders/{order_id}/total", response_model=schemas.OrderTotalOut)
def get_order_total(order_id: int, db: Session = Depends(get_db)):
    """Получить суммарную стоимость заказа."""
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    items = db.query(models.OrderItem).filter(models.OrderItem.order_id == order_id).all()
    total_amount = 0.0
    for item in items:
        chocolate = db.query(models.Chocolate).filter(models.Chocolate.id == item.chocolate_id).first()
        if chocolate:
            total_amount += chocolate.price * item.quantity

    return schemas.OrderTotalOut(
        order_id=order_id,
        total_amount=round(total_amount, 2),
        items_count=len(items)
    )


# 14. GET: Общая выручка
@app.get("/orders/total-revenue", response_model=schemas.RevenueStatsOut)
def get_total_revenue(
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Получить общую выручку, опционально по статусу заказа."""
    orders_query = db.query(models.Order)
    if status:
        orders_query = orders_query.filter(models.Order.status == status)
    orders = orders_query.all()

    total_revenue = 0.0
    for order in orders:
        items = db.query(models.OrderItem).filter(models.OrderItem.order_id == order.id).all()
        for item in items:
            chocolate = db.query(models.Chocolate).filter(models.Chocolate.id == item.chocolate_id).first()
            if chocolate:
                total_revenue += chocolate.price * item.quantity

    return schemas.RevenueStatsOut(
        total_revenue=round(total_revenue, 2),
        status_filter=status
    )


# 15. GET: Статистика заказов по статусам
@app.get("/stats/orders-by-status", response_model=List[schemas.OrdersByStatusOut])
def get_orders_by_status(db: Session = Depends(get_db)):
    """Получить количество заказов по каждому статусу."""
    orders = db.query(models.Order).all()
    status_counts = {}
    for order in orders:
        status_counts[order.status] = status_counts.get(order.status, 0) + 1

    return [
        schemas.OrdersByStatusOut(status=status, count=count)
        for status, count in status_counts.items()
    ]


# 16. GET: Топ покупатель по тратам
@app.get("/customers/top", response_model=schemas.TopCustomerOut)
def get_top_customer(db: Session = Depends(get_db)):
    """Получить покупателя с наибольшей суммой заказов."""
    customers = db.query(models.Customer).all()
    if not customers:
        raise HTTPException(status_code=404, detail="No customers found")

    max_spent = 0.0
    top_customer = None

    for customer in customers:
        orders = db.query(models.Order).filter(models.Order.customer_id == customer.id).all()
        total_spent = 0.0
        for order in orders:
            items = db.query(models.OrderItem).filter(models.OrderItem.order_id == order.id).all()
            for item in items:
                chocolate = db.query(models.Chocolate).filter(models.Chocolate.id == item.chocolate_id).first()
                if chocolate:
                    total_spent += chocolate.price * item.quantity

        if total_spent > max_spent:
            max_spent = total_spent
            top_customer = customer

    if not top_customer:
        raise HTTPException(status_code=404, detail="No orders found")

    return schemas.TopCustomerOut(
        customer_id=top_customer.id,
        customer_name=top_customer.name,
        total_spent=round(max_spent, 2)
    )