
from database import Base
from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship

# Modelo Cliente
class Cliente(Base):
    __tablename__ = "clientes"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    nivel_fidelidade = Column(Integer, default=0)
    pedidos = relationship("Pedido", back_populates="cliente")

# Modelo Produto
class Produto(Base):
    __tablename__ = "produtos"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    descricao = Column(String)
    preco = Column(Float, nullable=False)
    estoque = relationship("Estoque", back_populates="produto", uselist=False)

# Modelo Estoque
class Estoque(Base):
    __tablename__ = "estoques"
    produto_id = Column(Integer, ForeignKey("produtos.id"), primary_key=True)
    quantidade = Column(Integer, default=0)
    produto = relationship("Produto", back_populates="estoque")

# Modelo Pedido
class Pedido(Base):
    __tablename__ = "pedidos"
    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    produto_id = Column(Integer, ForeignKey("produtos.id"), nullable=False)
    quantidade = Column(Integer, nullable=False)
    valor_total = Column(Float, nullable=False)
    status = Column(String, nullable=False)
    cliente = relationship("Cliente", back_populates="pedidos")
