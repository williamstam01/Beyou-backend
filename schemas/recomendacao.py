"""
schemas/recomendacao.py

Define exatamente o "formato" que a API espera receber e devolver.
Isso é o que o frontend vai usar como referência pra saber o que
mandar e o que esperar de volta -- como um contrato entre as duas partes.
"""
from pydantic import BaseModel


class PedidoRecomendacao(BaseModel):
    """O que o frontend manda quando o usuário faz uma busca."""
    texto: str
    usuario_id: int


class VideoRecomendado(BaseModel):
    """Cada vídeo dentro do resultado final."""
    titulo: str
    canal: str
    url: str
    nivel_complexidade: str
    score_final: float
    posicao: int


class RespostaRecomendacao(BaseModel):
    """O que a API devolve para o frontend exibir."""
    busca_id: int
    tema: str
    modo: str
    recomendacoes: list[VideoRecomendado]
