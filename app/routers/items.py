from typing import List
from fastapi import APIRouter, HTTPException, Depends
from ..models import Item, ItemCreate, ItemUpdate
from ..db import get_db_connection
from ..dependencies import get_token_header

router = APIRouter(
    prefix="/items",
    tags=["items"],
    dependencies=[Depends(get_token_header)],
    responses={404: {"description": "Not found"}},
)

@router.post("/", response_model=Item)
async def create_item(item: ItemCreate):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # Check if owner exists
            cur.execute("SELECT id FROM users WHERE id = %s", (item.owner_id,))
            if not cur.fetchone():
                raise HTTPException(status_code=400, detail="Owner user does not exist")

            cur.execute(
                "INSERT INTO items (title, description, owner_id) VALUES (%s, %s, %s) RETURNING id, title, description, owner_id",
                (item.title, item.description, item.owner_id)
            )
            new_item = cur.fetchone()
            conn.commit()
            return new_item
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@router.get("/", response_model=List[Item])
async def read_items(skip: int = 0, limit: int = 100):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, description, owner_id FROM items OFFSET %s LIMIT %s", (skip, limit))
            items = cur.fetchall()
            return items
    finally:
        conn.close()

@router.get("/{item_id}", response_model=Item)
async def read_item(item_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, description, owner_id FROM items WHERE id = %s", (item_id,))
            item = cur.fetchone()
            if not item:
                raise HTTPException(status_code=404, detail="Item not found")
            return item
    finally:
        conn.close()

@router.put("/{item_id}", response_model=Item)
async def update_item(item_id: int, item: ItemUpdate):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # Check if item exists
            cur.execute("SELECT id, owner_id FROM items WHERE id = %s", (item_id,))
            existing_item = cur.fetchone()
            if not existing_item:
                raise HTTPException(status_code=404, detail="Item not found")
            
            update_data = item.model_dump(exclude_unset=True)
            if not update_data:
                raise HTTPException(status_code=400, detail="No data to update")

            set_clause = ", ".join([f"{k} = %s" for k in update_data.keys()])
            values = list(update_data.values())
            values.append(item_id)

            cur.execute(
                f"UPDATE items SET {set_clause} WHERE id = %s RETURNING id, title, description, owner_id",
                values
            )
            updated_item = cur.fetchone()
            conn.commit()
            return updated_item
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@router.delete("/{item_id}")
async def delete_item(item_id: int):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM items WHERE id = %s RETURNING id", (item_id,))
            deleted = cur.fetchone()
            conn.commit()
            if not deleted:
                raise HTTPException(status_code=404, detail="Item not found")
            return {"message": "Item deleted successfully"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()