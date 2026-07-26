"""
services/ranking.py

ETAPA FINAL do pipeline. Recebe a lista de vídeos que já passaram
pelo funil de complexidade e calcula o ranking final, seguindo
exatamente o que definimos juntos:

  1. Normalizar cada critério (0 a 1) DENTRO do grupo de candidatos
     dessa busca específica -- nunca em escala global, porque um
     vídeo com 2 milhões de views e outro com 3 mil podem ser
     igualmente relevantes pro tema.

  2. Combinar views + likes em UM ÚNICO bloco de popularidade,
     para não contar o mesmo sinal duas vezes.

  3. Somar os 3 blocos com peso igual:
     popularidade + credibilidade + recência

  4. Se o modo da busca for "aberto", garantir que o resultado final
     tenha pelo menos 1 vídeo básico e 1 avançado, mesmo que o
     ranking puro não desse esse resultado naturalmente.
"""

from datetime import datetime

from config import config


def normalizar(valores: list[float]) -> list[float]:
    """
    Transforma uma lista de números brutos em uma escala de 0 a 1,
    onde o maior valor do grupo vira 1.0 e o menor vira 0.0.
    """
    if not valores:
        return []

    minimo, maximo = min(valores), max(valores)

    if maximo == minimo:
        # Todos os vídeos têm o mesmo valor nesse critério --
        # não há o que diferenciar, todos recebem o mesmo score.
        return [0.5 for _ in valores]

    return [(v - minimo) / (maximo - minimo) for v in valores]


def calcular_score_recencia(data_publicacao: datetime) -> float:
    """
    Decaimento simples por tempo: vídeos mais novos pontuam mais perto de 1,
    vídeos mais antigos pontuam mais perto de 0. A queda é suave no início
    e vai ficando mais lenta -- não é combinatória nem probabilidade,
    é só uma curva de "quanto tempo se passou".
    """
    dias_desde_publicacao = (datetime.utcnow() - data_publicacao).days
    anos_desde_publicacao = dias_desde_publicacao / 365

    # Meia-vida de 3 anos: a cada 3 anos, o score de recência cai pela metade.
    meia_vida_anos = 3
    return 0.5 ** (anos_desde_publicacao / meia_vida_anos)


def calcular_ranking(candidatos: list[dict]) -> list[dict]:
    """
    Recebe uma lista de vídeos candidatos (já filtrados pelo funil de
    complexidade), cada um como um dicionário contendo pelo menos:
        visualizacoes, likes, score_credibilidade_canal, data_publicacao

    Devolve a mesma lista, ordenada, com os campos de score preenchidos:
        score_popularidade, score_credibilidade, score_recencia, score_final
    """
    if not candidatos:
        return []

    # --- Bloco 1: Popularidade (views + likes combinados) ---
    views_normalizadas = normalizar([c["visualizacoes"] for c in candidatos])
    likes_normalizados = normalizar([c["likes"] for c in candidatos])

    for i, candidato in enumerate(candidatos):
        # Média simples dos dois -- é isso que evita contar popularidade 2x
        candidato["score_popularidade"] = (
            views_normalizadas[i] + likes_normalizados[i]
        ) / 2

    # --- Bloco 2: Credibilidade (já vem calculada por canal) ---
    credibilidades = normalizar(
        [c["score_credibilidade_canal"] for c in candidatos]
    )
    for i, candidato in enumerate(candidatos):
        candidato["score_credibilidade"] = credibilidades[i]

    # --- Bloco 3: Recência ---
    for candidato in candidatos:
        candidato["score_recencia"] = calcular_score_recencia(
            candidato["data_publicacao"]
        )

    # --- Score final: soma com peso igual entre os 3 blocos ---
    for candidato in candidatos:
        candidato["score_final"] = (
            candidato["score_popularidade"] * config.PESO_POPULARIDADE
            + candidato["score_credibilidade"] * config.PESO_CREDIBILIDADE
            + candidato["score_recencia"] * config.PESO_RECENCIA
        )

    candidatos.sort(key=lambda c: c["score_final"], reverse=True)
    return candidatos


def selecionar_resultado_final(
    candidatos_ranqueados: list[dict], modo: str, quantidade: int
) -> list[dict]:
    """
    Aplica a regra final de seleção:

    - modo "especifico": pega os `quantidade` melhores colocados, ponto final,
      porque todos já são do mesmo nível de complexidade.

    - modo "aberto": garante diversidade -- pelo menos 1 vídeo "basico" e
      1 "avancado" no resultado, mesmo que eles não estejam no topo do
      ranking puro por score.
    """
    if modo == "especifico":
        return candidatos_ranqueados[:quantidade]

    # modo aberto: garantir diversidade de níveis
    selecionados = []
    niveis_ja_incluidos = set()

    # Primeiro passo: pega o melhor de cada nível (básico e avançado
    # garantidos, mesmo que não estejam entre os primeiros do ranking geral)
    for nivel_desejado in ["basico", "avancado"]:
        melhor_do_nivel = next(
            (c for c in candidatos_ranqueados if c["nivel_complexidade"] == nivel_desejado),
            None,
        )
        if melhor_do_nivel:
            selecionados.append(melhor_do_nivel)
            niveis_ja_incluidos.add(nivel_desejado)

    # Segundo passo: completa as vagas restantes com os melhores do
    # ranking geral, sem repetir vídeo já selecionado
    for candidato in candidatos_ranqueados:
        if len(selecionados) >= quantidade:
            break
        if candidato not in selecionados:
            selecionados.append(candidato)

    return selecionados[:quantidade]
