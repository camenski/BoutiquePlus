from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from prisma.models import Cart, CartItem

router_panier = APIRouter(prefix="/panier", tags=["panier"])


#Modèle d'action pour les opérations sur le panier
class CartAction(BaseModel):
    user_id: int
    product_id: int
    quantity: int


#Ajouter un produit au panier
@router_panier.post("/add")
async def add_to_cart(item: CartAction):
    user_cart = await Cart.prisma().find_unique(where={"userId": item.user_id}, include={"cartItems": True})

    if not user_cart:
        user_cart = await Cart.prisma().create(data={"userId": item.user_id})

    existing = await CartItem.prisma().find_first(
        where={"cartId": user_cart.id, "productId": item.product_id}
    )

    if existing:
        await CartItem.prisma().update(
            where={"id": existing.id},
            data={"quantity": existing.quantity + item.quantity}
        )
    else:
        await CartItem.prisma().create(data={
            "cartId": user_cart.id,
            "productId": item.product_id,
            "quantity": item.quantity
        })

    return {"message": "Produit ajouté au panier"}


#Voir le panier d’un utilisateur
@router_panier.get("/{user_id}")
async def view_cart(user_id: int):
    cart = await Cart.prisma().find_unique(
        where={"userId": user_id},
        include={"cartItems": {"include": {"product": True}}}
    )

    if not cart or not cart.cartItems:
        return {"items": []}

    return {
        "items": [
            {
                "product_id": item.product.id,
                "name": item.product.name,
                "price": item.product.price,
                "quantity": item.quantity
            }
            for item in cart.cartItems if item.product
        ]
    }


#Supprimer un produit du panier
@router_panier.delete("/remove")
async def remove_from_cart(item: CartAction):
    user_cart = await Cart.prisma().find_unique(where={"userId": item.user_id})
    if not user_cart:
        raise HTTPException(status_code=404, detail="Panier non trouvé")

    existing = await CartItem.prisma().find_first(
        where={"cartId": user_cart.id, "productId": item.product_id}
    )

    if not existing:
        raise HTTPException(status_code=404, detail="Produit non trouvé dans le panier")

    await CartItem.prisma().delete(where={"id": existing.id})
    return {"message": "Produit retiré du panier"}


#Mettre à jour la quantité d’un produit
@router_panier.put("/update")
async def update_quantity(item: CartAction):
    user_cart = await Cart.prisma().find_unique(where={"userId": item.user_id})
    if not user_cart:
        raise HTTPException(status_code=404, detail="Panier non trouvé")

    existing = await CartItem.prisma().find_first(
        where={"cartId": user_cart.id, "productId": item.product_id}
    )

    if not existing:
        raise HTTPException(status_code=404, detail="Produit non trouvé dans le panier")

    if item.quantity <= 0:
        await CartItem.prisma().delete(where={"id": existing.id})
        return {"message": "Produit supprimé car la quantité est à 0"}
    
    await CartItem.prisma().update(
        where={"id": existing.id},
        data={"quantity": item.quantity}
    )

    return {"message": "Quantité mise à jour"}


#Vider complètement le panier
@router_panier.delete("/clear/{user_id}")
async def clear_cart(user_id: int):
    user_cart = await Cart.prisma().find_unique(where={"userId": user_id}, include={"cartItems": True})
    if not user_cart:
        raise HTTPException(status_code=404, detail="Panier non trouvé")

    if user_cart.cartItems:
        for item in user_cart.cartItems:
            await CartItem.prisma().delete(where={"id": item.id})

    return {"message": "Panier vidé"}
