from pydantic import BaseModel, Field
from typing import Optional

# Cliente
class ClienteBase(BaseModel):
    nome: str
    email: str
    nivel_fidelidade: int = 0

class ClienteCreate(ClienteBase):
    pass

class ClienteRead(ClienteBase):
    id: int
    class Config:
        orm_mode = True

# Produto
class ProdutoBase(BaseModel):
    nome: str
    descricao: Optional[str] = None
    preco: float

class ProdutoCreate(ProdutoBase):
    pass

class ProdutoRead(ProdutoBase):
    id: int
    class Config:
        orm_mode = True

# Estoque
class EstoqueBase(BaseModel):
    produto_id: int
    quantidade: int = 0

class EstoqueCreate(EstoqueBase):
    pass

class EstoqueRead(EstoqueBase):
    class Config:
        orm_mode = True

# Pedido
class PedidoBase(BaseModel):
    cliente_id: int
    produto_id: int
    quantidade: int

class PedidoCreate(BaseModel):
    cliente_id: int
    produto_id: int
    quantidade: int

class PedidoRead(PedidoBase):
    id: int
    valor_total: float
    status: str
    class Config:
        orm_mode = True
