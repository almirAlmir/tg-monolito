from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from app import models

msg_produto_nao_encontrado_estoque = "Produto não encontrado no estoque"

router = APIRouter(prefix="/estoque", tags=["estoque"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/{produto_id}")
def consultar_quantidade(produto_id: int, db: Session = Depends(get_db)):
    estoque = db.query(models.Estoque).filter(models.Estoque.produto_id == produto_id).first()
    if not estoque:
        raise HTTPException(status_code=404, detail=msg_produto_nao_encontrado_estoque)
    return {"produto_id": produto_id, "quantidade": estoque.quantidade}

@router.post("/{produto_id}/atualizar")
def atualizar_quantidade(produto_id: int, quantidade: int, db: Session = Depends(get_db)):
    estoque = db.query(models.Estoque).filter(models.Estoque.produto_id == produto_id).first()
    if not estoque:
        raise HTTPException(status_code=404, detail=msg_produto_nao_encontrado_estoque)
    nova_quantidade = estoque.quantidade + quantidade
    if nova_quantidade < 0:
        raise HTTPException(status_code=400, detail="Estoque insuficiente")
    estoque.quantidade = nova_quantidade
    db.commit()
    db.refresh(estoque)
    return {"produto_id": produto_id, "quantidade": estoque.quantidade}

# Função utilitária para ser usada em pedidos

def pode_realizar_venda(produto_id: int, quantidade: int, db: Session):
    estoque = db.query(models.Estoque).filter(models.Estoque.produto_id == produto_id).first()
    if not estoque or estoque.quantidade < quantidade:
        return False
    return True
