import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox
import Compilador 
import Interpreter

# ================= CONFIGURAÇÃO GLOBAL =================

root = tk.Tk()
root.title("Compilador LALG")
root.geometry("1400x850")
root.configure(bg="#f4f6fb")

style = ttk.Style()
style.theme_use('clam')
style.configure("Treeview", 
                background="white", 
                foreground="#2d3436", 
                fieldbackground="white", 
                rowheight=35,
                borderwidth=0)
style.configure("Treeview.Heading", 
                background="#f1f3f9", 
                foreground="#2d3436", 
                font=("Segoe UI", 10, "bold"),
                borderwidth=0)

# ================= CORES E CONSTANTES =================

SIDEBAR_BG = "#ffffff"
CARD_BG = "#ffffff"
HOVER_BG = "#f0f4ff"  
PRIMARY = "#4a6cf7"
TEXT = "#2d3436"
BORDER = "#e3e6ef"
MISMATCH_BG = "#fE6e6e"

# ================= LÓGICA DE HOVER SINCRONIZADO =================

def on_enter(card, label_titulo, label_contador):
    card.configure(bg=HOVER_BG)
    label_titulo.configure(bg=HOVER_BG)
    label_contador.configure(bg="#dee7ff") 

def on_leave(card, label_titulo, label_contador):
    card.configure(bg=CARD_BG)
    label_titulo.configure(bg=CARD_BG)
    label_contador.configure(bg="#eef2ff")

# ================= FUNÇÃO CRIAR CARD =================

def criar_card(parent, titulo, contador, comando):
    card = tk.Frame(
        parent,
        bg=CARD_BG,
        padx=20,
        pady=15,
        highlightthickness=1,
        highlightbackground=BORDER,
        cursor="hand2"
    )
    card.pack(fill="x", padx=15, pady=8)

    titulo_label = tk.Label(
        card,
        text=titulo,
        bg=CARD_BG,
        fg=TEXT,
        font=("Segoe UI", 11, "bold")
    )
    titulo_label.pack(side="left")

    contador_label = tk.Label(
        card,
        text=contador,
        bg="#eef2ff",
        fg=PRIMARY,
        font=("Segoe UI", 9, "bold"),
        padx=12,
        pady=4
    )
    contador_label.pack(side="right")

    card.bind("<Enter>", lambda e: on_enter(card, titulo_label, contador_label))
    card.bind("<Leave>", lambda e: on_leave(card, titulo_label, contador_label))
    
    card.bind("<Button-1>", lambda e: comando())
    
    titulo_label.bind("<Button-1>", lambda e: comando())
    contador_label.bind("<Button-1>", lambda e: comando())

    return contador_label

# ================= ESTRUTURA DE LAYOUT =================

container = tk.Frame(root, bg="#f4f6fb")
container.pack(fill="both", expand=True)

sidebar = tk.Frame(container, bg=SIDEBAR_BG, width=300)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

tk.Label(
    sidebar, 
    text="COMPILADOR", 
    bg=SIDEBAR_BG, 
    fg=PRIMARY, 
    font=("Segoe UI", 16, "bold"),
    pady=40
).pack()

content = tk.Frame(container, bg="#f4f6fb")
content.pack(side="right", fill="both", expand=True, padx=25, pady=20)

# FRAMES
frame_codigo = tk.Frame(content, bg="#f4f6fb")
frame_lexico = tk.Frame(content, bg="#f4f6fb")
frame_simbolos = tk.Frame(content, bg="#f4f6fb")
frame_sintatico = tk.Frame(content, bg="#f4f6fb")
frame_semantico = tk.Frame(content, bg="#f4f6fb")
frame_geracao_codigo = tk.Frame(content, bg="#f4f6fb")

frames = [frame_codigo, frame_lexico, frame_simbolos, frame_sintatico, frame_semantico, frame_geracao_codigo]

def mostrar(frame):
    for f in frames: f.pack_forget()
    frame.pack(fill="both", expand=True)

