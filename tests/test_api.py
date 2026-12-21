"""
Тесты API шоколадного магазина с детальной разметкой Allure.

Иерархия отчёта:
- epic: Chocolate Store API
- feature: Категории / Шоколад / Покупатели и заказы
- story: конкретная функциональность
- title: название теста (что проверяется)
- step: каждый шаг проверки внутри теста
"""
import allure


@allure.epic("Chocolate Store API")
class TestCategories:
    """Эндпоинты 1-2: категории."""

    @allure.feature("Категории")
    @allure.story("Создание категории")
    @allure.title("POST /categories/ — создание новой категории")
    def test_01_post_create_category(self, client):
        with allure.step("Отправка POST-запроса на создание категории"):
            response = client.post("/categories/", json={"name": "Тёмный шоколад с чили"})

        with allure.step("Проверка кода ответа и тела"):
            assert response.status_code == 201 or response.status_code == 200
            data = response.json()
            assert data["name"] == "Тёмный шоколад с чили"
            assert "id" in data

        with allure.step("Проверка сохранения в БД"):
            list_response = client.get("/categories/")
            names = [c["name"] for c in list_response.json()]
            assert "Тёмный шоколад с чили" in names

    @allure.feature("Категории")
    @allure.story("Получение списка категорий")
    @allure.title("GET /categories/ — список категорий с пагинацией")
    def test_02_get_read_categories(self, client):
        with allure.step("Получение полного списка категорий"):
            response = client.get("/categories/")
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 5  # все категории из сидов
            assert data[0]["name"] == "Горький шоколад"

        with allure.step("Проверка пагинации (limit=2)"):
            limited = client.get("/categories/?limit=2").json()
            assert len(limited) == 2

        with allure.step("Проверка пагинации (skip=3)"):
            skipped = client.get("/categories/?skip=3").json()
            assert len(skipped) == 2


