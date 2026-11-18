from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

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


# 5. GET: Получить конкретный шоколад по ID
@app.get("/chocolates/{chocolate_id}", response_model=schemas.ChocolateOut)
def read_chocolate(chocolate_id: int, db: Session = Depends(get_db)):
    db_chocolate = db.query(models.Chocolate).filter(models.Chocolate.id == chocolate_id).first()
    if db_chocolate is None:
        raise HTTPException(status_code=404, detail="Chocolate not found")
    return db_chocolate


# 6. PUT: Обновить данные о шоколаде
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