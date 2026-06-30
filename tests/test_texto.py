"""
Testes da ferramenta ANALISAR_TEXTO (ferramentas/texto.py).

Cobrimos as três operações (contar palavras, contar caracteres, buscar palavra),
a busca sem diferenciar maiúsculas/minúsculas e os casos de erro.
"""

from ferramentas.texto import analisar_texto


# --------------------------------------------------------------------------- #
# Contagem de palavras
# --------------------------------------------------------------------------- #
def test_contar_palavras():
    resultado = analisar_texto("a inteligência artificial muda tudo", "contar_palavras")
    assert "5 palavra" in resultado


def test_contar_palavras_texto_vazio():
    resultado = analisar_texto("", "contar_palavras")
    assert "0 palavra" in resultado


# --------------------------------------------------------------------------- #
# Contagem de caracteres
# --------------------------------------------------------------------------- #
def test_contar_caracteres_conta_espacos():
    # "a b c" tem 5 caracteres (3 letras + 2 espaços).
    resultado = analisar_texto("a b c", "contar_caracteres")
    assert "5 caractere" in resultado


# --------------------------------------------------------------------------- #
# Busca de palavra
# --------------------------------------------------------------------------- #
def test_buscar_palavra_conta_ocorrencias():
    resultado = analisar_texto("o rato roeu o rato do rei", "buscar_palavra", palavra="rato")
    assert "2 vez" in resultado


def test_buscar_palavra_ignora_maiusculas():
    # A busca não diferencia maiúsculas/minúsculas.
    resultado = analisar_texto("Rato rato RATO", "buscar_palavra", palavra="rato")
    assert "3 vez" in resultado


def test_buscar_palavra_sem_informar_palavra_retorna_erro():
    resultado = analisar_texto("qualquer texto", "buscar_palavra")
    assert "Erro" in resultado


# --------------------------------------------------------------------------- #
# Operação inválida
# --------------------------------------------------------------------------- #
def test_operacao_desconhecida():
    resultado = analisar_texto("texto", "operacao_inexistente")
    assert "não reconhecida" in resultado
