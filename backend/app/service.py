import sqlite3

from app.database import get_connection
from app.schemas import hitung_total


def _row_to_dict(row: sqlite3.Row) -> dict:
    data = dict(row)
    data["total"] = hitung_total(data["harga_satuan"], data["koefisien"])
    return data


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def list_rekening_belanja(search: str = "", status: str = "aktif") -> dict:
    conditions = ["1 = 1"]
    params: list[object] = []

    if status in ("aktif", "nonaktif"):
        conditions.append("status = ?")
        params.append(status)

    keyword = search.strip()
    if keyword:
        pattern = f"%{_escape_like(keyword)}%"
        conditions.append(
            "("
            "kode_rekening LIKE ? ESCAPE '\\' COLLATE NOCASE "
            "OR uraian_rekening LIKE ? ESCAPE '\\' COLLATE NOCASE "
            "OR item_belanja LIKE ? ESCAPE '\\' COLLATE NOCASE"
            ")"
        )
        params.extend([pattern, pattern, pattern])

    where_clause = " AND ".join(conditions)
    query = f"""
        SELECT id, kode_rekening, uraian_rekening, item_belanja,
               harga_satuan, koefisien, status, created_at, updated_at
        FROM rekening_belanja
        WHERE {where_clause}
        ORDER BY kode_rekening ASC, item_belanja ASC
    """

    conn = get_connection()
    try:
        rows = conn.execute(query, params).fetchall()
    finally:
        conn.close()

    data = [_row_to_dict(row) for row in rows]
    return {"data": data, "count": len(data)}


def get_rekening_belanja_by_id(item_id: int) -> dict | None:
    query = """
        SELECT id, kode_rekening, uraian_rekening, item_belanja,
               harga_satuan, koefisien, status, created_at, updated_at
        FROM rekening_belanja
        WHERE id = ?
    """
    conn = get_connection()
    try:
        row = conn.execute(query, (item_id,)).fetchone()
    finally:
        conn.close()

    if row is None:
        return None
    return _row_to_dict(row)
