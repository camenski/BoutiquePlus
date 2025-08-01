from fastapi import APIRouter, HTTPException
from prisma import Prisma
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/commandes", tags=["commandes"])
db = Prisma()


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int

class OrderCreate(BaseModel):
    user_id: int
    shipping_address_id: int

class OrderOut(BaseModel):
    id: int
    userId: int
    total: float
    status: str


@router.post("/", response_model=OrderOut)
async def create_order(order: OrderCreate):
    user = await db.user.find_unique(where={"id": order.user_id})
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")

    address = await db.shippingaddress.find_unique(where={"id": order.shipping_address_id})
    if not address:
        raise HTTPException(status_code=404, detail="Adresse de livraison introuvable")

    cart = await db.cart.find_unique(
        where={"userId": order.user_id},
        include={"cartItems": {"include": {"product": True}}}
    )
    if not cart or not cart.cartItems:
        raise HTTPException(status_code=400, detail="Panier vide")

    total = 0.0
    items_data = []

    for item in cart.cartItems:
        if item.quantity <= 0:
            raise HTTPException(status_code=400, detail="Quantité invalide pour un produit")

        product = item.product
        if not product:
            raise HTTPException(status_code=400, detail="Produit introuvable dans le panier")

        if product.stock < item.quantity:
            raise HTTPException(status_code=400, detail=f"Stock insuffisant pour {product.name}")

        total += product.price * item.quantity

        items_data.append({
            "product": {"connect": {"id": product.id}},
            "quantity": item.quantity,
            "price": product.price
        })

        await db.product.update(
            where={"id": product.id},
            data={"stock": product.stock - item.quantity}
        )

    new_order = await db.order.create(
        data={
            "user": {"connect": {"id": order.user_id}},
            "shippingAddress": {"connect": {"id": order.shipping_address_id}},
            "total": total,
            "items": {"create": items_data}
        },
        include={"items": True}
    )

    await db.cartitem.delete_many(where={"cartId": cart.id})

    return OrderOut(
        id=new_order.id,
        userId=new_order.userId,
        total=new_order.total,
        status=new_order.status.name
    )

@router.get("/user/{user_id}", response_model=List[OrderOut])
async def get_user_orders(user_id: int):
    orders = await db.order.find_many(
        where={"userId": user_id},
        order={"createdAt": "desc"}
    )

    return [
        OrderOut(
            id=order.id,
            userId=order.userId,
            total=order.total,
            status=order.status.name
        )
        for order in orders
    ]
