from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import SessionLocal
from app import models, schemas
from app.estoque import pode_realizar_venda, atualizar_quantidade

router = APIRouter(prefix="/pedidos", tags=["pedidos"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schemas.PedidoRead)
def criar_pedido(pedido: schemas.PedidoCreate, db: Session = Depends(get_db)):
    # Buscar produto e preço
    produto = db.query(models.Produto).filter(models.Produto.id == pedido.produto_id).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    preco_produto = produto.preco

    # Verificar estoque suficiente
    estoque = db.query(models.Estoque).filter(models.Estoque.produto_id == pedido.produto_id).first()
    if not estoque or estoque.quantidade < pedido.quantidade:
        raise HTTPException(status_code=400, detail="Estoque insuficiente para o produto")

    # Calcular valor total
    valor_total = preco_produto * pedido.quantidade

    # Fidelidade: se valor_total > 100, incrementa 10 pontos
    cliente = db.query(models.Cliente).filter(models.Cliente.id == pedido.cliente_id).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    if valor_total > 100:
        cliente.nivel_fidelidade += 10
        db.commit()
        db.refresh(cliente)

    # Atualiza estoque (subtrai quantidade do produto)
    estoque.quantidade -= pedido.quantidade
    db.commit()
    db.refresh(estoque)

    # Cria o pedido
    db_pedido = models.Pedido(
        cliente_id=pedido.cliente_id,
        produto_id=pedido.produto_id,
        quantidade=pedido.quantidade,
        valor_total=valor_total,
        status="Pendente"
    )
    db.add(db_pedido)
    db.commit()
    db.refresh(db_pedido)
    return db_pedido
