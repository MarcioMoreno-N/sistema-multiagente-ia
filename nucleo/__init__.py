"""
Pacote 'nucleo' — a infraestrutura compartilhada do sistema.

Aqui mora tudo o que não é um agente em si, mas dá suporte a eles:
  - llm.py          -> acesso ao modelo Gemini (a única ponte com a API).
  - orquestrador.py -> o maestro que coordena o ciclo entre os agentes.
  - util.py         -> utilitários de impressão (modo verboso) e parsing de JSON.
"""
