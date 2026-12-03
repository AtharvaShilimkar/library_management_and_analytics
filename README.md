# Library Management & Analytics System

A cloud-hosted library management and analytics application built using **Python, MySQL, and Streamlit**, combining relational database design, advanced SQL, transactional workflows, and interactive dashboards.

The system manages **500 books, 1,671 physical copies, 400 members, and 7,969 borrowing transactions** across seven relational tables, providing insights into borrowing patterns, inventory utilization, member activity, and fine management.

## Live Demo & Source Code

- **[Live Demo](https://librarymanagementandanalytics-xruxf8eamnymgvageregqz.streamlit.app/)**
- **[GitHub Repository](https://github.com/AtharvaShilimkar/library_management_and_analytics)**

**Tech Stack:** Python | MySQL | Streamlit | Pandas | Filess.io | GitHub Actions

---

## Overview

This project models a complete library management workflow from the database layer to an interactive cloud-hosted dashboard.

It combines:

- Relational MySQL database design
- Synthetic but realistic library data
- Operational SQL
- Analytical and advanced SQL
- CTEs and window functions
- Analytical views
- Stored procedures
- Transactions with `COMMIT` / `ROLLBACK`
- Python and Streamlit
- Admin/staff authentication
- Filess.io cloud MySQL
- Streamlit Community Cloud deployment
- Search, filtering, catalogue, member, fine, and analytics workflows

The goal is to demonstrate how a relational database can support both **day-to-day operations** and **business-oriented analysis**.

---

## Key Features

### Library Operations

- Search and browse books
- Filter books by category
- View book availability
- View physical copy status
- Search members
- View member borrowing history
- Issue books
- Return books
- Track overdue loans
- Calculate and manage fines

### Analytics

- Most borrowed books
- Books never borrowed
- Popular categories
- Popular authors
- Most active members
- Monthly borrowing trends
- Average loan duration
- Category utilization
- Overdue activity
- Fine analysis
- Member borrowing profiles
- Publication-period analysis

### Advanced SQL

The project demonstrates:

- CTEs
- Subqueries
- Window functions
- `RANK()`
- `DENSE_RANK()`
- `ROW_NUMBER()`
- `LAG()`
- Running totals
- Percentage calculations
- Self-joins
- Conditional logic with `CASE`
- Date functions
- Aggregations
- Multi-table joins

### Database Programming

- Analytical views
- Stored procedures
- Transactional workflows
- Foreign-key relationships
- Constraints
- Indexing
- `COMMIT`
- `ROLLBACK`

---

## Dashboard

The Streamlit application provides a user-facing interface over the MySQL database.

### Main Sections

- **Overview** — operational KPIs and borrowing/category trends
- **Books** — searchable catalogue with list/grid views and book details
- **Members** — member lookup and borrowing history
- **Fines** — fine tracking and payment management
- **Analytics** — SQL-powered business analysis
- **Admin / Staff workflows** — controlled issue, return, and fine-payment operations

The interface uses a warm editorial visual system with cream backgrounds, serif typography, deep red accents, light analytical charts, and data-dense tables.

### Application Screenshots

#### Overview Dashboard

![Overview Dashboard](docs/screenshots/dashboard.png)

#### Books Catalogue

![Books Catalogue](docs/screenshots/books.png)

#### Analytics Dashboard

![Analytics Dashboard](docs/screenshots/analytics.png)



---

## Dataset

The project uses a purpose-built synthetic library dataset.

| Entity | Records |
|---|---:|
| Authors | 172 |
| Categories | 23 |
| Books | 500 |
| Physical book copies | 1,671 |
| Members | 400 |
| Loans | 7,969 |
| Fines | 1,141 |

The data is synthetic and intended for portfolio demonstration and analytics practice.

---

## Database Design

**Database:** `library_management`

### Tables

1. `authors`
2. `categories`
3. `books`
4. `book_copies`
5. `members`
6. `loans`
7. `fines`

The schema separates book metadata from physical copies and then connects copies to individual borrowing transactions. This allows the system to distinguish between a book title and the physical inventory available for borrowing.

### Entity-Relationship Diagram

The following diagram was created directly from the implemented `library_management` database using MySQL Workbench.

![Library Management ER Diagram](docs/er_diagram.png)

---

## System Architecture

The application connects a Streamlit interface to the cloud-hosted MySQL database. GitHub stores the source code and Streamlit Community Cloud hosts the deployed application.



### Technology Stack

| Layer | Technology | Role |
|---|---|---|
| Frontend / Application | Python, Streamlit | User interface, authentication, workflows and dashboard |
| Data Processing | Pandas | Data handling for dashboard outputs |
| Database | MySQL | Relational data storage and operational workflows |
| Cloud Database | Filess.io | Hosted MySQL database |
| Analytics | SQL | Business analysis, KPIs, trends and segmentation |
| Source Control | GitHub | Version control and project hosting |
| Deployment | Streamlit Community Cloud | Hosts the public Streamlit application |

### Application Flow

```text
User / Admin
     │
     ▼
Streamlit Application
     │
     │ SQL / CRUD over SSL
     ▼
Filess.io MySQL
     │
     ├── Tables
     ├── Analytical Views
     ├── Stored Procedures
     └── Transactions
     │
     ▼
SQL Analytics
     │
     ├── CTEs
     ├── Window Functions
     └── Aggregations
     │
     ▼
KPIs / Charts / Tables

GitHub ──► Streamlit Community Cloud ──► Streamlit Application
```

---

## SQL Layer

### Operational SQL

Located in:

```text
queries/operations.sql
```

Includes:

- Book search
- Category filtering
- Available-copy checks
- Member borrowing history
- Current loans
- Overdue books
- Unpaid fines
- Member fine totals
- Fine calculations

### Analytical SQL

Located in:

```text
queries/analytics.sql
```

Answers business questions such as:

- Which books are borrowed most?
- Which books have never been borrowed?
- Which categories are most popular?
- Which authors receive the most borrowing activity?
- Who are the most active members?
- What is the monthly borrowing trend?
- What is the average loan duration?
- Which members have significant unpaid fines?
- How is inventory distributed by status?

### Advanced SQL

Located in:

```text
queries/advanced_sql.sql
```

Demonstrates:

- CTEs
- Ranking
- Window functions
- Running totals
- Month-over-month analysis
- Top books within categories
- First/latest member loans
- Activity classification
- Overdue severity
- Repeat borrowing
- Member/book relationships
- Fine payment rates

---

## Analytical Views

Located in:

```text
views/analytical_views.sql
```

The project contains five analytical views:

| View | Purpose |
|---|---|
| `member_activity` | Member borrowing and fine activity |
| `popular_books` | Book-level borrowing performance |
| `category_performance` | Category-level library performance |
| `monthly_library_activity` | Monthly borrowing and active-loan trends |
| `fine_summary` | Paid/unpaid fine analysis |

These views provide reusable analytical layers for the dashboard and downstream reporting.

---

## Stored Procedures

Located in:

```text
procedures/procedures.sql
```

Procedures include:

- `issue_book`
- `return_book`
- `pay_fine`
- `member_summary`

They demonstrate how common operational workflows can be encapsulated inside the database.

---

## Transactions

Located in:

```text
transactions/transactions.sql
```

Transactional workflows demonstrate:

```sql
START TRANSACTION;
...
COMMIT;
```

and:

```sql
ROLLBACK;
```

The issue, return, and fine-payment workflows are designed around transactional consistency so related database changes can succeed or be reverted together.

---

## Project Structure

```text
library-management-filess/
│
├── README.md
├── app.py
├── requirements.txt
├── .gitignore
│
├── .streamlit/
│   └── secrets.toml.example
│
├── docs/
│   ├── er_diagram.png
│   └── screenshots/
│       ├── dashboard.png
│       ├── books.png
│       └── analytics.png
├── schema/
│   └── schema.sql
│
├── data/
│   ├── README.md
│   ├── data_insertion.sql
│   ├── authors.csv
│   ├── categories.csv
│   ├── books.csv
│   ├── book_copies.csv
│   ├── members.csv
│   ├── loans.csv
│   └── fines.csv
│
├── queries/
│   ├── operations.sql
│   ├── analytics.sql
│   └── advanced_sql.sql
│
├── transactions/
│   └── transactions.sql
│
├── views/
│   └── analytical_views.sql
│
├── procedures/
│   └── procedures.sql
│
└── scripts/
    ├── generate_dataset.py
    ├── catalog.py
    └── import_data.sql
```

> `.streamlit/secrets.toml` and database credentials are excluded from version control. The `certs/` directory is also ignored locally when an SSL CA certificate is required for development.

---

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/AtharvaShilimkar/library-management-filess.git
cd library-management-filess
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure MySQL

Create:

```text
.streamlit/secrets.toml
```

using `.streamlit/secrets.toml.example` as a template.

Example structure:

```toml
[mysql]
host = "YOUR_MYSQL_HOST"
port = 3306
user = "YOUR_MYSQL_USER"
password = "YOUR_MYSQL_PASSWORD"
database = "library_management"
```

Use the local database name for local development.

### 4. Configure admin access

```toml
[admin]
username = "admin"
password = "YOUR_ADMIN_PASSWORD"
```

Never commit the actual `secrets.toml` file.

### 5. Create the database

Run:

```text
schema/schema.sql
```

### 6. Load the dataset

Use the files in:

```text
data/
```

Import in foreign-key order:

```text
authors
categories
books
book_copies
members
loans
fines
```

Nullable dates such as `return_date` and `paid_date` should be imported as SQL `NULL` when empty.

### 7. Create views and procedures

Run:

```text
views/analytical_views.sql
procedures/procedures.sql
```

### 8. Run the dashboard

```bash
streamlit run app.py
```

---

## Deployment

1. Create an empty GitHub repository named `library-management-filess`. Push the extracted project contents, including `.github/workflows/import-filess.yml`. Check that `app.py` appears at the repository root.
2. In the new repository, open Settings → Secrets and variables → Actions. Add five repository secrets using the exact values from your empty Filess MySQL database. Use `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD` and `MYSQL_DATABASE`. Enter the hostname alone and the full assigned database name.
3. Open Actions → Import library into Filess → Run workflow. Select `check` first. This tests an encrypted connection and counts existing tables and views.
4. If the database is empty, run the same workflow with `import`. It uses the assigned database, creates tables, views and procedures, then loads the seven committed CSVs in one transaction. Check the log for 500 books and 7,969 loans. Confirm storage usage in Filess.
5. If creation fails, MySQL may retain some empty schema objects. The importer stops on existing objects to protect data. Resolve the reported permission or connection issue before retrying with a fresh empty database. Keep existing databases until you have checked their contents.
6. On Streamlit Community Cloud, create an app from this new repository using `main` and `app.py`. Paste the template from `.streamlit/secrets.toml.example` into the app's private Secrets settings. Replace all example values, including the port, and choose a separate staff password. GitHub secrets do not transfer automatically.
7. Check the dashboard, analytics and a staff issue/return. Add the working public URL to this README and your résumé.

## Security Considerations

The application includes an admin/staff authentication layer for write operations such as:

- Issuing books
- Returning books
- Paying fines

Public users can access read-oriented dashboard functionality without staff credentials.

For a production system, a stronger deployment would additionally use a dedicated least-privilege database account rather than a full administrative database user.

---

## What This Project Demonstrates

This project brings together several skills relevant to entry-level Data Analyst, SQL Analyst, and data-focused software roles.

### SQL

- Relational modelling
- Joins
- Aggregation
- CTEs
- Window functions
- Analytical queries
- Views
- Stored procedures
- Transactions

### Python

- Database connectivity
- Data handling
- Streamlit application development
- Interactive analytics

### Analytics

- KPI design
- Trend analysis
- Category analysis
- Member segmentation
- Fine analysis
- Inventory analysis

### Engineering

- Git/GitHub
- Cloud database deployment
- Streamlit deployment
- Secrets management
- Application/database separation

---

## Future Improvements

Potential extensions include:

- Dedicated least-privilege database user
- Role-based access control
- More granular staff permissions
- Book recommendation system
- Predictive demand forecasting
- Automated email reminders for overdue books
- Power BI integration
- More advanced member segmentation
- Automated data refresh pipelines
- Production-grade logging and monitoring

---

## Author

**Atharva Shilimkar**

GitHub: https://github.com/AtharvaShilimkar  
Email: atharvashilimkar8669@gmail.com

---

## License

This project is intended as a portfolio and learning project.
