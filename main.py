"""
main.py — Ponto de entrada do Sistema Multiagente (Planejador-Executor-Verificador).

Responsável por:
  1. Carregar as variáveis de ambiente do arquivo .env (onde está a API key).
  2. Montar o orquestrador (que por sua vez cria os três agentes e as ferramentas).
  3. Rodar um loop de conversa no terminal: o usuário digita um problema e
     acompanha, no modo verboso, os três agentes colaborando para resolvê-lo.

Execute com:  python main.py
Saia digitando: sair, exit ou quit (ou Ctrl+C).
"""

from dotenv import load_dotenv

from nucleo.orquestrador import criar_orquestrador_do_ambiente

# Modo verboso ligado por padrão: o objetivo do projeto é justamente TORNAR
# VISÍVEL a colaboração entre os agentes (valor didático/portfólio).
VERBOSO = True


def main():
    # Lê o arquivo .env e joga as variáveis para o ambiente do processo.
    load_dotenv()

    # Monta o sistema (falha com mensagem clara se a chave não estiver no .env).
    try:
        orquestrador = criar_orquestrador_do_ambiente(verboso=VERBOSO)
    except RuntimeError as erro:
        print(f"\n[ERRO] {erro}\n")
        return

    print("=" * 64)
    print("  SISTEMA MULTIAGENTE — Planejador / Executor / Verificador")
    print("  Tres agentes de IA colaboram para resolver o seu problema.")
    print("  (Google Gemini) — digite 'sair' para encerrar.")
    print("=" * 64)
    print("\nExemplos de problemas que voce pode pedir:")
    print("  - Quanto e 15% de 240, e some o resultado com 30?")
    print("  - Conte quantas palavras tem este texto: 'a IA muda tudo' e dobre o valor.")
    print("  - Que dia e hoje? Quantos dias faltam para o fim do ano?")

    while True:
        try:
            problema = input("\nSeu problema: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nAté mais!")
            break

        if not problema:
            continue
        if problema.lower() in {"sair", "exit", "quit"}:
            print("Até mais!")
            break

        # Aqui a mágica acontece: o orquestrador coordena os três agentes.
        resposta = orquestrador.resolver(problema)

        print("\n" + "=" * 64)
        print("  RESPOSTA FINAL AO USUÁRIO")
        print("=" * 64)
        print(resposta)


if __name__ == "__main__":
    main()
