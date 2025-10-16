import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd

COLUMNS = ["Nome", "Idade", "Curso", "Nota Final"]

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Cadastro e Relatórios de Alunos")
        self.df = pd.DataFrame(columns=COLUMNS)
        self.filtered_df = pd.DataFrame(columns=COLUMNS)
        self.build_ui()

    def build_ui(self):
        # --- Cadastro ---
        frm = ttk.LabelFrame(self.root, text="Cadastro de Aluno")
        frm.pack(fill="x", padx=10, pady=5)

        labels = ["Nome", "Idade", "Curso", "Nota Final"]
        self.entries = {}
        for i, lbl in enumerate(labels):
            ttk.Label(frm, text=f"{lbl}:").grid(row=i//2, column=i%2*2, padx=5, pady=3, sticky="e")
            e = ttk.Entry(frm, width=25)
            e.grid(row=i//2, column=i%2*2+1, padx=5, pady=3)
            self.entries[lbl] = e

        ttk.Button(frm, text="Adicionar", command=self.add_student).grid(row=2, column=0, padx=5, pady=5)
        ttk.Button(frm, text="Limpar", command=lambda: [e.delete(0, tk.END) for e in self.entries.values()]).grid(row=2, column=1, padx=5, pady=5)

        # --- Ações ---
        act = ttk.LabelFrame(self.root, text="Ações / Relatórios")
        act.pack(fill="x", padx=10, pady=5)
        ttk.Button(act, text="Exibir Todos", command=self.show_all).pack(side="left", padx=5)
        ttk.Label(act, text="Filtrar notas acima de:").pack(side="left")
        self.filtrar = ttk.Entry(act, width=10)
        self.filtrar.pack(side="left", padx=5)
        ttk.Button(act, text="Filtrar", command=self.filter_students).pack(side="left", padx=5)
        ttk.Button(act, text="Salvar CSV", command=self.save_csv).pack(side="left", padx=5)
        ttk.Button(act, text="Carregar CSV", command=self.load_csv).pack(side="left", padx=5)
        ttk.Button(act, text="Exportar Filtrado", command=self.export_filtered).pack(side="left", padx=5)

        # --- Tabela ---
        self.tree = ttk.Treeview(self.root, columns=COLUMNS, show="headings", height=12)
        for col in COLUMNS:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

    def add_student(self):
        try:
            nome = self.entries["Nome"].get().strip()
            idade = int(self.entries["Idade"].get())
            curso = self.entries["Curso"].get().strip()
            nota = float(self.entries["Nota Final"].get())
            if not nome or not curso: raise ValueError
            if nota < 0 or nota > 100: raise ValueError
        except ValueError:
            return messagebox.showwarning("Erro", "Preencha corretamente todos os campos.")
        self.df.loc[len(self.df)] = [nome, idade, curso, nota]
        self.show_all()
        [e.delete(0, tk.END) for e in self.entries.values()]

    def show_all(self):
        self.filtered_df = self.df.copy()
        self.refresh_tree(self.df)

    def refresh_tree(self, data):
        self.tree.delete(*self.tree.get_children())
        for _, row in data.iterrows():
            self.tree.insert("", "end", values=list(row))

    def filter_students(self):
        try:
            threshold = float(self.filtrar.get())
        except ValueError:
            return messagebox.showwarning("Erro", "Digite um valor numérico para filtrar.")
        self.filtered_df = self.df[self.df["Nota Final"] > threshold]
        self.refresh_tree(self.filtered_df)
        messagebox.showinfo("Filtro", f"{len(self.filtered_df)} aluno(s) com nota acima de {threshold}.")

    def save_csv(self):
        if self.df.empty: return messagebox.showwarning("Aviso", "Nenhum dado para salvar.")
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV","*.csv")])
        if path: self.df.to_csv(path, index=False)

    def load_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV","*.csv")])
        if not path: return
        try:
            self.df = pd.read_csv(path)
            if not all(col in self.df.columns for col in COLUMNS):
                raise ValueError("Colunas inválidas no CSV.")
            self.show_all()
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao carregar CSV:\n{e}")

    def export_filtered(self):
        if self.filtered_df.empty:
            return messagebox.showwarning("Aviso", "Nenhum dado filtrado para exportar.")
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV","*.csv")])
        if path: self.filtered_df.to_csv(path, index=False)

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.geometry("800x450")
    root.mainloop()
