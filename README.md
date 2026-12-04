# Sistema Bancário SQL

Aplicativo desktop em Python para cadastro de clientes bancários em SQL Server, com exportação dos dados para JSON e um gráfico de BI com o volume de cadastros por dia.

Projeto pessoal de Vinicius Vasconcelos Pereira — engenheiro de software Jr em transição para engenharia de dados. É o projeto que melhor conta a história da migração de carreira: o domínio bancário dele, agora aplicado em código, SQL e dados.

## O que o projeto faz

- **Cadastro (`app_banco.py`)** — interface gráfica em CustomTkinter com nome, CPF, endereço e telefone. Valida o CPF (11 dígitos, só números) e os campos obrigatórios antes de inserir.
- **Banco de dados** — SQL Server Express local, banco `SistemaBancario`, tabela `Usuarios` e as views `vw_RelatorioUsuarios` e `vw_ResumoCadastros`, que o aplicativo consulta. Atenção: os scripts de criação da tabela e das views (`queries.sql`) não estão neste repositório — precisam ser recriados (ver "Limitações e próximos passos").
- **Exportação** — a cada cadastro, os dados são exportados de `vw_RelatorioUsuarios` para `usuarios_bancario.json` (pandas + SQLAlchemy).
- **BI** — o gráfico `dashboard_cadastros.png` é gerado a partir de `vw_ResumoCadastros`, com o volume de cadastros por dia (matplotlib).

## Como rodar

Pré-requisitos: Python 3.10+, SQL Server Express local com o banco `SistemaBancario`, a tabela `Usuarios` e as views `vw_RelatorioUsuarios` e `vw_ResumoCadastros` criadas.

```bash
pip install -r requirements.txt
python app_banco.py
```

Para gerar o executável Windows (.exe) com PyInstaller:

```bash
pyinstaller app_banco.spec
```

O executável fica em `dist/app_banco.exe` e salva o JSON e o gráfico na mesma pasta onde está rodando.

## Estrutura

```
.
├── app_banco.py                    # Aplicativo (interface + cadastro + BI)
├── app_banco.spec                  # Configuração do PyInstaller
├── usuarios_bancario.exemplo.json  # Exemplo ANÔNIMO do JSON exportado (dados fictícios)
├── dashboard_cadastros.png         # Exemplo do gráfico de BI gerado
└── requirements.txt
```

## Dados — atenção à privacidade

O arquivo real `usuarios_bancario.json`, gerado pelo aplicativo a cada cadastro, **não está neste repositório** — ele é ignorado pelo `.gitignore`, porque contém dados pessoais (nome, CPF, telefone, endereço).

O arquivo `usuarios_bancario.exemplo.json` é apenas um exemplo do formato, com personagens fictícios e CPFs inventados, para mostrar a estrutura do JSON exportado sem expor dados reais. Nunca suba o JSON real para um repositório público.

## Tecnologias

Python 3, CustomTkinter, pandas, SQLAlchemy, pyodbc, matplotlib, SQL Server (T-SQL), PyInstaller.

## Limitações e próximos passos

- **Segurança — corrigir antes de apresentar em entrevista:** o `INSERT` em `app_banco.py` hoje é montado com f-string, interpolando direto o que o usuário digitou. Isso deixa o aplicativo vulnerável a SQL injection. O correto é usar query parametrizada (`sqlalchemy.text()` com parâmetros `:nome`, `:cpf`, etc.).
- A string de conexão está fixa no código (`localhost\SQLEXPRESS`, autenticação Windows) — mover para um `config.py` / variável de ambiente.
- Sem testes automatizados.
- Não há script de criação do schema: a tabela `Usuarios` e as views `vw_RelatorioUsuarios` e `vw_ResumoCadastros` precisam ser recriadas para o projeto rodar do zero.
- Próximos passos: corrigir o INSERT parametrizado, extrair a conexão para configuração e adicionar um script de criação do schema (`queries.sql`) completo e versionado.
