"""
models/canal.py

Guarda informações do CANAL do YouTube, separado do vídeo.
Fazemos isso porque o mesmo canal aparece em vários vídeos diferentes --
não faz sentido repetir "número de inscritos" em cada vídeo, então
guardamos o canal uma vez só e ligamos os vídeos a ele.
"""

from sqlalchemy import Column, Integer, String, DateTime, Float
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base


class Canal(Base):
    __tablename__ = "canais"

    id = Column(Integer, primary_key=True, index=True)
    id_youtube = Column(String, unique=True, index=True, nullable=False)
    nome = Column(String, nullable=False)
    numero_inscritos = Column(Integer, default=0)

    # Quantos vídeos desse canal já processamos sobre temas diversos.
    # Usado como parte do cálculo de credibilidade (canal consistente
    # no tema pesa mais do que um canal aleatório com 1 vídeo sobre o assunto).
    quantidade_videos_processados = Column(Integer, default=0)

    # Score de 0 a 1, calculado a partir de inscritos + consistência.
    # Guardamos já calculado para não recalcular toda hora.
    score_credibilidade = Column(Float, default=0.0)

    data_criacao = Column(DateTime, default=datetime.utcnow)
    data_atualizacao = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    videos = relationship("Video", back_populates="canal")
