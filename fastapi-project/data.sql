-- Очищаем таблицы перед вставкой, чтобы скрипт можно было запускать многократно без ошибок
TRUNCATE TABLE order_items, orders, customers, chocolates, categories RESTART IDENTITY CASCADE;

-- 1. Категории
INSERT INTO categories (id, name) VALUES
(1, 'Горький шоколад'),
(2, 'Молочный шоколад'),
(3, 'Белый шоколад'),
(4, 'Веганский шоколад'),
(5, 'Трюфели ручной работы');

-- 2. Шоколад
INSERT INTO chocolates (id, name, description, price, stock, category_id) VALUES
(1, 'Эквадор 75%', 'Премиальный темный шоколад из какао-бобов Эквадора', 4.50, 100, 1),
(2, 'Мадагаскар 85%', 'Экстра-горький шоколад с фруктовыми нотами', 5.00, 50, 1),
(3, 'Альпийское молоко', 'Нежный молочный шоколад', 3.50, 200, 2),
(4, 'Карамель и соль', 'Молочный шоколад с соленой карамелью', 4.00, 150, 2),
(5, 'Белая ваниль', 'Классический белый шоколад с натуральной ванилью', 3.80, 80, 3),
(6, 'Кокосовый рай', 'Веганский шоколад на кокосовом молоке', 4.80, 60, 4),
(7, 'Классический трюфель', 'Трюфель с какао-пудрой (цена за 1 шт)', 1.20, 300, 5);

-- 3. Покупатели
INSERT INTO customers (id, name, email) VALUES
(1, 'Иван Иванов', 'ivan@example.com'),
(2, 'Анна Смирнова', 'anna@example.com'),
(3, 'Петр Петров', 'petr@example.com');

-- 4. Заказы
INSERT INTO orders (id, customer_id, created_at, status) VALUES
(1, 1, NOW() - INTERVAL '2 days', 'completed'),
(2, 2, NOW() - INTERVAL '1 day', 'processing'),
(3, 3, NOW(), 'pending');

-- 5. Позиции в заказах
INSERT INTO order_items (id, order_id, chocolate_id, quantity) VALUES
(1, 1, 1, 2),
(2, 1, 7, 5),
(3, 2, 4, 1),
(4, 2, 3, 3),
(5, 3, 6, 4);

-- ОБЯЗАТЕЛЬНО: Синхронизируем автоинкремент (счетчики ID),
-- чтобы при добавлении новых записей через API не было конфликтов ID
SELECT setval('categories_id_seq', (SELECT MAX(id) FROM categories));
SELECT setval('chocolates_id_seq', (SELECT MAX(id) FROM chocolates));
SELECT setval('customers_id_seq', (SELECT MAX(id) FROM customers));
SELECT setval('orders_id_seq', (SELECT MAX(id) FROM orders));
SELECT setval('order_items_id_seq', (SELECT MAX(id) FROM order_items));