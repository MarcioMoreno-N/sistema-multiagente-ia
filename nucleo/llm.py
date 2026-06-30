"""
nucleo/llm.py — Cliente de acesso ao modelo de linguagem (Google Gemini).

Este módulo é a ÚNICA parte do sistema que fala diretamente com a API do Gemini.
Os três agentes (Planejador, Executor, Verificador) não conhecem o SDK: eles
recebem um objeto `ClienteLLM` e pedem a ele para gerar texto. Centralizar o
acesso ao modelo aqui tem duas vantagens:

  - Se um dia trocarmos de provedor (OpenAI, Anthropic, modelo local...), só
    este arquivo muda; os agentes continuam iguais.
  - Toda política de uso da rede mora num lugar só. É por isso que o controle de
    LIMITE DE REQUISIÇÕES vive aqui:

      * THROTTLE: garantimos um intervalo mínimo entre chamadas consecutivas
        (porque o sistema multiagente dispara várias chamadas em sequência).
      * RETRY no erro 429 (RESOURCE_EXHAUSTED): se a API disser "calma, você
        excedeu a cota por minuto", esperamos e tentamos de novo automaticamente,
        em vez de quebrar. A espera respeita o tempo sugerido pela própria API
        quando ele vem na mensagem de erro; senão, usa backoff exponencial.

Tudo é configurável (modelo, atraso, número de tentativas e espera) — por
parâmetro ou pelas variáveis de ambiente lidas em `criar_cliente_do_ambiente`.
"""

import os
import re
import time

from google import genai
from google.genai import types

# ----------------------------------------------------------------------------- #
# Valores PADRÃO (todos podem ser sobrescritos pelo .env — veja .env.example)
# ----------------------------------------------------------------------------- #
# Modelo padrão: o "flash-lite" tem limite de requisições mais alto no free tier,
# ideal para um sistema que faz várias chamadas seguidas.
MODELO_PADRAO = "gemini-2.5-flash-lite"

# Intervalo MÍNIMO (em segundos) entre duas chamadas à API. Suaviza o ritmo para
# não estourar o limite de requisições por minuto.
DELAY_PADRAO = 2.0

# Quantas vezes, no máximo, reenviar uma chamada que voltou com erro 429.
MAX_TENTATIVAS_429_PADRAO = 5

# Espera-base (em segundos) ao tomar 429, usada quando a API não sugere um tempo.
# Cresce com backoff exponencial a cada nova tentativa (limitado a 60s).
ESPERA_429_PADRAO = 20.0


class ClienteLLM:
    """Encapsula a conexão com o Gemini, com throttle e retry de cota embutidos."""

    def __init__(
        self,
        api_key: str,
        modelo: str = MODELO_PADRAO,
        delay: float = DELAY_PADRAO,
        max_tentativas_429: int = MAX_TENTATIVAS_429_PADRAO,
        espera_429: float = ESPERA_429_PADRAO,
        verboso: bool = True,
    ):
        # Cliente oficial do Gemini, criado uma única vez e reutilizado por todos
        # os agentes (eles compartilham a mesma conexão).
        self.cliente = genai.Client(api_key=api_key)
        self.modelo = modelo
        self.delay = delay
        self.max_tentativas_429 = max_tentativas_429
        self.espera_429 = espera_429
        self.verboso = verboso

        # Instante (relógio monotônico) da última chamada feita à API. Começa em 0
        # para que a primeira chamada não tenha espera nenhuma.
        self._ultimo_instante = 0.0

    # ------------------------------------------------------------------ #
    # Chamada de baixo nível à API — TODO o tráfego passa por aqui
    # ------------------------------------------------------------------ #
    def gerar(self, contents, config):
        """
        Faz uma chamada ao modelo aplicando throttle (atraso) e retry em 429.

        `contents` pode ser uma string simples (texto) ou uma lista de Content
        (usada pelo Executor no laço de ferramentas). Devolve a resposta crua do
        SDK. Tanto `gerar_texto` quanto o laço de tool use do Executor passam por
        este método — assim a proteção de cota vale para o sistema inteiro.
        """
        for tentativa in range(1, self.max_tentativas_429 + 1):
            self._aguardar_intervalo()
            try:
                resposta = self.cliente.models.generate_content(
                    model=self.modelo,
                    contents=contents,
                    config=config,
                )
                self._ultimo_instante = time.monotonic()
                return resposta
            except Exception as erro:  # noqa: BLE001 (queremos inspecionar o erro)
                self._ultimo_instante = time.monotonic()

                # Se NÃO for erro de cota, ou se já esgotamos as tentativas, propaga.
                if not _e_erro_de_cota(erro) or tentativa == self.max_tentativas_429:
                    raise

                espera = _segundos_para_esperar(erro, self.espera_429, tentativa)
                if self.verboso:
                    print(
                        f"   [LLM] Limite de requisicoes atingido (429). Aguardando "
                        f"{espera:.0f}s e tentando de novo "
                        f"(tentativa {tentativa}/{self.max_tentativas_429 - 1})..."
                    )
                time.sleep(espera)

    def gerar_texto(self, instrucao_de_sistema: str, prompt: str) -> str:
        """
        Gera uma resposta de texto simples (sem ferramentas).

        Parâmetros
        ----------
        instrucao_de_sistema : str
            O "papel" do agente — define quem ele é e como deve se comportar.
        prompt : str
            A mensagem concreta da vez (o problema, o passo, o que verificar...).
        """
        config = types.GenerateContentConfig(system_instruction=instrucao_de_sistema)
        resposta = self.gerar(prompt, config)
        return (resposta.text or "").strip()

    # ------------------------------------------------------------------ #
    # Apoio interno
    # ------------------------------------------------------------------ #
    def _aguardar_intervalo(self) -> None:
        """Dorme o necessário para respeitar o intervalo mínimo entre chamadas."""
        if self.delay <= 0:
            return
        decorrido = time.monotonic() - self._ultimo_instante
        restante = self.delay - decorrido
        if restante > 0:
            time.sleep(restante)