label_linhas = criar_card(sidebar, "Código Fonte", "0 linhas", lambda: mostrar(frame_codigo))
label_tokens = criar_card(sidebar, "Análise Léxica", "0 tokens", lambda: mostrar(frame_lexico))
label_simbolos = criar_card(sidebar, "Símbolos", "0 Símbolos", lambda: mostrar(frame_simbolos))
label_erros = criar_card(sidebar, "Análise Sintática", "0 erros", lambda: mostrar(frame_sintatico))
label_semantico = criar_card(sidebar, "Análise Semântica", "0 erros", lambda: mostrar(frame_semantico))
label_geracao_codigo = criar_card(sidebar, "Geração de Código", "0 instruções", lambda: mostrar(frame_geracao_codigo))

# Variável global com instrucoes
instrucoes_mepa_globais = []

# ================= TOPBAR =================

topbar = tk.Frame(content, bg="#f4f6fb")
topbar.pack(fill="x", pady=(0, 20))

def criar_botao_topo(texto, primary=False, command=None, root=topbar):
    bg_col = PRIMARY if primary else CARD_BG
    fg_col = "white" if primary else TEXT
    
    btn = tk.Label(
        root,
        text=texto,
        bg=bg_col,
        fg=fg_col,
        font=("Segoe UI", 10, "bold"),
        padx=20,
        pady=8,
        cursor="hand2",
        highlightthickness=1 if not primary else 0,
        highlightbackground=BORDER
    )
    btn.pack(side="left", padx=5)
    
    if command:
        btn.bind("<Button-1>", lambda e: command())
    
    if not primary:
        btn.bind("<Enter>", lambda e: btn.config(bg="#f8f9fa"))
        btn.bind("<Leave>", lambda e: btn.config(bg=CARD_BG))
    else:
        btn.bind("<Enter>", lambda e: btn.config(bg="#3a5bd9"))
        btn.bind("<Leave>", lambda e: btn.config(bg=PRIMARY))
    return btn

# ================= JANELA FLUTUANTE MODERNA DO INTERPRETADOR =================

