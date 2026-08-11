# 🛠️ Compilador LALG & Máquina Virtual MEPA

Este projeto consiste em um **compilador completo e ambiente de execução interativo** para a linguagem de programação **LALG** (um subconjunto acadêmico baseado em Pascal Simplificado).

O sistema é capaz de realizar todas as fases do processo de compilação — desde a **análise léxica** até a **geração de código intermediário** — e conta com um **interpretador gráfico em tempo de execução** para a máquina virtual **MEPA** (*Máquina de Execução para Pascal*).

---

## 🚀 Funcionalidades

### 🔤 Análise Léxica — `Lexer.py`

* Reconhecimento de tokens, identificadores (com limite de tamanho de até 10 caracteres), palavras reservadas, delimitadores e literais.
* Suporte a comentários de linha única (`//`) e comentários em bloco multilinha (`{ ... }`).
* Detecção de inconsistências léxicas (`MISMATCH`).

### 🌳 Análise Sintática e Árvore Abstrata — `Parser.py` & `Tree.py`

* Analisador descendente recursivo guiado pela gramática da linguagem.
* Construção dinâmica da Árvore de Sintaxe Abstrata (AST).
* Mecanismo de recuperação de erros baseado em conjuntos de sincronização.

### 📋 Tabela de Símbolos e Análise Semântica — `Symbol_table.py`

* Gerenciamento de escopo por pilha e nível léxico.
* Cálculo e mapeamento do **endereço relativo de memória (`end_rel`)** para cada variável declarada.
* Checagem de compatibilidade de tipos em operações e atribuições.
* Verificação semântica de:

  * Identificadores não declarados;
  * Identificadores duplicados;
  * Identificadores declarados e não utilizados.

### ⚙️ Geração de Código Intermediário MEPA — `Code_generation.py`

* Tradução *ad hoc* dirigida pela sintaxe para conjuntos de instruções em assembly virtual da MEPA:

  * `INPP`
  * `AMEM`
  * `CRVL`
  * `CRCT`
  * `ARMZ`
  * `SOMA`
  * `SUBT`
  * `MULT`
  * `DIVI`
  * `CMME`
  * `CMMA`
  * `CMIG`
  * `CMDG`
  * `DSVF`
  * `DSVS`
  * `LEIT`
  * `IMPR`
  * `PARA`
  * entre outras.

* **Regra de Restrição LALG:** a geração de código é habilitada exclusivamente para programas sem declaração de procedimentos.

### 🖥️ Máquina Virtual e Interpretador MEPA — `Interpreter.py`

* Simulação do ciclo da CPU virtual com registradores de contexto:

  * `C`: vetor de código;
  * `D`: pilha de dados;
  * `i`: *Program Counter*.

* Execução interativa de instruções de controle de fluxo e operações em pilha.

* Proteção contra travamentos e loops infinitos.

### 🎨 Interface Gráfica Interativa — `Compiler_interface.py`

* Desenvolvida em **Tkinter** com design moderno.

* Editor de código com numeração de linhas sincronizada.

* Animação passo a passo da árvore sintática.

* Inspeção visual da fila de tokens.

* Tabelas dedicadas para exibição de:

  * Tokens;
  * Tabela de Símbolos;
  * Erros;
  * Instruções MEPA.

* **Terminal Flutuante MEPA:** janela em estilo console para execução e entrada/saída de dados interativa através das instruções `LEIT` e `IMPR`.

---

## 🛠️ Estrutura do Projeto

```text
.
├── Code_generation.py    # Gerenciador da lista de instruções e rótulos MEPA
├── Compilador.py         # Módulo central de coordenação do pipeline de compilação
├── Compiler_interface.py # Interface gráfica principal do usuário (Tkinter)
├── Interpreter.py        # Interpretador / Máquina Virtual da MEPA
├── Lexer.py              # Analisador Léxico baseado em Expressões Regulares
├── Parser.py             # Analisador Sintático, Semântico e Gerador de Código
├── Style.py              # Estilização visual dos componentes Tkinter
├── Symbol_table.py       # Tabela de Símbolos e controle de escopo/endereçamento
└── Tree.py               # Estrutura de dados para os nós da árvore sintática
```

---

## 💻 Requisitos do Sistema

* **Python 3.8+**
* **Tkinter**

