"""
services/complexidade.py

ETAPA DO FUNIL: classifica cada vídeo em básico / médio / avançado
a partir do transcript. É a etapa mais cara do pipeline (processa
texto inteiro), por isso o resultado é sempre salvo no banco depois
de calculado uma vez -- nunca recalculamos pro mesmo vídeo.

Essa é a etapa que decide QUEM entra na disputa do ranking:
- Se o usuário pediu um nível específico, só passam os vídeos
  daquele nível.
- Se o usuário quer visão geral, todos os níveis passam, mas o
  resultado final garante pelo menos 1 básico e 1 avançado.

Usamos o Google Gemini (gratuito, sem cartão de crédito) para a
classificação -- ver interpretador_busca.py para mais detalhes sobre
essa escolha.
"""
import time

from google import genai
from google.genai.errors import ServerError

from config import config

cliente_ia = genai.Client(api_key=config.GEMINI_API_KEY)

PROMPT_SISTEMA = """Você classifica o nível de complexidade de um vídeo \
educacional a partir do seu transcript.

Responda APENAS com uma palavra, exatamente uma destas, sem pontuação, \
sem crases, sem explicação:
basico
medio
avancado

Use como referência:
- basico: linguagem simples, conceitos introdutórios, sem pré-requisitos.
- medio: pressupõe conhecimento prévio básico do tema, mas ainda acessível.
- avancado: linguagem técnica, pressupõe formação na área (ex: nível \
universitário ou profissional).
"""


def _chamar_gemini_com_retentativa(contents: str, max_tentativas: int = 5):
    """
    Chama o Gemini e, se ele responder "503 UNAVAILABLE" (sobrecarga
    temporária da Google, comum no nível gratuito), espera um pouco
    e tenta de novo -- em vez de quebrar a busca do usuário na hora.
    Espera crescente entre tentativas: 2s, 4s, 6s, 8s.
    """
    for tentativa in range(1, max_tentativas + 1):
        try:
            return cliente_ia.models.generate_content(
                model="gemini-2.5-flash-lite",
                contents=contents,
            )
        except ServerError as erro:
            if tentativa == max_tentativas:
                raise
            print(f"[complexidade] Gemini sobrecarregado (tentativa {tentativa}/{max_tentativas}): {erro}")
            time.sleep(2 * tentativa)


def classificar_complexidade(transcript: str) -> str:
    """
    Recebe o transcript do vídeo e devolve "basico", "medio" ou "avancado".

    Para vídeos muito longos, usamos só uma amostra do transcript
    (início + meio) -- isso já é suficiente para avaliar o nível de
    linguagem e evita gastar cota desnecessariamente com o texto inteiro.
    """
    amostra = _preparar_amostra(transcript)
    resposta = _chamar_gemini_com_retentativa(
        f"{PROMPT_SISTEMA}\n\nTranscript:\n{amostra}"
    )
    palavra = resposta.text.strip().lower()
    # Garantia extra: se o modelo devolver algo fora do esperado, cai em "medio"
    # em vez de quebrar o pipeline inteiro por causa de 1 vídeo malformado.
    if palavra not in ("basico", "medio", "avancado"):
        return "medio"
    return palavra


def _preparar_amostra(transcript: str, limite_caracteres: int = 4000) -> str:
    """
    Pega uma amostra representativa do transcript em vez do texto inteiro,
    para economizar processamento sem perder qualidade da classificação.
    """
    if len(transcript) <= limite_caracteres:
        return transcript
    metade = limite_caracteres // 2
    inicio = transcript[:metade]
    meio_do_texto = len(transcript) // 2
    meio = transcript[meio_do_texto:meio_do_texto + metade]
    return f"{inicio}\n[...]\n{meio}"
