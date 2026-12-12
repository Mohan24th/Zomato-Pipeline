# Zomato AI Data Engineering Pipeline

**An end-to-end data engineering project exploring cloud data pipelines, modern data warehousing, workflow orchestration, and AI-powered analytics.**

This project is part of my hands-on learning journey into Data Engineering. The goal is to understand how different tools and technologies work together to build a complete data pipeline, from raw data ingestion to transformation and intelligent data applications.

The project uses a Zomato-style food delivery dataset to explore a practical data engineering workflow using **Amazon S3, Snowflake, dbt, Apache Airflow, Python, and OpenAI**.

> **Project status:** Learning and exploration project. Features and integrations are being developed and tested incrementally as I gain experience with the tools.

---

## Architecture

![Zomato Data Engineering Architecture](docs/architecture.png)

**Overall workflow**

`Source Data → Amazon S3 → Snowflake → dbt → Airflow → AI Applications`

The project follows a layered data architecture:

- **Data Ingestion:** Uploading source datasets to Amazon S3.
- **Data Warehousing:** Loading raw data into Snowflake.
- **Data Transformation:** Cleaning and transforming data using dbt.
- **Orchestration:** Managing pipeline execution with Apache Airflow.
- **AI Integration:** Exploring LLM-based enrichment, RAG, and Text-to-SQL applications.

---

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python, SQL |
| Data Processing | Pandas |
| Cloud Storage | Amazon S3 |
| Data Warehouse | Snowflake |
| Data Transformation | dbt Core, dbt-snowflake |
| Workflow Orchestration | Apache Airflow |
| Containerization | Docker |
| AI / LLM | OpenAI GPT-4o-mini |
| Embeddings | text-embedding-3-small |
| Application Development | Streamlit |
| Version Control | Git, GitHub |

---

## Project Components

### 1. Data Source and Ingestion

Working with seven datasets representing different aspects of a food delivery platform:

- Restaurants
- Users
- Food
- Menu
- Orders
- Order Items
- Reviews

The datasets include customer information, restaurant details, transactions, menu information, and customer feedback.

The objective is to understand how structured source data can be organized and prepared for downstream processing.

### 2. Amazon S3 – Data Lake

Exploring Amazon S3 as a cloud-based storage layer for raw datasets.

- Organizing datasets into separate folders.
- Uploading CSV files to S3.
- Understanding bucket and object management.
- Connecting Snowflake to S3 through a storage integration.

### 3. Snowflake – Data Warehousing

Using Snowflake as the central analytical data warehouse.

Areas explored:

- Warehouses, databases, schemas, and roles.
- External stages and CSV file formats.
- AWS IAM roles and storage integrations.
- Loading datasets using `COPY INTO`.
- Organizing raw data into the `ZOMATO.RAW` schema.

### 4. dbt – Data Transformation

Exploring dbt to transform raw source data into structured analytical models using the medallion architecture.

| Layer | Schema | Purpose |
|---|---|---|
| Bronze | `ZOMATO.RAW` | Raw source data |
| Silver | `ZOMATO.STAGING` | Cleaning and standardization |
| Gold | `ZOMATO.MARTS` | Analytical models and business insights |

Concepts explored:

- Source definitions and staging models.
- SQL-based transformations.
- Fact and dimension modelling.
- Incremental models.
- Model dependencies and materializations.
- Data quality testing.

### 5. Apache Airflow – Workflow Orchestration

Exploring Apache Airflow to coordinate different stages of the data pipeline.

The project uses Docker to run the Airflow environment and Python DAGs to define task dependencies.

The intended workflow includes:

`Data Loading → dbt Transformations → Review Enrichment → AI Analytics Models`

This provides practical exposure to DAGs, task dependencies, scheduling, retries, and pipeline monitoring.

### 6. AI Integration – OpenAI

An additional AI layer explores how large language models can be integrated into data engineering workflows.

**Review Enrichment**

Using GPT-4o-mini to extract structured information such as sentiment and topics from customer reviews and store the results in Snowflake.

**Retrieval-Augmented Generation (RAG)**

Building an application that uses embeddings and similarity-based retrieval to answer questions based on customer reviews.

**Text-to-SQL**

Exploring how natural-language questions can be translated into SQL queries to interact with warehouse data, with a SELECT-only query restriction.

Streamlit is used to develop the interactive AI applications.

---

## Repository Structure

```text
Zomato Pipeline/
│
├── ai/
│   ├── enrich_reviews.py
│   ├── rag_chat.py
│   └── text_to_sql.py
│
├── airflow/
│   ├── dags/
│   │   └── zomato_batch.py
│   ├── Dockerfile
│   └── docker-compose.yaml
│
├── data/                       # Local source datasets (not committed)
│
├── docs/
│   └── architecture.png
│
├── snowflake/
│   ├── 01_setup.sql
│   ├── 02_storage_integration.sql
│   ├── 03_stage_and_formats.sql
│   ├── 04_raw_tables.sql
│   └── 05_copy_into.sql
│
├── zomato/
│   ├── models/
│   │   ├── staging/
│   │   └── marts/
│   ├── dbt_project.yml
│   └── profiles.yml
│
├── .gitignore
└── README.md
```

---

## Learning Objectives

This project is intended to strengthen my understanding of:

- Building end-to-end batch data pipelines.
- Working with cloud storage and data warehouses.
- Understanding data ingestion and loading strategies.
- Implementing medallion architecture with dbt.
- Designing fact and dimension models.
- Working with incremental data transformations.
- Orchestrating workflows using Apache Airflow.
- Containerizing services with Docker.
- Exploring AI and LLM integration in data workflows.

---

## Dataset

The project uses a collection of Zomato-style food delivery CSV datasets.

**[Access Dataset and Project Resources – Google Drive](https://drive.google.com/drive/folders/1FEnGWMHhHzzTUCZOw1-YnH2v3DMuM-rs?usp=sharing)**

Download the datasets and place the CSV files inside the local `data/` directory.

The datasets are intentionally excluded from this GitHub repository because of their size.

---

## Getting Started

### Prerequisites

- Python 3.12
- Git
- Docker Desktop
- AWS account
- Snowflake account
- OpenAI API access

### 1. Clone the repository

```bash
git clone https://github.com/Mohan24th/Zomato-Pipeline.git
cd "Zomato Pipeline"
```

### 2. Configure the data warehouse

Execute the SQL scripts inside the `snowflake/` directory in sequence.

Configure the required AWS IAM permissions and Snowflake storage integration before loading data.

### 3. Set up dbt

```bash
cd zomato
pip install dbt-snowflake
dbt debug
dbt build
```

Configure the Snowflake connection in `profiles.yml` using environment variables.

### 4. Run Airflow

```bash
cd airflow
cp example.env .env
docker compose build
docker compose up -d
```

Configure the required credentials in `.env` before starting the services.

### 5. Run the AI applications

From the repository root, configure the required API and Snowflake credentials.

```bash
python ai/enrich_reviews.py

streamlit run ai/rag_chat.py

streamlit run ai/text_to_sql.py
```

---

## Current Focus

This is an evolving practice project. My current focus is on understanding the complete data engineering workflow, learning the underlying tools, troubleshooting integrations, and improving the pipeline incrementally.

Rather than treating this as just a project to complete, I'm using it as an opportunity to explore how individual data engineering components fit together in a practical application.

**Learning by building. Experimenting with tools. Improving with every iteration.**

---

**Author:** Mohan  
**GitHub:** [Mohan24th](https://github.com/Mohan24th)