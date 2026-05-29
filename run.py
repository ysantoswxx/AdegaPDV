"""
Script de inicialização do servidor de desenvolvimento.

Uso:
    python run.py
"""

import uvicorn

if __name__ == "__main__":
    print("Iniciando o servidor Adega PDV...")
    print("Acesse: http://localhost:8000")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
