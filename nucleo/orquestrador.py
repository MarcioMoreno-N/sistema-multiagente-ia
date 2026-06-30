"""
nucleo/orquestrador.py — O maestro do sistema multiagente.

O orquestrador é o cérebro da COORDENAÇÃO. Ele não resolve o problema (quem faz
isso são os agentes); o papel dele é dirigir a colaboração entre os três agentes
e gerenciar o ciclo de tentativas:

        +-----------------------------------------------------+
        |                                                     |
        v                                                     |
   PLANEJADOR  --->  EXECUTOR  --->  VERIFICADOR  --(reprovado, com feedback)
   (faz o plano)   (executa,        (aprova ou
                    usa ferramentas)  reprova)
        |                                  |
        |                                  | (aprovado)
        |                                  v
        |                            RESPOSTA FINAL ao usuário
        |
        +-- (replaneja usando o feedback, até MAX_TENTATIVAS)

O limite de tentativas (MAX_TENTATIVAS) é essencial: sem ele, um problema que o
sistema não consegue resolver geraria um loop infinito de replanejamentos.
"""

from agentes import Executor, Planejador, Verificador
from nucleo.llm import ClienteLLM
from nucleo.util import secao, titulo

# Quantas vezes, no máximo, o ciclo planejar->executar->verificar pode repetir
# antes de o sistema desistir e entregar a melhor resposta que tiver.
MAX_TENTATIVAS = 3


class Orquestrador:
    """Coordena Planejador, Executor e Verificador num ciclo com tentativas."""

    def __init__(self, llm: ClienteLLM, verboso: bool = True, max_tentativas: int = MAX_TENTATIVAS):
        self.verboso = verboso
        self.max_tentativas = max_tentativas

        # Os três agentes compartilham o mesmo cliente de LLM, mas têm papéis
        # diferentes. É a separação de responsabilidades acontecendo na prática.
        self.planejador = Planejador(llm, verboso=verboso)
        self.executor = Executor(llm, verboso=verboso)
        self.verificador = Verificador(llm, verboso=verboso)

    def resolver(self, problema: str) -> str:
        """
        Resolve o problema do usuário coordenando os três agentes.

        Devolve a resposta final (aprovada pelo verificador ou, no pior caso, a
        última resposta produzida quando o limite de tentativas é atingido).
        """
        feedback: str | None = None       # feedback da tentativa anterior (se houve)
        ultima_resposta = ""              # guardamos a melhor resposta até agora

        for tentativa in range(1, self.max_tentativas + 1):
            if self.verboso:
                titulo(f"TENTATIVA {tentativa} de {self.max_tentativas}")

            # 1) PLANEJAR — decompor o problema (considerando o feedback, se houver).
            if self.verboso:
                secao("Fase 1 — PLANEJAMENTO")
            passos = self.planejador.planejar(problema, feedback)

            # 2) EXECUTAR — rodar o plano passo a passo, usando ferramentas.
            if self.verboso:
                secao("Fase 2 — EXECUÇÃO")
            ultima_resposta = self.executor.executar_plano(problema, passos)

            # 3) VERIFICAR — julgar criticamente a resposta final.
            if self.verboso:
                secao("Fase 3 — VERIFICAÇÃO")
            veredito = self.verificador.verificar(problema, ultima_resposta)

            # Decisão do ciclo: aprovado encerra; reprovado realimenta o planejador.
            if veredito["aprovado"]:
                if self.verboso:
                    titulo("PROBLEMA RESOLVIDO (aprovado pelo verificador)")
                return ultima_resposta

            # Reprovado: guardamos o feedback para o planejador usar na volta.
            feedback = veredito["feedback"]
            if self.verboso and tentativa < self.max_tentativas:
                print("\n... a resposta foi reprovada; replanejando com o feedback ...")

        # Esgotou as tentativas sem aprovação: somos honestos com o usuário e
        # entregamos a última resposta, sinalizando que ela não passou no controle.
        if self.verboso:
            titulo("LIMITE DE TENTATIVAS ATINGIDO")
        return (
            "[Atenção: o verificador não aprovou a resposta dentro do limite de "
            f"{self.max_tentativas} tentativas. Segue a melhor resposta obtida:]\n\n"
            f"{ultima_resposta}"
        )


def criar_orquestrador_do_ambiente(verboso: bool = True) -> Orquestrador:
    """
    Monta o sistema completo lendo a configuração do ambiente.

    Importa o pacote 'ferramentas' (o que registra as tools), cria o cliente do
    Gemini a partir do .env e devolve um Orquestrador pronto para uso.
    """
    # Importar 'ferramentas' aciona os decoradores @registrar e popula as tools.
    import ferramentas  # noqa: F401
    from nucleo.llm import criar_cliente_do_ambiente

    llm = criar_cliente_do_ambiente(verboso=verboso)
    return Orquestrador(llm, verboso=verboso)
