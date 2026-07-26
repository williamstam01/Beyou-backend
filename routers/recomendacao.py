"""
routers/recomendacao.py

Este arquivo cria a "porta de entrada" da API: o endereço que o
frontend vai chamar para pedir uma recomendação de vídeos.

Endpoint: POST /recomendacao
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from schemas.recomendacao import PedidoRecomendacao, RespostaRecomendacao
from services.orquestrador import processar_pedido_de_recomendacao

router = APIRouter()


@router.post("/recomendacao", response_model=RespostaRecomendacao)
def obter_recomendacao(pedido: PedidoRecomendacao, db: Session = Depends(get_db)):
    """
    Recebe o texto do usuário (ex: "quero aprender sobre citologia
    para o ensino médio") e devolve os vídeos recomendados, já
    processados pelo pipeline completo (funil de complexidade + ranking).
    """
    resultado = processar_pedido_de_recomendacao(
        texto_usuario=pedido.texto,
        usuario_id=pedido.usuario_id,
        db=db,
    )
    return resultado
