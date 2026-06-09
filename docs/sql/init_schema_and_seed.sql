-- Sport Store: schema + seed data
-- PostgreSQL

BEGIN;

DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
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

CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES users(user_id),
    manager_id INTEGER REFERENCES users(user_id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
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

-- Password hashes are SHA-256 from app code:
-- client123, manager123, admin123
INSERT INTO users (login, password_hash, full_name, role_id) VALUES
('client', '186474c1f2c2f735a54c2cf82ee8e87f2a5cd30940e280029363fecedfc5328c', 'Иван Клиентов', 2),
('manager', '866485796cfa8d7c0cf7111640205b83076433547577511d81f8030ae99ecea5', 'Мария Менеджер', 3),
('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'Алексей Администратор', 4);

INSERT INTO categories (category_name) VALUES ('Кроссовки');
INSERT INTO manufacturers (manufacturer_name) VALUES ('SportLine');
INSERT INTO suppliers (supplier_name) VALUES ('Active Trade');
INSERT INTO units (unit_name) VALUES ('пара');

INSERT INTO products (
    category_id, manufacturer_id, supplier_id, unit_id,
    product_name, description, price, discount, image_path, stock_quantity
) VALUES
(1, 1, 1, 1, 'Кроссовки Sprint X', 'Легкие беговые кроссовки для ежедневных тренировок.', 5200.00, 20, NULL, 12),
(1, 1, 1, 1, 'Кроссовки Urban Fit', 'Универсальная модель для зала и повседневной носки.', 4500.00, 10, NULL, 0);

INSERT INTO orders (customer_id, manager_id) VALUES (1, 2);
INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (1, 1, 1, 5200.00);

COMMIT;
