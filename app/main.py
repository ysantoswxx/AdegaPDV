"""
Ponto de entrada da aplicação Adega PDV.

Configura a instância FastAPI, registra os routers dos controllers,
monta os arquivos estáticos e define a rota raiz de redirecionamento.
"""

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.controllers import (
    auth_controller,
    dashboard_controller,
    usuarios_controller,
    categorias_controller,
    produtos_controller,
)

# ---------------------------------------------------------------------------
# Inicialização do Banco de Dados (Criação de tabelas se não existirem)
# ---------------------------------------------------------------------------
from app.database import engine, Base
Base.metadata.create_all(bind=engine)

# ---------------------------------------------------------------------------
# Inicialização da aplicação
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Adega PDV",
    description="Sistema de ponto de venda e gerenciamento de estoque para adegas.",
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# Arquivos estáticos
# ---------------------------------------------------------------------------

app.mount("/static", StaticFiles(directory="app/static"), name="static")

# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------

templates = Jinja2Templates(directory="app/templates")

# ---------------------------------------------------------------------------
# Registro dos routers
# ---------------------------------------------------------------------------

app.include_router(auth_controller.router)
app.include_router(dashboard_controller.router)
app.include_router(usuarios_controller.router)
app.include_router(categorias_controller.router)
app.include_router(produtos_controller.router)


# ---------------------------------------------------------------------------
# Rota raiz
# ---------------------------------------------------------------------------

@app.get("/", include_in_schema=False)
def raiz():
    """Redireciona a raiz para a tela de login."""
    return RedirectResponse(url="/auth/login")
