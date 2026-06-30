"""
Sistema de registro de ferramentas (tools).

A ideia central deste arquivo é separar DUAS coisas:

  1. A "declaração" da ferramenta (nome, descrição e parâmetros) — é o que o
     modelo Gemini lê para decidir SE e COMO usar a ferramenta.
  2. A "função Python" que de fato EXECUTA a ferramenta quando o modelo pede.

Tudo isso fica guardado num dicionário central (FERRAMENTAS). Para criar uma
ferramenta nova, basta escrever uma função Python e colocar o decorador
@registrar(...) em cima dela. O EXECUTOR passa a enxergá-la automaticamente.

Note que este arquivo NÃO depende do SDK do Gemini de propósito: as declarações
são dicionários puros (no formato JSON Schema). Assim as ferramentas ficam
desacopladas da biblioteca usada — boa prática para sistemas de agentes.
"""

# Dicionário central. Chave = nome da ferramenta; valor = {declaracao, funcao}.
FERRAMENTAS = {}


def registrar(declaracao: dict):
    """
    Decorador que registra uma função como ferramenta disponível para o agente.

    Parâmetros
    ----------
    declaracao : dict
        Descrição da ferramenta no formato esperado pela API Gemini
        (function declaration). Deve conter pelo menos:
          - "name": nome único da ferramenta
          - "description": explicação clara do que ela faz (o modelo lê isto!)
          - "parameters": esquema (JSON Schema) dos argumentos de entrada

    Uso
    ---
        @registrar({
            "name": "minha_tool",
            "description": "...",
            "parameters": {...},
        })
        def minha_tool(...):
            ...
    """

    def decorador(funcao):
        nome = declaracao["name"]
        FERRAMENTAS[nome] = {
            "declaracao": declaracao,
            "funcao": funcao,
        }
        return funcao

    return decorador


def listar_declaracoes() -> list:
    """Retorna a lista de declarações para enviar ao modelo Gemini."""
    return [item["declaracao"] for item in FERRAMENTAS.values()]


def listar_nomes() -> list:
    """Retorna apenas os nomes das ferramentas disponíveis (útil em prompts/logs)."""
    return list(FERRAMENTAS.keys())


def executar(nome: str, argumentos: dict) -> str:
    """
    Executa a ferramenta de nome `nome` com os `argumentos` recebidos do modelo.

    Sempre retorna uma string (o resultado é devolvido ao modelo como texto).
    Erros são capturados e transformados em mensagem, para que o agente não
    quebre — o próprio modelo pode então tentar se recuperar.
    """
    if nome not in FERRAMENTAS:
        return f"Erro: a ferramenta '{nome}' não existe."

    funcao = FERRAMENTAS[nome]["funcao"]
    try:
        return str(funcao(**argumentos))
    except Exception as erro:  # noqa: BLE001 (capturamos tudo de propósito)
        return f"Erro ao executar a ferramenta '{nome}': {erro}"
