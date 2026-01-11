from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from app import models, schemas
from app.estoque import pode_realizar_venda, atualizar_quantidade
from app.services import PedidoService

router = APIRouter(prefix="/pedidos", tags=["pedidos"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schemas.PedidoRead)
def criar_pedido(pedido: schemas.PedidoCreate, db: Session = Depends(get_db)):
    service = PedidoService()
    return service.criar_pedido(pedido, db)