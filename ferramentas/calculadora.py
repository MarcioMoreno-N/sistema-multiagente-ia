"""
Ferramenta 1: Calculadora.

Avalia uma expressão matemática simples (ex.: "2 + 3 * 4", "(10 / 2) ** 2").

ATENÇÃO À SEGURANÇA: nunca use eval() puro para avaliar texto vindo de fora —
isso permitiria executar código arbitrário. Aqui usamos o módulo `ast` para
interpretar APENAS operações matemáticas, bloqueando qualquer outra coisa.
"""

import ast
import operator

from .registro import registrar

# Mapeia cada tipo de nó da árvore sintática (AST) para a operação correspondente.
# Só o que estiver aqui é permitido — qualquer outra coisa é rejeitada.
_OPERACOES = {
    ast.Add: operator.add,        # +
    ast.Sub: operator.sub,        # -
    ast.Mult: operator.mul,       # *
    ast.Div: operator.truediv,    # /
    ast.FloorDiv: operator.floordiv,  # //
    ast.Mod: operator.mod,        # %
    ast.Pow: operator.pow,        # **
    ast.USub: operator.neg,       # -x (negativo)
    ast.UAdd: operator.pos,       # +x (positivo)
}


def _avaliar(no):
    """Percorre a árvore sintática validando que só há matemática."""
    if isinstance(no, ast.Constant) and isinstance(no.value, (int, float)):
        return no.value
    if isinstance(no, ast.BinOp) and type(no.op) in _OPERACOES:
        return _OPERACOES[type(no.op)](_avaliar(no.left), _avaliar(no.right))
    if isinstance(no, ast.UnaryOp) and type(no.op) in _OPERACOES:
        return _OPERACOES[type(no.op)](_avaliar(no.operand))
    raise ValueError("Expressão contém algo que não é uma operação matemática válida.")


@registrar({
    "name": "calculadora",
    "description": (
        "Calcula o resultado de uma expressão matemática. Use sempre que o "
        "usuário pedir uma conta, soma, subtração, multiplicação, divisão, "
        "potência, porcentagem ou cálculo numérico."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "expressao": {
                "type": "string",
                "description": (
                    "A expressão matemática a ser calculada, ex.: '2 + 3 * 4' "
                    "ou '(10 / 2) ** 2'."
                ),
            }
        },
        "required": ["expressao"],
    },
})
def calculadora(expressao: str) -> str:
    """Recebe uma expressão em texto e devolve o resultado calculado."""
    arvore = ast.parse(expressao, mode="eval")
    resultado = _avaliar(arvore.body)
    return f"O resultado de '{expressao}' é {resultado}."
