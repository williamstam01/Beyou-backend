"""
main.py

Este é o arquivo que você roda pra ligar o backend.
Ele:
  1. Cria as tabelas no banco (se ainda não existirem)
  2. Liga a rota de recomendação
  3. Sobe o servidor

Para rodar: veja o README.md na raiz do projeto.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base
from routers import recomendacao
from config import config

# Cria todas as tabelas no banco, caso ainda não existam
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=f"{config.NOME_PLATAFORMA} — API",
    description="API de recomendação inteligente de vídeos educacionais",
)

# Sem isso, o navegador bloqueia a chamada do frontend (que roda em outro
# domínio) para essa API -- é uma proteção do próprio navegador, não do FastAPI.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recomendacao.router)


@app.get("/")
def raiz():
    """Rota simples só para confirmar que o servidor está no ar."""
    return {
        "plataforma": config.NOME_PLATAFORMA,
        "status": "no ar",
        "suporte": config.EMAIL_SUPORTE,
    }