def executar_interpretador_janela_flutuante():
    if not instrucoes_mepa_globais:
        messagebox.showwarning("Aviso", "Nenhum código MEPA gerado para executar.")
        return

    if instrucoes_mepa_globais and instrucoes_mepa_globais[0].command.startswith("Code not generated"):
        messagebox.showerror("Aviso", instrucoes_mepa_globais[0].command)
        return

    # Janela Flutuante Estilo Terminal Moderno
    janela_mepa = tk.Toplevel(root)
    janela_mepa.title("Terminal MEPA — Máquina Virtual")
    janela_mepa.geometry("650x550")
    janela_mepa.configure(bg="#121212")

    # Header do Terminal
    header = tk.Frame(janela_mepa, bg="#1f1f1f", pady=8, padx=15)
    header.pack(fill="x")
    tk.Label(header, text="● ● ●", fg="#ff5f56", bg="#1f1f1f", font=("Consolas", 12, "bold")).pack(side="left")
    tk.Label(header, text="MEPA Virtual Machine", fg="#a0a0a0", bg="#1f1f1f", font=("Consolas", 10, "bold")).pack(side="right")

    # Console de Saída
    console_text = tk.Text(
        janela_mepa, 
        bg="#121212", 
        fg="#00ff66", 
        insertbackground="#00ff66",
        font=("Consolas", 11),
        bd=0, 
        padx=15, 
        pady=15
    )
    console_text.pack(fill="both", expand=True)

    # Painel de Entrada Nativizado (Sem Popup)
    frame_input = tk.Frame(janela_mepa, bg="#1f1f1f", padx=10, pady=8)
    frame_input.pack(fill="x")

    lbl_prompt = tk.Label(frame_input, text="Entrada [LEIT]:", bg="#1f1f1f", fg="#38bdf8", font=("Consolas", 10, "bold"))
    lbl_prompt.pack(side="left", padx=(0, 5))

    entry_val = tk.Entry(frame_input, bg="#2d2d2d", fg="#ffffff", insertbackground="white", font=("Consolas", 11), bd=0, relief="flat")
    entry_val.pack(side="left", fill="x", expand=True, padx=5)
    entry_val.config(state="disabled")

    btn_enviar = tk.Button(frame_input, text="Enviar", bg=PRIMARY, fg="white", font=("Consolas", 9, "bold"), bd=0, padx=15, cursor="hand2")
    btn_enviar.pack(side="right")
    btn_enviar.config(state="disabled")

    # Lógica de Sincronização de Entrada
    input_wait_var = tk.IntVar(value=0)

    def solicitar_entrada():
        console_text.insert(tk.END, "\n[Aguardando entrada de número inteiro...]\n", "prompt")
        console_text.tag_config("prompt", foreground="#eab308")
        console_text.see(tk.END)

        entry_val.config(state="normal")
        btn_enviar.config(state="normal")
        entry_val.focus_set()

        janela_mepa.wait_variable(input_wait_var)

        try:
            val = int(entry_val.get())
        except ValueError:
            val = 0
            
        console_text.insert(tk.END, f"> LIDO: {val}\n", "lido")
        console_text.tag_config("lido", foreground="#38bdf8")

        entry_val.delete(0, tk.END)
        entry_val.config(state="disabled")
        btn_enviar.config(state="disabled")
        return val

    def enviar_click(event=None):
        input_wait_var.set(1)

    btn_enviar.config(command=enviar_click)
    entry_val.bind("<Return>", enviar_click)

    def saida_mepa(texto):
        console_text.insert(tk.END, f"{texto}\n", "saida")
        console_text.tag_config("saida", foreground="#00ff66", font=("Consolas", 11, "bold"))
        console_text.see(tk.END)
        janela_mepa.update()

    def rodar():
        console_text.insert(tk.END, "Iniciando execução da MEPA...\n--------------------------------\n")
        try:
            interpreter = Interpreter.Interpreter(
                instructions=instrucoes_mepa_globais,
                input_callback=solicitar_entrada,
                output_callback=saida_mepa
            )
            interpreter.run()
        except Exception as e:
            console_text.insert(tk.END, f"\n[ERRO DE EXECUÇÃO]: {e}\n", "erro")
            console_text.tag_config("erro", foreground="#ef4444")

    janela_mepa.after(100, rodar)

btn_exec_mepa = criar_botao_topo("Executar MEPA", primary=False, command=executar_interpretador_janela_flutuante)

