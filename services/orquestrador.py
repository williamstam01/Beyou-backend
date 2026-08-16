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
