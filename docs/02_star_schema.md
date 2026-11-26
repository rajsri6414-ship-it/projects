# Star-Schema (ER) Diagram

GitHub renders the diagram below automatically. For the project report, take a screenshot of it (or redraw it in draw.io / Power BI Model view).

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_EXPENSE : "date_id"
    DIM_CATEGORY ||--o{ FACT_EXPENSE : "category_id"
    DIM_CATEGORY ||--o{ BUDGET : "category_id"

    DIM_DATE {
        number date_id PK "yyyymmdd"
        date full_date
        number day_num
        varchar day_name
        number month_num
        varchar month_name
        number year_num
        varchar month_key "YYYY-MM"
        number is_month_end
    }
    DIM_CATEGORY {
        number category_id PK
        varchar category_name UK
    }
    FACT_EXPENSE {
        varchar expense_id PK
        number date_id FK
        number category_id FK
        varchar description
        number amount "negative = refund"
        varchar payment_mode
        char is_refund "Y/N"
    }
    BUDGET {
        number category_id PK,FK
        varchar month_key PK
        number budget_amount
    }
    BUDGET_ALERT {
        number alert_id PK
        varchar month_key
        varchar category_name
        number spent
        number budget_amount
        number over_by
        timestamp created_at
    }
```

`BUDGET_ALERT` is an output table filled by the PL/SQL procedure `CHECK_BUDGET`; it has no foreign keys.

**Grain of the fact table:** one row per expense transaction.