def compilar():
    global instrucoes_mepa_globais
    mismatchs = []

    codigo = text_area.get("1.0", "end-1c")

    compilador = Compilador.Compilador()
    compilador.tokens = list(compilador.lexer.analise(codigo))
    tokens = compilador.tokens

    label_tokens.config(text=f"{len(tokens)} tokens")

    for i in tabela_lexica.get_children(): tabela_lexica.delete(i)
    for i in tabela_erros.get_children(): tabela_erros.delete(i)
    
    for tok in tokens:
        if tok.type not in {"MISMATCH", "MISMATCH_numero_inteiro", "MISMATCH_identificador", "comentario_bloco_incompleto"}:
            tabela_lexica.insert("", "end", values=(tok.type, tok.lexeme, tok.line, tok.col_start, tok.col_end))
        else:
            mismatchs.append(tok)
    
    for erro in mismatchs:
        tabela_erros.insert("", "end", values=(erro.lexeme, erro.line, erro.col_start, erro.col_end), tags=("mismatch",))

    try:
        symbols, errors, semantic_errors, treeNode, code_generator = compilador.compile(codigo)

        instrucoes_mepa_globais = code_generator.instructions
        
        for i in tabela_simbolos.get_children(): tabela_simbolos.delete(i)
        for i in tabela_erros_sintatico.get_children(): tabela_erros_sintatico.delete(i)
        for i in tree_sintatica.get_children(): tree_sintatica.delete(i)
        for i in tabela_erros_semantico.get_children(): tabela_erros_semantico.delete(i)
        for i in tabela_geracao_codigo.get_children(): tabela_geracao_codigo.delete(i)
        
        animacao_estado["passos"] = []
        animacao_estado["indice"] = 0
        animacao_estado["tokens_texto"] = [t.lexeme for t in tokens if t.type not in ('comentario_bloco', 'comentario_linha', 'SKIP', 'NEWLINE', 'comentario_bloco_incompleto')]
        atualizar_texto_fila()

        label_simbolos.config(text=f"{len(symbols.symbols)} símbolos")
        for sym in symbols.symbols:
            tabela_simbolos.insert("", "end", values=(sym.name, sym.type, sym.category, sym.value, sym.passed_as, sym.used, sym.lexical_level, sym.scope, getattr(sym, 'end_rel', '-')))

        label_erros.config(text=f"{len(errors)} erros")
        for err in errors:
            tabela_erros_sintatico.insert("", "end", values=(err["message"], err["line"], err["col"]))

        label_semantico.config(text=f"{len(semantic_errors)} erros")
        for err in semantic_errors:
            tabela_erros_semantico.insert("", "end", values=(err["message"], err["line"], err["col"]))

        mapear_arvore_para_passos(treeNode)
        
        if animacao_estado["passos"]:
            executar_passo()

        instructions = code_generator.instructions
        label_geracao_codigo.config(text=f"{len(instructions)} inst.")
        for inst in instructions:
            lbl = inst.label if inst.label else ""
            a1 = inst.arg1 if inst.arg1 is not None else ""
            a2 = inst.arg2 if inst.arg2 is not None else ""
            tabela_geracao_codigo.insert("", "end", values=(lbl, inst.command, a1, a2))

    except SyntaxError as erro:
        label_erros.config(text="1 erro")
        print("Erro sintático:", erro)

    mostrar(frame_lexico)

def novo():
    global instrucoes_mepa_globais
    instrucoes_mepa_globais = []
    text_area.delete("1.0", "end")
    label_linhas.config(text="0 linhas")
    label_tokens.config(text="0 tokens")
    label_erros.config(text="0 erros")
    label_simbolos.config(text="0 símbolos")
    label_semantico.config(text="0 erros")
    label_geracao_codigo.config(text="0 instruções")

    for i in tabela_erros_sintatico.get_children(): tabela_erros_sintatico.delete(i)
    for i in tabela_erros_semantico.get_children(): tabela_erros_semantico.delete(i)
    for i in tabela_simbolos.get_children(): tabela_simbolos.delete(i)
    for i in tabela_lexica.get_children(): tabela_lexica.delete(i)
    for i in tabela_geracao_codigo.get_children(): tabela_geracao_codigo.delete(i)

    mostrar(frame_codigo)

criar_botao_topo("Novo", command=novo)

def import_text():
    arquivo = filedialog.askopenfilename(
        title="Selecionar arquivo",
        filetypes=[("Arquivos de Texto", "*.txt")]
    )

    if arquivo:
        try:
            with open(arquivo, "r", encoding="utf-8") as f:
                conteudo = f.read()

            text_area.delete("1.0", tk.END)
            text_area.insert(tk.END, conteudo)
            atualizar_contadores()
            mostrar(frame_codigo)

        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível abrir o arquivo.\n{e}")

criar_botao_topo("Abrir", command=import_text)

btn_run = criar_botao_topo("Compilar", primary=True, command=compilar)
btn_run.pack(side="right")

# ================= EDITOR =================
editor_container = tk.Frame(frame_codigo, bg="white", highlightthickness=1, highlightbackground=BORDER)
editor_container.pack(fill="both", expand=True)

editor_inner = tk.Frame(editor_container, bg="white")
editor_inner.pack(fill="both", expand=True)

line_numbers = tk.Text(
    editor_inner,
    width=4,
    padx=5,
    pady=20, 
    takefocus=0,
    border=0,
    background="#f1f3f9",
    state="disabled",
    font=("Consolas", 12),
    wrap="none" 
)
line_numbers.pack(side="left", fill="y")

