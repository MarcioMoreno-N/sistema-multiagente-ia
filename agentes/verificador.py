"""
agentes/verificador.py — O agente VERIFICADOR.

Responsabilidade ÚNICA: ser o "controle de qualidade" do sistema. Ele recebe o
problema original e a resposta final produzida pelo EXECUTOR e julga, de forma
crítica, se a resposta resolve o problema de verdade.

Sua saída é uma decisão estruturada:
  - aprovado=True  -> o orquestrador entrega a resposta ao usuário e encerra.
  - aprovado=False -> ele explica o que está errado (feedback). Esse feedback
    volta ao PLANEJADOR, que tenta de novo. É esse "olhar externo" que melhora
    a qualidade: quem produz nem sempre enxerga o próprio erro.

Para o orquestrador conseguir decidir o fluxo, pedimos a resposta em JSON.
"""

from agentes.base import AgenteBase
from nucleo.util import extrair_json

PAPEL_VERIFICADOR = (
    "Você é o agente VERIFICADOR de um sistema multiagente colaborativo. "
    "Você é rigoroso, cético e objetivo. Sua tarefa é avaliar criticamente se a "
    "RESPOSTA FINAL produzida resolve, de forma correta e completa, o PROBLEMA "
    "original do usuário.\n\n"
    "Verifique: a resposta faz o que foi pedido? Os cálculos e fatos estão corretos? "
    "Falta alguma parte? Há erro de raciocínio?\n\n"
    "Responda SOMENTE com um objeto JSON, sem texto fora dele, neste formato:\n"
    '{\n'
    '  "aprovado": true ou false,\n'
    '  "justificativa": "explicação curta da sua decisão",\n'
    '  "feedback": "se reprovado, diga claramente o que corrigir; se aprovado, deixe vazio"\n'
    '}\n\n'
    "Seja honesto: só aprove se a resposta realmente estiver correta e completa."
)


class Verificador(AgenteBase):
    """Avalia a resposta final e decide se ela resolve o problema."""

    def __init__(self, llm, verboso: bool = True):
        super().__init__(
            nome="VERIFICADOR",
            papel=PAPEL_VERIFICADOR,
            llm=llm,
            verboso=verboso,
        )

    def verificar(self, problema: str, resposta_final: str) -> dict:
        """
        Julga a resposta final. Devolve sempre um dicionário com as chaves:
          - "aprovado":    bool
          - "justificativa": str
          - "feedback":    str  (relevante apenas quando aprovado=False)
        """
        self._log("Avaliando criticamente a resposta final...")

        prompt = (
            f"Problema original do usuário:\n{problema}\n\n"
            f"Resposta final produzida pelo executor:\n{resposta_final}\n\n"
            "Avalie e responda no formato JSON especificado."
        )

        resposta = self._pensar(prompt)
        veredito = self._interpretar_veredito(resposta)

        if veredito["aprovado"]:
            self._log(f"Veredito: APROVADO. {veredito['justificativa']}")
        else:
            self._log(f"Veredito: REPROVADO. {veredito['justificativa']}")
            self._log(f"Feedback para a próxima tentativa: {veredito['feedback']}", indentar=True)

        return veredito

    @staticmethod
    def _interpretar_veredito(resposta: str) -> dict:
        """
        Converte a resposta do modelo num dicionário padronizado.

        Se o parse do JSON falhar, adotamos uma postura conservadora: tratamos
        como REPROVADO e usamos o texto bruto como feedback. Assim o sistema tenta
        de novo em vez de aprovar algo que não conseguimos sequer interpretar.
        """
        dados = extrair_json(resposta)

        if isinstance(dados, dict) and "aprovado" in dados:
            return {
                "aprovado": bool(dados.get("aprovado")),
                "justificativa": str(dados.get("justificativa", "")).strip(),
                "feedback": str(dados.get("feedback", "")).strip(),
            }

        # Falha de parse -> reprova por segurança, com o texto bruto como feedback.
        return {
            "aprovado": False,
            "justificativa": "Não foi possível interpretar o veredito do verificador.",
            "feedback": resposta.strip(),
        }
