"""
models/video.py

A tabela mais importante do sistema. Cada vídeo é processado UMA VEZ
e fica guardado aqui -- inclusive o transcript e o nível de complexidade,
que são caros de calcular (custam tempo e chamadas de IA).

Assim, se dois usuários diferentes pedirem recomendação sobre o mesmo
tema e esse vídeo já foi avaliado antes, a gente reaproveita o resultado
em vez de pagar pra processar tudo de novo.
"""

from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from database import Base


class NivelComplexidade(str, enum.Enum):
    basico = "basico"
    medio = "medio"
    avancado = "avancado"


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    id_youtube = Column(String, unique=True, index=True, nullable=False)
    titulo = Column(String, nullable=False)
    url = Column(String, nullable=False)
    duracao_segundos = Column(Integer, default=0)
    data_publicacao = Column(DateTime, nullable=True)

    canal_id = Column(Integer, ForeignKey("canais.id"), nullable=False)
    canal = relationship("Canal", back_populates="videos")

    # Texto extraído da fala do vídeo (legenda/transcript).
    # É a matéria-prima usada para classificar complexidade e,
    # no futuro, gerar resumo/exercícios/reflexões.
    transcript = Column(Text, nullable=True)

    # Classificado por IA a partir do transcript.
    nivel_complexidade = Column(Enum(NivelComplexidade), nullable=True)

    # Métricas brutas vindas da YouTube API
    visualizacoes = Column(Integer, default=0)
    likes = Column(Integer, default=0)

    # Quando essas métricas foram atualizadas pela última vez
    # (views/likes mudam com o tempo, então não confiamos nelas pra sempre)
    metricas_atualizadas_em = Column(DateTime, default=datetime.utcnow)

    data_criacao = Column(DateTime, default=datetime.utcnow)

    recomendacoes = relationship("Recomendacao", back_populates="video")
