# 🛠️ Compilador LALG & Máquina Virtual MEPA

Este projeto consiste em um **compilador completo e ambiente de execução interativo** para a linguagem de programação **LALG** (um subconjunto acadêmico baseado em Pascal Simplificado)[cite: 8, 9, 25, 26]. 

O sistema é capaz de realizar todas as fases do processo de compilação — desde a **análise léxica** até a **geração de código intermediário** — e conta com um **interpretador gráfico em tempo de execução** para a máquina virtual **MEPA** (Máquina de Execução para Pascal)[cite: 8, 25, 26, 27].

---

## 🚀 Funcionalidades

- **Análise Léxica (`Lexer.py`):**
  - Reconhecimento de tokens, identificadores (com limite de tamanho de até 10 caracteres), palavras reservadas, delimitadores e literais[cite: 9, 28].
  - Suporte a comentários de linha única (`//`) e comentários em bloco multilinha (`{ ... }`)[cite: 9, 28].
  - Detecção de inconsistências lexicais (`MISMATCH`)[cite: 28].

- **Análise Sintática e Árvore Abstrata (`Parser.py` & `Tree.py`):**
  - Analisador descendente recursivo guiado pela gramática da linguagem[cite: 8, 29].
  - Construção dinâmica da Árvore de Sintaxe Abstrata (AST)[cite: 29, 32].
  - Mecanismo de recuperação de erros baseado em conjuntos de sincronização[cite: 29].

- **Tabela de Símbolos e Análise Semântica (`Symbol_table.py`):**
  - Gerenciamento de escopo por pilha e nível léxico[cite: 31].
  - Cálculo e mapeamento do **endereço relativo de memória (`end_rel`)** para cada variável declarada[cite: 8, 31].
  - Checagem de compatibilidade de tipos em operações e atribuições[cite: 29].
  - Verificação semântica de identificadores não declarados, duplicados ou declarados e não utilizados[cite: 29].

- **Geração de Código Intermediário MEPA (`Code_generation.py`):**
  - Tradução *Ad hoc* dirigida pela sintaxe para conjuntos de instruções em assembly virtual da MEPA (`INPP`, `AMEM`, `CRVL`, `CRCT`, `ARMZ`, `SOMA`, `SUBT`, `MULT`, `DIVI`, `CMME`, `CMMA`, `DSVF`, `DSVS`, `LEIT`, `IMPR`, `PARA`, etc.)[cite: 8, 24, 27, 29].
  - *Regra de Restrição LALG:* A geração de código é habilitada exclusivamente para programas sem declaração de procedimentos[cite: 8, 25, 29].

- **Máquina Virtual e Interpretador MEPA (`Interpreter.py`):**
  - Simulador do ciclo da CPU virtual com registradores de contexto: $C$ (Vetor de Código), $D$ (Pilha de Dados) e $i$ (Program Counter).
  - Execução interativa de instruções de controle de fluxo e operações em pilha.
  - Proteção nativa contra travamentos e loops infinitos[cite: 27].

- **Interface Gráfica Interativa (`Compiler_interface.py`):**
  - Desenvolvida em Tkinter com design moderno.
  - Editor de código com numeração de linhas sincronizada[cite: 26].
  - Animação passo a passo da árvore sintática e inspeção visual da fila de tokens[cite: 26].
  - Tabelas dedicadas para exibição de Tokens, Tabela de Símbolos, Erros e Instruções MEPA[cite: 26].
  - **Terminal Flutuante MEPA:** Janela estilo console escuro para execução e entrada/saída de dados interativa (`LEIT` / `IMPR`)[cite: 8, 26, 27].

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