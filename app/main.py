from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from prisma import Prisma
from app.Routers.auth import router
from app.Routers.produits import router_product
from app.Routers.panier import router_panier
from app.Routers.admin import router as router_admin


prisma = Prisma(auto_register=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await prisma.connect()
    yield
    if prisma.is_connected():
        await prisma.disconnect()

app = FastAPI(lifespan=lifespan)
app.include_router(router)
app.include_router(router_product)
app.include_router(router_panier)
app.include_router(router_admin)

templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
 


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("home.html", {"request": request})

@app.get("/Accueil", response_class=HTMLResponse)
def Accueil(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/apropos", response_class=HTMLResponse)
def apropos(request: Request):
    return templates.TemplateResponse("apropos.html", {"request": request})

@app.get("/contact", response_class=HTMLResponse)
def contact(request: Request):
    return templates.TemplateResponse("contact.html", {"request": request})
 