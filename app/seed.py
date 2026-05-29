"""
Script de seed para popular o banco de dados com dados iniciais de desenvolvimento.

Uso:
    python -m app.seed

Atenção: este script recria todas as tabelas, apagando os dados existentes.
         Utilize apenas em ambiente de desenvolvimento.
"""

from app.database import SessionLocal, Usuario, Categoria, Produto, Base, engine
from app.auth import hash_senha


def seed() -> None:
    """Recria as tabelas e insere dados de exemplo."""

    # Recria o esquema do banco de dados
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # ------------------------------------------------------------------
        # Usuários
        # ------------------------------------------------------------------
        usuarios = [
            Usuario(
                nome="Administrador do Sistema",
                email="admin@adega.com",
                senha_hash=hash_senha("admin123"),
                perfil="admin",
            ),
            Usuario(
                nome="João Operador",
                email="joao@adega.com",
                senha_hash=hash_senha("operador123"),
                perfil="operador",
            ),
        ]
        db.add_all(usuarios)
        db.commit()

        # ------------------------------------------------------------------
        # Categorias
        # ------------------------------------------------------------------
        categorias = [
            Categoria(nome="Vinhos", descricao="Vinhos tintos, brancos e rosés"),
            Categoria(nome="Cervejas", descricao="Cervejas artesanais e tradicionais"),
            Categoria(nome="Destilados", descricao="Whisky, Vodka, Gin e Cachaça"),
            Categoria(nome="Espumantes", descricao="Champagnes e espumantes diversos"),
            Categoria(nome="Acompanhamentos", descricao="Queijos, petiscos e acessórios"),
        ]
        db.add_all(categorias)
        db.commit()

        # ------------------------------------------------------------------
        # Produtos
        # ------------------------------------------------------------------
        vinhos_id = db.query(Categoria).filter_by(nome="Vinhos").first().id
        cervejas_id = db.query(Categoria).filter_by(nome="Cervejas").first().id
        destilados_id = db.query(Categoria).filter_by(nome="Destilados").first().id

        produtos = [
            Produto(nome="Vinho Tinto Cabernet Sauvignon", preco=59.90, estoque=20,
                    categoria_id=vinhos_id, descricao="Vinho seco e encorpado"),
            Produto(nome="Vinho Branco Chardonnay", preco=45.00, estoque=15,
                    categoria_id=vinhos_id, descricao="Vinho leve e frutado"),
            Produto(nome="Cerveja IPA Artesanal", preco=18.50, estoque=50,
                    categoria_id=cervejas_id, descricao="Cerveja forte e amarga"),
            Produto(nome="Whisky 12 Anos", preco=189.00, estoque=10,
                    categoria_id=destilados_id, descricao="Whisky escocês premium"),
            Produto(nome="Gin Botânico Premium", preco=120.00, estoque=3,
                    categoria_id=destilados_id, descricao="Gin com notas florais especiais"),
        ]
        db.add_all(produtos)
        db.commit()

        print("Banco de dados populado com sucesso.")
        print("Credenciais de acesso:")
        print("  Administrador : admin@adega.com   / admin123")
        print("  Operador      : joao@adega.com    / operador123")

    except Exception as exc:
        print(f"Erro ao popular o banco de dados: {exc}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
