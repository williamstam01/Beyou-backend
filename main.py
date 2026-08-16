"""
main.py

Este é o arquivo que você roda pra ligar o backend.
Ele:
  1. Cria as tabelas no banco (se ainda não existirem)
  2. Garante que existe um usuário "visitante" padrão (id=1), já que
     ainda não temos login -- o frontend sempre manda usuario_id=1
  3. Liga a rota de recomendação
  4. Trata erros específicos de forma clara (ex: IA sobrecarregada)
  5. Sobe o servidor

Para rodar: veja o README.md na raiz do projeto.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from google.genai.errors import ServerError as ErroServidorGemini

from database import engine, Base, SessionLocal
from models.usuario import Usuario
from routers import recomendacao
from config import config

# Cria todas as tabelas no banco, caso ainda não existam
Base.metadata.create_all(bind=engine)


def garantir_usuario_visitante():
    """
    Enquanto não existe sistema de login, todo mundo que usa a
    plataforma "empresta" a conta de um usuário visitante padrão.
    Isso evita o erro de "usuário não encontrado" ao salvar uma busca.
    Roda só uma vez -- se o usuário já existir, não faz nada.
    """
    db = SessionLocal()
    try:
        existe = db.query(Usuario).filter(Usuario.id == 1).first()
        if not existe:
            visitante = Usuario(
                email="visitante@beyou.app",
                nome="Visitante",
            )
            db.add(visitante)
            db.commit()
    finally:
        db.close()


garantir_usuario_visitante()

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


@app.exception_handler(ErroServidorGemini)
async def tratar_ia_sobrecarregada(request: Request, exc: ErroServidorGemini):
    """
    Quando o Gemini está sobrecarregado mesmo após as retentativas
    automáticas, devolvemos um erro 503 claro (em vez de deixar
    estourar como "Internal Server Error" genérico) -- assim o
    frontend consegue mostrar uma mensagem honesta pro usuário.
    """
    return JSONResponse(
        status_code=503,
        content={
            "detail": "ia_sobrecarregada",
            "mensagem": "Nosso serviço de IA está temporariamente sobrecarregado. Tente novamente em alguns segundos.",
        },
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
