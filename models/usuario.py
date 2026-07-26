"""
models/usuario.py

Conta do usuário na plataforma BE You.
Deixamos o campo `status_assinatura` já reservado, mas SEM construir
nenhuma lógica de pagamento ainda -- isso é fase posterior, como
combinamos. Por enquanto ele só existe como espaço pronto.
"""

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    nome = Column(String, nullable=True)

    # Reservado para quando o sistema de pagamento existir.
    # Valor padrão "gratuito" -- nenhuma lógica de cobrança ligada a isso ainda.
    status_assinatura = Column(String, default="gratuito")

    data_criacao = Column(DateTime, default=datetime.utcnow)

    buscas = relationship("Busca", back_populates="usuario")
