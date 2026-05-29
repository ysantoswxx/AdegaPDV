from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import sessionmaker, relationship, DeclarativeBase
from sqlalchemy.sql import func
from dotenv import load_dotenv
import os

# Carrega as variáveis de ambiente
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./adega_pdv.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


# ---------------------------------------------------------------------------
# Modelos
# ---------------------------------------------------------------------------

class Usuario(Base):
    """Representa um usuário do sistema com suporte a perfis e controle de acesso."""

    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    senha_hash = Column(String(255), nullable=False)
    # Perfil de acesso: "admin" ou "operador"
    perfil = Column(String(20), nullable=False, default="operador")
    # Permite desativar um usuário sem excluí-lo do banco de dados
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, server_default=func.now())


class Categoria(Base):
    """Representa uma categoria de produtos da adega."""

    __tablename__ = "categorias"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(100), unique=True, nullable=False)
    descricao = Column(String(255))
    produtos = relationship("Produto", back_populates="categoria")


class Produto(Base):
    """Representa um produto disponível no estoque da adega."""

    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(150), nullable=False)
    descricao = Column(String(500))
    preco = Column(Float, nullable=False)
    estoque = Column(Integer, default=0)
    # Caminho relativo da imagem dentro de static/uploads/
    imagem = Column(String(255))
    categoria_id = Column(Integer, ForeignKey("categorias.id"))
    categoria = relationship("Categoria", back_populates="produtos")


# ---------------------------------------------------------------------------
# Utilitário de sessão
# ---------------------------------------------------------------------------

def get_db():
    """Fornece uma sessão de banco de dados para injeção de dependência."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
