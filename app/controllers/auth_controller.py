"""
Controller de autenticação.

Gerencia as rotas de login, cadastro e logout de usuários.
Prefixo: /auth
"""

from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db, Usuario
from app.auth import hash_senha, verificar_senha, criar_token

router = APIRouter(prefix="/auth", tags=["Autenticação"])
templates = Jinja2Templates(directory="app/templates")


# ---------------------------------------------------------------------------
# Tela inicial (pública)
# ---------------------------------------------------------------------------

@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def tela_inicial(request: Request):
    """Exibe a página inicial pública do sistema."""
    return templates.TemplateResponse(request, "index.html", {"request": request})


# ---------------------------------------------------------------------------
# Cadastro
# ---------------------------------------------------------------------------

@router.get("/cadastro", response_class=HTMLResponse)
def tela_cadastro(request: Request):
    """Exibe o formulário de criação de conta."""
    return templates.TemplateResponse(request, "auth/cadastro.html", {"request": request})


@router.post("/cadastro")
def realizar_cadastro(
    request: Request,
    nome: str = Form(...),
    email: str = Form(...),
    senha: str = Form(...),
    db: Session = Depends(get_db),
):
    """
    Processa o cadastro de um novo usuário.
    Verifica duplicidade de e-mail antes de persistir o registro.
    """
    usuario_existente = db.query(Usuario).filter_by(email=email).first()
    if usuario_existente:
        return templates.TemplateResponse(
            request,
            "auth/cadastro.html",
            {"request": request, "erro": "Este e-mail já está cadastrado no sistema."},
            status_code=400,
        )

    novo_usuario = Usuario(
        nome=nome,
        email=email,
        senha_hash=hash_senha(senha),
        perfil="operador",
    )
    db.add(novo_usuario)
    db.commit()
    return RedirectResponse(url="/auth/login", status_code=status.HTTP_302_FOUND)


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------

@router.get("/login", response_class=HTMLResponse)
def tela_login(request: Request):
    """Exibe o formulário de autenticação."""
    return templates.TemplateResponse(request, "auth/login.html", {"request": request})


@router.post("/login")
def realizar_login(
    request: Request,
    email: str = Form(...),
    senha: str = Form(...),
    db: Session = Depends(get_db),
):
    """
    Autentica o usuário, valida credenciais e emite o token JWT via cookie.
    """
    usuario = db.query(Usuario).filter_by(email=email).first()
    credenciais_validas = usuario is not None and verificar_senha(senha, usuario.senha_hash)

    if not credenciais_validas:
        return templates.TemplateResponse(
            request,
            "auth/login.html",
            {"request": request, "erro": "E-mail ou senha incorretos."},
            status_code=401,
        )

    if not usuario.ativo:
        return templates.TemplateResponse(
            request,
            "auth/login.html",
            {"request": request, "erro": "Conta desativada. Entre em contato com o administrador."},
            status_code=403,
        )

    token_data = {
        "sub": usuario.email,
        "nome": usuario.nome,
        "perfil": usuario.perfil,
        "id": usuario.id,
    }
    token = criar_token(token_data)

    response = RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=28800,  # 8 horas em segundos
        samesite="lax",
    )
    return response


# ---------------------------------------------------------------------------
# Logout
# ---------------------------------------------------------------------------

@router.get("/logout")
def realizar_logout():
    """Encerra a sessão do usuário removendo o cookie de autenticação."""
    response = RedirectResponse(url="/auth/login", status_code=status.HTTP_302_FOUND)
    response.delete_cookie("access_token")
    return response
