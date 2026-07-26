"""
services/transcript.py

Extrai o texto falado (legenda) de um vídeo do YouTube.
Esse texto é a matéria-prima usada para:
  1. Classificar o nível de complexidade (etapa do funil)
  2. No futuro: gerar resumo, exercícios e reflexões

Se o vídeo não tiver legenda disponível, devolvemos None --
e esse vídeo é descartado do funil (não conseguimos avaliar
complexidade sem transcript, então é mais seguro não recomendar
do que recomendar sem avaliar).
"""

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound


def extrair_transcript(id_youtube: str) -> str | None:
    """
    Recebe o ID do vídeo no YouTube e devolve o texto completo falado,
    ou None se não houver legenda disponível.
    """
    try:
        lista_trechos = YouTubeTranscriptApi.get_transcript(
            id_youtube, languages=["pt", "pt-BR", "en"]
        )
        texto_completo = " ".join(trecho["text"] for trecho in lista_trechos)
        return texto_completo
    except (TranscriptsDisabled, NoTranscriptFound):
        return None
