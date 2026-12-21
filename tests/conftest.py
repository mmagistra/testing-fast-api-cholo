"""
Общая конфигурация тестов.

Использует in-memory SQLite вместо PostgreSQL:
- тесты не требуют запущенного Docker и Postgres;
- каждая тестовая функция получает свежую чистую БД с сидами
  из data.sql (те же данные, что и в postgres-варианте).
"""
import os

# ВАЖНО: задаём URL БД до импорта app.database (он читает env при импорте)
os.environ["DATABASE_URL"] = "sqlite://"

import allure
from datetime import datetime, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app
from app import models


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


def _seed(db):
    """Заполняет БД теми же данными, что и data.sql."""
    db.add_all([
        models.Category(id=1, name="Горький шоколад"),
        models.Category(id=2, name="Молочный шоколад"),
        models.Category(id=3, name="Белый шоколад"),
        models.Category(id=4, name="Веганский шоколад"),
        models.Category(id=5, name="Трюфели ручной работы"),
    ])
    db.add_all([
        models.Chocolate(id=1, name="Эквадор 75%", description="Премиальный темный шоколад", price=4.50, stock=100, category_id=1),
        models.Chocolate(id=2, name="Мадагаскар 85%", description="Экстра-горький шоколад", price=5.00, stock=50, category_id=1),
        models.Chocolate(id=3, name="Альпийское молоко", description="Нежный молочный шоколад", price=3.50, stock=200, category_id=2),
        models.Chocolate(id=4, name="Карамель и соль", description="Молочный шоколад с карамелью", price=4.00, stock=150, category_id=2),
        models.Chocolate(id=5, name="Белая ваниль", description="Классический белый шоколад", price=3.80, stock=80, category_id=3),
        models.Chocolate(id=6, name="Кокосовый рай", description="Веганский шоколад на кокосовом молоке", price=4.80, stock=60, category_id=4),
        models.Chocolate(id=7, name="Классический трюфель", description="Трюфель с какао-пудрой", price=1.20, stock=300, category_id=5),
    ])
    db.add_all([
        models.Customer(id=1, name="Иван Иванов", email="ivan@example.com"),
        models.Customer(id=2, name="Анна Смирнова", email="anna@example.com"),
        models.Customer(id=3, name="Петр Петров", email="petr@example.com"),
    ])
    now = datetime.utcnow()
    db.add_all([
        models.Order(id=1, customer_id=1, created_at=now - timedelta(days=2), status="completed"),
        models.Order(id=2, customer_id=2, created_at=now - timedelta(days=1), status="processing"),
        models.Order(id=3, customer_id=3, created_at=now, status="pending"),
    ])
    db.add_all([
        models.OrderItem(id=1, order_id=1, chocolate_id=1, quantity=2),
        models.OrderItem(id=2, order_id=1, chocolate_id=7, quantity=5),
        models.OrderItem(id=3, order_id=2, chocolate_id=4, quantity=1),
        models.OrderItem(id=4, order_id=2, chocolate_id=3, quantity=3),
        models.OrderItem(id=5, order_id=3, chocolate_id=6, quantity=4),
    ])
    db.commit()


@pytest.fixture(autouse=True)
def client():
    """Свежая БД + TestClient для каждого теста."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    _seed(db)
    db.close()
    with allure.step("Подготовка: создание тестовой БД (in-memory SQLite)"):
        pass
    with TestClient(app) as test_client:
        yield test_client


# Окружение для отчёта Allure (environment.properties)
allure.attach("SQLite (in-memory) — те же данные, что в data.sql", "Database")
allure.attach("FastAPI TestClient", "API client")