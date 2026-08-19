"""
services/orquestrador.py

Este é o "maestro": chama cada serviço na ordem certa, exatamente
como fechamos o pipeline:

  1. Interpretar o pedido do usuário (tema + termo de busca + modo)
  2. Buscar vídeos candidatos na YouTube (usando o termo de busca,
     mais descritivo que o tema puro -- e sem Shorts quando a
     intenção é aprender algo a fundo)
  3. Funil: extrair transcript e classificar complexidade,
     descartando quem não se encaixa (modo específico) ou
     mantendo todos (modo aberto)
  4. Ranking: normalizar, calcular popularidade + credibilidade + recência
  5. Selecionar o resultado final (com diversidade, se modo aberto)

Nenhuma lógica nova é criada aqui -- este arquivo só ORGANIZA a ordem
de chamadas dos serviços que já construímos.
"""

from sqlalchemy.orm import Session

from config import config
from models import Video, Canal, Busca, Recomendacao, ModoBusca, NivelComplexidade
from services.interpretador_busca import interpretar_busca
from services.youtube_api import buscar_videos_candidatos, buscar_dados_canal
from services.transcript import extrair_transcript
from services.complexidade import classificar_complexidade
from services.credibilidade import calcular_score_credibilidade_canal
from services.ranking import calcular_ranking, selecionar_resultado_final

# Enquanto o transcript continua bloqueado ao rodar em nuvem (ver
# services/transcript.py), quase todo vídeo novo é classificado como
# "medio" por padrão -- a classificação real não roda. Isso torna o
# filtro por nível específico inútil na prática (compara o pedido
# contra um banco onde quase tudo é "medio", e pode devolver 0
# resultados). Por isso, desativamos o filtro temporariamente: o modo
# "especifico" se comporta como o "aberto" por enquanto, garantindo
# que o usuário sempre recebe algum resultado. Reativar assim que o
# transcript voltar a funcionar de verdade (proxy residencial pago).
FILTRO_POR_NIVEL_ATIVO = False


def processar_pedido_de_recomendacao(texto_usuario: str, usuario_id: int, db: Session) -> dict:
    """
    Função principal chamada pela rota da API.
    Executa o pipeline inteiro e devolve o resultado final pronto
    para o frontend exibir.
    """

    # --- Etapa 1 e 2: entender o pedido ---
    interpretacao = interpretar_busca(texto_usuario)
    tema = interpretacao["tema"]
    termo_busca = interpretacao["termo_busca"]
    modo = interpretacao["modo"]
    nivel_solicitado = interpretacao.get("nivel_solicitado")
    aceita_conteudo_curto = interpretacao.get("aceita_conteudo_curto", False)

    busca = Busca(
        usuario_id=usuario_id,
        texto_original=texto_usuario,
        tema_identificado=tema,
        modo=ModoBusca(modo),
        nivel_solicitado=nivel_solicitado,
    )
    db.add(busca)
    db.commit()
    db.refresh(busca)

    # --- Etapa 3: buscar candidatos e passar pelo funil de complexidade ---
    candidatos_brutos = buscar_videos_candidatos(termo_busca, aceitar_conteudo_curto=aceita_conteudo_curto)
    candidatos_processados = []

    for candidato in candidatos_brutos:
        video_existente = db.query(Video).filter_by(
            id_youtube=candidato["id_youtube"]
        ).first()

        if video_existente:
            # Já processamos esse vídeo antes -- reaproveita, não gasta de novo
            video = video_existente
        else:
            video = _processar_video_novo(candidato, db)
            if video is None:
                # Sem transcript disponível -- descartado do funil
                continue

        # Filtro do funil: se o modo é específico, só passam vídeos do nível pedido.
        # Temporariamente desativado -- ver FILTRO_POR_NIVEL_ATIVO no topo do arquivo.
        if FILTRO_POR_NIVEL_ATIVO and modo == "especifico" and video.nivel_complexidade.value != _mapear_nivel(nivel_solicitado):
            continue

        candidatos_processados.append({
            "video_obj": video,
            "visualizacoes": video.visualizacoes,
            "likes": video.likes,
            "score_credibilidade_canal": video.canal.score_credibilidade,
            "data_publicacao": video.data_publicacao,
            "nivel_complexidade": video.nivel_complexidade.value,
        })

    if not candidatos_processados:
        return {"busca_id": busca.id, "tema": tema, "modo": modo, "recomendacoes": []}

    # --- Etapa 4: ranking ---
    ranking_calculado = calcular_ranking(candidatos_processados)

    # --- Etapa 5: seleção final ---
    resultado_final = selecionar_resultado_final(
        ranking_calculado, modo, config.QUANTIDADE_RECOMENDACOES
    )

    # --- Salvar as recomendações no banco ---
    recomendacoes_salvas = []
    for posicao, item in enumerate(resultado_final, start=1):
        recomendacao = Recomendacao(
            busca_id=busca.id,
            video_id=item["video_obj"].id,
            score_popularidade=item["score_popularidade"],
            score_credibilidade=item["score_credibilidade"],
            score_recencia=item["score_recencia"],
            score_final=item["score_final"],
            posicao_no_ranking=posicao,
        )
        db.add(recomendacao)
        recomendacoes_salvas.append({
            "titulo": item["video_obj"].titulo,
            "canal": item["video_obj"].canal.nome,
            "url": item["video_obj"].url,
            "nivel_complexidade": item["nivel_complexidade"],
            "score_final": round(item["score_final"], 3),
            "posicao": posicao,
        })

    db.commit()

    return {
        "busca_id": busca.id,
        "tema": tema,
        "modo": modo,
        "recomendacoes": recomendacoes_salvas,
    }