@allure.epic("Chocolate Store API")
class TestChocolates:
    """Эндпоинты 3-15: шоколад (CRUD + аналитика)."""

    @allure.feature("Шоколад")
    @allure.story("Создание шоколада")
    @allure.title("POST /chocolates/ — создание нового шоколада")
    def test_03_post_create_chocolate(self, client):
        with allure.step("Отправка POST-запроса на создание шоколада"):
            response = client.post("/chocolates/", json={
                "name": "Новинка: молочный с марципаном",
                "description": "Молочный шоколад с начинкой",
                "price": 4.20,
                "stock": 40,
                "category_id": 2,
            })

        with allure.step("Проверка кода ответа и полей"):
            assert response.status_code == 200
            data = response.json()
            assert data["name"] == "Новинка: молочный с марципаном"
            assert data["price"] == 4.20
            assert data["category_id"] == 2

        with allure.step("Проверка появления шоколада в списке"):
            assert client.get("/chocolates/").json().__len__() == 8

    @allure.feature("Шоколад")
    @allure.story("Получение списка шоколада")
    @allure.title("GET /chocolates/ — список шоколада с пагинацией")
    def test_04_get_read_chocolates(self, client):
        with allure.step("Получение полного списка шоколада"):
            response = client.get("/chocolates/")
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 7

        with allure.step("Проверка пагинации (limit=3)"):
            limited = client.get("/chocolates/?limit=3").json()
            assert len(limited) == 3

    @allure.feature("Шоколад")
    @allure.story("Получение шоколада по ID")
    @allure.title("GET /chocolates/{id} — конкретный шоколад + 404")
    def test_05_get_chocolate_by_id(self, client):
        with allure.step("Получение шоколада по существующему ID"):
            response = client.get("/chocolates/1")
            assert response.status_code == 200
            data = response.json()
            assert data["name"] == "Эквадор 75%"
            assert data["price"] == 4.50
            assert data["stock"] == 100

        with allure.step("Проверка 404 для несуществующего ID"):
            assert client.get("/chocolates/999").status_code == 404

    @allure.feature("Шоколад")
    @allure.story("Обновление шоколада")
    @allure.title("PUT /chocolates/{id} — обновление шоколада")
    def test_06_put_update_chocolate(self, client):
        with allure.step("Отправка PUT-запроса на обновление"):
            response = client.put("/chocolates/1", json={
                "name": "Эквадор 90%",
                "description": "Экстра-горький",
                "price": 6.00,
                "stock": 30,
                "category_id": 1,
            })

        with allure.step("Проверка возвращённых данных"):
            assert response.status_code == 200
            data = response.json()
            assert data["name"] == "Эквадор 90%"
            assert data["price"] == 6.00
            assert data["stock"] == 30

        with allure.step("Проверка сохранения изменений в БД"):
            updated = client.get("/chocolates/1").json()
            assert updated["price"] == 6.00

        with allure.step("Проверка 404 для несуществующего ID"):
            assert client.put("/chocolates/999", json={
                "name": "x", "price": 1.0, "stock": 1, "category_id": 1,
            }).status_code == 404

    @allure.feature("Шоколад")
    @allure.story("Удаление шоколада")
    @allure.title("DELETE /chocolates/{id} — удаление шоколада + 404")
    def test_07_delete_chocolate(self, client):
        with allure.step("Удаление шоколада по ID"):
            response = client.delete("/chocolates/7")
            assert response.status_code == 200
            assert response.json()["message"] == "Chocolate deleted successfully"

        with allure.step("Проверка удаления из БД"):
            assert client.get("/chocolates/7").status_code == 404
            assert len(client.get("/chocolates/").json()) == 6

        with allure.step("Проверка 404 при повторном удалении"):
            assert client.delete("/chocolates/7").status_code == 404

    @allure.feature("Шоколад")
    @allure.story("Аналитика: средняя цена")
    @allure.title("GET /chocolates/avg-price — средняя цена (вычисляется в приложении)")
    def test_11_avg_price(self, client):
        with allure.step("Запрос общей средней цены"):
            response = client.get("/chocolates/avg-price")
            assert response.status_code == 200
            data = response.json()

        with allure.step("Проверка расчёта: (4.5 + 5.0 + 3.5 + 4.0 + 3.8 + 4.8 + 1.2) / 7 = 3.83"):
            assert data["average_price"] == 3.83
            assert data["total_chocolates"] == 7
            assert data["category_id"] is None

        with allure.step("Проверка фильтра по категории: (4.5 + 5.0) / 2 = 4.75"):
            filtered = client.get("/chocolates/avg-price?category_id=1").json()
            assert filtered["average_price"] == 4.75
            assert filtered["total_chocolates"] == 2

        with allure.step("Проверка пустой категории (нули, без ошибки)"):
            empty = client.get("/chocolates/avg-price?category_id=999").json()
            assert empty["average_price"] == 0.0
            assert empty["total_chocolates"] == 0

    @allure.feature("Шоколад")
    @allure.story("Аналитика: общий остаток")
    @allure.title("GET /chocolates/total-stock — суммарный остаток")
    def test_12_total_stock(self, client):
        with allure.step("Запрос суммарного остатка"):
            response = client.get("/chocolates/total-stock")
            assert response.status_code == 200

        with allure.step("Проверка расчёта: 100 + 50 + 200 + 150 + 80 + 60 + 300 = 940"):
            assert response.json()["total_stock"] == 940

    @allure.feature("Шоколад")
    @allure.story("Аналитика: самый дорогой шоколад")
    @allure.title("GET /chocolates/expensive — самый дорогой шоколад")
    def test_13_expensive_chocolate(self, client):
        with allure.step("Запрос самого дорогого шоколада"):
            response = client.get("/chocolates/expensive")
            assert response.status_code == 200
            data = response.json()

        with allure.step("Проверка: Мадагаскар 85% (5.00)"):
            assert data["name"] == "Мадагаскар 85%"
            assert data["price"] == 5.00

    @allure.feature("Шоколад")
    @allure.story("Аналитика: самый дешёвый шоколад")
    @allure.title("GET /chocolates/cheap — самый дешёвый шоколад")
    def test_14_cheap_chocolate(self, client):
        with allure.step("Запрос самого дешёвого шоколада"):
            response = client.get("/chocolates/cheap")
            assert response.status_code == 200
            data = response.json()

        with allure.step("Проверка: Классический трюфель (1.20)"):
            assert data["name"] == "Классический трюфель"
            assert data["price"] == 1.20

    @allure.feature("Шоколад")
    @allure.story("Аналитика: самый популярный шоколад")
    @allure.title("GET /chocolates/popular — самый продаваемый шоколад")
    def test_15_popular_chocolate(self, client):
        with allure.step("Запрос самого популярного шоколада"):
            response = client.get("/chocolates/popular")
            assert response.status_code == 200
            data = response.json()

        with allure.step("Проверка: Трюфель — 5 шт в заказе 1 (максимум)"):
            assert data["chocolate_id"] == 7
            assert data["total_quantity_sold"] == 5


