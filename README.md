<div align="center">

# Royal Cafe Management System

### A Full-Stack Restaurant Management Platform

A modern restaurant management application featuring online ordering,
table reservations, customer feedback and an integrated administration dashboard.

![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)

![Tests](https://img.shields.io/badge/Tests-110%20Passed-success?style=flat-square)
![Coverage](https://img.shields.io/badge/Backend%20Coverage-92%25-success?style=flat-square)
![Security](https://img.shields.io/badge/Security-11%20Tests%20Passed-success?style=flat-square)
![Version](https://img.shields.io/badge/Version-1.0.0--dev-blue?style=flat-square)
[![Royal Cafe CI](https://github.com/zeeshansheikh-dev/royal-cafe-management-system/actions/workflows/ci.yml/badge.svg)](https://github.com/zeeshansheikh-dev/royal-cafe-management-system/actions/workflows/ci.yml)

[Features](#features) |
[Architecture](#system-architecture) |
[Screenshots](#screenshots) |
[Installation](#installation) |
[Testing](#testing)

</div>

---

## Overview

Royal Cafe Management System is a full-stack web application designed
to digitize restaurant operations through a unified platform for
customers and administrators.

Originally developed as an academic project, the application has been
re-engineered into a modular Flask-based system with persistent database
storage, secure authentication, REST APIs, role-based authorization
and automated testing.

The project demonstrates practical software engineering principles,
including separation of concerns, server-side validation, relational
database design and automated quality assurance.

## Project Highlights

| Metric | Result |
|---|---|
| Automated tests | 110 passed |
| Backend statement coverage | 92% |
| Dedicated security tests | 11 passed |
| Database entities | 6 |
| User roles | Customer and Administrator |
| Default menu items | 24 |
| Menu categories | 6 |
| Architecture | Modular full-stack application |

Testing metrics are based on the verified local test run of December 5, 2026.

## Features

### Customer Portal

- Account registration and authentication
- Browse and search the restaurant menu
- Category-based menu filtering
- Shopping cart and quantity management
- Checkout and order placement
- Server-side order total calculation
- Order history and delivery status tracking
- Table reservation and cancellation
- Star ratings and customer feedback
- Responsive user interface

### Administration Portal

- Centralized business dashboard
- Customer, order and reservation statistics
- Menu creation, editing and soft deletion
- Order lifecycle management
- Reservation approval and cancellation
- Customer feedback monitoring
- Rating distribution analytics
- Role-based access restrictions

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, Flask |
| Database | SQLite |
| ORM | SQLAlchemy, Flask-SQLAlchemy |
| Authentication | Flask-Login |
| Password Security | Werkzeug password hashing |
| CSRF Protection | Flask-WTF |
| Configuration | python-dotenv |
| Image Processing | Pillow |
| Testing | pytest, pytest-cov |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    C[Customer]
    A[Administrator]

    C --> UI[Responsive Web Interface]
    A --> UI

    UI --> API[Flask REST API]

    API --> AUTH[Authentication and Authorization]
    API --> MENU[Menu Management]
    API --> ORD[Order Management]
    API --> RES[Reservation Management]
    API --> FB[Feedback Management]
    API --> ADM[Administration Dashboard]

    AUTH --> ORM[SQLAlchemy ORM]
    MENU --> ORM
    ORD --> ORM
    RES --> ORM
    FB --> ORM
    ADM --> ORM

    ORM --> DB[(SQLite Database)]
```

The application uses Flask Blueprints to separate business modules
and maintain a modular backend architecture.

## Database Architecture

```mermaid
erDiagram
    USER ||--o{ ORDER : places
    USER ||--o{ RESERVATION : creates
    USER ||--o{ FEEDBACK : submits
    ORDER ||--|{ ORDER_ITEM : contains
    MENU_ITEM ||--o{ ORDER_ITEM : references

    USER {
        int id PK
        string name
        string email
        string password_hash
        string role
    }

    MENU_ITEM {
        int id PK
        string name
        string category
        decimal price
        boolean is_available
    }

    ORDER {
        int id PK
        int user_id FK
        decimal total
        string status
        string payment_method
        string payment_status
    }

    ORDER_ITEM {
        int id PK
        int order_id FK
        int menu_item_id FK
        int quantity
        decimal unit_price
    }

    RESERVATION {
        int id PK
        int user_id FK
        date reservation_date
        time reservation_time
        int guests
        string status
    }

    FEEDBACK {
        int id PK
        int user_id FK
        int rating
        string message
    }
```

The diagram highlights the primary entities and relationships.

## Order Workflow

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Confirmed
    Confirmed --> Preparing
    Preparing --> Ready
    Ready --> OutForDelivery
    OutForDelivery --> Delivered

    Pending --> Cancelled
    Confirmed --> Cancelled
    Preparing --> Cancelled

    Delivered --> [*]
    Cancelled --> [*]
```

Order status transitions are validated on the server to prevent
unauthorized or invalid workflow changes.

## Reservation Workflow

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Confirmed
    Pending --> Cancelled
    Confirmed --> Completed
    Confirmed --> Cancelled
    Completed --> [*]
    Cancelled --> [*]
```

## Screenshots

### Homepage

![Royal Cafe Homepage](screenshots/homepage.png)

### Restaurant Menu

![Restaurant Menu](screenshots/menu.png)

### Shopping Cart

![Shopping Cart](screenshots/cart.png)

### Order Tracking

![Order Tracking](screenshots/order-tracking.png)

### Table Reservations

![Table Reservations](screenshots/reservations.png)

### Administration Dashboard

![Administration Dashboard](screenshots/admin-dashboard.png)

### Order Management

![Administrator Order Management](screenshots/admin-orders.png)

## REST API

### Authentication

| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/auth/csrf` | Public |
| POST | `/api/auth/register` | Public |
| POST | `/api/auth/login` | Public |
| POST | `/api/auth/logout` | Authenticated |
| GET | `/api/auth/me` | Authenticated |

### Menu Management

| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/menu` | Public |
| GET | `/api/menu/{id}` | Public |
| POST | `/api/menu` | Admin |
| PUT | `/api/menu/{id}` | Admin |
| DELETE | `/api/menu/{id}` | Admin |

### Order Management

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/orders` | Authenticated |
| GET | `/api/orders` | Own orders |
| GET | `/api/orders/{id}` | Owner or Admin |
| GET | `/api/orders/admin/all` | Admin |
| PATCH | `/api/orders/{id}/status` | Admin |

### Reservations

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/reservations` | Authenticated |
| GET | `/api/reservations` | Own reservations |
| GET | `/api/reservations/admin/all` | Admin |
| PATCH | `/api/reservations/{id}/status` | Owner or Admin, restricted by role |

### Feedback and Administration

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/feedback` | Authenticated |
| GET | `/api/feedback` | Own feedback |
| GET | `/api/feedback/admin/all` | Admin |
| GET | `/api/admin/dashboard` | Admin |
| GET | `/api/admin/check` | Admin |
| GET | `/api/health` | Public |
| GET | `/api/info` | Public |

State-changing API requests require a valid CSRF token.

## Security

The application implements:

- Hashed password storage
- Session-based authentication
- Role-based access control
- CSRF protection
- HTTP-only session cookies
- SameSite cookie configuration
- Server-side input validation
- ORM-based database queries
- Customer-level data isolation
- Server-side price calculation
- Validated order and reservation transitions
- Environment-based secret configuration
- Database foreign key enforcement

Dedicated automated security tests verify selected unauthorized
access attempts, invalid CSRF tokens, cross-account data access
and password exposure prevention.

These tests do not constitute a comprehensive security audit.

## Project Structure

```text
royal-cafe-management-system/
|
|-- app.py
|-- config.py
|-- extensions.py
|-- models.py
|-- create_admin.py
|-- seed_full_menu.py
|-- link_menu_images.py
|-- requirements.txt
|-- pytest.ini
|-- .env.example
|-- .gitignore
|
|-- routes/
|   |-- auth.py
|   |-- menu.py
|   |-- orders.py
|   |-- reservations.py
|   |-- feedback.py
|   |-- admin.py
|   |-- pages.py
|
|-- templates/
|   |-- partials/
|   |-- index.html
|   |-- menu.html
|   |-- cart.html
|   |-- checkout.html
|   |-- orders.html
|   |-- reservations.html
|   |-- feedback.html
|   |-- admin.html
|   |-- login.html
|   |-- signup.html
|   |-- about.html
|   |-- contact.html
|
|-- static/
|   |-- css/
|   |-- js/
|   |-- images/
|
|-- tests/
|   |-- conftest.py
|   |-- test_environment.py
|   |-- test_health.py
|   |-- test_auth.py
|   |-- test_authorization.py
|   |-- test_menu.py
|   |-- test_orders.py
|   |-- test_reservations.py
|   |-- test_feedback.py
|   |-- test_pages.py
|   |-- test_security.py
|
|-- screenshots/
|-- README.md
```

## Installation

### Prerequisites

- Python 3.14
- Git
- A modern web browser

### 1. Clone the repository

```bash
git clone https://github.com/zeeshansheikh-dev/royal-cafe-management-system.git
cd royal-cafe-management-system
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the environment

Create a `.env` file containing a unique secret key.

```bash
python -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))"
```

Copy the generated value into `.env`.

Never commit this file or share the generated secret.

### 5. Initialize and seed the database

```bash
python seed_full_menu.py
python link_menu_images.py
```

The database tables are initialized automatically.
The image-linking script associates available local WebP photographs
with menu items.

### 6. Create an administrator

```bash
python create_admin.py
```

Follow the prompts to configure your administrator account.

### 7. Run the application

```bash
python app.py
```

Open:

http://127.0.0.1:5000

The included Flask development server is intended for local development,
not production deployment.

## Testing

The project includes an automated test suite using isolated in-memory
SQLite databases, ensuring that tests do not modify development data.

### Run all tests

```bash
python -m pytest
```

### Run security tests

```bash
python -m pytest tests/test_security.py -v
```

### Generate a coverage report

```bash
python -m pytest --cov=app --cov=routes --cov=models --cov-report=term-missing --cov-report=html
```

### Verified Test Results

| Test Category | Tests Passed |
|---|---:|
| Environment | 2 |
| Application Health | 6 |
| Authentication | 14 |
| Authorization | 6 |
| Menu Management | 13 |
| Order Management | 16 |
| Reservations | 11 |
| Feedback | 11 |
| Page Routes | 20 |
| Security | 11 |
| **Total** | **110** |

### Backend Code Coverage

| Module | Coverage |
|---|---:|
| Database Models | 100% |
| Administration | 100% |
| Page Routes | 100% |
| Feedback | 97% |
| Reservations | 92% |
| Menu Management | 90% |
| Authentication | 88% |
| Application Core | 87% |
| Orders | 86% |
| **Overall** | **92%** |

![Backend Test Coverage](screenshots/test-coverage.png)

## Engineering Principles

- Separation of concerns
- Modular application architecture
- REST-oriented API design
- Relational database modeling
- Server-side business rule enforcement
- Secure authentication and authorization
- Automated regression testing
- Reproducible local development

## Current Limitations

- Payment methods are demonstration workflows.
- No real payment gateway is integrated.
- SQLite is intended for local development and demonstration.
- Reservation capacity and overlapping bookings are not enforced.
- Some menu photographs may be unavailable.
- Production deployment and comprehensive security hardening remain future work.

## Future Enhancements

- PostgreSQL database integration
- Docker containerization
- GitHub Actions continuous integration
- Production WSGI deployment
- Payment gateway integration
- Reservation capacity management
- Email and order notifications
- Advanced business analytics
- Cloud deployment

## Author

**Zeeshan Sheikh**

Master of Computer Applications (MCA)

St Joseph Engineering College, Mangaluru

[GitHub](https://github.com/zeeshansheikh-dev) |
[LinkedIn](https://www.linkedin.com/in/zeeshan-sheikh-1a57b5282/)

---

<div align="center">

Built with Python, Flask and modern web technologies.

Royal Cafe Management System

</div>
