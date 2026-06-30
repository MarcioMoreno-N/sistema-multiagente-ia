"""
Ferramenta 4: Cálculo com datas.

Nasceu de uma limitação real observada em teste: o EXECUTOR tentou calcular a
diferença entre duas datas usando a 'calculadora' (que só faz aritmética pura) e
falhou. A solução, num sistema de ferramentas bem desenhado, é simples: criar
uma ferramenta DEDICADA a datas — sem mexer em nenhuma linha dos agentes.

Cobre duas operações:
  - "diferenca_dias": quantos dias separam duas datas.
  - "dias_restantes": quantos dias faltam de hoje até uma data futura
    (ex.: o fim do ano).

As datas são interpretadas de forma flexível: aceitamos dd/mm/aaaa, dd/mm/aa,
aaaa-mm-dd e também dd/mm (sem ano, assumindo o ano atual) — porque o modelo
nem sempre informa a data no mesmo formato.
"""

from datetime import date, datetime

from .registro import registrar

# Formatos de data que sabemos interpretar, tentados nesta ordem.
_FORMATOS = ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d", "%d-%m-%Y")


def _converter_data(texto: str) -> date:
    """
    Converte uma string em um objeto `date`, testando vários formatos comuns.

    Caso especial: se vier só dia/mês (ex.: '31/12'), assumimos o ANO ATUAL —
    útil para perguntas como "quantos dias faltam para o fim do ano?".

    Lança ValueError com mensagem clara se nada casar (o registro de ferramentas
    captura esse erro e o devolve ao modelo, que pode então se corrigir).
    """
    texto = (texto or "").strip()

    # Tenta os formatos completos (com ano) primeiro.
    for formato in _FORMATOS:
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            continue

    # Fallback: dia/mês SEM ano -> assumimos o ano corrente. Em vez de deixar o
    # strptime "adivinhar" o ano (comportamento ambíguo e deprecado a partir do
    # Python 3.13), nós mesmos anexamos o ano atual ao texto antes de interpretar.
    ano_atual = date.today().year
    for separador, formato in (("/", "%d/%m/%Y"), ("-", "%d-%m-%Y")):
        try:
            return datetime.strptime(f"{texto}{separador}{ano_atual}", formato).date()
        except ValueError:
            continue

    raise ValueError(
        f"não reconheci a data '{texto}'. Use dd/mm/aaaa (ex.: 31/12/2026)."
    )


@registrar({
    "name": "calcular_datas",
    "description": (
        "Faz cálculos com datas. Use SEMPRE que precisar contar dias entre datas "
        "(NÃO use a calculadora para isso). Operações: 'diferenca_dias' (quantos "
        "dias separam duas datas) e 'dias_restantes' (quantos dias faltam de hoje "
        "até uma data futura, como o fim do ano)."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "operacao": {
                "type": "string",
                "description": (
                    "Qual cálculo fazer: 'diferenca_dias' (precisa de data_inicial "
                    "e data_final) ou 'dias_restantes' (precisa de data_final; "
                    "data_inicial é opcional e, se omitida, vale hoje)."
                ),
                "enum": ["diferenca_dias", "dias_restantes"],
            },
            "data_final": {
                "type": "string",
                "description": (
                    "A data-alvo, em dd/mm/aaaa (ex.: '31/12/2026'). Para o fim do "
                    "ano, use 31/12 do ano desejado."
                ),
            },
            "data_inicial": {
                "type": "string",
                "description": (
                    "A data de partida, em dd/mm/aaaa. Opcional em 'dias_restantes' "
                    "(o padrão é a data de hoje)."
                ),
            },
        },
        "required": ["operacao", "data_final"],
    },
})
def calcular_datas(operacao: str, data_final: str, data_inicial: str = "") -> str:
    """Executa o cálculo de datas pedido e devolve o resultado em texto."""
    alvo = _converter_data(data_final)

    if operacao == "dias_restantes":
        # Sem data_inicial, contamos a partir de hoje.
        inicio = _converter_data(data_inicial) if data_inicial else date.today()
        dias = (alvo - inicio).days

        if dias > 0:
            return f"Faltam {dias} dia(s) de {inicio.strftime('%d/%m/%Y')} até {alvo.strftime('%d/%m/%Y')}."
        if dias == 0:
            return f"É hoje mesmo ({alvo.strftime('%d/%m/%Y')}): 0 dia(s) restante(s)."
        return f"A data {alvo.strftime('%d/%m/%Y')} já passou há {abs(dias)} dia(s)."

    if operacao == "diferenca_dias":
        if not data_inicial:
            return "Erro: 'diferenca_dias' exige data_inicial e data_final."
        inicio = _converter_data(data_inicial)
        # Usamos o valor absoluto: a "diferença" não depende da ordem das datas.
        dias = abs((alvo - inicio).days)
        return (
            f"Há {dias} dia(s) entre {inicio.strftime('%d/%m/%Y')} e "
            f"{alvo.strftime('%d/%m/%Y')}."
        )

    return f"Operação '{operacao}' não reconhecida. Use 'diferenca_dias' ou 'dias_restantes'."
