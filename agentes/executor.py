"""
agentes/executor.py — O agente EXECUTOR.

Responsabilidade ÚNICA: pegar o plano feito pelo PLANEJADOR e executá-lo, um
passo de cada vez. É o único agente com acesso a FERRAMENTAS (tool use): a cada
passo, ele decide sozinho se precisa usar a calculadora, consultar a data/hora
ou analisar um texto — e usa.

O coração deste arquivo é o laço de TOOL USE, o mesmo padrão "pensar -> agir ->
observar -> pensar" que está na base de qualquer agente:

    1. Mandamos ao modelo o passo a executar + a lista de ferramentas.
    2. O modelo responde com texto OU pede para chamar uma ferramenta.
    3. Se pediu, NÓS executamos a ferramenta em Python e devolvemos o resultado.
    4. Repetimos até ele produzir o resultado final daquele passo.

Depois de executar todos os passos, o Executor sintetiza uma RESPOSTA FINAL
única para o problema, juntando os resultados parciais.
"""

from google.genai import types

from agentes.base import AgenteBase
from ferramentas.registro import executar, listar_declaracoes, listar_nomes

# Limite de rodadas de ferramenta por passo. Protege contra loops infinitos caso
# o modelo fique "preso" pedindo ferramentas sem nunca concluir.
MAX_RODADAS_FERRAMENTA = 5

PAPEL_EXECUTOR = (
    "Você é o agente EXECUTOR de um sistema multiagente colaborativo. "
    "Você recebe um plano pronto (feito por outro agente) e executa UM passo por vez, "
    "de forma objetiva e factual.\n\n"
    "Você tem ferramentas à disposição e DEVE usá-las sempre que tornarem a resposta "
    "mais precisa (por exemplo: use a calculadora para qualquer conta, em vez de "
    "calcular 'de cabeça'). Não invente números nem datas: use as ferramentas.\n\n"
    "Responda de forma curta e direta, dizendo o resultado concreto do passo atual."
)

# Papel usado só na etapa final de síntese (sem ferramentas): juntar tudo numa
# resposta única e bem escrita para o usuário.
PAPEL_SINTESE = (
    "Você é o agente EXECUTOR concluindo uma tarefa. Com base nos resultados dos "
    "passos já executados, escreva a RESPOSTA FINAL ao problema do usuário, de forma "
    "clara, completa e direta. Não mencione 'passos' nem o processo interno; entregue "
    "apenas a resposta final, como se falasse diretamente com o usuário."
)


class Executor(AgenteBase):
    """Executa o plano passo a passo, usando ferramentas quando necessário."""

    def __init__(self, llm, verboso: bool = True):
        super().__init__(
            nome="EXECUTOR",
            papel=PAPEL_EXECUTOR,
            llm=llm,
            verboso=verboso,
        )

    def executar_plano(self, problema: str, passos: list[str]) -> str:
        """
        Executa cada passo do plano em ordem e devolve a resposta final consolidada.

        Mantém um histórico dos resultados parciais para que um passo possa se
        apoiar no que os anteriores produziram (eles "conversam" através desse
        histórico).
        """
        self._log(f"Tenho ferramentas: {', '.join(listar_nomes())}.")
        resultados: list[str] = []

        for indice, passo in enumerate(passos, start=1):
            self._log(f"Passo {indice}/{len(passos)}: {passo}")
            resultado = self._executar_passo(problema, passos, resultados, passo)
            self._log(f"-> resultado: {resultado}", indentar=True)
            resultados.append(resultado)

        # Com todos os passos feitos, sintetizamos a resposta final ao usuário.
        self._log("Consolidando a resposta final...")
        return self._sintetizar(problema, passos, resultados)

    # ------------------------------------------------------------------ #
    # Execução de um único passo, COM acesso a ferramentas (tool use)
    # ------------------------------------------------------------------ #
    def _executar_passo(
        self,
        problema: str,
        plano: list[str],
        resultados_anteriores: list[str],
        passo_atual: str,
    ) -> str:
        """Roda o laço de tool use para concluir um único passo do plano."""
        # Contexto: o que já foi feito até aqui (para o passo atual se apoiar nele).
        if resultados_anteriores:
            historico = "\n".join(
                f"- Passo {i}: {r}" for i, r in enumerate(resultados_anteriores, start=1)
            )
        else:
            historico = "Nenhum passo executado ainda."

        plano_formatado = "\n".join(
            f"{i}. {p}" for i, p in enumerate(plano, start=1)
        )

        prompt = (
            f"Problema original do usuário:\n{problema}\n\n"
            f"Plano completo:\n{plano_formatado}\n\n"
            f"Resultados dos passos já executados:\n{historico}\n\n"
            f"Execute agora APENAS este passo e responda com o resultado dele:\n"
            f">> {passo_atual}"
        )

        # Configuração com as ferramentas disponíveis (o "cardápio" do modelo).
        config = types.GenerateContentConfig(
            system_instruction=self.papel,
            tools=[types.Tool(function_declarations=listar_declaracoes())],
        )

        # `contents` é o histórico desta conversa de execução; cresce a cada rodada.
        contents = [types.Content(role="user", parts=[types.Part(text=prompt)])]

        for _ in range(MAX_RODADAS_FERRAMENTA):
            # Passa pelo self.llm.gerar (e não pelo cliente cru) para herdar o
            # throttle entre chamadas e o retry automático em caso de erro 429.
            resposta = self.llm.gerar(contents, config)

            candidato = resposta.candidates[0]
            partes = candidato.content.parts or []

            # O modelo pediu uma ou mais ferramentas?
            chamadas = [p.function_call for p in partes if p.function_call]

            # Não pediu nada => já tem o resultado final do passo (em texto).
            if not chamadas:
                return (resposta.text or "").strip()

            # Guardamos no histórico o turno do modelo (que contém os function_call)
            # e então executamos cada ferramenta pedida.
            contents.append(candidato.content)
            for chamada in chamadas:
                nome = chamada.name
                argumentos = dict(chamada.args)
                self._log(f"-> usando ferramenta '{nome}' com {argumentos}", indentar=True)

                # AQUI o Python de fato executa a ferramenta e obtém o resultado.
                saida = executar(nome, argumentos)

                # Devolvemos o resultado ao modelo como uma function_response.
                contents.append(
                    types.Content(
                        role="user",
                        parts=[
                            types.Part(
                                function_response=types.FunctionResponse(
                                    name=nome,
                                    response={"resultado": saida},
                                )
                            )
                        ],
                    )
                )

        # Se estourou o limite de rodadas sem concluir, avisamos de forma honesta.
        return "(Não foi possível concluir este passo após várias rodadas de ferramentas.)"

    # ------------------------------------------------------------------ #
    # Síntese final (sem ferramentas)
    # ------------------------------------------------------------------ #
    def _sintetizar(self, problema: str, plano: list[str], resultados: list[str]) -> str:
        """Junta os resultados parciais numa resposta final única ao usuário."""
        linhas = "\n".join(
            f"- Passo {i} ({plano[i - 1]}): {r}"
            for i, r in enumerate(resultados, start=1)
        )
        prompt = (
            f"Problema original:\n{problema}\n\n"
            f"Resultados de cada passo executado:\n{linhas}\n\n"
            "Escreva agora a resposta final ao problema."
        )
        return self.llm.gerar_texto(PAPEL_SINTESE, prompt)
