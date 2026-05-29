"""
Controller de gerenciamento de categorias.

Operações de listagem (todos os usuários autenticados) e
criação/exclusão (restrito a administradores).
Prefixo: /categorias
"""

from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db, Categoria, Usuario
from app.auth import exigir_usuario_logado, exigir_admin

router = APIRouter(prefix="/categorias", tags=["Categorias"])
templates = Jinja2Templates(directory="app/templates")


# ---------------------------------------------------------------------------
# Listagem
# ---------------------------------------------------------------------------

@router.get("/", response_class=HTMLResponse)
def listar_categorias(
    request: Request,
    usuario: Usuario = Depends(exigir_usuario_logado),
    db: Session = Depends(get_db),
):
    """Lista todas as categorias cadastradas."""
    categorias = db.query(Categoria).order_by(Categoria.nome).all()
    return templates.TemplateResponse(
        request,
        "categorias/lista.html",
        {"request": request, "usuario": usuario, "categorias": categorias},
    )


# ---------------------------------------------------------------------------
# Criação
# ---------------------------------------------------------------------------

@router.post("/novo")
def criar_categoria(
    nome: str = Form(...),
    descricao: str = Form(None),
    admin: Usuario = Depends(exigir_admin),
    db: Session = Depends(get_db),
):
    """Cadastra uma nova categoria. Restrito a administradores."""
    nova = Categoria(nome=nome, descricao=descricao)
    db.add(nova)
    db.commit()
    return RedirectResponse(url="/categorias/", status_code=status.HTTP_303_SEE_OTHER)


# ---------------------------------------------------------------------------
# Exclusão
# ---------------------------------------------------------------------------

@router.post("/{categoria_id}/excluir")
def excluir_categoria(
    categoria_id: int,
    admin: Usuario = Depends(exigir_admin),
    db: Session = Depends(get_db),
):
    """
    Remove uma categoria do sistema.
    Restrito a administradores.
    """
    categoria = db.query(Categoria).filter_by(id=categoria_id).first()
    if categoria:
        db.delete(categoria)
        db.commit()
    return RedirectResponse(url="/categorias/", status_code=status.HTTP_303_SEE_OTHER)
