from typing import List
from fastapi import APIRouter, HTTPException
from ..models import User, UserCreate, UserUpdate
from ..db import get_db_connection

router = APIRouter(tags=["users"])

@router.post("/users/", response_model=User)
async def create_user(user: UserCreate):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (username, email, full_name, disabled) VALUES (%s, %s, %s, %s) RETURNING id, username, email, full_name, disabled",
                (user.username, user.email, user.full_name, user.disabled)
            )
            new_user = cur.fetchone()
            conn.commit()
            return new_user
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@router.get("/users/", response_model=List[User])
async def read_users(skip: int = 0, limit: int = 100):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, username, email, full_name, disabled FROM users OFFSET %s LIMIT %s", (skip, limit))
            users = cur.fetchall()
            return users
    finally:
        conn.close()

@router.get("/users/{user_id}", response_model=User)
async def read_user(user_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, username, email, full_name, disabled FROM users WHERE id = %s", (user_id,))
            user = cur.fetchone()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            return user
    finally:
        conn.close()

@router.put("/users/{user_id}", response_model=User)
async def update_user(user_id: int, user: UserUpdate):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # Check if user exists
            cur.execute("SELECT id FROM users WHERE id = %s", (user_id,))
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="User not found")
            
            update_data = user.model_dump(exclude_unset=True)
            if not update_data:
                raise HTTPException(status_code=400, detail="No data to update")

            set_clause = ", ".join([f"{k} = %s" for k in update_data.keys()])
            values = list(update_data.values())
            values.append(user_id)

            cur.execute(
                f"UPDATE users SET {set_clause} WHERE id = %s RETURNING id, username, email, full_name, disabled",
                values
            )
            updated_user = cur.fetchone()
            conn.commit()
            return updated_user
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@router.delete("/users/{user_id}")
async def delete_user(user_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM users WHERE id = %s RETURNING id", (user_id,))
            deleted = cur.fetchone()
            conn.commit()
            if not deleted:
                raise HTTPException(status_code=404, detail="User not found")
            return {"message": "User deleted successfully"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()