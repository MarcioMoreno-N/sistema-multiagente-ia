"""
Ferramenta 2: Data e hora atual.

Retorna a data e/ou hora do momento. Útil porque o modelo de linguagem, sozinho,
NÃO sabe que horas são agora — ele só conhece dados até a data de treinamento.
Isso ilustra bem por que ferramentas existem: dar ao agente acesso ao "mundo real".
"""

from datetime import datetime

from .registro import registrar


@registrar({
    "name": "data_hora_atual",
    "description": (
        "Retorna a data e a hora atuais do sistema. Use sempre que o usuário "
        "perguntar que dia é hoje, que horas são, ou pedir a data/hora atual."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "formato": {
                "type": "string",
                "description": (
                    "O que retornar: 'data' (só a data), 'hora' (só a hora) ou "
                    "'completo' (data e hora). O padrão é 'completo'."
                ),
                "enum": ["data", "hora", "completo"],
            }
        },
        # Nenhum parâmetro é obrigatório: se o usuário não especificar, usamos o padrão.
        "required": [],
    },
})
def data_hora_atual(formato: str = "completo") -> str:
    """Devolve a data/hora atual já formatada em português."""
    agora = datetime.now()

    if formato == "data":
        return f"A data de hoje é {agora.strftime('%d/%m/%Y')}."
    if formato == "hora":
        return f"Agora são {agora.strftime('%H:%M:%S')}."

    # formato == "completo" (ou qualquer valor inesperado)
    return f"Agora é {agora.strftime('%d/%m/%Y às %H:%M:%S')}."
