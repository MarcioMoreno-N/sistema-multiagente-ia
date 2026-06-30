"""
Testes da ferramenta CALCULADORA (ferramentas/calculadora.py).

Cobrimos duas frentes:
  1. Operações matemáticas corretas (soma, subtração, ..., precedência).
  2. SEGURANÇA: expressões que não são "só matemática" devem ser rejeitadas
     (nomes, chamadas de função, acesso a atributos). Isso garante que o uso de
     `ast` impede execução de código arbitrário — nada de eval() solto.

Nenhuma chamada à API do Gemini acontece aqui: testamos a função Python pura.
"""

import pytest

from ferramentas.calculadora import calculadora
from ferramentas.registro import executar


# --------------------------------------------------------------------------- #
# 1. Operações corretas
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "expressao, esperado",
    [
        ("2 + 3", "5"),
        ("10 - 4", "6"),
        ("6 * 7", "42"),
        ("20 / 4", "5.0"),        # divisão sempre vira float
        ("2 ** 10", "1024"),      # potência
        ("(2 + 3) * 4", "20"),    # precedência com parênteses
        ("10 % 3", "1"),          # módulo (resto)
        ("7 // 2", "3"),          # divisão inteira
        ("-5 + 2", "-3"),         # operador unário (negativo)
    ],
)
def test_operacoes_corretas(expressao, esperado):
    resultado = calculadora(expressao)
    # A função devolve algo como "O resultado de '2 + 3' é 5."
    assert f"é {esperado}." in resultado


# --------------------------------------------------------------------------- #
# 2. Rejeição de expressões inseguras
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "expressao_perigosa",
    [
        "nome_qualquer",          # um nome/variável não é matemática
        "__import__('os')",       # tentativa de importar módulo
        "os.system('echo oi')",   # acesso a atributo + chamada
        "(1).__class__",          # acesso a atributo
        "abs(-3)",                # chamada de função (mesmo "inofensiva") é barrada
    ],
)
def test_expressoes_inseguras_levantam_erro(expressao_perigosa):
    # A função pura levanta ValueError ao encontrar algo que não é operação
    # matemática válida.
    with pytest.raises(ValueError):
        calculadora(expressao_perigosa)


def test_expressao_insegura_via_registro_vira_mensagem_de_erro():
    # Quando chamada pelo agente (via registro.executar), o erro NÃO quebra o
    # programa: é capturado e devolvido como texto começando por "Erro".
    resultado = executar("calculadora", {"expressao": "__import__('os')"})
    assert resultado.startswith("Erro")
