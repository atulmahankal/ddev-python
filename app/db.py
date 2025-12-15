import os
import psycopg
from psycopg.rows import dict_row
from fastapi import APIRouter, HTTPException

router = APIRouter(tags=["database"])

def get_db_connection():
    try:
        conn = psycopg.connect(
            host=os.environ.get("DDEV_DB_HOST", "db"),
            dbname=os.environ.get("DDEV_DB_NAME", "db"),
            user=os.environ.get("DDEV_DB_USER", "db"),
            password=os.environ.get("DDEV_DB_PASS", "db"),
            port=os.environ.get("DDEV_DB_PORT", "5432"),
            row_factory=dict_row
        )
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        raise e

def init_db():
    schema = """
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        email VARCHAR(100) UNIQUE,
        full_name VARCHAR(100),
        disabled BOOLEAN DEFAULT FALSE
    );

    CREATE TABLE IF NOT EXISTS items (
        id SERIAL PRIMARY KEY,
        title VARCHAR(100) NOT NULL,
        description TEXT,
        owner_id INTEGER REFERENCES users(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS admins (
        id SERIAL PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        permissions VARCHAR(255)
    );
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(schema)
                conn.commit()
                print("Database initialized successfully.")
    except Exception as e:
        print(f"Error initializing database: {e}")

@router.get("/db-test")
async def test_db_connection():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                result = cur.fetchone()
                return {
                    "status": "success", 
                    "message": "Connected to PostgreSQL database!",
                    "result": result["?column?"] if result else None
                }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")
