"""
database.py

Este arquivo cria a "ponte" entre o código Python e o banco PostgreSQL.
Você não precisa entender cada linha -- só saiba que:

- `engine` é a conexão em si com o banco.
- `SessionLocal` é o que cada parte do código usa pra conversar com o banco.
- `Base` é o "molde" que todas as tabelas (em models/) vão seguir.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from config import config

engine = create_engine(config.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """
    Toda vez que uma parte da API precisar falar com o banco,
    ela usa essa função para abrir uma conexão e, no final,
    fechar automaticamente -- evita deixar conexões "penduradas".
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
