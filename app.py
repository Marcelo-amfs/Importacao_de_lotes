import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import subprocess
import platform
from transformador import TransformadorPlanilha


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configurações principais
        self.title("Gerador .BMQ por Planilha")
        self.geometry("540x480")  # Aumentei a altura para acomodar os novos elementos
        self.resizable(False, False)

        # Tema (dark/light/system)
        ctk.set_appearance_mode("system")  
        ctk.set_default_color_theme("blue")  

        # Variáveis
        self.arquivo_excel = None
        self.arquivo_gerado = None

        # Frame principal
        frame = ctk.CTkFrame(self, corner_radius=15)
        frame.pack(padx=20, pady=20, fill="both", expand=True)

        # Título
        titulo = ctk.CTkLabel(
            frame, 
            text="📊 Gerador .BMQ por Planilha", 
            font=("Segoe UI", 18, "bold")
        )
        titulo.pack(pady=(10, 15))

        # Botão escolher arquivo
        self.btn_arquivo = ctk.CTkButton(
            frame, text="Selecionar Planilha Excel", 
            command=self.escolher_arquivo, 
            height=40
        )
        self.btn_arquivo.pack(pady=10, fill="x", padx=40)

        # Label para mostrar o caminho do arquivo selecionado
        self.label_arquivo = ctk.CTkLabel(
            frame, 
            text="Nenhum arquivo selecionado",
            font=("Segoe UI", 10),
            text_color="gray",
            wraplength=400
        )
        self.label_arquivo.pack(pady=(0, 10))

        # Entrada: Código do lote
        self.entry_lote = ctk.CTkEntry(
            frame, placeholder_text="Código do Lote", 
            height=35
        )
        self.entry_lote.pack(pady=10, fill="x", padx=40)

        # Entrada: Documento contábil
        self.entry_doc = ctk.CTkEntry(
            frame, placeholder_text="Documento Contábil", 
            height=35
        )
        self.entry_doc.pack(pady=10, fill="x", padx=40)

        # Botão principal
        self.btn_gerar = ctk.CTkButton(
            frame, text="🚀 Gerar .BMQ", 
            command=self.gerar, 
            height=45, 
            fg_color="#1E88E5", hover_color="#1565C0"
        )
        self.btn_gerar.pack(pady=20, fill="x", padx=40)

        # Botão para abrir pasta (inicialmente desabilitado)
        self.btn_abrir_pasta = ctk.CTkButton(
            frame, 
            text="📂 Abrir Pasta do Arquivo Gerado", 
            command=self.abrir_pasta,
            height=35,
            width=25,
            fg_color="#1F5721",
            hover_color="#1c581f",
            state="disabled"
        )
        self.btn_abrir_pasta.pack(pady=(0, 10), fill="x", padx=40)

        # Rodapé
        rodape = ctk.CTkLabel(
            self, 
            text="© 2025 - Gerador BMQ", 
            font=("Segoe UI", 10), 
            text_color="gray"
        )
        rodape.pack(side="bottom", pady=8)

    def escolher_arquivo(self):
        caminho = filedialog.askopenfilename(
            title="Selecione a planilha",
            filetypes=[("Excel", "*.xlsx *.xls")]
        )
        if caminho:
            self.arquivo_excel = caminho
            # Mostra apenas o nome do arquivo para não ocupar muito espaço
            nome_arquivo = os.path.basename(caminho)
            self.label_arquivo.configure(text=f"Arquivo selecionado: {nome_arquivo}")
            # messagebox.showinfo("Arquivo selecionado", caminho)

    def gerar(self):
        if not self.arquivo_excel:
            messagebox.showerror("Erro", "Selecione a planilha.")
            return

        codigo_lote = self.entry_lote.get().strip()
        documento_contabil = self.entry_doc.get().strip()

        if not codigo_lote or not documento_contabil:
            messagebox.showerror("Erro", "Preencha Código do Lote e Documento Contábil.")
            return

        try:
            t = TransformadorPlanilha(self.arquivo_excel, codigo_lote, documento_contabil)
            saida = t.gerar_arquivo()
            self.arquivo_gerado = saida
            
            # Habilita o botão de abrir pasta
            self.btn_abrir_pasta.configure(state="normal")
            
            messagebox.showinfo("Sucesso", f"Arquivo gerado:\n{saida}")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um problema:\n{e}")

    def abrir_pasta(self):
        """Abre a pasta onde o arquivo foi salvo"""
        if self.arquivo_gerado and os.path.exists(self.arquivo_gerado):
            caminho_pasta = os.path.dirname(self.arquivo_gerado)
            
            # Abre a pasta no explorador de arquivos dependendo do sistema operacional
            try:
                if platform.system() == "Windows":
                    os.startfile(caminho_pasta)
                elif platform.system() == "Darwin":  # macOS
                    subprocess.Popen(["open", caminho_pasta])
                else:  # Linux
                    subprocess.Popen(["xdg-open", caminho_pasta])
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível abrir a pasta:\n{e}")
        else:
            messagebox.showwarning("Aviso", "Nenhum arquivo foi gerado ainda ou o arquivo não existe.")


if __name__ == "__main__":
    app = App()
    app.mainloop()