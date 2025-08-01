from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from prisma.models import User, ShippingAddress

router = APIRouter(prefix="/adresses", tags=["adresses"])


class AdresseCreate(BaseModel):
    user_id: int
    fullName: str
    address: str
    city: str
    postalCode: str
    country: str
    phone: str


class AdresseOut(BaseModel):
    id: int
    fullName: str
    address: str
    city: str
    postalCode: str
    country: str
    phone: str


@router.post("/", response_model=AdresseOut)
async def create_address(adresse: AdresseCreate):
    user = await User.prisma().find_unique(where={"id": adresse.user_id})
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")

    new_address = await ShippingAddress.prisma().create(data={
        "userId": adresse.user_id,
        "fullName": adresse.fullName,
        "address": adresse.address,
        "city": adresse.city,
        "postalCode": adresse.postalCode,
        "country": adresse.country,
        "phone": adresse.phone
    })
    return new_address


@router.get("/user/{user_id}", response_model=List[AdresseOut])
async def get_addresses_by_user(user_id: int):
    addresses = await ShippingAddress.prisma().find_many(where={"userId": user_id})
    return addresses


@router.put("/{id}", response_model=AdresseOut)
async def update_address(id: int, data: AdresseCreate):
    existing = await ShippingAddress.prisma().find_unique(where={"id": id})
    if not existing:
        raise HTTPException(status_code=404, detail="Adresse introuvable")

    updated = await ShippingAddress.prisma().update(
        where={"id": id},
        data={
            "fullName": data.fullName,
            "address": data.address,
            "city": data.city,
            "postalCode": data.postalCode,
            "country": data.country,
            "phone": data.phone
        }
    )
    return updated


@router.delete("/{id}")
async def delete_address(id: int):
    existing = await ShippingAddress.prisma().find_unique(where={"id": id})
    if not existing:
        raise HTTPException(status_code=404, detail="Adresse introuvable")

    await ShippingAddress.prisma().delete(where={"id": id})
    return {"message": "Adresse supprimée"}
