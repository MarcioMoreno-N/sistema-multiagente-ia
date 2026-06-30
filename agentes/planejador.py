"""
agentes/planejador.py — O agente PLANEJADOR.

Responsabilidade ÚNICA: receber o problema do usuário e decompô-lo em uma lista
de passos claros, objetivos e ordenados. Ele NÃO resolve o problema nem executa
nada — apenas pensa na estratégia. Essa divisão é justamente o que torna o
sistema multiagente poderoso: cada agente faz uma coisa, e faz bem.

Quando uma tentativa anterior é reprovada pelo VERIFICADOR, o orquestrador passa
o feedback de volta para cá. O Planejador então cria um plano MELHOR, levando em
conta o que deu errado — é assim que o sistema "aprende" dentro do ciclo.
"""

from agentes.base import AgenteBase
from nucleo.util import extrair_json

# O PAPEL (system prompt) do Planejador. Repare como ele é específico e proíbe
# explicitamente que o agente saia da sua função.
PAPEL_PLANEJADOR = (
    "Você é o agente PLANEJADOR de um sistema multiagente colaborativo. "
    "Sua ÚNICA tarefa é decompor o problema do usuário em uma sequência de passos "
    "claros, pequenos, objetivos e ORDENADOS, que outro agente (o EXECUTOR) seguirá "
    "um a um.\n\n"
    "Regras importantes:\n"
    "- NÃO resolva o problema você mesmo; apenas descreva os passos para resolvê-lo.\n"
    "- Cada passo deve ser uma instrução curta e acionável (uma frase).\n"
    "- Use o MENOR número de passos necessário (normalmente de 2 a 6).\n"
    "- O EXECUTOR tem ferramentas: calculadora, data/hora atual e análise de texto. "
    "Planeje passos que aproveitem essas ferramentas quando fizer sentido.\n\n"
    "Responda SOMENTE com um array JSON de strings, sem nenhum texto fora do JSON. "
    'Exemplo de formato: ["Primeiro passo...", "Segundo passo...", "Terceiro passo..."]'
)


class Planejador(AgenteBase):
    """Transforma um problema em um plano (lista ordenada de passos)."""

    def __init__(self, llm, verboso: bool = True):
        super().__init__(
            nome="PLANEJADOR",
            papel=PAPEL_PLANEJADOR,
            llm=llm,
            verboso=verboso,
        )

    def planejar(self, problema: str, feedback: str | None = None) -> list[str]:
        """
        Recebe o problema (e, opcionalmente, o feedback de uma tentativa anterior
        reprovada) e devolve a lista de passos.

        Retorna sempre uma lista de strings. Se o modelo devolver algo fora do
        formato esperado, caímos num plano de uma etapa só, para o sistema não
        travar.
        """
        self._log("Analisando o problema e montando um plano...")

        # Montamos o pedido. Se houver feedback, deixamos claro que é uma nova
        # tentativa e que o plano precisa corrigir o que deu errado.
        if feedback:
            self._log("Replanejando com base no feedback do verificador.")
            prompt = (
                f"Problema do usuário:\n{problema}\n\n"
                f"A tentativa anterior foi REPROVADA pelo verificador, que apontou:\n"
                f"\"{feedback}\"\n\n"
                "Crie um novo plano, corrigido, que leve esse feedback em conta."
            )
        else:
            prompt = f"Problema do usuário:\n{problema}\n\nCrie o plano de passos."

        resposta = self._pensar(prompt)
        passos = self._interpretar_plano(resposta)

        # Mostra o plano no terminal, numerado, para o usuário acompanhar.
        self._log(f"Plano criado com {len(passos)} passo(s):")
        for i, passo in enumerate(passos, start=1):
            self._log(f"{i}. {passo}", indentar=True)

        return passos

    @staticmethod
    def _interpretar_plano(resposta: str) -> list[str]:
        """
        Converte a resposta do modelo numa lista de passos (strings).

        Tenta primeiro fazer o parse de um array JSON (formato pedido). Se falhar,
        usa um plano B: quebrar por linhas e limpar numeração/marcadores.
        """
        dados = extrair_json(resposta)
        if isinstance(dados, list) and dados:
            return [str(item).strip() for item in dados if str(item).strip()]

        # Plano B: interpretar linha a linha (ex.: "1. fazer X", "- fazer Y").
        passos = []
        for linha in resposta.splitlines():
            linha = linha.strip()
            if not linha:
                continue
            # Remove numeração/marcadores comuns no início da linha.
            linha = linha.lstrip("0123456789.-) ").strip()
            if linha:
                passos.append(linha)

        # Se nem isso funcionou, devolve o texto inteiro como passo único.
        return passos or [resposta.strip()]