O Tkinter geralmente está incluído na instalação padrão do Python no Windows e macOS.

Em distribuições Linux baseadas em Debian/Ubuntu, pode ser instalado com:

```bash
sudo apt-get install python3-tk
```

---

## ⚙️ Como Executar

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/compilador-lalg.git
cd compilador-lalg
```

### 2. Execute a interface do compilador

```bash
python Compiler_interface.py
```

---

## 📖 Exemplo de Código LALG

Insira o código LALG no editor e clique em **Compilar**:

```pascal
program correto;

int a, b, c;
boolean d;

begin
    a := 2;
    b := 10;
    c := 11;
    a := b + c;

    read(a);
    write(a);

    if (a > 10) then
    begin
        b := a * 2
    end;

    while (a > 1) do
    begin
        a := a - 1
    end
end.
```

Após a compilação, acesse a aba **Geração de Código** e clique em **Executar MEPA** para abrir o terminal interativo da Máquina Virtual.

---

## 🔬 Especificação da Máquina MEPA

| Instrução | Descrição                                                                 |
| --------- | ------------------------------------------------------------------------- |
| `INPP`    | Inicializa o Programa Principal e reseta a pilha de dados.                |
| `AMEM n`  | Aloca `n` posições de memória na pilha de dados.                          |
| `CRCT k`  | Carrega a constante `k` no topo da pilha.                                 |
| `CRVL n`  | Carrega o valor armazenado no endereço relativo `n` para o topo da pilha. |
| `ARMZ n`  | Desempilha o valor do topo e armazena no endereço relativo `n`.           |
| `SOMA`    | Executa a soma entre os dois elementos no topo da pilha.                  |
| `SUBT`    | Executa a subtração entre os dois elementos no topo da pilha.             |
| `MULT`    | Executa a multiplicação entre os dois elementos no topo da pilha.         |
| `DIVI`    | Executa a divisão entre os dois elementos no topo da pilha.               |
| `CMME`    | Compara se o primeiro valor é menor que o segundo.                        |
| `CMMA`    | Compara se o primeiro valor é maior que o segundo.                        |
| `CMIG`    | Compara se os dois valores são iguais.                                    |
| `CMDG`    | Compara se os dois valores são diferentes.                                |
| `DSVS L`  | Realiza um desvio incondicional para o rótulo `L`.                        |
| `DSVF L`  | Realiza um desvio para `L` caso o valor no topo da pilha seja falso.      |
| `LEIT`    | Lê um número da entrada e coloca o valor na pilha.                        |
| `IMPR`    | Imprime o valor presente no topo da pilha.                                |
| `PARA`    | Encerra a execução do programa.                                           |

---

## 🧩 Pipeline de Compilação

O compilador segue o seguinte fluxo:

```text
Código LALG
    │
    ▼
┌───────────────┐
│ Lexer.py      │
│ Análise Léxica│
└───────┬───────┘
        │
        ▼
┌──────────────────┐
│ Parser.py        │
│ Análise Sintática│
│ + Semântica      │
└────────┬─────────┘
         │
         ├──────────────► Tree.py
         │                 AST
         │
         ├──────────────► Symbol_table.py
         │                 Tabela de Símbolos
         │
         ▼
┌──────────────────────┐
│ Code_generation.py   │
│ Geração de código    │
│ MEPA                 │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Interpreter.py       │
│ Máquina Virtual MEPA │
└──────────┬───────────┘
           │
           ▼
      Execução do
      programa LALG
```

---

## 📌 Observações

* O projeto possui caráter **acadêmico**, sendo desenvolvido para estudo dos conceitos de construção de compiladores e máquinas virtuais.
* A geração de código MEPA está integrada diretamente ao processo de análise sintática.
* A tabela de símbolos é utilizada tanto durante a análise semântica quanto durante a geração de código.
* O interpretador permite executar o código MEPA gerado sem a necessidade de uma máquina física ou compilador externo.

---

## 👨‍💻 Projeto

**Compilador LALG & Máquina Virtual MEPA**

Projeto acadêmico desenvolvido para implementação dos principais conceitos envolvidos em:

* Análise Léxica;
* Análise Sintática;
* Análise Semântica;
* Tabela de Símbolos;
* Árvore Sintática;
* Geração de Código;
* Máquinas Virtuais;
* Interpretação de código.