@allure.epic("Chocolate Store API")
class TestCustomersAndOrders:
    """Эндпоинты 16-23: покупатели, заказы, аналитика."""

    @allure.feature("Покупатели и заказы")
    @allure.story("Создание покупателя")
    @allure.title("POST /customers/ — создание покупателя")
    def test_16_post_create_customer(self, client):
        with allure.step("Отправка POST-запроса на создание покупателя"):
            response = client.post("/customers/", json={
                "name": "Мария Кузнецова",
                "email": "maria@example.com",
            })

        with allure.step("Проверка возвращённых данных"):
            assert response.status_code == 200
            data = response.json()
            assert data["name"] == "Мария Кузнецова"
            assert data["email"] == "maria@example.com"
            assert data["id"] == 4

    @allure.feature("Покупатели и заказы")
    @allure.story("Создание заказа")
    @allure.title("POST /orders/ — создание заказа с позициями")
    def test_17_post_create_order(self, client):
        with allure.step("Отправка POST-запроса с заказом и позициями"):
            response = client.post("/orders/", json={
                "customer_id": 2,
                "items": [
                    {"chocolate_id": 1, "quantity": 3},
                    {"chocolate_id": 5, "quantity": 2},
                ],
            })

        with allure.step("Проверка возвращённых данных заказа"):
            assert response.status_code == 200
            data = response.json()
            assert data["customer_id"] == 2
            assert data["status"] == "pending"
            assert data["id"] == 4

        with allure.step("Проверка появления заказа в БД"):
            assert len(client.get("/orders/").json()) == 4

    @allure.feature("Покупатели и заказы")
    @allure.story("Получение списка заказов")
    @allure.title("GET /orders/ — список заказов с пагинацией")
    def test_18_get_read_orders(self, client):
        with allure.step("Получение полного списка заказов"):
            response = client.get("/orders/")
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 3
            assert data[0]["status"] == "completed"

        with allure.step("Проверка пагинации (limit=1)"):
            limited = client.get("/orders/?limit=1").json()
            assert len(limited) == 1

    @allure.feature("Покупатели и заказы")
    @allure.story("Аналитика: сумма заказа")
    @allure.title("GET /orders/{id}/total — сумма заказа")
    def test_19_order_total(self, client):
        with allure.step("Запрос суммы заказа 1"):
            response = client.get("/orders/1/total")
            assert response.status_code == 200
            data = response.json()

        with allure.step("Проверка расчёта: 2×4.50 + 5×1.20 = 9.00 + 6.00 = 15.00"):
            assert data["total_amount"] == 15.0
            assert data["items_count"] == 2

        with allure.step("Проверка 404 для несуществующего заказа"):
            assert client.get("/orders/999/total").status_code == 404

    @allure.feature("Покупатели и заказы")
    @allure.story("Аналитика: общая выручка")
    @allure.title("GET /orders/total-revenue — общая выручка + фильтр по статусу")
    def test_20_total_revenue(self, client):
        with allure.step("Запрос общей выручки (без фильтра)"):
            response = client.get("/orders/total-revenue")
            assert response.status_code == 200

        with allure.step("Проверка расчёта: 15.00 + 14.50 + 19.20 = 48.70"):
            assert response.json()["total_revenue"] == 48.7
            assert response.json()["status_filter"] is None

        with allure.step("Проверка фильтра по статусу (completed): 15.00"):
            completed = client.get("/orders/total-revenue?status=completed").json()
            assert completed["total_revenue"] == 15.0

        with allure.step("Проверка несуществующего статуса (0.0)"):
            empty = client.get("/orders/total-revenue?status=nope").json()
            assert empty["total_revenue"] == 0.0

    @allure.feature("Покупатели и заказы")
    @allure.story("Аналитика: статистика по статусам")
    @allure.title("GET /stats/orders-by-status — GROUP BY статус")
    def test_21_orders_by_status(self, client):
        with allure.step("Запрос статистики по статусам"):
            response = client.get("/stats/orders-by-status")
            assert response.status_code == 200
            data = response.json()

        with allure.step("Проверка: completed=1, processing=1, pending=1"):
            statuses = {item["status"]: item["count"] for item in data}
            assert statuses == {"completed": 1, "processing": 1, "pending": 1}

    @allure.feature("Покупатели и заказы")
    @allure.story("Аналитика: топ покупатель")
    @allure.title("GET /customers/top — покупатель с максимальными тратами")
    def test_22_top_customer(self, client):
        with allure.step("Запрос топ-покупателя"):
            response = client.get("/customers/top")
            assert response.status_code == 200
            data = response.json()

        with allure.step("Проверка: Петр Петров (заказ 3): 4×4.80 = 19.20 — больше всех"):
            assert data["customer_id"] == 3
            assert data["customer_name"] == "Петр Петров"
            assert data["total_spent"] == 19.2

    @allure.feature("Покупатели и заказы")
    @allure.story("Аналитика: стоимость остатков категории")
    @allure.title("GET /categories/{id}/stock-value — стоимость остатков категории")
    def test_23_category_stock_value(self, client):
        with allure.step("Запрос стоимости остатков категории 1"):
            response = client.get("/categories/1/stock-value")
            assert response.status_code == 200
            data = response.json()

        with allure.step("Проверка расчёта: 100×4.50 + 50×5.00 = 450 + 250 = 700"):
            assert data["total_stock_value"] == 700.0
            assert data["chocolates_count"] == 2

        with allure.step("Проверка 404 для несуществующей категории"):
            assert client.get("/categories/999/stock-value").status_code == 404