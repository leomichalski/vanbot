import tkinter as tk

cor_sae = '#6f7a9e'
#cor_sae = '#2596be'
#cor_sae = '#4f5875'


def exibir_overlay_discreto(texto):
    """Cria uma janela quase invisível. O texto só aparece ao ser selecionado e possui botão X."""
    root = tk.Tk()
    
    # Remove as bordas da janela do SO
    root.overrideredirect(True) 
    
    # Mantém a janela sempre no topo das outras
    root.attributes("-topmost", True) 
    
    # Define a transparência base (0.2 = quase invisível)
    root.attributes("-alpha", 0.2) 
    
    # cor_fundo = '#000000'
    cor_fundo = cor_sae
    
    cor_texto_invisivel = cor_fundo 
    
    # --- 1. BARRA SUPERIOR E BOTÃO 'X' ---
    top_frame = tk.Frame(root, bg=cor_fundo)
    top_frame.pack(fill="x")
    
    # Botão de Fechar (Usamos uma Label agindo como botão para controle total da cor)
    btn_fechar = tk.Label(
        top_frame, text=" ✖ ", 
        bg=cor_fundo, fg="#555555", # Cinza bem escuro para ficar discreto
        font=("Ubuntu", 12, "bold"), cursor="hand2"
    )
    btn_fechar.pack(side="right", padx=5, pady=2)
    
    # Eventos do Botão X
    btn_fechar.bind("<Button-1>", lambda e: root.destroy()) # Fecha ao clicar
    btn_fechar.bind("<Enter>", lambda e: btn_fechar.config(fg="#555555")) # Fica vermelho ao focar
    btn_fechar.bind("<Leave>", lambda e: btn_fechar.config(fg="#444444")) # Volta a ficar cinza
    
    # --- 2. ÁREA DE TEXTO INVISÍVEL ---
    text_widget = tk.Text(
        root, 
        bg=cor_fundo, 
        fg=cor_texto_invisivel,
        font=("Ubuntu", 12, "bold"), 
        wrap="word", 
        padx=15, pady=5, # Pady reduzido para encaixar bem com a barra superior
        bd=0, highlightthickness=0, 
        insertbackground=cor_fundo, 
        selectbackground="#00ff00", # Cor de fundo da seleção (Verde neon)
        selectforeground="#000000"  # Cor do texto selecionado
    )
    
    text_widget.insert("1.0", texto)
    text_widget.bind("<Key>", lambda e: "break") # Bloqueia digitação
    text_widget.pack(expand=True, fill="both")
    
    # --- 3. CÁLCULO DE TAMANHO E POSIÇÃO ---
    linhas = texto.split('\n')
    largura_max_chars = min(max((len(l) for l in linhas), default=10), 50)
    linhas_estimadas = sum(max(1, len(l)//largura_max_chars + 1) for l in linhas)
    text_widget.config(width=largura_max_chars, height=linhas_estimadas)
    
    root.update_idletasks()
    largura = root.winfo_width()
    altura = root.winfo_height()
    largura_tela = root.winfo_screenwidth()
    altura_tela = root.winfo_screenheight()
    
    # Posiciona no canto inferior direito
    x = largura_tela - largura - 20
    y = altura_tela - altura - 60 
    root.geometry(f"+{x}+{y}")
    
    # --- 4. EFEITOS DE HOVER (Sem piscar) ---
    def ao_entrar(e):
        """Deixa a janela 90% opaca quando o mouse entra nela."""
        root.attributes("-alpha", 0.90)

    def ao_sair(e):
        """Só volta para 20% opaca se o mouse realmente sair da área inteira da janela."""
        wx, wy = root.winfo_rootx(), root.winfo_rooty()
        ww, wh = root.winfo_width(), root.winfo_height()
        # Verifica as coordenadas do mouse na tela
        if not (wx <= e.x_root < wx + ww and wy <= e.y_root < wy + wh):
            root.attributes("-alpha", 0.20)

    # Aplica os eventos na janela inteira
    root.bind("<Enter>", ao_entrar)
    root.bind("<Leave>", ao_sair)
    
    # Botão direito do mouse também fecha (opcional, como atalho extra)
    text_widget.bind("<Button-3>", lambda e: root.destroy())
    
    # Auto-destruição
    root.after(25000, root.destroy)
    
    # Inicia a interface
    root.mainloop()


def exibir_caixa_copiar(texto, on_copy=None):
    """Cria uma caixa branca pequena sem bordas/linhas/sombra com um único botão de copiar.
    Ao clicar, copia o texto completo e fecha a janela, liberando o mainloop."""
    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-alpha", 0.2)
    root.configure(bg="#ffffff", bd=0, highlightthickness=0)

    largura = 200
    altura = 80
    largura_tela = root.winfo_screenwidth()
    altura_tela = root.winfo_screenheight()

    x = largura_tela - largura - 20
    y = altura_tela - altura - 60
    root.geometry(f"{largura}x{altura}+{x}+{y}")

    def copiar_e_fechar():
        try:
            if on_copy is not None:
                on_copy(texto)
            else:
                root.clipboard_clear()
                root.clipboard_append(texto)
                root.update()
        except Exception as e:
            print(f"Erro ao copiar para o clipboard: {e}")
        finally:
            root.destroy()

    texto_preview = "."
    # texto_preview = texto if len(texto) <= 80 else texto[:77] + "..."

    btn_copiar = tk.Button(
        root,
        text=texto_preview,
        command=copiar_e_fechar,
        bg="#ffffff",
        fg="#111111",
        activebackground="#ffffff",
        activeforeground="#ffffff",
        font=("Ubuntu", 9),
        wraplength=largura - 12,
        relief="flat",
        overrelief="flat",
        bd=0,
        highlightthickness=0,
        highlightbackground="#ffffff",
        highlightcolor="#ffffff",
        cursor="hand2"
    )
    btn_copiar.pack(expand=True, fill="both", padx=2, pady=2)

    # Botão direito fecha sem copiar
    btn_copiar.bind("<Button-3>", lambda e: root.destroy())

    root.mainloop()
