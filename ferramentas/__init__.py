"""
Pacote de ferramentas (tools) do sistema multiagente.

Ao importar este pacote, importamos cada módulo de ferramenta. Esse import é o
que "dispara" os decoradores @registrar(...), populando o dicionário central
FERRAMENTAS. Em outras palavras: basta importar o pacote para as ferramentas
ficarem disponíveis ao agente EXECUTOR.

>>> PARA ADICIONAR UMA NOVA FERRAMENTA <<<
  1. Crie um arquivo novo em ferramentas/, ex.: clima.py
  2. Escreva sua função e decore com @registrar({...})
  3. Adicione uma linha de import aqui embaixo: "from . import clima"
  Pronto — o EXECUTOR já saberá usá-la (sem mudar mais nenhuma linha de código).
"""

from . import calculadora    # noqa: F401  (importado pelo efeito de registro)
from . import data_hora      # noqa: F401
from . import texto          # noqa: F401
from . import calculo_datas  # noqa: F401
