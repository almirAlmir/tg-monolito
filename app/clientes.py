from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from app import models, schemas

msg_cliente_nao_encontrado = "Cliente não encontrado"

router = APIRouter(prefix="/clientes", tags=["clientes"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schemas.ClienteRead)
def create_cliente(cliente: schemas.ClienteCreate, db: Session = Depends(get_db)):
    db_cliente = models.Cliente(**cliente.dict())
    db.add(db_cliente)
    db.commit()
    db.refresh(db_cliente)
    return db_cliente

@router.get("/", response_model=list[schemas.ClienteRead])
def list_clientes(db: Session = Depends(get_db)):
    return db.query(models.Cliente).all()

@router.get("/{cliente_id}", response_model=schemas.ClienteRead)
def get_cliente(cliente_id: int, db: Session = Depends(get_db)):
    cliente = db.query(models.Cliente).filter(models.Cliente.id == cliente_id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail=msg_cliente_nao_encontrado)
    return cliente

@router.put("/{cliente_id}", response_model=schemas.ClienteRead)
def update_cliente(cliente_id: int, cliente: schemas.ClienteCreate, db: Session = Depends(get_db)):
    db_cliente = db.query(models.Cliente).filter(models.Cliente.id == cliente_id).first()
    if not db_cliente:
        raise HTTPException(status_code=404, detail=msg_cliente_nao_encontrado)
    for key, value in cliente.dict().items():
        setattr(db_cliente, key, value)
    db.commit()
    db.refresh(db_cliente)
    return db_cliente

@router.delete("/{cliente_id}")
def delete_cliente(cliente_id: int, db: Session = Depends(get_db)):
    db_cliente = db.query(models.Cliente).filter(models.Cliente.id == cliente_id).first()
    if not db_cliente:
        raise HTTPException(status_code=404, detail=msg_cliente_nao_encontrado)
    db.delete(db_cliente)
    db.commit()
    return {"ok": True}

@router.get("/{cliente_id}/nivel_fidelidade")
def get_nivel_fidelidade(cliente_id: int, db: Session = Depends(get_db)):
    cliente = db.query(models.Cliente).filter(models.Cliente.id == cliente_id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail=msg_cliente_nao_encontrado)
    return {"nivel_fidelidade": cliente.nivel_fidelidade}
