"""
models/busca.py

Toda vez que um usuário pede uma recomendação (ex: "quero aprender
citologia para o ensino médio"), registramos aqui. Isso serve tanto
para gerar as recomendações quanto para, no futuro, entender o que
as pessoas mais buscam na plataforma.
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from database import Base


class ModoBusca(str, enum.Enum):
    especifico = "especifico"  # usuário definiu o nível (ex: "ensino médio")
    aberto = "aberto"          # usuário quer visão geral (ex: "tudo sobre o tema")


class Busca(Base):
    __tablename__ = "buscas"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    usuario = relationship("Usuario", back_populates="buscas")

    texto_original = Column(String, nullable=False)  # o que o usuário digitou
    tema_identificado = Column(String, nullable=False)  # extraído por IA
    modo = Column(Enum(ModoBusca), nullable=False)

    # Nível identificado, só preenchido quando modo == especifico
    nivel_solicitado = Column(String, nullable=True)

    data_criacao = Column(DateTime, default=datetime.utcnow)

    recomendacoes = relationship("Recomendacao", back_populates="busca")
