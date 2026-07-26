"""
models/__init__.py

Este arquivo só existe para "avisar" o Python que todos os modelos
abaixo devem ser conhecidos quando o banco for criado. Sem isso,
algumas tabelas podem não ser criadas corretamente.
"""

from models.canal import Canal
from models.video import Video, NivelComplexidade
from models.usuario import Usuario
from models.busca import Busca, ModoBusca
from models.recomendacao import Recomendacao
