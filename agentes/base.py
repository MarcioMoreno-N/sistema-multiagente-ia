"""
agentes/base.py — A classe base de todo agente do sistema.

Todos os agentes compartilham o mesmo "esqueleto":
  - têm um NOME (ex.: "PLANEJADOR") usado nos logs;
  - têm um PAPEL, que é o seu system prompt — a definição clara da sua única
    responsabilidade. É isto que dá a cada agente uma "personalidade" e o impede
    de invadir a função dos outros;
  - usam um ClienteLLM compartilhado para conversar com o modelo;
  - sabem se imprimir no terminal quando o modo verboso está ligado.

Cada agente concreto (Planejador, Executor, Verificador) herda desta classe e
implementa o método público que representa a sua função no fluxo.
"""

from nucleo.llm import ClienteLLM


class AgenteBase:
    """Funcionalidade comum a todos os agentes especializados."""

    def __init__(self, nome: str, papel: str, llm: ClienteLLM, verboso: bool = True):
        self.nome = nome          # etiqueta usada nos logs, ex.: "PLANEJADOR"
        self.papel = papel        # system prompt: a responsabilidade do agente
        self.llm = llm            # cliente compartilhado de acesso ao Gemini
        self.verboso = verboso    # se True, o agente "pensa em voz alta" no terminal

    # ------------------------------------------------------------------ #
    # Ferramentas internas reutilizadas pelas subclasses
    # ------------------------------------------------------------------ #
    def _pensar(self, prompt: str) -> str:
        """
        Envia o `prompt` ao modelo usando o PAPEL deste agente como instrução de
        sistema. É o ato de "raciocinar" do agente: entra um pedido, sai uma
        resposta moldada pela sua responsabilidade.
        """
        return self.llm.gerar_texto(self.papel, prompt)

    def _log(self, mensagem: str, indentar: bool = False) -> None:
        """
        Imprime uma mensagem etiquetada com o nome do agente (só no modo verboso).

        Exemplo de saída:
            [PLANEJADOR] Decompondo o problema em passos...
            [EXECUTOR]      -> usando ferramenta 'calculadora'
        """
        if not self.verboso:
            return
        prefixo = "   " if indentar else ""
        print(f"{prefixo}[{self.nome}] {mensagem}")
