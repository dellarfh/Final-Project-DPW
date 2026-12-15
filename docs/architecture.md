# Arsitektur dan Data Flow

## Alur data
```mermaid
flowchart LR
  A[UCI Online Retail II] -->|unduh| B[Ingestion]
  B --> C[(Raw Parquet)]
  C --> D{Validasi}
  D -->|tidak valid| Q[(Karantina)]
  D -->|valid| E[(Valid Parquet)]
  E --> F[(DuckDB Star Schema)]
  F --> G[RFM + K-Means]
  G --> H[Segmen dan grafik]
```

## Star Schema
```mermaid
erDiagram
  dim_date ||--o{ fact_sales : date_key
  dim_customer ||--o{ fact_sales : customer_key
  dim_product ||--o{ fact_sales : product_key
  dim_country ||--o{ fact_sales : country_key
  fact_sales {
    int date_key FK
    int customer_key FK
    int product_key FK
    int country_key FK
    string invoice_no
    timestamp invoice_ts
    double quantity
    double unit_price
    double revenue
  }
  dim_date {
    int date_key PK
    date full_date
    int year
    int month
    int day
    string day_name
  }
  dim_customer {
    int customer_key PK
    int customer_id
  }
  dim_product {
    int product_key PK
    string stock_code
    string description
  }
  dim_country {
    int country_key PK
    string country_name
  }
```

## Arsitektur sistem
```mermaid
flowchart TB
  subgraph Docker["Docker Compose"]
    AF[Airflow DAG] --> P[Pipeline Python]
  end
  S[UCI Online Retail II] --> P
  P --> D[(Parquet dan DuckDB)]
  P --> R[Laporan CSV dan grafik]
  P --> M[Metrik, alert, webhook opsional]
  G[GitHub] --> CI[GitHub Actions: lint, test, build, cek DAG]
  G -->|git pull| Docker
```