"""Product catalog, search, filtering, and deterministic sorting endpoints (FR-5..FR-8)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query, status

from backend.database import get_db
from backend.models import cents_to_dollars, format_currency

router = APIRouter(prefix="/api", tags=["Catalog"])

VALID_SORTS = {
    "featured": "id ASC",
    "price_asc": "price_cents ASC, id ASC",
    "price_desc": "price_cents DESC, id ASC",
    "name_asc": "name COLLATE NOCASE ASC, id ASC",
}


def serialize_product(row: Any) -> dict[str, Any]:
    stock = int(row["stock"])
    if stock <= 0:
        stock_status = "out_of_stock"
        stock_label = "Out of Stock"
    elif stock <= 3:
        stock_status = "low_stock"
        stock_label = f"Low Stock ({stock})"
    else:
        stock_status = "in_stock"
        stock_label = f"In Stock ({stock})"

    price_cents = int(row["price_cents"])
    return {
        "id": int(row["id"]),
        "sku": row["sku"],
        "name": row["name"],
        "category": row["category"],
        "description": row["description"],
        "price_cents": price_cents,
        "price": cents_to_dollars(price_cents),
        "price_formatted": format_currency(price_cents),
        "stock": stock,
        "stock_status": stock_status,
        "stock_label": stock_label,
        "image_url": row["image_url"],
    }


@router.get("/products")
def list_products(
    q: str = Query(default="", description="Search query against name and description"),
    case_sensitive: bool = Query(default=False, description="Match exact letter casing"),
    category: str = Query(default="", description="Category filter or 'All'"),
    min_price: float | None = Query(default=None, description="Minimum price in USD"),
    max_price: float | None = Query(default=None, description="Maximum price in USD"),
    in_stock_only: bool = Query(default=False, description="Only return products with stock > 0"),
    sort: str = Query(default="featured", description="featured | price_asc | price_desc | name_asc"),
) -> dict[str, Any]:
    if sort not in VALID_SORTS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid sort option '{sort}'. Valid options: {', '.join(VALID_SORTS)}.",
        )
    if min_price is not None and min_price < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Minimum price cannot be negative.",
        )
    if max_price is not None and max_price < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum price cannot be negative.",
        )
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Minimum price cannot exceed maximum price.",
        )

    clauses: list[str] = []
    params: list[Any] = []

    if category and category.lower() != "all":
        clauses.append("category = ?")
        params.append(category)

    if min_price is not None:
        clauses.append("price_cents >= ?")
        params.append(int(round(min_price * 100)))

    if max_price is not None:
        clauses.append("price_cents <= ?")
        params.append(int(round(max_price * 100)))

    if in_stock_only:
        clauses.append("stock > 0")

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    order_sql = VALID_SORTS[sort]

    with get_db() as conn:
        rows = conn.execute(
            f"SELECT * FROM products {where_sql} ORDER BY {order_sql}",
            params,
        ).fetchall()

    search_term = q.strip()
    products: list[dict[str, Any]] = []
    for row in rows:
        if search_term:
            haystack_name = row["name"]
            haystack_desc = row["description"]
            if case_sensitive:
                matched = search_term in haystack_name or search_term in haystack_desc
            else:
                needle = search_term.lower()
                matched = needle in haystack_name.lower() or needle in haystack_desc.lower()
            if not matched:
                continue
        products.append(serialize_product(row))

    return {
        "products": products,
        "total": len(products),
    }


@router.get("/products/{product_id}")
def get_product(product_id: int) -> dict[str, Any]:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found.",
        )
    return serialize_product(row)


@router.get("/categories")
def list_categories() -> dict[str, Any]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT DISTINCT category FROM products ORDER BY category ASC"
        ).fetchall()
    return {"categories": [row["category"] for row in rows]}