text_area = tk.Text(
    editor_inner,
    font=("Consolas", 12),
    bd=0,
    padx=10,
    pady=20,
    insertbackground=PRIMARY,
    selectbackground="#dbe4ff",
    undo=True,
    wrap="none"
)
text_area.pack(side="right", fill="both", expand=True)

def atualizar_linhas(event=None):
    line_numbers.config(state="normal")
    line_numbers.delete("1.0", "end")
    total_linhas = int(text_area.index('end-1c').split('.')[0])
    linhas_texto = "\n".join(str(i) for i in range(1, total_linhas + 1))
    line_numbers.insert("1.0", linhas_texto)
    line_numbers.config(state="disabled")
    line_numbers.yview_moveto(text_area.yview()[0])

def atualizar_contadores(event=None):
    linhas = int(text_area.index('end-1c').split('.')[0])
    label_linhas.config(text=f"{linhas} linhas")

def ao_modificar_texto(event=None):
    atualizar_linhas()
    atualizar_contadores()

def sincronizar_scroll(*args):
    text_area.yview(*args)
    line_numbers.yview(*args)

def ao_scroll_mudar(*args):
    scrollbar.set(*args)
    line_numbers.yview_moveto(args[0])

scrollbar = ttk.Scrollbar(editor_inner, command=sincronizar_scroll)
scrollbar.pack(side="right", fill="y")

text_area.config(yscrollcommand=ao_scroll_mudar)

text_area.bind("<KeyRelease>", ao_modificar_texto)
text_area.bind("<MouseWheel>", lambda e: line_numbers.yview_moveto(text_area.yview()[0]))
text_area.bind("<Button-4>", lambda e: line_numbers.yview_moveto(text_area.yview()[0]))
text_area.bind("<Button-5>", lambda e: line_numbers.yview_moveto(text_area.yview()[0]))

text_area.bind("<<Paste>>", lambda e: root.after(10, ao_modificar_texto))
text_area.bind("<<Undo>>", lambda e: root.after(10, ao_modificar_texto))
text_area.bind("<<Redo>>", lambda e: root.after(10, ao_modificar_texto))

atualizar_linhas()

# ================= TABELAS =================

tabela_lexica = ttk.Treeview(
    frame_lexico,
    columns=("Tipo", "Lexema", "Linha", "Coluna Inicial", "Coluna Final"),
    show="headings"
)
for col in tabela_lexica["columns"]:
    tabela_lexica.heading(col, text=col.upper())
    tabela_lexica.column(col, width=120, anchor="center")
tabela_lexica.pack(fill="both", expand=True)

label_titulo_erros = tk.Label(frame_lexico, text="ERROS ENCONTRADOS", bg=MISMATCH_BG, fg="white", font=("Segoe UI", 14, "bold"), pady=10)
label_titulo_erros.pack(fill="x", pady=(10, 0))
scrollbar_erros = ttk.Scrollbar(frame_lexico, orient="vertical")
scrollbar_erros.pack(side="right", fill="y")

tabela_erros = ttk.Treeview(
    frame_lexico,
    columns=("Lexema", "Linha", "Coluna Inicial", "Coluna Final"),
    show="headings",
    yscrollcommand=scrollbar_erros.set
)
scrollbar_erros.config(command=tabela_erros.yview)

for col in tabela_erros["columns"]:
    tabela_erros.heading(col, text=col.upper())
    tabela_erros.column(col, width=120, anchor="center")
tabela_erros.pack(fill="both", expand=True)

tabela_simbolos = ttk.Treeview(
    frame_simbolos,
    columns=("símbolo", "tipo", "categoria", "valor", "passado como", "usado", "nível léxico", "escopo", "end_rel"),
    show="headings"
)
for col in tabela_simbolos["columns"]:
    tabela_simbolos.heading(col, text=col.upper())
    tabela_simbolos.column(col, width=110, anchor="center")
