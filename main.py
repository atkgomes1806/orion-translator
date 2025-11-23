"""
Orion Translator - Aplicação de tradução de legendas e textos
Ponto de entrada da aplicação
"""

import customtkinter
from gui.main_window import MainWindow


if __name__ == "__main__":
    # Configura o tema da aplicação
    customtkinter.set_appearance_mode("Dark")
    
    # Configura o esquema de cores
    customtkinter.set_default_color_theme("blue")
    
    # Instancia a janela principal
    app = MainWindow()
    
    # Inicia o loop principal da aplicação
    app.mainloop()
