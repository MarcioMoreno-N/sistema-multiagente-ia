"""
Ferramenta 3: Análise de texto.

Faz contagens e buscas simples em um texto: número de palavras, de caracteres,
e quantas vezes uma determinada palavra aparece. Demonstra uma ferramenta que
processa dados fornecidos pelo próprio usuário.
"""

from .registro import registrar


@registrar({
    "name": "analisar_texto",
    "description": (
        "Analisa um texto: conta palavras, conta caracteres ou conta quantas "
        "vezes uma palavra específica aparece. Use quando o usuário pedir para "
        "contar palavras/caracteres ou procurar quantas vezes algo aparece num texto."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "texto": {
                "type": "string",
                "description": "O texto que será analisado.",
            },
            "operacao": {
                "type": "string",
                "description": (
                    "A análise desejada: 'contar_palavras', 'contar_caracteres' "
                    "ou 'buscar_palavra'."
                ),
                "enum": ["contar_palavras", "contar_caracteres", "buscar_palavra"],
            },
            "palavra": {
                "type": "string",
                "description": (
                    "A palavra a ser procurada. Obrigatória apenas quando a "
                    "operação for 'buscar_palavra'."
                ),
            },
        },
        "required": ["texto", "operacao"],
    },
})
def analisar_texto(texto: str, operacao: str, palavra: str = "") -> str:
    """Executa a operação de análise pedida sobre o texto."""
    if operacao == "contar_palavras":
        quantidade = len(texto.split())
        return f"O texto tem {quantidade} palavra(s)."

    if operacao == "contar_caracteres":
        quantidade = len(texto)
        return f"O texto tem {quantidade} caractere(s) (contando espaços)."

    if operacao == "buscar_palavra":
        if not palavra:
            return "Erro: para buscar, informe qual palavra deseja contar."
        # Busca sem diferenciar maiúsculas/minúsculas, comparando palavra a palavra.
        ocorrencias = texto.lower().split().count(palavra.lower())
        return f"A palavra '{palavra}' aparece {ocorrencias} vez(es) no texto."

    return f"Operação '{operacao}' não reconhecida."
