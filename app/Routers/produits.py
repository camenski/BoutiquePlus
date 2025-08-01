from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from prisma.models import Product

router_product = APIRouter(prefix="/produits", tags=["produits"])


class ProductCreate(BaseModel):
    name: str
    description: str
    price: float
    stock: int
    imageUrl: Optional[str] = None
    categoryId: int

class ProductUpdate(BaseModel):
    name: Optional[str]
    description: Optional[str]
    price: Optional[float]
    stock: Optional[int]
    imageUrl: Optional[str]
    categoryId: Optional[int]

class ProductOut(BaseModel):
    id: int
    name: str
    description: str
    price: float
    stock: int
    imageUrl: Optional[str]
    categoryId: int
    createdAt: str


@router_product.post("/produits", response_model=ProductOut)
async def create_product(product: ProductCreate):
    new_product = await Product.prisma().create(
        data={
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "stock": product.stock,
            "imageUrl": product.imageUrl,
            "categoryId": product.categoryId
        }
    )
    return new_product


@router_product.get("/produits", response_model=List[ProductOut])
async def get_all_products():
    products = await Product.prisma().find_many()
    return products


@router_product.get("/produits/{product_id}", response_model=ProductOut)
async def get_product(product_id: int):
    product = await Product.prisma().find_unique(where={"id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    return product


@router_product.put("/produits/{product_id}", response_model=ProductOut)
async def update_product(product_id: int, updates: ProductUpdate):
    product = await Product.prisma().find_unique(where={"id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Produit non trouvé")

    # updated_product = await Product.prisma().update(
    #     where={"id": product_id},
    #     data={
    #         "name": updates.name,
    #         "description": updates.description,
    #         "price": updates.price,
    #         "stock": updates.stock,
    #         "imageUrl": updates.imageUrl,
    #         "categoryId": updates.categoryId
    #     }
    # )
    return "updated_product"


@router_product.delete("/produits/{product_id}")
async def delete_product(product_id: int):
    product = await Product.prisma().find_unique(where={"id": product_id})
    if not product:
        raise HTTPException(status_code=404, detail="Produit non trouvé")

    await Product.prisma().delete(where={"id": product_id})
    return {"message": "Produit supprimé avec succès."}
