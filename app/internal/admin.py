from typing import List
from fastapi import APIRouter, HTTPException, Depends
from ..models import Admin, AdminCreate, AdminUpdate
from ..db import get_db_connection

router = APIRouter()

@router.post("/", response_model=Admin)
async def create_admin(admin: AdminCreate):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO admins (username, permissions) VALUES (%s, %s) RETURNING id, username, permissions",
                (admin.username, admin.permissions)
            )
            new_admin = cur.fetchone()
            conn.commit()
            return new_admin
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@router.get("/", response_model=List[Admin])
async def read_admins(skip: int = 0, limit: int = 100):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, username, permissions FROM admins OFFSET %s LIMIT %s", (skip, limit))
            admins = cur.fetchall()
            return admins
    finally:
        conn.close()

@router.get("/{admin_id}", response_model=Admin)
async def read_admin(admin_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, username, permissions FROM admins WHERE id = %s", (admin_id,))
            admin = cur.fetchone()
            if not admin:
                raise HTTPException(status_code=404, detail="Admin not found")
            return admin
    finally:
        conn.close()

@router.put("/{admin_id}", response_model=Admin)
async def update_admin(admin_id: int, admin: AdminUpdate):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # Check if admin exists
            cur.execute("SELECT id FROM admins WHERE id = %s", (admin_id,))
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="Admin not found")
            
            update_data = admin.model_dump(exclude_unset=True)
            if not update_data:
                raise HTTPException(status_code=400, detail="No data to update")

            set_clause = ", ".join([f"{k} = %s" for k in update_data.keys()])
            values = list(update_data.values())
            values.append(admin_id)

            cur.execute(
                f"UPDATE admins SET {set_clause} WHERE id = %s RETURNING id, username, permissions",
                values
            )
            updated_admin = cur.fetchone()
            conn.commit()
            return updated_admin
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@router.delete("/{admin_id}")
async def delete_admin(admin_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM admins WHERE id = %s RETURNING id", (admin_id,))
            deleted = cur.fetchone()
            conn.commit()
            if not deleted:
                raise HTTPException(status_code=404, detail="Admin not found")
            return {"message": "Admin deleted successfully"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()