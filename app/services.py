from sqlalchemy.orm import Session
from fastapi import HTTPException
from app import models, schemas
from app.clientes import msg_cliente_nao_encontrado

#Logica de dominio de Clientes em uma classe propria
class ClienteService:
    def pontuar_fidelidade(self, cliente_id: int, valor_compra: float, db: Session):
        if valor_compra > 100:
            cliente = db.query(models.Cliente).filter(models.Cliente.id == cliente_id).first()
            if not cliente:
                raise HTTPException(status_code=404, detail=msg_cliente_nao_encontrado)
            
            cliente.nivel_fidelidade += 10 # type: ignore

class PedidoService:

    def __init__(self):
        self.cliente_service = ClienteService() #Injeção manual de dependencia do ClienteService
    
    
    def criar_pedido(self, pedido: schemas.PedidoCreate, db: Session):
        try:
            #Buscar produto e preço do produto
            produto = db.query(models.Produto).filter(models.Produto.id == pedido.produto_id).first()
            if not produto:
                raise HTTPException(status_code=404, detail="Produto não encontrado")

            #Verificar se há estoque
            estoque = db.query(models.Estoque).filter(models.Estoque.produto_id == pedido.produto_id).first()
            if not estoque or estoque.quantidade < pedido.quantidade: # type: ignore
                raise HTTPException(status_code=400, detail="Estoque insuficiente para o produto")
            
            #Calcular valor do pedido
            valor_total = produto.preco * pedido.quantidade

            #Atualiza o estoque de acordo com a quantidade vendida
            estoque.quantidade -= pedido.quantidade # type: ignore

            #Lógica de fidelidade - Desacoplada (O Pedido nao tem ideia da regra de negocio de pontuação)
            self.cliente_service.pontuar_fidelidade(pedido.cliente_id, valor_total, db) # type: ignore

            #Persiste o pedido
            db_pedido = models.Pedido(
                cliente_id=pedido.cliente_id,
                produto_id=pedido.produto_id,
                quantidade=pedido.quantidade,
                valor_total=valor_total,
                status="Pendente"
            )
            db.add(db_pedido)

            #Operacao ACID para commit no banco de dados
            db.commit()
            db.refresh(db_pedido)

            return db_pedido
        except Exception as e:
            db.rollback()
            raise e