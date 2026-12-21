"""
Тесты CRUD-эндпоинтов 1-10 (основные HTTP-методы: GET, POST, PUT, DELETE).
Каждый тест проверяет один эндпоинт: успешный сценарий + состояние БД.
"""


class TestCategories:
    """Эндпоинты 1-2: категории."""

    def test_01_post_create_category(self, client):
        """POST /categories/ — создание новой категории."""
        response = client.post("/categories/", json={"name": "Тёмный шоколад с чили"})
        assert response.status_code == 201 or response.status_code == 200
        data = response.json()
        assert data["name"] == "Тёмный шоколад с чили"
        assert "id" in data
        # Проверяем, что категория реально появилась в БД
        list_response = client.get("/categories/")
        names = [c["name"] for c in list_response.json()]
        assert "Тёмный шоколад с чили" in names

    def test_02_get_read_categories(self, client):
        """GET /categories/ — список категорий с пагинацией."""
        response = client.get("/categories/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 5  # все категории из сидов
        assert data[0]["name"] == "Горький шоколад"
        # Пагинация: limit=2 должен вернуть только 2 записи
        limited = client.get("/categories/?limit=2").json()
        assert len(limited) == 2
        # skip=3 — пропустить первые 3
        skipped = client.get("/categories/?skip=3").json()
        assert len(skipped) == 2


class TestChocolates:
    """Эндпоинты 3-9 и 10-12: шоколад (CRUD + аналитика)."""

    def test_03_post_create_chocolate(self, client):
        """POST /chocolates/ — создание нового шоколада."""
        response = client.post("/chocolates/", json={
            "name": "Новинка: молочный с марципаном",
            "description": "Молочный шоколад с начинкой",
            "price": 4.20,
            "stock": 40,
            "category_id": 2,
        })
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Новинка: молочный с марципаном"
        assert data["price"] == 4.20
        assert data["category_id"] == 2
        # Шоколад появился в списке
        assert client.get("/chocolates/").json().__len__() == 8

    def test_04_get_read_chocolates(self, client):
        """GET /chocolates/ — список шоколада с пагинацией."""
        response = client.get("/chocolates/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 7
        limited = client.get("/chocolates/?limit=3").json()
        assert len(limited) == 3

    def test_05_get_chocolate_by_id(self, client):
        """GET /chocolates/{id} — конкретный шоколад + 404."""
        response = client.get("/chocolates/1")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Эквадор 75%"
        assert data["price"] == 4.50
        assert data["stock"] == 100
        # Несуществующий id -> 404
        assert client.get("/chocolates/999").status_code == 404

    def test_06_put_update_chocolate(self, client):
        """PUT /chocolates/{id} — обновление шоколада."""
        response = client.put("/chocolates/1", json={
            "name": "Эквадор 90%",
            "description": "Экстра-горький",
            "price": 6.00,
            "stock": 30,
            "category_id": 1,
        })
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Эквадор 90%"
        assert data["price"] == 6.00
        assert data["stock"] == 30
        # Изменения сохранились в БД
        updated = client.get("/chocolates/1").json()
        assert updated["price"] == 6.00
        # Несуществующий id -> 404
        assert client.put("/chocolates/999", json={
            "name": "x", "price": 1.0, "stock": 1, "category_id": 1,
        }).status_code == 404

    def test_07_delete_chocolate(self, client):
        """DELETE /chocolates/{id} — удаление шоколада + 404."""
        response = client.delete("/chocolates/7")
        assert response.status_code == 200
        assert response.json()["message"] == "Chocolate deleted successfully"
        # Шоколад удалён
        assert client.get("/chocolates/7").status_code == 404
        assert len(client.get("/chocolates/").json()) == 6
        # Повторное удаление -> 404
        assert client.delete("/chocolates/7").status_code == 404

    def test_11_avg_price(self, client):
        """GET /chocolates/avg-price — средняя цена (считается в приложении)."""
        response = client.get("/chocolates/avg-price")
        assert response.status_code == 200
        data = response.json()
        # (4.5 + 5.0 + 3.5 + 4.0 + 3.8 + 4.8 + 1.2) / 7 = 26.8 / 7 ≈ 3.83
        assert data["average_price"] == 3.83
        assert data["total_chocolates"] == 7
        assert data["category_id"] is None
        # Фильтр по категории: (4.5 + 5.0) / 2 = 4.75
        filtered = client.get("/chocolates/avg-price?category_id=1").json()
        assert filtered["average_price"] == 4.75
        assert filtered["total_chocolates"] == 2
        # Пустая категория -> нули, без ошибки
        empty = client.get("/chocolates/avg-price?category_id=999").json()
        assert empty["average_price"] == 0.0
        assert empty["total_chocolates"] == 0

    def test_12_total_stock(self, client):
        """GET /chocolates/total-stock — суммарный остаток."""
        response = client.get("/chocolates/total-stock")
        assert response.status_code == 200
        # 100 + 50 + 200 + 150 + 80 + 60 + 300 = 940
        assert response.json()["total_stock"] == 940

    def test_13_expensive_chocolate(self, client):
        """GET /chocolates/expensive — самый дорогой шоколад."""
        response = client.get("/chocolates/expensive")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Мадагаскар 85%"
        assert data["price"] == 5.00

    def test_14_cheap_chocolate(self, client):
        """GET /chocolates/cheap — самый дешёвый шоколад."""
        response = client.get("/chocolates/cheap")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Классический трюфель"
        assert data["price"] == 1.20

    def test_15_popular_chocolate(self, client):
        """GET /chocolates/popular — самый продаваемый шоколад."""
        response = client.get("/chocolates/popular")
        assert response.status_code == 200
        data = response.json()
        # Трюфель: 5 шт в заказе 1 (самое большое количество)
        assert data["chocolate_id"] == 7
        assert data["total_quantity_sold"] == 5


class TestCustomersAndOrders:
    """Эндпоинты 13-16 + 17-20: покупатели, заказы, аналитика."""

    def test_16_post_create_customer(self, client):
        """POST /customers/ — создание покупателя."""
        response = client.post("/customers/", json={
            "name": "Мария Кузнецова",
            "email": "maria@example.com",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Мария Кузнецова"
        assert data["email"] == "maria@example.com"
        assert data["id"] == 4

    def test_17_post_create_order(self, client):
        """POST /orders/ — создание заказа с позициями."""
        response = client.post("/orders/", json={
            "customer_id": 2,
            "items": [
                {"chocolate_id": 1, "quantity": 3},
                {"chocolate_id": 5, "quantity": 2},
            ],
        })
        assert response.status_code == 200
        data = response.json()
        assert data["customer_id"] == 2
        assert data["status"] == "pending"
        assert data["id"] == 4
        # Заказ реально в БД
        assert len(client.get("/orders/").json()) == 4

    def test_18_get_read_orders(self, client):
        """GET /orders/ — список заказов с пагинацией."""
        response = client.get("/orders/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert data[0]["status"] == "completed"
        limited = client.get("/orders/?limit=1").json()
        assert len(limited) == 1

    def test_19_order_total(self, client):
        """GET /orders/{id}/total — сумма заказа."""
        response = client.get("/orders/1/total")
        assert response.status_code == 200
        data = response.json()
        # Заказ 1: 2 × Эквадор (4.50) + 5 × Трюфель (1.20) = 9.00 + 6.00 = 15.00
        assert data["total_amount"] == 15.0
        assert data["items_count"] == 2
        # Несуществующий заказ -> 404
        assert client.get("/orders/999/total").status_code == 404

    def test_20_total_revenue(self, client):
        """GET /orders/total-revenue — общая выручка + фильтр по статусу."""
        response = client.get("/orders/total-revenue")
        assert response.status_code == 200
        # Заказ 1: 15.00; Заказ 2: 1×4.00 + 3×3.50 = 14.50; Заказ 3: 4×4.80 = 19.20
        # Итого: 15.00 + 14.50 + 19.20 = 48.70
        assert response.json()["total_revenue"] == 48.7
        assert response.json()["status_filter"] is None
        # Только completed: 15.00
        completed = client.get("/orders/total-revenue?status=completed").json()
        assert completed["total_revenue"] == 15.0
        # Несуществующий статус -> 0.0
        empty = client.get("/orders/total-revenue?status=nope").json()
        assert empty["total_revenue"] == 0.0

    def test_21_orders_by_status(self, client):
        """GET /stats/orders-by-status — GROUP BY статус."""
        response = client.get("/stats/orders-by-status")
        assert response.status_code == 200
        data = response.json()
        statuses = {item["status"]: item["count"] for item in data}
        assert statuses == {"completed": 1, "processing": 1, "pending": 1}

    def test_22_top_customer(self, client):
        """GET /customers/top — покупатель с максимальными тратами."""
        response = client.get("/customers/top")
        assert response.status_code == 200
        data = response.json()
        # Петр Петров (заказ 3): 4 × 4.80 = 19.20 — больше всех
        assert data["customer_id"] == 3
        assert data["customer_name"] == "Петр Петров"
        assert data["total_spent"] == 19.2

    def test_23_category_stock_value(self, client):
        """GET /categories/{id}/stock-value — стоимость остатков категории."""
        response = client.get("/categories/1/stock-value")
        assert response.status_code == 200
        data = response.json()
        # Категория 1: 100×4.50 + 50×5.00 = 450 + 250 = 700
        assert data["total_stock_value"] == 700.0
        assert data["chocolates_count"] == 2
        # Несуществующая категория -> 404
        assert client.get("/categories/999/stock-value").status_code == 404