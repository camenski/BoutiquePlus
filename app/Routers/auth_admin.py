from fastapi import Depends
from fastapi import APIRouter
from app.Routers.fonction_admin import get_current_admin_user
from prisma.models import Order

router = APIRouter(prefix="/auth_admin", tags=["auth_admin"])

@router.get("/admin/commandes")
async def commandes_admin(admin=Depends(get_current_admin_user)):
    commandes = await Order.prisma().find_many(order={"createdAt": "desc"})
    return commandes
