from fastapi import FastAPI
from database import Base, engine
from app import models
from app.clientes import router as clientes_router
from app.produtos import router as produtos_router
from app.estoque import router as estoque_router
from app.pedidos import router as pedidos_router

app = FastAPI()

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

app.include_router(clientes_router)
app.include_router(produtos_router)
app.include_router(estoque_router)
app.include_router(pedidos_router)

@app.get("/")
def read_root():
    return {"message": "FastAPI monolítico rodando!"}
