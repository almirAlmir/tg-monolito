
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from app import models, schemas

router = APIRouter(prefix="/produtos", tags=["produtos"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schemas.ProdutoRead)
def create_produto(produto: schemas.ProdutoCreate, db: Session = Depends(get_db)):
    db_produto = models.Produto(**produto.dict())
    db.add(db_produto)
    db.commit()
    db.refresh(db_produto)
    # Cria registro de estoque automaticamente
    db_estoque = models.Estoque(produto_id=db_produto.id, quantidade=0)
    db.add(db_estoque)
    db.commit()
    return db_produto

@router.get("/", response_model=list[schemas.ProdutoRead])
def list_produtos(db: Session = Depends(get_db)):
    return db.query(models.Produto).all()

@router.get("/{produto_id}", response_model=schemas.ProdutoRead)
def get_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = db.query(models.Produto).filter(models.Produto.id == produto_id).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return produto
