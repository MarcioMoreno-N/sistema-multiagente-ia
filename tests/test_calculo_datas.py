"""
Testes da ferramenta CALCULAR_DATAS (ferramentas/calculo_datas.py).

Cobrimos:
  - diferença de dias entre duas datas (e a independência da ordem);
  - dias restantes até uma data futura (com e sem data inicial);
  - formatos variados de data (dd/mm/aaaa, ISO aaaa-mm-dd, dd/mm sem ano);
  - casos de erro (data inválida, parâmetro obrigatório faltando).

Para os testes que dependem de "hoje", calculamos o esperado com a MESMA
referência (date.today()) usada pela ferramenta, mantendo o teste determinístico
em qualquer dia em que ele rode.
"""

from datetime import date, timedelta

import pytest

from ferramentas.calculo_datas import calcular_datas
from ferramentas.registro import executar


# --------------------------------------------------------------------------- #
# Diferença de dias
# --------------------------------------------------------------------------- #
def test_diferenca_dias_ano_completo():
    resultado = calcular_datas("diferenca_dias", "31/12/2026", "01/01/2026")
    assert "364 dia" in resultado


def test_diferenca_dias_independe_da_ordem():
    # Trocar inicial<->final não muda a diferença (usamos valor absoluto).
    a = calcular_datas("diferenca_dias", "31/12/2026", "01/01/2026")
    b = calcular_datas("diferenca_dias", "01/01/2026", "31/12/2026")
    assert "364 dia" in a
    assert "364 dia" in b


def test_diferenca_dias_formato_iso():
    # Aceita o formato ISO (aaaa-mm-dd) misturado com dd/mm/aaaa.
    resultado = calcular_datas("diferenca_dias", "2026-12-31", "01/01/2026")
    assert "364 dia" in resultado


# --------------------------------------------------------------------------- #
# Dias restantes
# --------------------------------------------------------------------------- #
def test_dias_restantes_com_data_inicial_explicita():
    resultado = calcular_datas("dias_restantes", "31/12/2026", "01/12/2026")
    assert "Faltam 30 dia" in resultado


def test_dias_restantes_a_partir_de_hoje():
    # Sem data_inicial, conta a partir de hoje. Montamos um alvo 10 dias à frente.
    alvo = date.today() + timedelta(days=10)
    resultado = calcular_datas("dias_restantes", alvo.strftime("%d/%m/%Y"))
    assert "Faltam 10 dia" in resultado


def test_dias_restantes_sem_ano_assume_ano_atual():
    # '31/12' (sem ano) deve assumir o ano corrente.
    esperado = (date(date.today().year, 12, 31) - date.today()).days
    resultado = calcular_datas("dias_restantes", "31/12")
    assert str(esperado) in resultado


def test_dias_restantes_data_passada():
    resultado = calcular_datas("dias_restantes", "01/01/2000")
    assert "já passou" in resultado


def test_dias_restantes_hoje():
    hoje = date.today().strftime("%d/%m/%Y")
    resultado = calcular_datas("dias_restantes", hoje)
    assert "0 dia" in resultado


# --------------------------------------------------------------------------- #
# Casos de erro
# --------------------------------------------------------------------------- #
def test_data_invalida_levanta_erro():
    with pytest.raises(ValueError):
        calcular_datas("dias_restantes", "data-zoeira")


def test_data_invalida_via_registro_vira_mensagem_de_erro():
    # Pelo registro, o erro é capturado e devolvido como texto (não quebra).
    resultado = executar("calcular_datas", {"operacao": "dias_restantes", "data_final": "32/13/2026"})
    assert resultado.startswith("Erro")


def test_diferenca_dias_sem_data_inicial_retorna_erro():
    # 'diferenca_dias' exige as duas datas; sem a inicial, devolve mensagem clara.
    resultado = calcular_datas("diferenca_dias", "31/12/2026")
    assert "Erro" in resultado


def test_operacao_desconhecida():
    resultado = calcular_datas("operacao_inexistente", "31/12/2026", "01/01/2026")
    assert "não reconhecida" in resultado
