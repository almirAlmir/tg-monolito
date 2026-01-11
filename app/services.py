from sqlalchemy.orm import Session
from fastapi import HTTPException
from app import models, schemas
from app.clientes import msg_cliente_nao_encontrado

class PedidoService:
    def criar_pedido(self, pedido: schemas.PedidoCreate, db: Session):
        #Buscar produto e preço do produto
        produto = db.query(models.Produto).filter(models.Produto.id == pedido.produto_id).first()
        if not produto:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        
        preco_produto = produto.preco

        #Verificar se há estoque
        estoque = db.query(models.Estoque).filter(models.Estoque.produto_id == pedido.produto_id).first()
        if not estoque or estoque.quantidade < pedido.quantidade: # type: ignore
            raise HTTPException(status_code=400, detail="Estoque insuficiente para o produto")
        
        #Calcular valor do pedido
        valor_total = preco_produto * pedido.quantidade

        #Lógica de fidelidade - Onde aplicarse-á a intervenção posterior
        cliente = db.query(models.Cliente).filter(models.Cliente.id == pedido.cliente_id).first()
        if not cliente:
            raise HTTPException(status_code=404, detail=msg_cliente_nao_encontrado)
        
        if valor_total > 100: # type: ignore
            cliente.nivel_fidelidade += 10 # type: ignore
            db.commit()
            db.refresh(cliente)

        #Atualiza o estoque de acordo com a quantidade vendida
        estoque.quantidade -= pedido.quantidade # type: ignore
        db.commit()
        db.refresh(estoque)

        #Persiste o pedido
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