# Sistema Multiagente — Planejador · Executor · Verificador

Um sistema **multiagente** em Python no qual **três agentes de IA especializados
colaboram** para resolver um problema dado pelo usuário. Cada agente tem um papel
único e bem definido; um **orquestrador** central coordena a conversa entre eles
num ciclo de **planejar → executar → verificar → (repetir se preciso)**.

Construído com a **API gratuita do Google Gemini**. Projeto educacional / de
portfólio acadêmico, com foco em **clareza de arquitetura** e **separação de
responsabilidades** — os pilares de qualquer sistema multiagente.

---

## Índice

- [O que é um sistema multiagente?](#o-que-é-um-sistema-multiagente)
- [A arquitetura Planejador-Executor-Verificador](#a-arquitetura-planejador-executor-verificador)
- [Diagrama do fluxo](#diagrama-do-fluxo)
- [Por que essa separação melhora o resultado?](#por-que-essa-separação-melhora-o-resultado)
- [Funcionalidades](#funcionalidades)
- [Tecnologias](#tecnologias)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Instalação](#instalação)
- [Como rodar](#como-rodar)
- [Exemplo de execução](#exemplo-de-execução)
- [Como estender](#como-estender)
- [Testes](#testes)
- [Limitações e aprendizados](#limitações-e-aprendizados)
- [Trabalho futuro](#trabalho-futuro)

---

## O que é um sistema multiagente?

Um **agente** de IA é um programa que recebe um objetivo, **raciocina** sobre ele
e **age** para alcançá-lo — muitas vezes usando **ferramentas** (calculadora,
busca, acesso a dados) para interagir com o mundo real, em vez de só "responder
de cabeça".

Um **sistema multiagente** (MAS, de *Multi-Agent System*) vai além: em vez de um
único agente tentando dar conta de tudo, **vários agentes especializados
colaboram**, cada um responsável por uma parte do trabalho. Eles se comunicam,
trocam resultados e, juntos, resolvem problemas que seriam difíceis para um
agente solitário.

A inspiração é a forma como **equipes humanas** trabalham: numa empresa, quem
*planeja* a estratégia, quem *executa* as tarefas e quem *revisa* a qualidade
costumam ser pessoas diferentes — e o resultado fica melhor justamente por isso.
Este projeto traz essa ideia para a IA.

---

## A arquitetura Planejador-Executor-Verificador

Este sistema implementa um padrão clássico de colaboração entre agentes, dividido
em três papéis:

### 1. 🧭 PLANEJADOR (`agentes/planejador.py`)
Recebe o problema do usuário e o **decompõe em uma lista de passos** claros,
pequenos e ordenados. Ele **não resolve** o problema — apenas traça a estratégia.
Pensar antes de agir evita que o sistema "saia fazendo" sem rumo.

### 2. 🛠️ EXECUTOR (`agentes/executor.py`)
Pega o plano e **executa um passo de cada vez**. É o único agente com acesso a
**ferramentas** (*tool use*): a cada passo, ele decide sozinho se precisa da
**calculadora**, da **data/hora atual**, da **análise de texto** ou do **cálculo
com datas** (diferença em dias / dias restantes) — e as usa.
Ao final, **sintetiza** os resultados parciais numa resposta única.

### 3. ✅ VERIFICADOR (`agentes/verificador.py`)
É o **controle de qualidade**. Recebe o problema original e a resposta final e
julga, de forma crítica, se ela **resolve mesmo** o problema.
- Se **aprova**, o sistema entrega a resposta ao usuário.
- Se **reprova**, devolve um **feedback** explicando o que está errado. Esse
  feedback volta ao Planejador, que cria um plano melhor e o ciclo recomeça —
  até um **limite máximo de tentativas** (para evitar loop infinito).

### 🎯 ORQUESTRADOR (`nucleo/orquestrador.py`)
Não resolve o problema: ele **coordena**. É o maestro que chama cada agente na
ordem certa, repassa as mensagens entre eles e gerencia o ciclo de tentativas.

---

## Diagrama do fluxo

```
                          PROBLEMA DO USUÁRIO
                                   |
                                   v
        +==================================================+
        |               ORQUESTRADOR (maestro)             |
        |        coordena o ciclo e conta as tentativas    |
        +==================================================+
                                   |
              (tentativa N, com feedback da anterior)
                                   |
                                   v
                    +-----------------------------+
                    |        PLANEJADOR           |
                    |  decompõe em passos 1..n    |
                    +-----------------------------+
                                   |
                          plano (lista de passos)
                                   v
                    +-----------------------------+
                    |          EXECUTOR           |
                    |  executa passo a passo      |
                    |  usa ferramentas:           |
                    |   [calculadora]             |
                    |   [data_hora_atual]         |
                    |   [analisar_texto]          |
                    |   [calcular_datas]          |
                    +-----------------------------+
                                   |
                           resposta final
                                   v
                    +-----------------------------+
                    |        VERIFICADOR          |
                    |  a resposta resolve mesmo?  |
                    +-----------------------------+
                          |                  |
                 REPROVADO|                  |APROVADO
                 (+ feedback)                |
                          |                  v
                          |        +===================+
                          |        |  RESPOSTA FINAL   |
                          |        |    AO USUÁRIO     |
                          |        +===================+
                          |
                          +---> volta ao PLANEJADOR
                                (replaneja usando o feedback,
                                 até o limite de tentativas)
```

---

## Por que essa separação melhora o resultado?

Poderíamos pedir a um único agente: *"resolva isso e verifique você mesmo"*. Na
prática, separar os papéis entrega resultados melhores. Por quê?

- **Foco (uma responsabilidade por agente).** Cada agente recebe um *system
  prompt* enxuto e específico. Um prompt focado produz respostas melhores do que
  um prompt gigante tentando fazer o agente ser planejador, executor e revisor ao
  mesmo tempo.
- **Revisão independente reduz erros.** Quem produz uma resposta tende a não
  enxergar o próprio erro (viés de confirmação). Um Verificador com "olhar
  externo" pega falhas que o Executor deixaria passar.
- **Ciclo de feedback = melhora iterativa.** Quando o Verificador reprova, o
  feedback dele torna o próximo plano melhor. O sistema **se autocorrige** em vez
  de entregar a primeira resposta que aparecer.
- **Decompor reduz a complexidade.** Quebrar um problema grande em passos pequenos
  (Planejador) e resolvê-los um a um (Executor) é mais confiável do que tentar
  acertar tudo de uma vez.
- **Manutenção e extensibilidade.** Com papéis isolados em módulos separados, dá
  para melhorar um agente sem tocar nos outros, e adicionar ferramentas sem mexer
  na lógica dos agentes.

> Em resumo: **dividir para conquistar**, com um revisor crítico no fim e um ciclo
> que aprende com os próprios erros.

---

## Funcionalidades

- ✅ **Três agentes especializados** (Planejador, Executor, Verificador), cada um
  em seu próprio módulo, com papel (system prompt) bem definido.
- ✅ **Orquestrador central** que gerencia o ciclo planejar → executar → verificar.
- ✅ **Ciclo de auto-correção** com feedback do Verificador e **limite de
  tentativas** (sem loop infinito).
- ✅ **Tool use**: o Executor usa ferramentas reais (calculadora segura,
  data/hora, análise de texto e cálculo com datas) decidindo sozinho quando cada
  uma é útil.
- ✅ **Suíte de testes** com 45 testes unitários (pytest) cobrindo as ferramentas
  e o parser, sem depender da API.
- ✅ **Modo verboso didático**: o terminal mostra o que cada agente está
  "pensando" e fazendo, deixando a colaboração visível.
- ✅ **Ferramentas extensíveis** por um sistema de registro com decorador — criar
  uma ferramenta nova não exige mudar o código dos agentes.
- ✅ **Chave de API protegida** em `.env` (fora do versionamento via `.gitignore`).

---

## Tecnologias

| Tecnologia | Para que serve |
|---|---|
| **Python 3.10+** | Linguagem do projeto |
| **Google Gemini** (`google-genai`) | Modelo de linguagem que dá "cérebro" aos agentes (API gratuita) |
| **python-dotenv** | Lê a chave da API do arquivo `.env` com segurança |
| **Function calling / Tool use** | Permite ao Executor chamar ferramentas Python |

> Usa o pacote oficial **`google-genai`** (o SDK novo/atual do Gemini) e, por
> padrão, o modelo gratuito **`gemini-2.5-flash-lite`** — escolhido por ter um
> limite de requisições mais alto no free tier, já que o sistema faz várias
> chamadas em sequência.

### Limite de requisições (free tier) e como o sistema lida com isso

Como os três agentes disparam várias chamadas seguidas, o free tier do Gemini
(poucas requisições por minuto) pode retornar o erro **429 RESOURCE_EXHAUSTED**.
O sistema trata isso de duas formas, **sem quebrar**:

- **Throttle:** respeita um intervalo mínimo entre chamadas (`GEMINI_DELAY_SEGUNDOS`).
- **Retry automático com backoff:** ao tomar 429, espera e tenta de novo. Se a
  própria API sugerir um tempo de espera, ele é respeitado; senão, a espera cresce
  exponencialmente (até um teto).

Tudo é configurável pelo `.env` (todas opcionais):

| Variável | Padrão | O que faz |
|---|---|---|
| `GEMINI_MODEL` | `gemini-2.5-flash-lite` | Modelo usado |
| `GEMINI_DELAY_SEGUNDOS` | `2.0` | Intervalo mínimo entre chamadas à API |
| `GEMINI_MAX_TENTATIVAS_429` | `5` | Quantas vezes tentar de novo no erro 429 |
| `GEMINI_ESPERA_429_SEGUNDOS` | `20.0` | Espera-base do backoff ao tomar 429 |

> Ainda tomando 429? Aumente `GEMINI_DELAY_SEGUNDOS` (ex.: para `4` ou `6`).

---

## Estrutura do projeto

```
sistema-multiagente/
│
├── main.py                  # Ponto de entrada: CLI que conversa com o usuário
│
├── nucleo/                  # Infraestrutura compartilhada (não é agente)
│   ├── __init__.py
│   ├── llm.py               # Única ponte com a API Gemini (cliente compartilhado)
│   ├── orquestrador.py      # O maestro: coordena o ciclo entre os 3 agentes
│   └── util.py              # Impressão do modo verboso + parsing robusto de JSON
│
├── agentes/                 # Os três agentes especializados
│   ├── __init__.py
│   ├── base.py              # AgenteBase: papel + comportamento comum a todos
│   ├── planejador.py        # PLANEJADOR  — decompõe o problema em passos
│   ├── executor.py          # EXECUTOR    — executa os passos (com ferramentas)
│   └── verificador.py       # VERIFICADOR — aprova ou pede nova tentativa
│
├── ferramentas/             # Ferramentas (tool use) — reaproveitadas e extensíveis
│   ├── __init__.py
│   ├── registro.py          # Registro central de ferramentas (decorador @registrar)
│   ├── calculadora.py       # Avalia expressões matemáticas com segurança (AST)
│   ├── data_hora.py         # Data e hora atuais do sistema
│   ├── texto.py             # Contagem/busca em textos
│   └── calculo_datas.py     # Diferença de dias entre datas e dias restantes
│
├── tests/                   # Testes unitários (pytest) — só lógica pura, sem API
│   ├── test_calculadora.py
│   ├── test_calculo_datas.py
│   ├── test_texto.py
│   └── test_extrair_json.py
│
├── requirements.txt         # Dependências do projeto (inclui pytest)
├── pytest.ini               # Configuração dos testes (faz "pytest" rodar direto)
├── .env.example             # Modelo de configuração (copie para .env)
├── .gitignore               # Garante que o .env (chave real) não vá ao Git
└── README.md                # Este arquivo
```

**Por que essa divisão de pastas?** `agentes/` contém *quem pensa* (cada agente e
seu papel), `nucleo/` contém *a infraestrutura* (acesso ao modelo, coordenação e
utilidades) e `ferramentas/` contém *as ações no mundo real*. Essa separação
física no disco espelha a separação de responsabilidades do sistema.

---

## Instalação

> Pré-requisito: **Python 3.10 ou superior** instalado.

**1. Entre na pasta do projeto**
```powershell
cd sistema-multiagente
```

**2. (Recomendado) Crie e ative um ambiente virtual**
```powershell
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1
```
```bash
# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

**3. Instale as dependências**
```powershell
pip install -r requirements.txt
```

**4. Configure a sua chave da API do Gemini**
```powershell
# Windows (PowerShell)
Copy-Item .env.example .env
```
```bash
# Linux / macOS
cp .env.example .env
```
Depois, abra o arquivo `.env` e cole a sua chave no lugar de `cole_sua_chave_aqui`.
Pegue uma **chave gratuita** em: https://aistudio.google.com/app/apikey

> 🔒 O arquivo `.env` está no `.gitignore` e **nunca** será enviado ao GitHub.

---

## Como rodar

Com o ambiente ativado e o `.env` configurado:

```powershell
python main.py
```

Digite o seu problema quando solicitado. Para sair, digite `sair` (ou `Ctrl+C`).

**Problemas que combinam bem com este sistema** (envolvem passos + ferramentas):
- *"Quanto é 15% de 240, e some o resultado com 30?"*
- *"Conte quantas palavras tem o texto 'a inteligência artificial muda tudo' e
  multiplique por 3."*
- *"Que dia é hoje? E quanto é 2 elevado a 10?"*

---

## Exemplo de execução

Para o problema *"Quantos dias faltam para o fim do ano? E quanto é 15% desse
número?"*, a saída resumida do modo verboso fica assim (os valores de dias
variam conforme o dia em que você roda):

```
================================================================
  TENTATIVA 1 de 3
================================================================

----------------------------------------------------------------
  Fase 1 — PLANEJAMENTO
----------------------------------------------------------------
[PLANEJADOR] Analisando o problema e montando um plano...
[PLANEJADOR] Plano criado com 2 passo(s):
   [PLANEJADOR] 1. Descobrir quantos dias faltam de hoje até 31/12 deste ano.
   [PLANEJADOR] 2. Calcular 15% desse número de dias.

----------------------------------------------------------------
  Fase 2 — EXECUÇÃO
----------------------------------------------------------------
[EXECUTOR] Tenho ferramentas: calculadora, data_hora_atual, analisar_texto, calcular_datas.
[EXECUTOR] Passo 1/2: Descobrir quantos dias faltam de hoje até 31/12 deste ano.
   [EXECUTOR] -> usando ferramenta 'calcular_datas' com {'operacao': 'dias_restantes', 'data_final': '31/12'}
   [EXECUTOR] -> resultado: Faltam 185 dia(s) de 29/06/2026 até 31/12/2026.
[EXECUTOR] Passo 2/2: Calcular 15% desse número de dias.
   [EXECUTOR] -> usando ferramenta 'calculadora' com {'expressao': '185 * 0.15'}
   [EXECUTOR] -> resultado: O resultado de '185 * 0.15' é 27.75.
[EXECUTOR] Consolidando a resposta final...

----------------------------------------------------------------
  Fase 3 — VERIFICAÇÃO
----------------------------------------------------------------
[VERIFICADOR] Avaliando criticamente a resposta final...
[VERIFICADOR] Veredito: APROVADO. O número de dias e o cálculo de 15% estão corretos.

================================================================
  PROBLEMA RESOLVIDO (aprovado pelo verificador)
================================================================

================================================================
  RESPOSTA FINAL AO USUÁRIO
================================================================
Faltam 185 dias para o fim do ano, e 15% desse número é 27,75.
```

> Repare que o Executor escolheu sozinho a ferramenta certa para cada passo:
> `calcular_datas` para a parte de datas e `calculadora` para a porcentagem.

---

## Como estender

**Adicionar uma ferramenta nova** (o Executor passa a usá-la automaticamente):

1. Crie um arquivo em `ferramentas/`, por exemplo `clima.py`.
2. Escreva sua função e a decore com `@registrar({...})`, descrevendo nome,
   descrição e parâmetros (a descrição é o que o modelo lê para decidir usá-la).
3. Adicione `from . import clima` em `ferramentas/__init__.py`.

Pronto — nenhuma linha dos agentes precisa mudar. Esse desacoplamento é
intencional e é uma boa prática de sistemas de agentes.

**Ajustar o comportamento dos agentes:** edite o *papel* (system prompt) no topo
de cada arquivo em `agentes/`. **Mudar o número de tentativas:** altere
`MAX_TENTATIVAS` em `nucleo/orquestrador.py`.

---

## Testes

O projeto inclui **45 testes unitários** (com **pytest**) que cobrem a **lógica
pura** das ferramentas e do parser de JSON. Eles **não fazem nenhuma chamada à
API do Gemini** — por isso rodam offline, em milissegundos, e são determinísticos
(ideais para integração contínua).

O que é coberto:

| Arquivo de teste | Cobre |
|---|---|
| `tests/test_calculadora.py` | Operações corretas e **rejeição de expressões inseguras** (sem `eval`) |
| `tests/test_calculo_datas.py` | Diferença de dias, dias restantes, formatos variados e casos de erro |
| `tests/test_texto.py` | Contagem de palavras/caracteres e busca (inclusive sem diferenciar maiúsculas) |
| `tests/test_extrair_json.py` | Parser robusto de JSON: blocos de código, texto em volta e entradas inválidas |

Os **agentes** e o **acesso ao LLM** não são testados aqui de propósito: isso
exigiria a API (rede, chave, cota) e tornaria os testes lentos e não
determinísticos. A fronteira é clara — testamos o que é **lógica determinística
nossa**, não o comportamento do modelo.

Para rodar (com o ambiente virtual ativado):

```bash
pytest
```

Atalhos úteis: `pytest tests/test_calculadora.py` roda um arquivo só; `pytest -x`
para no primeiro erro.

---

## Limitações e aprendizados

Construir este sistema deixou claras algumas limitações reais — não de
implementação, mas **de design de sistemas multiagentes**. Registrá-las faz parte
do valor do projeto.

- **Custo em chamadas de API.** Um sistema multiagente é "conversador": cada
  problema dispara várias chamadas ao modelo (planejar + um ou mais passos de
  execução + verificar, vezes o número de tentativas). No **free tier** do Gemini
  isso esbarra rápido no limite de requisições por minuto (erro `429
  RESOURCE_EXHAUSTED`). **Mitigação adotada:** throttle (intervalo mínimo entre
  chamadas) e retry automático com backoff exponencial, respeitando o tempo de
  espera sugerido pela própria API. Isso resolve o limite *por minuto*, mas não o
  fato de que **mais agentes = mais chamadas** — um trade-off inerente da
  arquitetura.

- **O Verificador não tem ferramentas — e isso o torna falível em aritmética.**
  Hoje o Verificador avalia a resposta final "de cabeça", usando apenas o
  raciocínio do LLM. Como modelos de linguagem **erram contas** com alguma
  frequência, ele pode tanto **reprovar uma resposta correta** quanto **aprovar
  uma errada** — justamente em problemas numéricos, em que o Executor (que *tem*
  calculadora) tende a estar certo. É uma limitação **conhecida e de design**: o
  revisor é menos capaz que o executor naquilo que mais importa verificar. Um
  verificador sem as mesmas ferramentas do executor é um revisor parcial.

- **A verificação por LLM é subjetiva.** Sem um critério objetivo (testes,
  ferramentas, ground truth), o veredito depende do "julgamento" do modelo, que
  varia entre execuções. O ciclo de feedback ajuda, mas não garante convergência.

Nenhum desses pontos está escondido no código: o limite de tentativas existe
exatamente para que essas incertezas não virem loop infinito, e as mitigações de
cota são explícitas e configuráveis. São **direções de trabalho futuro**, não
defeitos varridos para baixo do tapete.

---

## Trabalho futuro

- **Dar ferramentas ao Verificador.** Permitir que ele recalcule com a
  calculadora e confira datas com a ferramenta de datas, em vez de "conferir de
  cabeça". A hipótese é que um verificador *com* ferramentas erre muito menos em
  problemas numéricos — fechando a lacuna descrita nas limitações.

- **Otimizar o número de chamadas de API.** Estratégias possíveis: executar
  passos independentes numa só chamada, mesclar a etapa de síntese com o último
  passo, ou pular a verificação em problemas triviais. Objetivo: manter a
  qualidade gastando menos cota.

- **Investigar experimentalmente o impacto do Verificador.** Medir, com um
  conjunto de problemas de resposta conhecida, se a presença do Verificador
  **melhora ou piora** a taxa de acerto — e em quais tipos de problema. Essa é uma
  pergunta de **pesquisa**: agentes verificadores nem sempre ajudam, e quantificar
  isso (com e sem ferramentas, variando o número de tentativas) conecta o projeto
  diretamente ao estudo acadêmico de sistemas multiagentes.

---

### Contexto acadêmico

Este é o segundo projeto de uma trilha de estudos em IA, com foco em **sistemas
multiagentes** (área de interesse para mestrado). O primeiro projeto explorou um
**agente único com tool use**; este avança para a **colaboração entre múltiplos
agentes** com papéis especializados e um ciclo de verificação e auto-correção.
