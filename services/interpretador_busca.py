"""
services/interpretador_busca.py

ETAPA 1 e 2 do pipeline: leitura e compreensão do pedido.

Recebe o texto que o usuário digitou (ex: "quero um vídeo sobre
citologia para o ensino médio") e devolve, de forma estruturada:
- o tema (ex: "citologia")
- o modo: "especifico" (nível definido) ou "aberto" (visão geral)
- o nível solicitado, se houver (ex: "ensino médio")

Usamos o Google Gemini (via Google AI Studio) para isso -- é gratuito,
sem precisar de cartão de crédito, diferente da Anthropic API que exige
faturamento configurado. Se um dia você quiser trocar para a Anthropic
(geralmente mais precisa em tarefas complexas), só mexe neste arquivo.
"""
import json
import time

from google import genai
from google.genai.errors import ServerError

from config import config

cliente_ia = genai.Client(api_key=config.GEMINI_API_KEY)

PROMPT_SISTEMA = """Você interpreta pedidos de usuários de uma plataforma de \
recomendação de vídeos educacionais do YouTube.

Dado o texto do usuário, responda APENAS com um JSON no formato exato:
{
  "tema": "assunto principal identificado, de forma objetiva",
  "modo": "especifico" ou "aberto",
  "nivel_solicitado": "nível de ensino/complexidade mencionado, ou null se não houver"
}

Regras:
- "modo" é "especifico" quando o usuário menciona um nível claro \
(ex: "ensino médio", "para iniciantes", "nível universitário").
- "modo" é "aberto" quando o usuário quer uma visão geral do tema, \
sem nível definido (ex: "tudo sobre citologia", "quero aprender sobre X").
- Não escreva nada além do JSON, sem crases, sem markdown.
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
                model="gemini-3.5-flash-lite",
                contents=contents,
            )
        except ServerError as erro:
            if tentativa == max_tentativas:
                raise
            print(f"[interpretador_busca] Gemini sobrecarregado (tentativa {tentativa}/{max_tentativas}): {erro}")
            time.sleep(2 * tentativa)


def interpretar_busca(texto_usuario: str) -> dict:
    """
    Recebe o texto bruto do usuário e devolve um dicionário estruturado.

    Exemplo de retorno:
        {"tema": "citologia", "modo": "especifico", "nivel_solicitado": "ensino médio"}
    """
    resposta = _chamar_gemini_com_retentativa(
        f"{PROMPT_SISTEMA}\n\nTexto do usuário: {texto_usuario}"
    )
    texto_resposta = resposta.text.strip()
    # O Gemini às vezes envolve a resposta em crases de markdown -- removemos se houver.
    texto_resposta = texto_resposta.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(texto_resposta)
