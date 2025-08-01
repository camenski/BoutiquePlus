from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from app.Routers.jwt_handler import verify_token
from prisma.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_admin_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = verify_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Token invalide ou expiré")

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(status_code=400, detail="User ID is missing in the token")
    user = await User.prisma().find_unique(where={"id": int(user_id)})

    if user is None or not user.isAdmin:
        raise HTTPException(status_code=403, detail="Accès réservé à l'administrateur")

    return user
