# Adega PDV

Sistema de gerenciamento de estoque e ponto de venda para adegas, desenvolvido com **FastAPI**, **SQLAlchemy** e **Jinja2**, seguindo o padrão arquitetural **MVC** (Model-View-Controller).

---

## Sumário

- [Visão Geral](#visão-geral)
- [Tecnologias](#tecnologias)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Instalação e Configuração](#instalação-e-configuração)
- [Executando a Aplicação](#executando-a-aplicação)
- [Migrações de Banco de Dados](#migrações-de-banco-de-dados)
- [Populando o Banco (Seed)](#populando-o-banco-seed)
- [Controle de Acesso](#controle-de-acesso)
- [Credenciais de Desenvolvimento](#credenciais-de-desenvolvimento)

---

## Visão Geral

O **Adega PDV** oferece as seguintes funcionalidades:

> **Nota Importante:** O sistema cria as tabelas do banco de dados automaticamente na primeira execução (`python run.py`). No entanto, para ter acesso aos usuários de teste, você deve executar o script de seed conforme as instruções abaixo.

- Autenticação segura com JWT armazenado em cookie `httponly`
- Cadastro e gerenciamento de usuários com controle de perfil (`admin` / `operador`)
- Ativação e desativação de contas sem exclusão do banco de dados
- CRUD completo de categorias e produtos
- Upload de imagens para produtos
- Indicação visual de estoque baixo (menos de 5 unidades)
- Interface responsiva com sidebar de navegação

---

## Tecnologias

| Camada | Tecnologia |
|---|---|
| Framework web | FastAPI |
| ORM | SQLAlchemy |
| Migrações | Alembic |
| Templates | Jinja2 |
| Autenticação | JWT (`python-jose`) + bcrypt (`passlib`) |
| Banco de dados | SQLite (desenvolvimento) / PostgreSQL (produção) |
| Servidor | Uvicorn |

---

## Estrutura do Projeto

```
AdegaPDV/
├── app/
│   ├── __init__.py
│   ├── main.py                  # Ponto de entrada e registro de routers
│   ├── auth.py                  # Funções de autenticação e dependências FastAPI
│   ├── database.py              # Modelos SQLAlchemy e sessão de banco de dados
│   ├── seed.py                  # Script de dados iniciais para desenvolvimento
│   ├── controllers/
│   │   ├── __init__.py
│   │   ├── auth_controller.py       # Rotas: /auth/login, /auth/cadastro, /auth/logout
│   │   ├── dashboard_controller.py  # Rota: /dashboard
│   │   ├── usuarios_controller.py   # Rotas: /usuarios/
│   │   ├── categorias_controller.py # Rotas: /categorias/
│   │   └── produtos_controller.py   # Rotas: /produtos/
│   ├── templates/
│   │   ├── base.html                # Layout base com sidebar (herança Jinja2)
│   │   ├── index.html               # Página pública inicial
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   └── cadastro.html
│   │   ├── dashboard/
│   │   │   └── index.html
│   │   ├── usuarios/
│   │   │   ├── lista.html
│   │   │   └── cadastro.html
│   │   ├── categorias/
│   │   │   └── lista.html
│   │   └── produtos/
│   │       └── lista.html
│   └── static/
│       ├── css/
│       │   └── style.css            # Folha de estilos principal
│       └── uploads/                 # Imagens de produtos (gerado em tempo de execução)
├── migrations/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── .env                         # Variáveis de ambiente (não versionado)
├── .env.example                 # Modelo de variáveis de ambiente
├── .gitignore
├── alembic.ini
├── requirements.txt
├── run.py                       # Script de inicialização do servidor
└── README.md
```

---

## Instalação e Configuração

**1. Clone o repositório e acesse o diretório:**

```bash
git clone <url-do-repositorio>
cd AdegaPDV
```

**2. Crie e ative um ambiente virtual:**

```bash
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows
```

**3. Instale as dependências:**

```bash
pip install -r requirements.txt
```

**4. Configure as variáveis de ambiente:**

```bash
cp .env.example .env
# Edite o arquivo .env conforme necessário
```

---

## Executando a Aplicação

```bash
python run.py
```

A aplicação estará disponível em `http://localhost:8000`.

---

## Migrações de Banco de Dados

**Inicializar o Alembic** (apenas na primeira vez, se o diretório `migrations/` ainda não existir):

```bash
python -m alembic init migrations
```

**Gerar uma nova migração** após alterações nos modelos:

```bash
python -m alembic revision --autogenerate -m "Descrição da alteração"
```

**Aplicar as migrações ao banco:**

```bash
python -m alembic upgrade head
```

---

## Populando o Banco (Seed)

Para popular o banco com dados iniciais de desenvolvimento:

```bash
python -m app.seed
```

> **Atenção:** este comando recria todas as tabelas, apagando os dados existentes. Utilize apenas em ambiente de desenvolvimento.

---

## Controle de Acesso

| Perfil | Permissões |
|---|---|
| `admin` | Acesso total: gerenciar usuários, categorias e produtos |
| `operador` | Acesso de leitura: visualizar produtos e categorias |

A autenticação é realizada via token **JWT** assinado com HS256, armazenado em cookie `httponly` com validade de 8 horas. As rotas protegidas utilizam dependências FastAPI (`exigir_usuario_logado`, `exigir_admin`) para validação automática.

---

## Credenciais de Desenvolvimento

Após executar o script de seed:

| Perfil | E-mail | Senha |
|---|---|---|
| Administrador | admin@adega.com | admin123 |
| Operador | joao@adega.com | operador123 |