# --------------------------------------------------------------------------- #
# Funções auxiliares de tratamento do erro 429
# --------------------------------------------------------------------------- #
def _e_erro_de_cota(erro: Exception) -> bool:
    """Detecta se a exceção é um erro de limite de requisições (HTTP 429)."""
    if getattr(erro, "code", None) == 429:
        return True
    texto = str(erro).upper()
    return "429" in texto or "RESOURCE_EXHAUSTED" in texto


def _segundos_para_esperar(erro: Exception, espera_base: float, tentativa: int) -> float:
    """
    Decide quantos segundos esperar antes de tentar de novo após um 429.

    Estratégia:
      1) Se a mensagem de erro trouxer um tempo sugerido pela API (campo
         'retryDelay', ex.: "retryDelay': '34s'"), respeitamos esse valor (+1s
         de folga).
      2) Caso contrário, usamos backoff exponencial a partir da espera-base,
         limitado a 60s para não travar o programa por tempo demais.
    """
    correspondencia = re.search(
        r"retry[\-_ ]?delay['\"]?\s*[:=]\s*['\"]?(\d+)", str(erro), re.IGNORECASE
    )
    if correspondencia:
        return float(correspondencia.group(1)) + 1.0

    return min(espera_base * (2 ** (tentativa - 1)), 60.0)


# --------------------------------------------------------------------------- #
# Fábrica que lê a configuração do ambiente (.env)
# --------------------------------------------------------------------------- #
def criar_cliente_do_ambiente(verboso: bool = True) -> ClienteLLM:
    """
    Cria um ClienteLLM lendo chave, modelo e parâmetros de cota das variáveis de
    ambiente. Espera que o .env já tenha sido carregado (ver main.py).

    Variáveis lidas (todas opcionais, exceto a chave):
      - GEMINI_API_KEY            (obrigatória)
      - GEMINI_MODEL              (padrão: gemini-2.5-flash-lite)
      - GEMINI_DELAY_SEGUNDOS     (padrão: 2.0)  intervalo mínimo entre chamadas
      - GEMINI_MAX_TENTATIVAS_429 (padrão: 5)    retries ao tomar 429
      - GEMINI_ESPERA_429_SEGUNDOS(padrão: 20.0) espera-base do backoff
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "cole_sua_chave_aqui":
        raise RuntimeError(
            "Chave da API não encontrada. Copie .env.example para .env e "
            "preencha GEMINI_API_KEY com sua chave do Google AI Studio."
        )

    modelo = os.getenv("GEMINI_MODEL", MODELO_PADRAO)
    delay = _ler_float_do_ambiente("GEMINI_DELAY_SEGUNDOS", DELAY_PADRAO)
    max_tentativas_429 = _ler_int_do_ambiente("GEMINI_MAX_TENTATIVAS_429", MAX_TENTATIVAS_429_PADRAO)
    espera_429 = _ler_float_do_ambiente("GEMINI_ESPERA_429_SEGUNDOS", ESPERA_429_PADRAO)

    return ClienteLLM(
        api_key=api_key,
        modelo=modelo,
        delay=delay,
        max_tentativas_429=max_tentativas_429,
        espera_429=espera_429,
        verboso=verboso,
    )


def _ler_float_do_ambiente(nome: str, padrao: float) -> float:
    """Lê uma variável de ambiente como float; usa o padrão se faltar ou for inválida."""
    valor = os.getenv(nome)
    if valor is None:
        return padrao
    try:
        return float(valor)
    except ValueError:
        return padrao


def _ler_int_do_ambiente(nome: str, padrao: int) -> int:
    """Lê uma variável de ambiente como int; usa o padrão se faltar ou for inválida."""
    valor = os.getenv(nome)
    if valor is None:
        return padrao
    try:
        return int(valor)
    except ValueError:
        return padrao
