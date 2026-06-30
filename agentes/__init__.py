"""
Pacote dos agentes especializados do sistema.

Cada agente vive em seu próprio módulo, com um papel (system prompt) bem definido
e uma única responsabilidade:

  - Planejador  -> decompõe o problema em passos.
  - Executor    -> executa os passos (com ferramentas).
  - Verificador -> avalia o resultado e aprova ou pede nova tentativa.

Todos herdam de AgenteBase, que concentra o comportamento comum.
"""

from agentes.planejador import Planejador
from agentes.executor import Executor
from agentes.verificador import Verificador

__all__ = ["Planejador", "Executor", "Verificador"]
