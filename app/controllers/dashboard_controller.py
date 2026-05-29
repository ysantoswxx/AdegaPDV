"""
Controller do painel de controle (dashboard).

Exibe um resumo geral do sistema para usuários autenticados.
Prefixo: /dashboard
"""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db, Usuario, Produto, Categoria
from app.auth import exigir_usuario_logado

router = APIRouter(tags=["Dashboard"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/dashboard", response_class=HTMLResponse)
def painel_principal(
    request: Request,
    usuario: Usuario = Depends(exigir_usuario_logado),
    db: Session = Depends(get_db),
):
    """
    Exibe o painel de controle com estatísticas gerais do sistema:
    total de produtos, categorias e itens com estoque baixo.
    """
    total_produtos = db.query(Produto).count()
    total_categorias = db.query(Categoria).count()
    estoque_baixo = db.query(Produto).filter(Produto.estoque < 5).count()

    return templates.TemplateResponse(
        request,
        "dashboard/index.html",
        {
            "request": request,
            "usuario": usuario,
            "total_produtos": total_produtos,
            "total_categorias": total_categorias,
            "estoque_baixo": estoque_baixo,
        },
    )
