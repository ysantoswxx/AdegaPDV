"""
Controller de gerenciamento de usuários.

Operações restritas a administradores: listagem, cadastro e
ativação/desativação de contas.
Prefixo: /usuarios
"""

from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db, Usuario
from app.auth import hash_senha, exigir_admin

router = APIRouter(prefix="/usuarios", tags=["Usuários"])
templates = Jinja2Templates(directory="app/templates")


# ---------------------------------------------------------------------------
# Listagem
# ---------------------------------------------------------------------------

@router.get("/", response_class=HTMLResponse)
def listar_usuarios(
    request: Request,
    admin: Usuario = Depends(exigir_admin),
    db: Session = Depends(get_db),
):
    """Lista todos os usuários cadastrados no sistema."""
    usuarios = db.query(Usuario).order_by(Usuario.criado_em.desc()).all()
    return templates.TemplateResponse(
        request,
        "usuarios/lista.html",
        {"request": request, "usuario": admin, "usuarios": usuarios},
    )


# ---------------------------------------------------------------------------
# Cadastro de novo usuário (pelo administrador)
# ---------------------------------------------------------------------------

@router.get("/novo", response_class=HTMLResponse)
def tela_novo_usuario(
    request: Request,
    admin: Usuario = Depends(exigir_admin),
):
    """Exibe o formulário de cadastro de novo usuário."""
    return templates.TemplateResponse(
        request,
        "usuarios/cadastro.html",
        {"request": request, "usuario": admin},
    )


@router.post("/novo")
def cadastrar_usuario(
    request: Request,
    nome: str = Form(...),
    email: str = Form(...),
    senha: str = Form(...),
    perfil: str = Form(...),
    admin: Usuario = Depends(exigir_admin),
    db: Session = Depends(get_db),
):
    """
    Cadastra um novo usuário no sistema.
    Apenas administradores podem executar esta operação.
    """
    if db.query(Usuario).filter_by(email=email).first():
        return templates.TemplateResponse(
            request,
            "usuarios/cadastro.html",
            {
                "request": request,
                "usuario": admin,
                "erro": "Este e-mail já está cadastrado no sistema.",
            },
            status_code=400,
        )

    novo = Usuario(
        nome=nome,
        email=email,
        senha_hash=hash_senha(senha),
        perfil=perfil,
    )
    db.add(novo)
    db.commit()
    return RedirectResponse(url="/usuarios/", status_code=status.HTTP_303_SEE_OTHER)


# ---------------------------------------------------------------------------
# Ativação / Desativação
# ---------------------------------------------------------------------------

@router.post("/{usuario_id}/toggle-ativo")
def alternar_status_usuario(
    usuario_id: int,
    admin: Usuario = Depends(exigir_admin),
    db: Session = Depends(get_db),
):
    """
    Alterna o status de ativo/inativo de um usuário.
    O administrador não pode desativar a própria conta.
    """
    alvo = db.query(Usuario).filter_by(id=usuario_id).first()
    if alvo and alvo.id != admin.id:
        alvo.ativo = not alvo.ativo
        db.commit()
    return RedirectResponse(url="/usuarios/", status_code=status.HTTP_303_SEE_OTHER)
