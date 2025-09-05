import tkinter as tk
from tkinter import filedialog, messagebox
from transformador import TransformadorPlanilha


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Gerador .BMQ por Planilha")
        self.arquivo_excel = None

        frame = tk.Frame(root, padx=20, pady=20)
        frame.pack()

        tk.Label(frame, text="Planilha Excel:").grid(row=0, column=0, sticky="w")
        tk.Button(frame, text="Selecionar...", command=self.escolher_arquivo)\
            .grid(row=0, column=1, padx=8)

        tk.Label(frame, text="Código do Lote:").grid(row=1, column=0, sticky="w", pady=(12, 0))
        self.entry_lote = tk.Entry(frame, width=30)
        self.entry_lote.grid(row=1, column=1, pady=(12, 0))

        tk.Label(frame, text="Documento Contábil:").grid(row=2, column=0, sticky="w")
        self.entry_doc = tk.Entry(frame, width=30)
        self.entry_doc.grid(row=2, column=1)

        tk.Button(frame, text="Gerar .BMQ", command=self.gerar).grid(row=3, column=0, columnspan=2, pady=16)

    def escolher_arquivo(self):
        caminho = filedialog.askopenfilename(
            title="Selecione a planilha",
            filetypes=[("Excel", "*.xlsx *.xls")]
        )
        if caminho:
            self.arquivo_excel = caminho
            messagebox.showinfo("Arquivo selecionado", caminho)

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
            messagebox.showinfo("Sucesso", f"Arquivo gerado:\n{saida}")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um problema:\n{e}")


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
