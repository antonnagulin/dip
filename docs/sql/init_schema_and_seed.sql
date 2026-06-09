-- ВелоМаркет: схема БД и данные (вариант В2, велосипеды)
-- PostgreSQL

BEGIN;

DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS order_statuses CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS units CASCADE;
DROP TABLE IF EXISTS suppliers CASCADE;
DROP TABLE IF EXISTS manufacturers CASCADE;
DROP TABLE IF EXISTS categories CASCADE;
DROP TABLE IF EXISTS users CASCADE;
DROP TABLE IF EXISTS roles CASCADE;

CREATE TABLE roles (
    role_id SERIAL PRIMARY KEY,
    role_name VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    login VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role_id INTEGER NOT NULL REFERENCES roles(role_id)
);

CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE manufacturers (
    manufacturer_id SERIAL PRIMARY KEY,
    manufacturer_name VARCHAR(150) UNIQUE NOT NULL
);

CREATE TABLE suppliers (
    supplier_id SERIAL PRIMARY KEY,
    supplier_name VARCHAR(150) UNIQUE NOT NULL
);

CREATE TABLE units (
    unit_id SERIAL PRIMARY KEY,
    unit_name VARCHAR(50) UNIQUE NOT NULL
);

CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    category_id INTEGER NOT NULL REFERENCES categories(category_id),
    manufacturer_id INTEGER NOT NULL REFERENCES manufacturers(manufacturer_id),
    supplier_id INTEGER NOT NULL REFERENCES suppliers(supplier_id),
    unit_id INTEGER NOT NULL REFERENCES units(unit_id),
    product_name VARCHAR(255) NOT NULL,
    description TEXT,
    price NUMERIC(10, 2) NOT NULL CHECK (price >= 0),
    discount INTEGER NOT NULL DEFAULT 0 CHECK (discount >= 0 AND discount <= 100),
    image_path VARCHAR(255),
    stock_quantity INTEGER NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0)
);

CREATE TABLE order_statuses (
    status_id SERIAL PRIMARY KEY,
    status_name VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    order_article VARCHAR(50) UNIQUE NOT NULL,
    status_id INTEGER NOT NULL REFERENCES order_statuses(status_id),
    pickup_address VARCHAR(255) NOT NULL,
    customer_id INTEGER NOT NULL REFERENCES users(user_id),
    manager_id INTEGER REFERENCES users(user_id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    delivery_date TIMESTAMPTZ
);

CREATE TABLE order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10, 2) NOT NULL CHECK (unit_price >= 0)
);

INSERT INTO roles (role_name) VALUES
('guest'),
('client'),
('manager'),
('admin');

INSERT INTO users (login, password_hash, full_name, role_id) VALUES
('client', '186474c1f2c2f735a54c2cf82ee8e87f2a5cd30940e280029363fecedfc5328c', 'Иванов Иван Иванович', 2),
('manager', '866485796cfa8d7c0cf7111640205b83076433547577511d81f8030ae99ecea5', 'Петрова Мария Сергеевна', 3),
('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'Сидоров Алексей Петрович', 4);

INSERT INTO categories (category_name) VALUES
('Горные велосипеды'),
('Шоссейные велосипеды'),
('Городские велосипеды'),
('Детские велосипеды'),
('BMX'),
('Электровелосипеды');

INSERT INTO manufacturers (manufacturer_name) VALUES
('Stels'),
('Trek'),
('Forward'),
('Stern'),
('Haro'),
('Eltreco');

INSERT INTO suppliers (supplier_name) VALUES
('ВелоОпт'),
('СпортВело'),
('ДетВело');

INSERT INTO units (unit_name) VALUES ('шт');

INSERT INTO products (
    category_id, manufacturer_id, supplier_id, unit_id,
    product_name, description, price, discount, image_path, stock_quantity
) VALUES
(1, 1, 1, 1, 'Горный велосипед Storm 26', 'Надёжная рама из алюминия, 21 скорость, дисковые тормоза.', 35990.00, 20, NULL, 5),
(2, 2, 2, 1, 'Шоссейный Sprint Pro', 'Лёгкая карбоновая рама для длительных заездов.', 89990.00, 10, NULL, 0),
(3, 3, 1, 1, 'Городской Urban Rider', 'Комфортная посадка и багажник для ежедневных поездок.', 27990.00, 5, NULL, 8),
(4, 4, 3, 1, 'Детский Kids Fun 20', 'Безопасная модель с защитой цепи и регулируемым рулём.', 14990.00, 18, NULL, 3),
(5, 5, 2, 1, 'BMX Trick Master', 'Прочная рама для трюков и катания в парке.', 41990.00, 0, NULL, 2),
(6, 6, 1, 1, 'Электровелосипед E-City', 'Мотор 250 Вт, запас хода до 60 км.', 64990.00, 16, NULL, 4);

INSERT INTO order_statuses (status_name) VALUES
('Новый'),
('В обработке'),
('Готов к выдаче'),
('Выдан'),
('Отменён');

INSERT INTO orders (order_article, status_id, pickup_address, customer_id, manager_id, delivery_date) VALUES
('ORD-2026-001', 1, 'г. Москва, ул. Велозаводская, 12', 1, 2, NULL),
('ORD-2026-002', 3, 'г. Москва, пр-т Мира, 45', 1, 2, '2026-06-15'),
('ORD-2026-003', 4, 'г. Москва, ул. Садовая, 8', 1, 2, '2026-05-20');

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
(1, 1, 1, 35990.00),
(2, 3, 1, 27990.00),
(3, 4, 1, 14990.00);

COMMIT;
