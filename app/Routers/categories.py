from fastapi import APIRouter, HTTPException
from prisma import Prisma
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/categories", tags=["categories"])
db = Prisma()

class CategoryCreate(BaseModel):
    name: str

class CategoryOut(BaseModel):
    id: int
    name: str

@router.post("/", response_model=CategoryOut)
async def create_category(category: CategoryCreate):
    existing = await db.category.find_first(where={"name": category.name})
    if existing:
        raise HTTPException(status_code=400, detail="Cette catégorie existe déjà")
    new_category = await db.category.create(data={"name": category.name})
    return new_category

@router.get("/", response_model=List[CategoryOut])
async def list_categories():
    categories = await db.category.find_many()
    return categories

@router.get("/{category_id}", response_model=CategoryOut)
async def get_category(category_id: int):
    category = await db.category.find_unique(where={"id": category_id})
    if not category:
        raise HTTPException(status_code=404, detail="Catégorie non trouvée")
    return category

@router.put("/{category_id}", response_model=CategoryOut)
async def update_category(category_id: int, category: CategoryCreate):
    existing = await db.category.find_unique(where={"id": category_id})
    if not existing:
        raise HTTPException(status_code=404, detail="Catégorie non trouvée")
    updated = await db.category.update(
        where={"id": category_id},
        data={"name": category.name}
    )
    return updated

@router.delete("/{category_id}")
async def delete_category(category_id: int):
    existing = await db.category.find_unique(where={"id": category_id})
    if not existing:
        raise HTTPException(status_code=404, detail="Catégorie non trouvée")
    # Optionnel : vérifier qu'aucun produit n'est lié avant suppression
    products = await db.product.find_first(where={"categoryId": category_id})
    if products:
        raise HTTPException(status_code=400, detail="Impossible de supprimer : des produits sont associés à cette catégorie")
    await db.category.delete(where={"id": category_id})
    return {"detail": "Catégorie supprimée avec succès"}
