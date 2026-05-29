"""
Módulo de autenticação e autorização.

Responsável por:
- Hash e verificação de senhas com bcrypt
- Geração e decodificação de tokens JWT
- Dependências FastAPI para proteção de rotas
"""

from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database import get_db, Usuario

# ---------------------------------------------------------------------------
# Configurações de segurança
# ---------------------------------------------------------------------------

SECRET_KEY = "adega_pdv_chave_secreta_alterar_em_producao"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8 horas

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ---------------------------------------------------------------------------
# Funções de senha
# ---------------------------------------------------------------------------

def hash_senha(senha: str) -> str:
    """Gera o hash bcrypt de uma senha em texto simples."""
    return pwd_context.hash(senha)


def verificar_senha(senha: str, senha_hash: str) -> bool:
    """Verifica se a senha em texto simples corresponde ao hash armazenado."""
    return pwd_context.verify(senha, senha_hash)


# ---------------------------------------------------------------------------
# Funções de token JWT
# ---------------------------------------------------------------------------

def criar_token(dados: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Gera um token JWT assinado com os dados fornecidos."""
    payload = dados.copy()
    expiracao = datetime.utcnow() + (
        expires_delta if expires_delta else timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload.update({"exp": expiracao})
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def _decodificar_token(token: str) -> Optional[dict]:
    """Decodifica e valida um token JWT. Retorna None em caso de falha."""
    try:
        if token.startswith("Bearer "):
            token = token[7:]
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None


# ---------------------------------------------------------------------------
# Dependências FastAPI
# ---------------------------------------------------------------------------

def get_usuario_logado(
    request: Request,
    db: Session = Depends(get_db),
) -> Optional[Usuario]:
    """
    Dependência que retorna o usuário autenticado a partir do cookie JWT.
    Retorna None se o token estiver ausente ou inválido.
    """
    token = request.cookies.get("access_token")
    if not token:
        return None

    payload = _decodificar_token(token)
    if not payload:
        return None

    email: str = payload.get("sub")
    if not email:
        return None

    return db.query(Usuario).filter(Usuario.email == email).first()


def exigir_usuario_logado(
    usuario: Optional[Usuario] = Depends(get_usuario_logado),
) -> Usuario:
    """
    Dependência que exige autenticação.
    Lança HTTP 401 caso o usuário não esteja autenticado.
    """
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Autenticação necessária. Faça login para continuar.",
        )
    if not usuario.ativo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Conta desativada. Entre em contato com o administrador.",
        )
    return usuario


def exigir_admin(
    usuario: Usuario = Depends(exigir_usuario_logado),
) -> Usuario:
    """
    Dependência que exige perfil de administrador.
    Lança HTTP 403 caso o usuário não possua o perfil adequado.
    """
    if usuario.perfil != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso negado. Esta ação é restrita a administradores.",
        )
    return usuario
