from prisma.models import User
from fastapi import HTTPException
from fastapi import status
from app.Routers.security import hash_password

class ServiceAuth():
    @staticmethod
    async def inscription(name, first_name, email, password, conf_password):
        existe_user = User.prisma().find_unique(where={"email":email})
        if existe_user:
            raise HTTPException(status_code=409 , detail="l'utilisateur existe déjà")
        
        if password != conf_password:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="mot de passe différent")
        
        hashed_password = hash_password(password)
        
        user = User.prisma().create(data={
            "name":name,
            "first_name":first_name,
            "email":email,
            "password": hashed_password
        })
        return True