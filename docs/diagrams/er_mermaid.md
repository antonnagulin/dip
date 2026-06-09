# ER Diagram (Mermaid)

```mermaid
erDiagram
    ROLES ||--o{ USERS : has
    USERS ||--o{ ORDERS : creates
    USERS ||--o{ ORDERS : manages

    CATEGORIES ||--o{ PRODUCTS : classifies
    MANUFACTURERS ||--o{ PRODUCTS : makes
    SUPPLIERS ||--o{ PRODUCTS : supplies
    UNITS ||--o{ PRODUCTS : measures

    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : includes

    ROLES {
        int role_id PK
        string role_name UK
    }

    USERS {
        int user_id PK
        string login UK
        string password_hash
        string full_name
        int role_id FK
    }

    CATEGORIES {
        int category_id PK
        string category_name UK
    }

    MANUFACTURERS {
        int manufacturer_id PK
        string manufacturer_name UK
    }

    SUPPLIERS {
        int supplier_id PK
        string supplier_name UK
    }

    UNITS {
        int unit_id PK
        string unit_name UK
    }

    PRODUCTS {
        int product_id PK
        int category_id FK
        int manufacturer_id FK
        int supplier_id FK
        int unit_id FK
        string product_name
        text description
        decimal price
        int discount
        string image_path
        int stock_quantity
    }

    ORDERS {
        int order_id PK
        int customer_id FK
        int manager_id FK
        datetime created_at
    }

    ORDER_ITEMS {
        int order_item_id PK
        int order_id FK
        int product_id FK
        int quantity
        decimal unit_price
    }
```
