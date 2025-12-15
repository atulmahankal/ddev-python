# ddev-python-uv-fastapi

A FastAPI application managed with [uv](https://github.com/astral-sh/uv), configured for both **DDEV** and standard **Docker Compose** environments.

## Features

- **FastAPI**: Modern, fast (high-performance) web framework for building APIs with Python.
- **uv**: Extremely fast Python package installer and resolver.
- **PostgreSQL**: Advanced open source relational database.
- **pgAdmin 4**: Administration and development platform for PostgreSQL.

---

## 🚀 Option 1: Running with DDEV (Recommended)

DDEV provides a robust local development environment with HTTPS, hostname resolution, and easy configuration.

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop) or [OrbStack](https://orbstack.dev/)
- [DDEV](https://ddev.readthedocs.io/en/stable/users/install/ddev-installation/)

### Quick Start

1.  **Start the environment:**

    ```bash
    ddev start
    ```

2.  **Access the Application:**

    - Web URL: https://ddev-python.local/
    - API Docs: https://ddev-python.local/docs

3.  **Access pgAdmin:**

    ```bash
    ddev pgadmin
    ```

    - URL: https://pgadmin.ddev-python.local/

4.  **Database Connection (Internal):**
    - Host: `db`
    - User: `db`
    - Password: `db`
    - Database: `db`

---

## 🐳 Option 2: Running with Docker Compose

If you don't have or want to use DDEV, you can run the stack using standard Docker Compose.

### Quick Start

1.  **Start the containers:**

    ```bash
    docker-compose up --build
    ```

2.  **Access the Application:**

    - Web URL: http://localhost:8000/
    - API Docs: http://localhost:8000/docs

3.  **Access pgAdmin:**

    - URL: http://localhost:5050/
    - **Login Email**: `admin@example.com`
    - **Login Password**: `admin`

4.  **Database Credentials (for pgAdmin/External):**
    - **Host**: `db`
    - **User**: `app_user`
    - **Password**: `app_password`
    - **Database**: `app_db`

---

## 🛠 Native Development (Optional)

You can also run the project natively if you have Python and `uv` installed, but you will need to provide your own database.

1.  **Install dependencies:**

    ```bash
    uv sync
    ```

2.  **Run the server:**
    ```bash
    uv run fastapi dev app/main.py
    ```

## API Usage

The API is protected by a token for demonstration purposes.

- **Query Param**: `?token=jessica` (Required for most endpoints)
- **Admin Header**: `x-token: fake-super-secret-token`

### Example Request

```bash
curl -X POST "https://ddev-python.local/users/?token=jessica" \
     -H "Content-Type: application/json" \
     -d '{"username": "rick", "email": "rick@example.com", "full_name": "Rick Sanchez"}'
```
