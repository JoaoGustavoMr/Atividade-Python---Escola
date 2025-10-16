
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import os

CSV_COLUMNS = ["Nome", "Idade", "Curso", "Nota Final"]

class StudentManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Cadastro e Relatórios de Alunos")
        self.df = pd.DataFrame(columns=CSV_COLUMNS)
        self.filtered_df = pd.DataFrame(columns=CSV_COLUMNS)

        self._build_ui()
        self._place_ui()

    def _build_ui(self):
        # Frame de cadastro
        self.frame_form = ttk.LabelFrame(self.root, text="Cadastro de Aluno")
        self.lbl_nome = ttk.Label(self.frame_form, text="Nome:")
        self.ent_nome = ttk.Entry(self.frame_form, width=30)

        self.lbl_idade = ttk.Label(self.frame_form, text="Idade:")
        self.ent_idade = ttk.Entry(self.frame_form, width=10)

        self.lbl_curso = ttk.Label(self.frame_form, text="Curso:")
        self.ent_curso = ttk.Entry(self.frame_form, width=20)

        self.lbl_nota = ttk.Label(self.frame_form, text="Nota Final:")
        self.ent_nota = ttk.Entry(self.frame_form, width=10)

        self.btn_add = ttk.Button(self.frame_form, text="Adicionar", command=self.add_student)
        self.btn_clear = ttk.Button(self.frame_form, text="Limpar", command=self.clear_form)

        # Frame de ações
        self.frame_actions = ttk.LabelFrame(self.root, text="Ações / Relatórios")
        self.btn_show_all = ttk.Button(self.frame_actions, text="Exibir Todos", command=self.refresh_table)
        self.lbl_filter = ttk.Label(self.frame_actions, text="Filtrar notas acima de:")
        self.ent_filter = ttk.Entry(self.frame_actions, width=10)
        self.btn_filter = ttk.Button(self.frame_actions, text="Filtrar", command=self.filter_above_average)

        self.btn_save = ttk.Button(self.frame_actions, text="Salvar CSV", command=self.save_csv)
        self.btn_load = ttk.Button(self.frame_actions, text="Carregar CSV", command=self.load_csv)
        self.btn_export = ttk.Button(self.frame_actions, text="Exportar Filtrado", command=self.export_filtered_csv)

        # Frame tabela
        self.frame_table = ttk.Frame(self.root)
        self.tree = ttk.Treeview(self.frame_table, columns=CSV_COLUMNS, show="headings", height=12)
        for col in CSV_COLUMNS:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor=tk.CENTER)

        # Scrollbars
        self.vsb = ttk.Scrollbar(self.frame_table, orient="vertical", command=self.tree.yview)
        self.hsb = ttk.Scrollbar(self.frame_table, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=self.vsb.set, xscrollcommand=self.hsb.set)

    def _place_ui(self):
        pad = {"padx": 6, "pady": 6}
        self.frame_form.grid(row=0, column=0, sticky="nsew", **pad)
        self.frame_actions.grid(row=1, column=0, sticky="ew", **pad)
        self.frame_table.grid(row=0, column=1, rowspan=2, sticky="nsew", **pad)

        # Form layout
        self.lbl_nome.grid(row=0, column=0, sticky="w")
        self.ent_nome.grid(row=0, column=1, columnspan=3, sticky="w")

        self.lbl_idade.grid(row=1, column=0, sticky="w")
        self.ent_idade.grid(row=1, column=1, sticky="w")

        self.lbl_curso.grid(row=1, column=2, sticky="w")
        self.ent_curso.grid(row=1, column=3, sticky="w")

        self.lbl_nota.grid(row=2, column=0, sticky="w")
        self.ent_nota.grid(row=2, column=1, sticky="w")

        self.btn_add.grid(row=3, column=0, sticky="w", pady=(8,0))
        self.btn_clear.grid(row=3, column=1, sticky="w", pady=(8,0))

        # Actions layout
        self.btn_show_all.grid(row=0, column=0, sticky="w", padx=(4,10))
        self.lbl_filter.grid(row=0, column=1, sticky="e")
        self.ent_filter.grid(row=0, column=2, sticky="w")
        self.btn_filter.grid(row=0, column=3, sticky="w", padx=(6,10))

        self.btn_save.grid(row=1, column=0, sticky="w", pady=(6,0))
        self.btn_load.grid(row=1, column=1, sticky="w", pady=(6,0))
        self.btn_export.grid(row=1, column=2, sticky="w", pady=(6,0))

        # Table layout
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.vsb.grid(row=0, column=1, sticky="ns")
        self.hsb.grid(row=1, column=0, sticky="ew", columnspan=2)

        self.frame_table.rowconfigure(0, weight=1)
        self.frame_table.columnconfigure(0, weight=1)

        # Configure root resizing
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

    def add_student(self):
        nome = self.ent_nome.get().strip()
        idade = self.ent_idade.get().strip()
        curso = self.ent_curso.get().strip()
        nota = self.ent_nota.get().strip()

        # Validações simples
        if not nome:
            messagebox.showwarning("Validação", "O campo 'Nome' é obrigatório.")
            return
        try:
            idade_val = int(idade)
            if idade_val < 0:
                raise ValueError()
        except Exception:
            messagebox.showwarning("Validação", "Informe uma idade inteira válida.")
            return

        try:
            nota_val = float(nota)
            if nota_val < 0 or nota_val > 100:
                # assumimos escala 0-100; se desejar 0-10, ajuste aqui
                messagebox.showwarning("Validação", "Informe uma nota entre 0 e 100.")
                return
        except Exception:
            messagebox.showwarning("Validação", "Informe uma nota numérica válida.")
            return

        # Adiciona ao DataFrame
        new_row = {"Nome": nome, "Idade": idade_val, "Curso": curso, "Nota Final": nota_val}
        self.df = pd.concat([self.df, pd.DataFrame([new_row])], ignore_index=True)
        messagebox.showinfo("Sucesso", f"Aluno '{nome}' adicionado.")
        self.clear_form()
        self.refresh_table()

    def clear_form(self):
        self.ent_nome.delete(0, tk.END)
        self.ent_idade.delete(0, tk.END)
        self.ent_curso.delete(0, tk.END)
        self.ent_nota.delete(0, tk.END)

    def refresh_table(self):
        # Limpa a tree
        for r in self.tree.get_children():
            self.tree.delete(r)
        # Mostra todos os registros
        for _, row in self.df.iterrows():
            self.tree.insert("", tk.END, values=(row['Nome'], int(row['Idade']), row['Curso'], float(row['Nota Final'])))

        # Reset filtered_df (quando exibir todos)
        self.filtered_df = self.df.copy()

    def filter_above_average(self):
        txt = self.ent_filter.get().strip()
        if not txt:
            messagebox.showwarning("Validação", "Informe a média para filtrar.")
            return
        try:
            threshold = float(txt)
        except Exception:
            messagebox.showwarning("Validação", "Informe uma média numérica válida.")
            return

        self.filtered_df = self.df[self.df['Nota Final'] > threshold].copy()
        # Atualiza a tabela apenas com os filtrados
        for r in self.tree.get_children():
            self.tree.delete(r)
        for _, row in self.filtered_df.iterrows():
            self.tree.insert("", tk.END, values=(row['Nome'], int(row['Idade']), row['Curso'], float(row['Nota Final'])))

        messagebox.showinfo("Filtro", f"{len(self.filtered_df)} aluno(s) com nota maior que {threshold}.")

    def save_csv(self):
        if self.df.empty:
            messagebox.showwarning("Salvar CSV", "Não há dados para salvar.")
            return
        filepath = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")], title="Salvar CSV")
        if not filepath:
            return
        try:
            # Salvamos com index False
            self.df.to_csv(filepath, index=False)
            messagebox.showinfo("Salvar CSV", f"Dados salvos em: {filepath}")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao salvar CSV:\n{e}")

    def load_csv(self):
        filepath = filedialog.askopenfilename(filetypes=[("CSV files","*.csv")], title="Abrir CSV")
        if not filepath:
            return
        try:
            loaded = pd.read_csv(filepath)
            # Validar colunas
            missing = [c for c in CSV_COLUMNS if c not in loaded.columns]
            if missing:
                messagebox.showerror("Erro", f"O arquivo CSV está faltando colunas obrigatórias: {missing}")
                return

            # Normaliza tipos
            loaded = loaded[CSV_COLUMNS].copy()
            loaded['Idade'] = loaded['Idade'].astype(int)
            loaded['Nota Final'] = loaded['Nota Final'].astype(float)

            self.df = loaded.reset_index(drop=True)
            self.refresh_table()
            messagebox.showinfo("Carregar CSV", f"Dados carregados de: {os.path.basename(filepath)}")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao carregar CSV:\n{e}")

    def export_filtered_csv(self):
        if self.filtered_df.empty:
            messagebox.showwarning("Exportar", "Não há dados filtrados para exportar. Execute um filtro antes de exportar.")
            return
        filepath = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")], title="Exportar CSV Filtrado")
        if not filepath:
            return
        try:
            self.filtered_df.to_csv(filepath, index=False)
            messagebox.showinfo("Exportar", f"Relatório filtrado salvo em: {filepath}")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao exportar CSV:\n{e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = StudentManagerApp(root)
    root.geometry("900x420")
    root.mainloop()
