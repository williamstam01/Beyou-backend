"""
services/credibilidade.py

Calcula um score de credibilidade do canal, combinando:
  - número de inscritos (alcance/reconhecimento)
  - quantos vídeos daquele canal já vimos sobre o tema (consistência)

Isso é um PROXY (uma aproximação razoável), não uma medida perfeita
de "reconhecimento" -- como conversamos, não existe métrica pronta
pra isso, então construímos uma que faz sentido com os dados que
realmente temos disponíveis.
"""

import math


def calcular_score_credibilidade_canal(
    numero_inscritos: int, quantidade_videos_no_tema: int
) -> float:
    """
    Combina inscritos e consistência no tema em um único número.

    Usamos log (logaritmo) no número de inscritos porque a diferença
    entre 1.000 e 10.000 inscritos é muito mais significativa do que
    a diferença entre 5.000.000 e 5.010.000 -- sem o log, canais
    gigantes dominariam o score sozinhos.
    """
    score_inscritos = math.log10(numero_inscritos + 1)  # +1 evita log(0)
    score_consistencia = math.log10(quantidade_videos_no_tema + 1)

    return score_inscritos + score_consistencia
