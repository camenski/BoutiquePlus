from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from prisma.models import Product, Category
from prisma import Prisma
from typing import List
from typing import Optional
from fastapi import UploadFile, File
import shutil
import os
from starlette.status import HTTP_303_SEE_OTHER
from fastapi import Cookie, HTTPException


router = APIRouter()

templates = Jinja2Templates(directory="app/templates")

db = Prisma()



@router.get("/admin")
async def admin_dashboard(
    request: Request,
    category_id: Optional[int] = None,
    price_min: Optional[float] = None,
    price_max: Optional[float] = None,
    page: int = 1,
    limit: int = 5,
):
    await db.connect()

    skip = (page - 1) * limit

    # Construction des filtres dynamiques
    where = {}
    if category_id:
        where["categoryId"] = category_id
    if price_min is not None or price_max is not None:
        where["price"] = {}
        if price_min is not None:
            where["price"]["gte"] = price_min
        if price_max is not None:
            where["price"]["lte"] = price_max

    # Récupération des produits avec pagination et filtre
    products = await Product.prisma().find_many(
        where={},
        skip=skip,
        take=limit,
        include={"category": True},
    )

    total = await Product.prisma().count(where={})
    total_pages = max((total + limit - 1) // limit, 1)
    categories = await Category.prisma().find_many()

    await db.disconnect()

    return templates.TemplateResponse("admin.html", {
        "request": request,
        "products": products,
        "categories": categories,
        "selected_category": category_id,
        "price_min": price_min,
        "price_max": price_max,
        "current_page": page,
        "total_pages": total_pages
    })


@router.post("/admin/add-product")
async def add_product(
    name: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    stock: int = Form(...),
    image: UploadFile = File(...),
    categoryId: int = Form(...)
):
    # Sauvegarder l'image dans /static/images
    image_path = f"app/static/images/{image.filename}"
    with open(image_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    # Stocker le chemin relatif
    image_url = f"/static/images/{image.filename}"

    await db.connect()
    await db.product.create(data={
        "name": name,
        "description": description,
        "price": price,
        "stock": stock,
        "imageUrl": image_url,
        "categoryId": categoryId,
    })
    await db.disconnect()
    return RedirectResponse(url="/admin", status_code=HTTP_303_SEE_OTHER)


@router.get("/admin/update-product/{product_id}")
async def edit_product(request: Request, product_id: int):
    await db.connect()
    product = await Product.prisma().find_unique(where={"id": product_id})
    categories = await Category.prisma().find_many()
    await db.disconnect()
    
    return templates.TemplateResponse("mise_a_jour.html", {
        "request": request,
        "product": product,
        "categories": categories
    })

@router.post("/admin/update-product")
async def update_product(
    id: int = Form(...),
    name: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    stock: int = Form(...),
    imageUrl: str = Form(...),
    categoryId: int = Form(...)
):
    await db.connect()
    await Product.prisma().update(
        where={"id": id},
        data={
            "name": name,
            "description": description,
            "price": price,
            "stock": stock,
            "imageUrl": imageUrl,
            "category": {  
                "connect": {
                    "id": categoryId
                }
            }
        }
    )
    await db.disconnect()
    return RedirectResponse(url="/admin", status_code=HTTP_303_SEE_OTHER)


@router.get("/admin/delete-products")
async def get_delete_products(request: Request):
    await db.connect()
    products = await Product.prisma().find_many()
    await db.disconnect()
    return templates.TemplateResponse("delete_products.html", {
        "request": request,
        "products": products
    })

@router.post("/admin/delete-products")
async def post_delete_products(product_ids: List[int] = Form(...)):
    await db.connect()
    # Suppression en boucle ou avec une requête en batch
    for pid in product_ids:
        await db.product.delete(where={"id": pid})
    await db.disconnect()
    return RedirectResponse(url="/admin", status_code=HTTP_303_SEE_OTHER)
