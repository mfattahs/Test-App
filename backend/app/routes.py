from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from app.schemas import RekeningBelanjaListResponse, RekeningBelanjaResponse
from app.service import get_rekening_belanja_by_id, list_rekening_belanja

router = APIRouter(prefix="/api/v1", tags=["Rekening Belanja"])


@router.get("/rekening-belanja", response_model=RekeningBelanjaListResponse)
def get_daftar_rekening_belanja(
    search: str = Query(default=""),
    status: Literal["aktif", "nonaktif", "semua"] = Query(default="aktif"),
):
    return list_rekening_belanja(search=search, status=status)


@router.get("/rekening-belanja/{item_id}", response_model=RekeningBelanjaResponse)
def get_detail_rekening_belanja(item_id: int):
    data = get_rekening_belanja_by_id(item_id)
    if data is None:
        raise HTTPException(
            status_code=404,
            detail="Data rekening belanja tidak ditemukan.",
        )
    return data
