"""
services/transcript.py

Extrai o texto falado (legenda) de um vídeo do YouTube.

Esse texto é a matéria-prima usada para:
  1. Classificar o nível de complexidade (etapa do funil)
  2. No futuro: gerar resumo, exercícios e reflexões

Se o vídeo não tiver legenda disponível -- ou se o YouTube bloquear
o pedido (comum quando o servidor roda em nuvem, já que o YouTube
trata IPs de datacenter como suspeitos) -- devolvemos None. Quem
chama essa função decide o que fazer nesse caso: hoje, classifica
o vídeo como "médio" por padrão em vez de descartá-lo inteiro.
"""
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound


def extrair_transcript(id_youtube: str) -> str | None:
    """
    Recebe o ID do vídeo no YouTube e devolve o texto completo falado,
    ou None se não houver legenda disponível ou se o pedido falhar
    por qualquer outro motivo (ex: bloqueio de IP do YouTube).
    """
    try:
        lista_trechos = YouTubeTranscriptApi.get_transcript(
            id_youtube, languages=["pt", "pt-BR", "en"]
        )
        texto_completo = " ".join(trecho["text"] for trecho in lista_trechos)
        return texto_completo
    except (TranscriptsDisabled, NoTranscriptFound):
        return None
    except Exception as erro:
        # Qualquer outra falha (ex: bloqueio de IP do YouTube, erro de rede)
        # não deve derrubar a busca inteira -- só significa que não
        # conseguimos avaliar a complexidade desse vídeo específico agora.
        print(f"[transcript] Falha ao extrair transcript de {id_youtube}: {erro}")
        return None