tabela_simbolos.pack(fill="both", expand=True)

# ================= ESTRUTURA DO FRAME SINTÁTICO =================

frame_animacao = tk.Frame(frame_sintatico, bg="#f4f6fb")
frame_animacao.pack(fill="x", pady=(0, 10))

frame_fila_tokens = tk.Frame(frame_animacao, bg="white", highlightthickness=1, highlightbackground=BORDER)
frame_fila_tokens.pack(side="left", fill="both", expand=True, padx=(0, 5))

tk.Label(frame_fila_tokens, text="FILA DE TOKENS", bg="#f1f3f9", fg=TEXT, font=("Segoe UI", 10, "bold"), anchor="w", padx=10, pady=5).pack(fill="x")

texto_fila_tokens = tk.Text(frame_fila_tokens, height=2, font=("Consolas", 12), bd=0, padx=10, pady=10, bg="white", state="disabled")
texto_fila_tokens.pack()

frame_botoes = tk.Frame(frame_animacao, bg="#f4f6fb")
frame_botoes.pack(side="right", fill="y", padx=(5, 0))

btn_proximo = criar_botao_topo("Próximo Passo", primary=True, root=frame_botoes)
btn_proximo.pack(fill="x", pady=2)

btn_tudo = criar_botao_topo("Mostrar Tudo", root=frame_botoes)
btn_tudo.pack(fill="x", pady=2)

frame_arvore = tk.Frame(frame_sintatico, bg="white", highlightthickness=1, highlightbackground=BORDER)
frame_arvore.pack(fill="both", expand=True, pady=(0, 10))

scroll_arvore = ttk.Scrollbar(frame_arvore, orient="vertical")
scroll_arvore.pack(side="right", fill="y")

tree_sintatica = ttk.Treeview(frame_arvore, show="tree", yscrollcommand=scroll_arvore.set)
scroll_arvore.config(command=tree_sintatica.yview)
tree_sintatica.pack(fill="both", expand=True)

frame_erros_sintatico = tk.Frame(frame_sintatico, bg="white", highlightthickness=1, highlightbackground=BORDER)
frame_erros_sintatico.pack(fill="x")

scroll_erros_sintatico = ttk.Scrollbar(frame_erros_sintatico, orient="vertical")
scroll_erros_sintatico.pack(side="right", fill="y")

tabela_erros_sintatico = ttk.Treeview(
    frame_erros_sintatico,
    columns=("Mensagem", "Linha", "Coluna"),
    show="headings",
    height=5,
    yscrollcommand=scroll_erros_sintatico.set
)
scroll_erros_sintatico.config(command=tabela_erros_sintatico.yview)

for col in tabela_erros_sintatico["columns"]:
    tabela_erros_sintatico.heading(col, text=col.upper())
    tabela_erros_sintatico.column(col, anchor="center", width=150)
tabela_erros_sintatico.pack(fill="both", expand=True)

# ================= ESTRUTURA DO FRAME SEMÂNTICO =================

label_titulo_semantico = tk.Label(frame_semantico, text="ERROS SEMÂNTICOS", bg=MISMATCH_BG, fg="white", font=("Segoe UI", 14, "bold"), pady=10)
label_titulo_semantico.pack(fill="x", pady=(10, 0))

frame_erros_semantico = tk.Frame(frame_semantico, bg="white", highlightthickness=1, highlightbackground=BORDER)
frame_erros_semantico.pack(fill="both", expand=True)

scroll_erros_semantico = ttk.Scrollbar(frame_erros_semantico, orient="vertical")
scroll_erros_semantico.pack(side="right", fill="y")

tabela_erros_semantico = ttk.Treeview(
    frame_erros_semantico,
    columns=("Mensagem", "Linha", "Coluna"),
    show="headings",
    yscrollcommand=scroll_erros_semantico.set
)
scroll_erros_semantico.config(command=tabela_erros_semantico.yview)

for col in tabela_erros_semantico["columns"]:
    tabela_erros_semantico.heading(col, text=col.upper())
    tabela_erros_semantico.column(col, anchor="center", width=100)

