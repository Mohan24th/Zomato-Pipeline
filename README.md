# Zomato AI Data Engineering Pipeline

An end-to-end data engineering project that transforms large-scale food delivery data into analytics-ready datasets using **Amazon S3, Snowflake, dbt, and Apache Airflow**, with an AI layer for review enrichment, Retrieval-Augmented Generation (RAG), and natural-language SQL querying.

## Project Overview

This project demonstrates a modern batch data pipeline built around Zomato-style food delivery data.

Raw CSV datasets are stored in Amazon S3 and loaded into Snowflake using a storage integration. dbt transforms the raw data through a medallion architecture, while Apache Airflow orchestrates the pipeline. An additional AI layer uses OpenAI models to enrich customer reviews and enable natural-language interaction with the data warehouse.

**Pipeline Architecture**

`CSV Files → Amazon S3 → Snowflake → dbt → Airflow → AI Applications`

![Project Architecture](docs/architecture.png)

## Key Features

- **Cloud Data Lake:** Stores source CSV datasets in Amazon S3.
- **Snowflake Data Warehouse:** Loads raw data using external stages, storage integrations, and `COPY INTO`.
- **Medallion Architecture:** Organizes transformations into RAW (Bronze), STAGING (Silver), and MARTS (Gold).
- **Data Transformation:** Uses dbt models, incremental processing, and data quality tests.
- **Workflow Orchestration:** Automates pipeline execution using Apache Airflow and Docker.
- **AI Review Enrichment:** Uses OpenAI to extract sentiment and topics from customer reviews.
- **RAG Application:** Enables users to ask questions about customer reviews.
- **Text-to-SQL:** Converts natural-language questions into SQL queries against Snowflake.
- **Streamlit Applications:** Provides interactive interfaces for AI-powered data exploration.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python, SQL |
| Data Processing | Pandas |
| Cloud Storage | Amazon S3 |
| Data Warehouse | Snowflake |
| Transformation | dbt Core, dbt-snowflake |
| Orchestration | Apache Airflow, Docker |
| AI / LLM | OpenAI GPT-4o-mini |
| Embeddings | OpenAI text-embedding-3-small |
| Applications | Streamlit |
| Version Control | Git, GitHub |

## Repository Structure

```text
Zomato Pipeline/
│
├── ai/
│   ├── enrich_reviews.py       # AI-based review enrichment
│   ├── rag_chat.py             # RAG application for customer reviews
│   └── text_to_sql.py          # Natural-language to SQL application
│
├── airflow/
│   ├── dags/
│   │   └── zomato_batch.py     # Airflow pipeline DAG
│   ├── Dockerfile
│   └── docker-compose.yaml
│
├── data/                       # Source CSV datasets (local)
│   ├── food.csv
│   ├── menu.csv
│   ├── order_items.csv
│   ├── orders.csv
│   ├── restaurant.csv
│   ├── reviews.csv
│   └── users.csv
│
├── docs/
│   └── architecture.png        # Pipeline architecture diagram
│
├── snowflake/
│   ├── 01_setup.sql
│   ├── 02_storage_integration.sql
│   ├── 03_stage_and_formats.sql
│   ├── 04_raw_tables.sql
│   └── 05_copy_into.sql
│
├── zomato/                     # dbt project
│   ├── models/
│   │   ├── staging/            # Silver layer
│   │   └── marts/              # Gold layer
│   ├── dbt_project.yml
│   └── profiles.yml
│
├── .gitignore
└── README.md
```

## Data Pipeline Architecture

### 1. Data Source

The project uses seven CSV datasets representing the food delivery business:

- Restaurants
- Users
- Food
- Menu
- Orders
- Order Items
- Reviews

These datasets represent customer information, restaurant details, food menus, transactions, and customer feedback.

### 2. Amazon S3 – Data Lake

The CSV files are uploaded to an Amazon S3 bucket.

The data is organized into separate folders for each dataset, making it easier to manage and load individual source tables.

Example:

```text
s3://<bucket-name>/raw/
    restaurants/
    users/
    food/
    menu/
    orders/
    order_items/
    reviews/
```

### 3. Snowflake – Data Warehouse

