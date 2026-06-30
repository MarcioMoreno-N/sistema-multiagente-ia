"""
Testes do parser de JSON robusto (nucleo/util.py -> extrair_json).

Esse utilitário é o que torna o sistema resiliente às respostas "sujas" do
modelo: às vezes o JSON vem embrulhado em blocos de código markdown, ou com
texto explicativo antes/depois. O parser precisa extrair o JSON mesmo assim — e
devolver None quando realmente não há JSON.

(Não há nada de LLM aqui: testamos só a função de parsing.)
"""

from nucleo.util import extrair_json


# --------------------------------------------------------------------------- #
# JSON "limpo"
# --------------------------------------------------------------------------- #
def test_objeto_json_puro():
    assert extrair_json('{"a": 1, "b": 2}') == {"a": 1, "b": 2}


def test_lista_json_pura():
    assert extrair_json('["um", "dois", "tres"]') == ["um", "dois", "tres"]


def test_booleano_e_tipos():
    assert extrair_json('{"aprovado": true, "nota": 9}') == {"aprovado": True, "nota": 9}


# --------------------------------------------------------------------------- #
# JSON dentro de blocos de código markdown
# --------------------------------------------------------------------------- #
def test_bloco_de_codigo_com_marcador_json():
    texto = '```json\n{"aprovado": false}\n```'
    assert extrair_json(texto) == {"aprovado": False}


def test_bloco_de_codigo_sem_marcador():
    texto = '```\n[1, 2, 3]\n```'
    assert extrair_json(texto) == [1, 2, 3]


# --------------------------------------------------------------------------- #
# JSON com texto em volta
# --------------------------------------------------------------------------- #
def test_texto_antes_e_depois_do_objeto():
    texto = 'Claro! Aqui está: {"aprovado": true, "feedback": ""} Espero ter ajudado.'
    assert extrair_json(texto) == {"aprovado": True, "feedback": ""}


def test_texto_em_volta_de_lista():
    texto = 'O plano é: ["passo 1", "passo 2"] pronto.'
    assert extrair_json(texto) == ["passo 1", "passo 2"]


# --------------------------------------------------------------------------- #
# Casos sem JSON -> None
# --------------------------------------------------------------------------- #
def test_texto_sem_json_retorna_none():
    assert extrair_json("não há nenhum json por aqui") is None


def test_string_vazia_retorna_none():
    assert extrair_json("") is None


def test_none_retorna_none():
    assert extrair_json(None) is None


def test_json_malformado_retorna_none():
    # Chaves abertas mas conteúdo inválido -> não dá para fazer parse.
    assert extrair_json('{"a": }') is None
