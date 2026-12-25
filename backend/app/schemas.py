from decimal import Decimal
import math
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator

KODE_REKENING_PATTERN = re.compile(r"^[0-9.]+$")


def hitung_total(harga_satuan: int, koefisien: int | float | Decimal) -> int | float:
    """Hitung total harga_satuan * koefisien memakai Decimal agar bebas galat float."""
    hasil = Decimal(str(harga_satuan)) * Decimal(str(koefisien))
    if hasil == hasil.to_integral_value():
        return int(hasil)
    return float(hasil.normalize())


class RekeningBelanjaBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kode_rekening: str
    uraian_rekening: str
    item_belanja: str
    harga_satuan: int
    koefisien: float

    @field_validator("kode_rekening", mode="before")
    @classmethod
    def validasi_kode_rekening(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("Kode rekening harus berupa teks.")
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Kode rekening wajib diisi.")
        if len(cleaned) > 50:
            raise ValueError("Kode rekening maksimal 50 karakter.")
        if not KODE_REKENING_PATTERN.match(cleaned):
            raise ValueError("Kode rekening hanya boleh berisi angka dan titik (contoh: 5.1.02.01).")
        if cleaned.startswith(".") or cleaned.endswith(".") or ".." in cleaned:
            raise ValueError(
                "Kode rekening tidak boleh diawali/diakhiri titik atau mengandung titik ganda (..)."
            )
        return cleaned

    @field_validator("uraian_rekening", mode="before")
    @classmethod
    def validasi_uraian_rekening(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("Uraian rekening harus berupa teks.")
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Uraian rekening wajib diisi.")
        if len(cleaned) > 255:
            raise ValueError("Uraian rekening maksimal 255 karakter.")
        return cleaned

    @field_validator("item_belanja", mode="before")
    @classmethod
    def validasi_item_belanja(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("Item belanja harus berupa teks.")
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Item belanja wajib diisi.")
        if len(cleaned) > 255:
            raise ValueError("Item belanja maksimal 255 karakter.")
        return cleaned

    @field_validator("harga_satuan", mode="before")
    @classmethod
    def validasi_harga_satuan(cls, value: object) -> int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Harga satuan harus berupa bilangan bulat Rupiah.")
        if value < 0:
            raise ValueError("Harga satuan tidak boleh bernilai negatif.")
        return value

    @field_validator("koefisien", mode="before")
    @classmethod
    def validasi_koefisien(cls, value: object) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Koefisien harus berupa angka.")
        if not math.isfinite(value) or value <= 0:
            raise ValueError("Koefisien harus berupa angka lebih besar dari 0.")
        return float(value)


class RekeningBelanjaCreate(RekeningBelanjaBase):
    pass


class RekeningBelanjaUpdate(RekeningBelanjaBase):
    pass


class RekeningBelanjaResponse(BaseModel):
    id: int
    kode_rekening: str
    uraian_rekening: str
    item_belanja: str
    harga_satuan: int
    koefisien: int | float
    total: int | float
    status: Literal["aktif", "nonaktif"]
    created_at: str
    updated_at: str


class RekeningBelanjaListResponse(BaseModel):
    data: list[RekeningBelanjaResponse]
    count: int