Snowflake is used as the central data warehouse.

The project uses a storage integration to connect Snowflake to Amazon S3 without storing AWS access keys directly in Snowflake.

The loading process includes:

1. Creating the Snowflake warehouse, database, schemas, and role.
2. Configuring an AWS IAM policy and role.
3. Creating a Snowflake storage integration.
4. Configuring an external stage and CSV file format.
5. Creating raw tables.
6. Loading data using `COPY INTO`.

**Database:** `ZOMATO`

**Warehouse:** `ZOMATO_WH`

**Role:** `DBT_ROLE`

### 4. dbt – Medallion Architecture

dbt transforms raw data into structured, analytics-ready datasets using three layers.

| Layer | Schema | Purpose |
|---|---|---|
| Bronze | `ZOMATO.RAW` | Stores raw source data |
| Silver | `ZOMATO.STAGING` | Cleans and standardizes source data |
| Gold | `ZOMATO.MARTS` | Creates business-ready dimensions, facts, and marts |

**Staging Layer (Silver)**

- Cleans inconsistent source values.
- Standardizes column names and data types.
- Handles missing or invalid values.
- Creates staging models for downstream transformations.

**Marts Layer (Gold)**

- Builds dimension and fact models.
- Uses incremental models for large transactional datasets.
- Creates business-level analytical models.
- Supports reporting and analytical queries.

Data quality is maintained through dbt tests such as `unique`, `not_null`, `relationships`, and `accepted_values`, where configured.

### 5. Apache Airflow – Orchestration

Apache Airflow manages and schedules the batch pipeline.

The project runs Airflow using Docker and defines the workflow through a DAG.

The pipeline workflow is designed around these stages:

```text
Data Loading
     |
     v
Snowflake RAW Layer
     |
     v
dbt Transformations
     |
     v
AI Review Enrichment
     |
     v
AI Analytics Models
```

Airflow provides centralized scheduling, task dependencies, execution monitoring, and retry handling.

### 6. AI Layer – OpenAI

The AI layer adds intelligent capabilities on top of the Snowflake data warehouse.

**A. Review Enrichment – `enrich_reviews.py`**

Uses OpenAI GPT-4o-mini to analyze customer reviews and generate structured information such as:

- Sentiment
- Review topic
- Other configured enrichment fields

The enriched data is stored in Snowflake for further analysis.

**B. Retrieval-Augmented Generation – `rag_chat.py`**

Allows users to interact with customer reviews through natural language.

The application:

1. Retrieves review data from Snowflake.
2. Generates embeddings using `text-embedding-3-small`.
3. Finds relevant reviews for a user question.
4. Uses GPT-4o-mini to generate a response based on retrieved reviews.

**C. Text-to-SQL – `text_to_sql.py`**

Allows users to ask questions about warehouse data in plain English.

The application:

1. Provides the LLM with relevant warehouse schema information.
2. Generates SQL based on the user's question.
3. Validates the generated query using a SELECT-only restriction.
4. Executes permitted queries against Snowflake.
5. Displays the query results.

Streamlit provides the interface for interacting with these AI applications.

## Project Setup

### Prerequisites

Install or configure the following:

- Python 3.12
- Git
- Docker Desktop
- Amazon Web Services account
- Snowflake account
- OpenAI API account with API billing enabled

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
cd "Zomato Pipeline"
```

### 2. Configure Snowflake

Run the SQL scripts in the `snowflake/` directory in the specified order:

```text
01_setup.sql
02_storage_integration.sql
03_stage_and_formats.sql
04_raw_tables.sql
05_copy_into.sql
```

Configure the AWS IAM policy, role, and trust relationship before completing the storage integration.

Update your Snowflake connection details through environment variables.

### 3. Configure dbt

```bash
cd zomato
```

Install the required adapter:

```bash
pip install dbt-snowflake
```

Configure your Snowflake credentials in `profiles.yml` using environment variables.

Test the connection:

```bash
dbt debug
```

Run the transformations:

```bash
dbt build
```

### 4. Configure Airflow

```bash
cd airflow
```

Create your environment file:

```bash
cp example.env .env
```

Add the required Snowflake and OpenAI configuration values to `.env`.

Build and start the