"""
nucleo/util.py — Pequenos utilitários compartilhados.

Reúne duas coisas que vários módulos precisam:

  1. Impressão "didática" no terminal (o modo verboso): caixas de título e
     mensagens com etiquetas por agente, para o fluxo de colaboração ficar
     visível e bonito.
  2. Extração robusta de JSON da resposta do modelo. Modelos de linguagem às
     vezes embrulham o JSON em ```json ... ``` ou escrevem texto em volta;
     aqui limpamos isso antes de fazer o parse.

Mantemos tudo em ASCII puro (sem emojis) para evitar problemas de codificação
no terminal do Windows.
"""

import json
import re

# Largura padrão das "caixas" de texto desenhadas no terminal.
LARGURA = 64


def titulo(texto: str) -> None:
    """Imprime um título destacado dentro de uma moldura de '='. """
    print()
    print("=" * LARGURA)
    print(f"  {texto}")
    print("=" * LARGURA)


def secao(texto: str) -> None:
    """Imprime um separador mais leve de '-' (para subdivisões internas)."""
    print()
    print("-" * LARGURA)
    print(f"  {texto}")
    print("-" * LARGURA)


def extrair_json(texto: str):
    """
    Tenta extrair uma estrutura JSON (objeto ou lista) de um texto qualquer.

    Lida com os casos mais comuns de "sujeira" devolvida pelo modelo:
      - blocos de código markdown (```json ... ``` ou ``` ... ```);
      - texto explicativo antes/depois do JSON.

    Retorna o objeto Python correspondente (dict/list) ou None se nada der certo.
    """
    if not texto:
        return None

    limpo = texto.strip()

    # 1) Remove cercas de código markdown, se houver.
    if limpo.startswith("```"):
        limpo = re.sub(r"^```[a-zA-Z]*\n?", "", limpo)
        limpo = re.sub(r"\n?```$", "", limpo).strip()

    # 2) Tentativa direta.
    try:
        return json.loads(limpo)
    except json.JSONDecodeError:
        pass

    # 3) Último recurso: procurar o primeiro bloco que pareça um objeto {...}
    #    ou uma lista [...] dentro do texto e tentar fazer o parse dele.
    correspondencia = re.search(r"(\{.*\}|\[.*\])", limpo, re.DOTALL)
    if correspondencia:
        try:
            return json.loads(correspondencia.group(1))
        except json.JSONDecodeError:
            return None

    return None
