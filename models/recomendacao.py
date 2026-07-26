"""
models/recomendacao.py

Esta tabela é o RESULTADO FINAL do pipeline inteiro que desenhamos:
liga uma busca a um vídeo e guarda os scores que justificaram a
recomendação (popularidade, credibilidade, recência e o score final).

Guardar os scores separados (não só o resultado final) é importante:
se um dia você quiser entender POR QUE um vídeo foi recomendado,
ou ajustar os pesos, esse histórico é o que permite investigar isso.
"""

from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base


class Recomendacao(Base):
    __tablename__ = "recomendacoes"

    id = Column(Integer, primary_key=True, index=True)

    busca_id = Column(Integer, ForeignKey("buscas.id"), nullable=False)
    busca = relationship("Busca", back_populates="recomendacoes")

    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    video = relationship("Video", back_populates="recomendacoes")

    score_popularidade = Column(Float, nullable=False)
    score_credibilidade = Column(Float, nullable=False)
    score_recencia = Column(Float, nullable=False)
    score_final = Column(Float, nullable=False)

    posicao_no_ranking = Column(Integer, nullable=False)  # 1º, 2º, 3º lugar

    data_criacao = Column(DateTime, default=datetime.utcnow)
