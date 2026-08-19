"""
services/youtube_api.py

Busca vídeos candidatos na YouTube Data API a partir do tema
identificado na etapa anterior. Também traz as métricas brutas
(views, likes, duração, data de publicação, dados do canal).

Este é o único arquivo que "conversa" diretamente com o YouTube --
se um dia a forma de buscar mudar, só mexemos aqui.
"""
import re
from datetime import datetime

from googleapiclient.discovery import build

from config import config

youtube = build("youtube", "v3", developerKey=config.YOUTUBE_API_KEY)

# Vídeos mais curtos que isso (em segundos) são descartados quando o
# pedido não aceita conteúdo curto -- normalmente são Shorts, que não
# têm profundidade suficiente pra ensinar algo de verdade. Quando o
# pedido é sobre entretenimento/humor/coisas rápidas por natureza,
# esse filtro é ignorado (ver aceitar_conteudo_curto abaixo).
DURACAO_MINIMA_SEGUNDOS = 180  # 3 minutos


def _duracao_em_segundos(duracao_iso: str) -> int:
    """
    Converte a duração no formato ISO 8601 que o YouTube devolve
    (ex: "PT4M13S" = 4 minutos e 13 segundos) para segundos totais.
    """
    padrao = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", duracao_iso or "")
    if not padrao:
        return 0
    horas, minutos, segundos = (int(g) if g else 0 for g in padrao.groups())
    return horas * 3600 + minutos * 60 + segundos


def buscar_videos_candidatos(
    termo_busca: str,
    quantidade: int = 15,
    aceitar_conteudo_curto: bool = False,
) -> list[dict]:
    """
    Busca até `quantidade` vídeos sobre o termo informado.

    Devolve uma lista de dicionários com os dados brutos de cada vídeo --
    ainda sem transcript, sem nível de complexidade e sem score.

    Se `aceitar_conteudo_curto` for False (padrão -- usado quando a
    intenção é aprender/entender algo), vídeos muito curtos (prováveis
    Shorts) são descartados. Se for True (pedido de entretenimento,
    humor, ou algo rápido por natureza), nenhum vídeo é descartado por
    duração.
    """
    resultado_busca = youtube.search().list(
        q=termo_busca,
        part="id",
        type="video",
        maxResults=quantidade,
        relevanceLanguage="pt",
    ).execute()

    ids_videos = [item["id"]["videoId"] for item in resultado_busca["items"]]
    if not ids_videos:
        return []

    detalhes = youtube.videos().list(
        part="snippet,statistics,contentDetails",
        id=",".join(ids_videos),
    ).execute()

    videos_candidatos = []
    for item in detalhes["items"]:
        duracao_segundos = _duracao_em_segundos(item["contentDetails"]["duration"])
        if not aceitar_conteudo_curto and duracao_segundos < DURACAO_MINIMA_SEGUNDOS:
            continue  # provável Short -- descartado só quando faz sentido descartar

        snippet = item["snippet"]
        estatisticas = item["statistics"]
        videos_candidatos.append({
            "id_youtube": item["id"],
            "titulo": snippet["title"],
            "url": f"https://www.youtube.com/watch?v={item['id']}",
            "data_publicacao": datetime.strptime(
                snippet["publishedAt"], "%Y-%m-%dT%H:%M:%SZ"
            ),
            "duracao_segundos": duracao_segundos,
            "visualizacoes": int(estatisticas.get("viewCount", 0)),
            "likes": int(estatisticas.get("likeCount", 0)),
            "canal_id_youtube": snippet["channelId"],
            "canal_nome": snippet["channelTitle"],
        })
    return videos_candidatos


def buscar_dados_canal(canal_id_youtube: str) -> dict:
    """
    Busca número de inscritos do canal -- usado no cálculo de credibilidade.
    """
    resposta = youtube.channels().list(
        part="statistics",
        id=canal_id_youtube,
    ).execute()

    if not resposta["items"]:
        return {"numero_inscritos": 0}

    estatisticas = resposta["items"][0]["statistics"]
    return {"numero_inscritos": int(estatisticas.get("subscriberCount", 0))}
