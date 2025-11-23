import customtkinter as ctk
from tkinter import filedialog
from typing import List
import threading
import os
import sys

# Adiciona o diretório pai ao path para permitir imports do core
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.translator_engine import TranslatorEngine
from core.translation_orchestrator import TranslationOrchestrator


class MainWindow(ctk.CTk):
    """
    Janela principal da aplicação Orion Translator.
    Interface gráfica moderna com abas para tradução de arquivos e texto.
    """
    
    def __init__(self):
        super().__init__()
        
        # Configuração da janela principal
        self.title("Orion Translator v2.0")
        self.geometry("800x600")
        self.minsize(800, 600)
        
        # Idioma de destino padrão
        self.target_lang = "pt"
        
        # Lista de arquivos selecionados
        self.selected_files: List[str] = []
        
        # Configuração do tema (opcional)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Inicializa a interface
        self._setup_ui()
        
        # Adiciona créditos no rodapé
        self.credits_label = ctk.CTkLabel(
            self,
            text="Desenvolvido por: Arthur Gomes Soares",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        )
        self.credits_label.place(relx=0.01, rely=0.98, anchor="sw")
    
    def _setup_ui(self):
        """Configura todos os componentes da interface."""
        # Criar o painel de abas
        self.tabview = ctk.CTkTabview(self, width=780, height=580)
        self.tabview.pack(padx=10, pady=10, fill="both", expand=True)
        
        # Adicionar as abas
        self.tab_files = self.tabview.add("Tradução de Arquivos")
        self.tab_text = self.tabview.add("Tradução de Texto")
        
        # Configurar a aba de Tradução de Arquivos
        self._setup_file_translation_tab()
        
        # Configurar a aba de Tradução de Texto
        self._setup_text_translation_tab()
    
    def _setup_file_translation_tab(self):
        """Configura os componentes da aba 'Tradução de Arquivos'."""
        # Frame lateral (sidebar) para controles
        sidebar = ctk.CTkFrame(self.tab_files, width=200)
        sidebar.pack(side="left", fill="y", padx=10, pady=10)
        
        # Título da sidebar
        title_label = ctk.CTkLabel(
            sidebar, 
            text="Controles",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title_label.pack(pady=(10, 20))
        
        # Label e menu para idioma de origem
        source_lang_label = ctk.CTkLabel(sidebar, text="Idioma de Origem:")
        source_lang_label.pack(pady=(10, 5))
        
        self.source_lang_menu = ctk.CTkOptionMenu(
            sidebar,
            values=["auto", "en", "pt", "es", "fr", "de", "it"]
        )
        self.source_lang_menu.set("auto")
        self.source_lang_menu.pack(pady=(0, 10))
        
        # Label para seleção de idioma de destino
        lang_label = ctk.CTkLabel(sidebar, text="Idioma de Destino:")
        lang_label.pack(pady=(10, 5))
        
        # OptionMenu para seleção do idioma de destino
        self.language_menu = ctk.CTkOptionMenu(
            sidebar,
            values=["pt", "en", "es", "fr", "de"],
            command=self._on_language_changed
        )
        self.language_menu.set("pt")  # Define o valor padrão
        self.language_menu.pack(pady=(0, 20))
        
        # Botão para selecionar arquivos
        self.select_files_button = ctk.CTkButton(
            sidebar,
            text="Selecionar Arquivos",
            command=self._select_files
        )
        self.select_files_button.pack(pady=10)
        
        # Botão para iniciar a tradução
        self.translate_button = ctk.CTkButton(
            sidebar,
            text="Traduzir Selecionados",
            command=self._translate_files,
            fg_color="green",
            hover_color="darkgreen"
        )
        self.translate_button.pack(pady=10)
        
        # Barra de progresso
        self.progress_bar = ctk.CTkProgressBar(sidebar)
        self.progress_bar.pack(pady=(20, 10), padx=10)
        self.progress_bar.set(0)
        
        # Frame principal para exibir logs e arquivos
        main_frame = ctk.CTkFrame(self.tab_files)
        main_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        
        # Label para o textbox
        log_label = ctk.CTkLabel(
            main_frame,
            text="Arquivos Selecionados e Log de Progresso:",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        log_label.pack(pady=(10, 5), anchor="w")
        
        # Textbox para exibir arquivos selecionados e logs
        self.log_textbox = ctk.CTkTextbox(
            main_frame,
            wrap="word",
            font=ctk.CTkFont(size=12)
        )
        self.log_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        self.log_textbox.insert("1.0", "Bem-vindo ao Orion Translator!\n\n")
        self.log_textbox.insert("end", "Selecione um ou mais arquivos .srt para começar.\n")
    
    def _setup_text_translation_tab(self):
        """Configura os componentes da aba 'Tradução de Texto'."""
        # Frame de controles no topo
        controls_frame = ctk.CTkFrame(self.tab_text)
        controls_frame.pack(fill="x", padx=10, pady=(10, 5))
        
        # Label e OptionMenu para idioma de origem
        source_lang_label = ctk.CTkLabel(controls_frame, text="Idioma de Origem:", font=ctk.CTkFont(size=12))
        source_lang_label.pack(side="left", padx=(10, 5))
        
        self.text_source_menu = ctk.CTkOptionMenu(
            controls_frame,
            values=["auto", "en", "pt", "es", "fr", "de", "it"],
            width=100
        )
        self.text_source_menu.set("auto")
        self.text_source_menu.pack(side="left", padx=5)
        
        # Label e OptionMenu para idioma de destino
        lang_label = ctk.CTkLabel(controls_frame, text="Idioma de Destino:", font=ctk.CTkFont(size=12))
        lang_label.pack(side="left", padx=(10, 5))
        
        self.text_language_menu = ctk.CTkOptionMenu(
            controls_frame,
            values=["pt", "en", "es", "fr", "de"],
            width=100
        )
        self.text_language_menu.set("pt")
        self.text_language_menu.pack(side="left", padx=5)
        
        # Frame para o texto de origem
        source_frame = ctk.CTkFrame(self.tab_text)
        source_frame.pack(fill="both", expand=True, padx=10, pady=(10, 5))
        
        # Label para texto de origem
        source_label = ctk.CTkLabel(
            source_frame,
            text="Texto de Origem:",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        source_label.pack(pady=(10, 5), anchor="w", padx=10)
        
        # Textbox para texto de origem
        self.source_textbox = ctk.CTkTextbox(
            source_frame,
            wrap="word",
            font=ctk.CTkFont(size=12),
            height=200
        )
        self.source_textbox.pack(fill="both", expand=True, padx=10, pady=(0, 5))
        
        # Label para idioma detectado
        self.detected_lang_label = ctk.CTkLabel(
            source_frame,
            text="Idioma detectado: ...",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        self.detected_lang_label.pack(pady=(0, 10), padx=10, anchor="w")
        
        # Botão para traduzir texto
        self.translate_text_button = ctk.CTkButton(
            self.tab_text,
            text="Traduzir Texto",
            command=self._translate_text,
            fg_color="green",
            hover_color="darkgreen"
        )
        self.translate_text_button.pack(pady=5)
        
        # Frame para o texto traduzido
        translated_frame = ctk.CTkFrame(self.tab_text)
        translated_frame.pack(fill="both", expand=True, padx=10, pady=(5, 10))
        
        # Label para texto traduzido
        translated_label = ctk.CTkLabel(
            translated_frame,
            text="Texto Traduzido:",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        translated_label.pack(pady=(10, 5), anchor="w", padx=10)
        
        # Textbox para texto traduzido (não editável)
        self.translated_textbox = ctk.CTkTextbox(
            translated_frame,
            wrap="word",
            font=ctk.CTkFont(size=12),
            height=200,
            state="disabled"
        )
        self.translated_textbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))
    
    def _on_language_changed(self, selected_lang: str):
        """
        Callback chamado quando o usuário altera o idioma de destino.
        
        Args:
            selected_lang: Código do idioma selecionado.
        """
        self.target_lang = selected_lang
        self._log(f"Idioma de destino alterado para: {selected_lang.upper()}")
    
    def _select_files(self):
        """
        Abre a caixa de diálogo para selecionar múltiplos arquivos compatíveis.
        """
        # Extensões suportadas pelo LibreTranslate
        files = filedialog.askopenfilenames(
            title="Selecione os arquivos para tradução",
            filetypes=[
                ("Documentos Suportados", "*.srt *.txt *.docx *.pptx *.epub *.html *.odt *.pdf"),
                ("Todos", "*.*")
            ]
        )
        
        if files:
            # Filtra apenas as extensões compatíveis
            valid_extensions = {'.txt', '.odt', '.odp', '.docx', '.pptx', '.epub', '.html', '.srt', '.pdf'}
            valid_files = [f for f in files if os.path.splitext(f)[1].lower() in valid_extensions]
            
            if not valid_files:
                self._log_message("⚠️ Nenhum arquivo com extensão compatível foi selecionado.", "orange")
                self._log_message(f"Extensões suportadas: {', '.join(valid_extensions)}\n", "gray")
                self.selected_files = []
                return
            
            self.selected_files = valid_files
            self._log_message(f"\n📂 {len(valid_files)} arquivo(s) selecionado(s):", "cyan")
            for file in valid_files:
                self._log_message(f"  • {os.path.basename(file)}", "white")
            self._log_message("", "white")
            
            if len(files) != len(valid_files):
                ignored = len(files) - len(valid_files)
                self._log_message(f"⚠️ {ignored} arquivo(s) ignorado(s) por extensão incompatível.\n", "orange")
        else:
            self._log_message("❌ Nenhum arquivo selecionado.\n", "red")
    
    def _translate_files(self):
        """
        Inicia o processo de tradução dos arquivos selecionados em uma thread separada.
        """
        if not self.selected_files:
            self._log_message("⚠️ Nenhum arquivo selecionado! Use o botão 'Selecionar Arquivos' primeiro.\n", "orange")
            return
        
        # Bloqueia a UI durante o processamento
        self._set_inputs_state("disabled")
        
        # Inicia a tradução em uma thread separada para não travar a interface
        threading.Thread(target=self._run_translation_thread, daemon=True).start()
    
    def _translate_text(self):
        """
        Inicia o processo de tradução do texto inserido na aba de Tradução de Texto.
        """
        # Obtém o texto do textbox de origem
        source_text = self.source_textbox.get("1.0", "end-1c").strip()
        
        # Valida se há texto para traduzir
        if not source_text:
            self._update_translated_text("⚠️ Por favor, insira um texto para traduzir.")
            return
        
        # Desabilita o botão durante o processamento
        self.translate_text_button.configure(state="disabled")
        
        # Inicia a tradução em uma thread separada para não travar a interface
        threading.Thread(target=self._run_text_translation_thread, args=(source_text,), daemon=True).start()
    
    def _log(self, message: str):
        """
        Adiciona uma mensagem ao textbox de log (compatibilidade).
        
        Args:
            message: Mensagem a ser exibida no log.
        """
        self._log_message(message, "white")
    
    def _log_message(self, message: str, color: str = "white"):
        """
        Adiciona uma mensagem colorida ao textbox de log.
        
        Args:
            message: Mensagem a ser exibida no log.
            color: Cor da mensagem (não totalmente suportado por CTkTextbox, mas mantido para consistência).
        """
        # CTkTextbox não suporta tags de cor nativamente, então apenas inserimos o texto
        # Em uma implementação futura, poderíamos usar Text widget do tkinter para suporte a cores
        self.log_textbox.insert("end", f"{message}\n")
        self.log_textbox.see("end")  # Scroll automático para o final
    
    def _run_translation_thread(self):
        """
        Executa o processo de tradução em uma thread separada.
        Coordena o TranslatorEngine e TranslationOrchestrator para processar todos os arquivos.
        """
        # Zera a barra de progresso
        self.after(0, lambda: self.progress_bar.set(0))
        
        # Define função de callback para atualizar progresso
        def update_progress(val):
            self.after(0, lambda v=val: self.progress_bar.set(v))
        
        # a. Instancia o TranslatorEngine
        engine = TranslatorEngine(self.target_lang)
        
        # b. Instancia o TranslationOrchestrator
        orchestrator = TranslationOrchestrator(self.target_lang, engine)
        
        self._log_message("🚀 INICIANDO PROCESSO DE TRADUÇÃO", "green")
        self._log_message(f"📌 Idioma de destino: {self.target_lang.upper()}", "cyan")
        self._log_message(f"📁 Total de arquivos: {len(self.selected_files)}", "cyan")
        self._log_message("", "white")
        
        try:
            # c. Itera sobre cada arquivo selecionado
            for idx, file_path in enumerate(self.selected_files, 1):
                try:
                    # d. Processa o arquivo (SRT ou documento)
                    file_name = os.path.basename(file_path)
                    
                    self._log_message(f"[{idx}/{len(self.selected_files)}] 📄 {file_name}", "cyan")
                    
                    # I. Obtém idioma de origem selecionado
                    source_lang = self.source_lang_menu.get()
                    
                    # II. Progress callback já está definido no início do método
                    
                    # III. Chamada unificada e inteligente para o Orquestrador
                    output_file = orchestrator.process_file(file_path, source_lang, progress_callback=update_progress)
                    
                    # IV. Log de sucesso
                    self._log_message(f"✅ Concluído: {os.path.basename(output_file)}", "green")
                    
                    self._log_message("", "white")
                    
                except Exception as e:
                    # e. Captura exceções e loga o erro
                    self._log_message(f"❌ Erro: {str(e)}", "red")
                    self._log_message("", "white")
        
        finally:
            # f. Reativa a UI e finaliza o processo
            self.after(0, lambda: self._set_inputs_state("normal"))
            self._log_message("🏁 Processo finalizado.", "white")
            self._log_message("", "white")
    
    def _run_text_translation_thread(self, text: str):
        """
        Executa a tradução de texto em uma thread separada.
        
        Args:
            text: Texto a ser traduzido.
        """
        try:
            # Obtém o idioma de destino do menu da aba de texto
            target_lang = self.text_language_menu.get()
            
            # Instancia o TranslatorEngine
            engine = TranslatorEngine(target_lang)
            
            # Mostra mensagem de processamento
            self._update_translated_text("⏳ Traduzindo...")
            
            # Obtém idioma de origem selecionado pelo usuário
            source_lang = self.text_source_menu.get()
            
            if source_lang == "auto":
                # Lógica antiga: Detecta idioma automaticamente
                detected = engine.detect_language(text)
                final_source = 'auto' if detected == 'und' else detected
                
                if detected == 'und':
                    self.after(0, lambda: self.detected_lang_label.configure(text="Idioma detectado: Auto (Indefinido)"))
                else:
                    self.after(0, lambda d=detected: self.detected_lang_label.configure(text=f"Idioma detectado: {d.upper()}"))
                
                translated = engine.translate(text, final_source)
            else:
                # Lógica otimizada: Pula detecção!
                self.after(0, lambda sl=source_lang: self.detected_lang_label.configure(text=f"Idioma definido: {sl.upper()}"))
                translated = engine.translate(text, source_lang)
            
            # Atualiza o textbox com o resultado
            self._update_translated_text(translated)
            
        except Exception as e:
            # Em caso de erro, mostra a mensagem
            self._update_translated_text(f"❌ Erro ao traduzir: {str(e)}")
        
        finally:
            # Reabilita o botão após a conclusão
            self.after(0, lambda: self.translate_text_button.configure(state="normal"))
    
    def _update_translated_text(self, text: str):
        """
        Atualiza o textbox de texto traduzido.
        
        Args:
            text: Texto traduzido a ser exibido.
        """
        self.translated_textbox.configure(state="normal")
        self.translated_textbox.delete("1.0", "end")
        self.translated_textbox.insert("1.0", text)
        self.translated_textbox.configure(state="disabled")
    
    def _set_inputs_state(self, state: str):
        """
        Define o estado dos componentes de entrada da interface.
        
        Args:
            state: Estado a ser aplicado ("normal" ou "disabled").
        """
        self.select_files_button.configure(state=state)
        self.translate_button.configure(state=state)
        self.language_menu.configure(state=state)
    
    def _enable_buttons(self):
        """
        Reativa os botões após o término do processo de tradução.
        """
        self.select_files_button.configure(state="normal")
        self.translate_button.configure(state="normal")
