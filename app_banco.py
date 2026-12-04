import pandas as pd
import sqlalchemy
import urllib
import customtkinter as ctk
from tkinter import messagebox
import matplotlib.pyplot as plt
import os
import sys

# --- LÓGICA DE CAMINHO PARA EXECUTÁVEL ---
# Descobre onde o programa está rodando para salvar os arquivos no lugar certo
if getattr(sys, 'frozen', False):
    # Se for o executável (.exe)
    diretorio_atual = os.path.dirname(sys.executable)
else:
    # Se for o script rodando no VS Code
    diretorio_atual = os.path.dirname(os.path.abspath(__file__))

caminho_json = os.path.join(diretorio_atual, 'usuarios_bancario.json')
caminho_grafico = os.path.join(diretorio_atual, 'dashboard_cadastros.png')

# --- CONFIGURAÇÃO DO BANCO ---
server = 'localhost\\SQLEXPRESS'
database = 'SistemaBancario'
driver = '{ODBC Driver 17 for SQL Server}'
params = urllib.parse.quote_plus(f'DRIVER={driver};SERVER={server};DATABASE={database};Trusted_Connection=yes;')
engine = sqlalchemy.create_engine(f"mssql+pyodbc:///?odbc_connect={params}")

# --- FUNÇÃO DE BI (GERAR GRÁFICO) ---
def gerar_grafico_bi():
    try:
        query = "SELECT * FROM SistemaBancario.dbo.vw_ResumoCadastros"
        df_resumo = pd.read_sql(query, engine)

        if not df_resumo.empty:
            plt.figure(figsize=(6, 4))
            plt.bar(df_resumo['Data'].astype(str), df_resumo['Total_Cadastros'], color='green')
            plt.title('Volume de Cadastros por Dia')
            plt.xlabel('Data')
            plt.ylabel('Quantidade')
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            # Salva no caminho dinâmico
            plt.savefig(caminho_grafico)
            print(f"📊 Dashboard atualizado em: {caminho_grafico}")
            plt.close() 
    except Exception as e:
        print(f"Erro ao gerar gráfico: {e}")

# --- FUNÇÃO DE ATUALIZAÇÃO ---
def atualizar_json():
    try:
        df = pd.read_sql("SELECT * FROM SistemaBancario.dbo.vw_RelatorioUsuarios", engine)
        # Salva no caminho dinâmico
        df.to_json(caminho_json, orient='records', indent=4, force_ascii=False, date_format='iso')
        print(f"✅ JSON Atualizado em: {caminho_json}")
        gerar_grafico_bi()
    except Exception as e:
        print(f"Erro ao atualizar arquivos: {e}")

# --- FUNÇÃO DE CADASTRO ---
def cadastrar_usuario():
    nome = entry_nome.get()
    cpf = entry_cpf.get()
    endereco = entry_endereco.get()
    telefone = entry_telefone.get()

    if not cpf.isdigit() or len(cpf) != 11:
        messagebox.showerror("Erro de Segurança", "CPF inválido! Digite apenas os 11 números.")
        return

    if nome == "" or endereco == "":
        messagebox.showwarning("Aviso", "Preencha todos os campos obrigatórios!")
        return

    try:
        query = f"INSERT INTO Usuarios (Nome, CPF, Endereco, Telefone) VALUES ('{nome}', '{cpf}', '{endereco}', '{telefone}')"
        with engine.begin() as conn:
            conn.execute(sqlalchemy.text(query))
        
        messagebox.showinfo("Sucesso", f"Usuário {nome} cadastrado com sucesso!")
        limpar_campos()
        atualizar_json() 
        
    except Exception as e:
        messagebox.showerror("Erro SQL", f"Erro ao inserir no banco: {e}")

def limpar_campos():
    entry_nome.delete(0, 'end')
    entry_cpf.delete(0, 'end')
    entry_endereco.delete(0, 'end')
    entry_telefone.delete(0, 'end')

# --- INTERFACE VISUAL (CustomTkinter) ---
ctk.set_appearance_mode("dark")
app = ctk.CTk()
app.title("Sistema Bancário - Cadastro & BI")
app.geometry("400x550")

ctk.CTkLabel(app, text="CADASTRO DE CLIENTES", font=("Arial", 20, "bold")).pack(pady=20)

entry_nome = ctk.CTkEntry(app, placeholder_text="Nome Completo", width=300)
entry_nome.pack(pady=10)

entry_cpf = ctk.CTkEntry(app, placeholder_text="CPF (Somente números)", width=300)
entry_cpf.pack(pady=10)

entry_endereco = ctk.CTkEntry(app, placeholder_text="Endereço", width=300)
entry_endereco.pack(pady=10)

entry_telefone = ctk.CTkEntry(app, placeholder_text="Telefone", width=300)
entry_telefone.pack(pady=10)

btn_salvar = ctk.CTkButton(app, text="Salvar no SQL Server", command=cadastrar_usuario, fg_color="green", hover_color="darkgreen")
btn_salvar.pack(pady=30)

app.mainloop()