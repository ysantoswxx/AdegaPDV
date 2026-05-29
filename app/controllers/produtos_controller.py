"""
Controller de gerenciamento de produtos.

Operações de listagem (todos os usuários autenticados) e
criação/exclusão com upload de imagem (restrito a administradores).
Prefixo: /produtos
"""

import os
import shutil

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db, Produto, Categoria, Usuario
from app.auth import exigir_usuario_logado, exigir_admin

router = APIRouter(prefix="/produtos", tags=["Produtos"])
templates = Jinja2Templates(directory="app/templates")

UPLOAD_DIR = os.path.join("app", "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Listagem
# ---------------------------------------------------------------------------

@router.get("/", response_class=HTMLResponse)
def listar_produtos(
    request: Request,
    usuario: Usuario = Depends(exigir_usuario_logado),
    db: Session = Depends(get_db),
):
    """Lista todos os produtos com suas respectivas categorias."""
    produtos = db.query(Produto).order_by(Produto.nome).all()
    categorias = db.query(Categoria).order_by(Categoria.nome).all()
    return templates.TemplateResponse(
        request,
        "produtos/lista.html",
        {
            "request": request,
            "usuario": usuario,
            "produtos": produtos,
            "categorias": categorias,
        },
    )


# ---------------------------------------------------------------------------
# Criação
# ---------------------------------------------------------------------------

@router.post("/novo")
async def criar_produto(
    nome: str = Form(...),
    descricao: str = Form(None),
    preco: float = Form(...),
    estoque: int = Form(...),
    categoria_id: int = Form(...),
    imagem: UploadFile = File(None),
    admin: Usuario = Depends(exigir_admin),
    db: Session = Depends(get_db),
):
    """
    Cadastra um novo produto.
    Suporta upload de imagem; restrito a administradores.
    """
    nome_arquivo = None
    if imagem and imagem.filename:
        nome_arquivo = f"{int(os.path.getmtime(UPLOAD_DIR) * 1000)}_{imagem.filename}"
        destino = os.path.join(UPLOAD_DIR, nome_arquivo)
        with open(destino, "wb") as buffer:
            shutil.copyfileobj(imagem.file, buffer)

    novo = Produto(
        nome=nome,
        descricao=descricao,
        preco=preco,
        estoque=estoque,
        categoria_id=categoria_id,
        imagem=nome_arquivo,
    )
    db.add(novo)
    db.commit()
    return RedirectResponse(url="/produtos/", status_code=status.HTTP_303_SEE_OTHER)


# ---------------------------------------------------------------------------
# Exclusão
# ---------------------------------------------------------------------------

@router.post("/{produto_id}/excluir")
def excluir_produto(
    produto_id: int,
    admin: Usuario = Depends(exigir_admin),
    db: Session = Depends(get_db),
):
    """
    Remove um produto do sistema.
    Exclui também o arquivo de imagem associado, se existir.
    Restrito a administradores.
    """
    produto = db.query(Produto).filter_by(id=produto_id).first()
    if produto:
        if produto.imagem:
            caminho_imagem = os.path.join(UPLOAD_DIR, produto.imagem)
            if os.path.exists(caminho_imagem):
                os.remove(caminho_imagem)
        db.delete(produto)
        db.commit()
    return RedirectResponse(url="/produtos/", status_code=status.HTTP_303_SEE_OTHER)
