"""
config.py

Aqui ficam TODAS as configurações do projeto em um lugar só.
Nada de senha ou chave de API escrita direto no código -- tudo vem
de um arquivo .env (que você nunca compartilha nem sobe pro GitHub).

Se um dia precisar trocar o e-mail de suporte, a chave da YouTube API,
ou qualquer coisa assim, é AQUI que você mexe -- em nenhum outro lugar.
"""

import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env para dentro do programa
load_dotenv()


class Configuracoes:
    # --- Banco de dados ---
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://usuario:senha@localhost:5432/beyou_db"
    )

    # --- Chaves de API externas ---
    YOUTUBE_API_KEY: str = os.getenv("YOUTUBE_API_KEY", "")
    # Gemini (Google AI Studio) -- gratuito, sem cartão de crédito.
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    # --- Configurações da plataforma BE You ---
    NOME_PLATAFORMA: str = "BE You"
    EMAIL_SUPORTE: str = "beyousupport@gmail.com"

    # --- Pesos do ranking (os 3 blocos que definimos juntos) ---
    # Iguais entre si, como combinamos: popularidade, credibilidade, recência
    PESO_POPULARIDADE: float = 1.0
    PESO_CREDIBILIDADE: float = 1.0
    PESO_RECENCIA: float = 1.0

    # --- Quantidade de vídeos recomendados por busca ---
    QUANTIDADE_RECOMENDACOES: int = 3


config = Configuracoes()
