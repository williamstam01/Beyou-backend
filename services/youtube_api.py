"""
services/youtube_api.py

Busca vídeos candidatos na YouTube Data API a partir do tema
identificado na etapa anterior. Também traz as métricas brutas
(views, likes, duração, data de publicação, dados do canal).

Este é o único arquivo que "conversa" diretamente com o YouTube --
se um dia a forma de buscar mudar, só mexemos aqui.
"""

from googleapiclient.discovery import build
from datetime import datetime

from config import config

youtube = build("youtube", "v3", developerKey=config.YOUTUBE_API_KEY)


def buscar_videos_candidatos(tema: str, quantidade: int = 15) -> list[dict]:
    """
    Busca até `quantidade` vídeos sobre o tema informado.
    Devolve uma lista de dicionários com os dados brutos de cada vídeo --
    ainda sem transcript, sem nível de complexidade e sem score.
    Essas etapas vêm depois, nos próximos serviços.
    """
    resultado_busca = youtube.search().list(
        q=tema,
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
        snippet = item["snippet"]
        estatisticas = item["statistics"]

        videos_candidatos.append({
            "id_youtube": item["id"],
            "titulo": snippet["title"],
            "url": f"https://www.youtube.com/watch?v={item['id']}",
            "data_publicacao": datetime.strptime(
                snippet["publishedAt"], "%Y-%m-%dT%H:%M:%SZ"
            ),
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