def _processar_video_novo(candidato: dict, db: Session) -> Video | None:
    """
    Processa um vídeo que ainda não está no banco: extrai transcript,
    classifica complexidade, calcula credibilidade do canal, e salva tudo.

    Se não for possível extrair o transcript (ex: bloqueio de IP do
    YouTube ao rodar em nuvem), o vídeo NÃO é descartado -- ele entra
    no funil classificado como "médio" por padrão, para a busca
    continuar devolvendo resultados mesmo quando a legenda falhar.
    Isso é temporário: quando tivermos um proxy residencial (fase
    futura), essa classificação volta a ser real na maioria dos casos.
    """
    transcript = extrair_transcript(candidato["id_youtube"])

    if transcript is not None:
        nivel = classificar_complexidade(transcript)
    else:
        nivel = "medio"

    canal = db.query(Canal).filter_by(id_youtube=candidato["canal_id_youtube"]).first()
    if canal is None:
        dados_canal = buscar_dados_canal(candidato["canal_id_youtube"])
        canal = Canal(
            id_youtube=candidato["canal_id_youtube"],
            nome=candidato["canal_nome"],
            numero_inscritos=dados_canal["numero_inscritos"],
            quantidade_videos_processados=1,
        )
        canal.score_credibilidade = calcular_score_credibilidade_canal(
            canal.numero_inscritos, canal.quantidade_videos_processados
        )
        db.add(canal)
    else:
        canal.quantidade_videos_processados += 1
        canal.score_credibilidade = calcular_score_credibilidade_canal(
            canal.numero_inscritos, canal.quantidade_videos_processados
        )

    db.commit()
    db.refresh(canal)

    video = Video(
        id_youtube=candidato["id_youtube"],
        titulo=candidato["titulo"],
        url=candidato["url"],
        duracao_segundos=candidato.get("duracao_segundos", 0),
        data_publicacao=candidato["data_publicacao"],
        visualizacoes=candidato["visualizacoes"],
        likes=candidato["likes"],
        transcript=transcript,
        nivel_complexidade=NivelComplexidade(nivel),
        canal_id=canal.id,
    )
    db.add(video)
    db.commit()
    db.refresh(video)

    return video


def _mapear_nivel(nivel_solicitado: str | None) -> str:
    """
    Traduz o nível que o usuário pediu em linguagem livre
    (ex: "ensino médio") para uma das 3 categorias fixas do sistema.
    Simplificado no MVP -- pode evoluir para algo mais robusto depois.
    """
    if not nivel_solicitado:
        return "medio"

    nivel_lower = nivel_solicitado.lower()
    if any(p in nivel_lower for p in ["universit", "profissional", "avanç", "especialist"]):
        return "avancado"
    if any(p in nivel_lower for p in ["médio", "medio", "intermedi"]):
        return "medio"
    return "basico"
