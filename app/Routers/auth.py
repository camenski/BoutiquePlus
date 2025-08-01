from fastapi import APIRouter, Depends, HTTPException, Form, Request, status
from starlette.status import HTTP_303_SEE_OTHER
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from typing import Optional
from datetime import timedelta
import bcrypt
from fastapi import Cookie
from pydantic import BaseModel
from prisma.models import User

from app.Routers.jwt_handler import create_access_token, verify_token

router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory="app/templates")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


class UserOut(BaseModel):
    id: int
    email: str
    name: str
    first_name: str
    isAdmin: bool


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    isAdmin: bool


def hash_password(password: str):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed_password: str):
    return bcrypt.checkpw(password.encode(), hashed_password.encode())


async def authenticate_user(email: str, password: str):
    user = await User.prisma().find_unique(where={"email": email})
    if not user or not verify_password(password, user.password):
        return False
    return user


@router.get("/register")
async def get_register(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@router.post("/register")
async def register(
    email: str = Form(...),
    name: str = Form(...),
    first_name: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...)
):
    if password != confirm_password:
        raise HTTPException(status_code=400, detail="Les mots de passe ne correspondent pas")

    existing_user = await User.prisma().find_first(where={"email": email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email déjà utilisé")
    
    hashed_password = hash_password(password)
    user = await User.prisma().create(data={
        "name": name,
        "first_name": first_name,
        "email": email,
        "password": hashed_password,
        "isAdmin": False,
    })

    return RedirectResponse(url="/auth/login", status_code=HTTP_303_SEE_OTHER)

@router.get("/login", response_class=HTMLResponse)
async def get_login(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login")
async def login_post(request: Request, form_data: OAuth2PasswordRequestForm = Depends()):
    user = await authenticate_user(form_data.username, form_data.password)
    if not user:
        return templates.TemplateResponse("login.html", {
            "request": request,
            "error": "Email ou mot de passe invalide"
        }, status_code=401)

    # ✅ Génère un token avec "id" et "isAdmin" (pas "sub")
    access_token = create_access_token(data={
        "id": user.id,
        "isAdmin": user.isAdmin
    }, expires_delta=timedelta(minutes=30))

    # ✅ Redirection vers la bonne page (admin ou index)
    redirect_url = "/admin" if user.isAdmin else "/Accueil"

    response = RedirectResponse(url=redirect_url, status_code=HTTP_303_SEE_OTHER)
    response.set_cookie(key="access_token", value=f"Bearer {access_token}", httponly=True)

    return response

    


@router.get("/me", response_model=UserOut)
async def read_users_me(token: str = Depends(oauth2_scheme)):
    try:
        payload = verify_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Token invalide ou expiré")

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(status_code=400, detail="User ID is missing or invalid")

    user = await User.prisma().find_unique(where={"id": int(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")

    return UserOut(
        id=user.id,
        email=user.email,
        name=user.name,
        first_name=user.first_name,
        isAdmin=user.isAdmin
    )