tabela_erros_semantico.column("Mensagem", anchor="w", width=600) 
tabela_erros_semantico.pack(fill="both", expand=True)

# ================= LÓGICA DE ANIMAÇÃO SINTÁTICA =================

animacao_estado = {
    "passos": [],      
    "indice": 0,       
    "tokens_texto": [] 
}

def atualizar_texto_fila():
    texto_fila_tokens.config(state="normal")
    texto_fila_tokens.delete("1.0", "end")
    texto_fila_tokens.insert("end", " ".join(animacao_estado["tokens_texto"]))
    texto_fila_tokens.config(state="disabled")

def executar_passo():
    if animacao_estado["indice"] >= len(animacao_estado["passos"]):
        return 

    acao, parent_id, node_id, tipo, valor = animacao_estado["passos"][animacao_estado["indice"]]
    texto_no = valor if valor else tipo
    
    tag = ("erro",) if "ERROR" in tipo or "ERRO" in tipo else ()
    tree_sintatica.tag_configure("erro", foreground="#d63031", font=("Segoe UI", 10, "bold"))
    
    tree_sintatica.insert(parent_id, "end", iid=node_id, text=texto_no, open=True, tags=tag)
    tree_sintatica.see(node_id)
    if valor and animacao_estado["tokens_texto"]:
        if animacao_estado["tokens_texto"][0] == valor:
            animacao_estado["tokens_texto"].pop(0)
            atualizar_texto_fila()
            
    animacao_estado["indice"] += 1

def executar_tudo():
    while animacao_estado["indice"] < len(animacao_estado["passos"]):
        executar_passo()

btn_proximo.bind("<Button-1>", lambda e: executar_passo())
btn_tudo.bind("<Button-1>", lambda e: executar_tudo())

def mapear_arvore_para_passos(no, parent_id=""):
    if no is None: return
    node_id = str(id(no))
    tipo_no = getattr(no, 'type', getattr(no, 'tipo', 'Desconhecido'))
    valor_no = getattr(no, 'value', getattr(no, 'valor', None))
    animacao_estado["passos"].append(("ADD", parent_id, node_id, tipo_no, valor_no))
    filhos = getattr(no, 'children', getattr(no, 'filhos', []))
    for filho in filhos:
        mapear_arvore_para_passos(filho, node_id)

# ================= FRAME GERAÇÃO DE CÓDIGO (MEPA) =================

label_titulo_geracao = tk.Label(frame_geracao_codigo, text="CÓDIGO INTERMEDIÁRIO (MEPA)", bg=PRIMARY, fg="white", font=("Segoe UI", 14, "bold"), pady=10)
label_titulo_geracao.pack(fill="x")

frame_tabela_geracao = tk.Frame(frame_geracao_codigo, bg="white", highlightthickness=1, highlightbackground=BORDER)
frame_tabela_geracao.pack(fill="both", expand=True)

scrollbar_geracao = ttk.Scrollbar(frame_tabela_geracao, orient="vertical")
scrollbar_geracao.pack(side="right", fill="y")

tabela_geracao_codigo = ttk.Treeview(
    frame_tabela_geracao,
    columns=("Rótulo", "Comando", "Parâmetro 1", "Parâmetro 2"),
    show="headings",
    yscrollcommand=scrollbar_geracao.set
)
scrollbar_geracao.config(command=tabela_geracao_codigo.yview)

for col in tabela_geracao_codigo["columns"]:
    tabela_geracao_codigo.heading(col, text=col.upper())

tabela_geracao_codigo.column("Rótulo", anchor="center", width=100)
tabela_geracao_codigo.column("Comando", anchor="center", width=300)
tabela_geracao_codigo.column("Parâmetro 1", anchor="center", width=150)
tabela_geracao_codigo.column("Parâmetro 2", anchor="center", width=150)

tabela_geracao_codigo.pack(fill="both", expand=True)

mostrar(frame_codigo)
root.mainloop()