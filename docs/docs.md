# Base de Conhecimento: Python, Pandas, SQL e Streamlit
## Contexto: Engenharia de Dados e Dashboards (MySQL <-> Postgres)

### 1. Regex e Extração de Strings
**Problema:** O uso de `.*` (ponto asterisco) é "guloso" e pode causar erros de match quando a string contém sufixos variados ou caracteres invisíveis.
**Solução:** Usar negação de caracteres delimitadores.
* **Padrão Robusto:** `([^/]+)`
    * Significado: "Capture tudo que NÃO for uma barra".
    * Uso: Ideal para extrair IDs dentro de URLs/Paths, independente do que vem depois.
* **Código:**
    ```python
    # Extrai o ID entre 'v2/' e a próxima barra, ignorando o resto
    df['urn_id'] = df['path'].str.extract(r"products/v2/([^/]+)")[0]
    ```

### 2. Performance: SQL vs. Pandas
**Princípio:** "Filtre na fonte, refine na memória."
* **Evitar:** Carregar tabelas inteiras (`SELECT *`) para filtrar no Pandas (`df[df['col'].str.contains(...)]`). Isso consome muita rede e RAM.
* **Preferir:** Usar `WHERE` e `LIKE` no SQL.
* **Parâmetros Seguros:** Usar `params` do SQLAlchemy para evitar SQL Injection e erros de sintaxe.
    ```python
    query = text("SELECT * FROM products WHERE path LIKE :pattern LIMIT 100")
    df = pd.read_sql(query, conn, params={"pattern": f"%{valor}%"})
    ```

### 3. Resiliência e Timeouts
**Problema:** Queries pesadas (`LIKE '%...%'`) podem travar o banco de produção.
**Solução:** Definir timeouts na conexão ou na execução.
* **MySQL:** Erro comum é o 2013 (Lost connection).
* **Implementação:**
    ```python
    # Define timeout de 5 segundos para esta execução específica
    with engine.connect().execution_options(timeout=5) as conn:
        df = pd.read_sql(query, conn)
    ```
* **Tratamento de Erro (UX):** Capturar exceções específicas para informar o usuário amigavelmente.

### 4. Limpeza de Dados (Data Cleaning)
**Função `dropna()`:**
* **Uso Crítico:** Essencial antes de converter colunas em listas para queries SQL (`IN (...)`).
* **Risco:** Se houver `NaN` (nulos) resultantes de falhas no Regex, a query SQL subsequente falhará ou ficará malformada.
    ```python
    lista_ids = df['urn_id'].dropna().unique().tolist()
    ```

### 5. Streamlit: Boas Práticas e Erros Comuns
* **Circular Import:** Nunca nomeie seu script como `streamlit.py` ou importe o próprio arquivo dentro dele. Isso gera erro de módulo parcialmente inicializado.
* **Estabilidade:** O `st.dataframe()` é mais estável para grandes volumes de dados do que o Data Viewer nativo de IDEs (como VS Code) ao lidar com conexões de banco ativas.
* **Cache:** Usar `@st.cache_data` para evitar reprocessamento de queries pesadas.
    * *Dica:* Incluir botão para limpar cache (`st.cache_data.clear()`) em casos de timeout.

### 6. Gerenciamento de Conexão (SQLAlchemy)
**Context Managers (`with` statement):**
* Sempre usar `with engine.connect() as conn:` para garantir que a conexão seja fechada (commit/rollback) e devolvida ao pool, evitando travamentos no banco ou na IDE.

### 7. Ambientes Virtuais (venv) e Gerenciamento de Dependências 📦

O ambiente virtual é uma camada de isolamento que garante que as bibliotecas de um projeto não interfiram em outros projetos ou no Python do sistema operacional.

#### 1️⃣ Ciclo de Vida do Ambiente (Terminal)
A criação é universal, mas a ativação depende do seu Shell/Sistema:

* **Criar:** `python -m venv .venv` (Cria a pasta oculta `.venv` no diretório atual).
* **Ativar (Windows PowerShell):** `.\.venv\Scripts\Activate.ps1`
* **Ativar (Windows CMD):** `.\.venv\Scripts\activate.bat`
* **Ativar (Linux/macOS/WSL):** `source .venv/bin/activate`
* **Desativar:** Basta digitar `deactivate` em qualquer terminal ativo.

#### 2️⃣ Configuração em IDEs e Notebooks
Para que o código reconheça as bibliotecas instaladas no ambiente:

* **VS Code (Interpretador):** 1. Abra o Command Palette (`Ctrl+Shift+P`).
    2. Digite `Python: Select Interpreter`.
    3. Selecione a opção que contém `('.venv': venv)`.
* **Jupyter Notebook / Interactive Window:**
    1. No canto superior direito do arquivo `.ipynb`, clique em `Select Kernel`.
    2. Escolha o kernel correspondente ao seu `.venv`.
    3. *Nota:* Se o kernel não aparecer, instale o suporte dentro do venv: `pip install ipykernel`.

#### 3️⃣ Gestão com requirements.txt
O "contrato" de dependências do projeto para garantir reprodutibilidade:

* **Gerar (Freeze):** `pip freeze > requirements.txt`
    * *O que faz:* Salva todas as bibliotecas e versões exatas instaladas no momento.
* **Instalar (Restore):** `pip install -r requirements.txt`
    * *O que faz:* Lê o arquivo e instala todas as dependências listadas de uma só vez.
* **Boa Prática:** Sempre gere um novo `freeze` após instalar uma biblioteca nova que será usada no código de produção.

#### 4️⃣ Erros Comuns e Soluções
* **Permissão no PowerShell:** Se o script de ativação for bloqueado, execute: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process`.
* **Bibliotecas "não encontradas":** Geralmente ocorre porque a biblioteca foi instalada no Python global, mas o VS Code está usando o `.venv` (ou vice-versa). Verifique sempre com `pip list` após ativar o ambiente.

### 8. Trabalhando com Scripts Externos e Auto-reload 🔄

Ao desenvolver lógicas em arquivos `.py` para usar no Jupyter, o Python não atualiza automaticamente as funções se o código fonte mudar. 

#### 1️⃣ O problema do Cache de Import
* Uma vez importado (`import utilidades`), o módulo fica "congelado" na memória do Kernel.
* Salvar o arquivo `.py` não altera o comportamento das funções já carregadas no Notebook.

#### 2️⃣ A Solução: Extensão `autoreload`
Para evitar ter que reiniciar o Kernel toda hora, use estes comandos no topo do seu Notebook:

```python
%load_ext autoreload
%autoreload 2

import utilidades as util
```

### 9. Estrutura de Pastas e Importação de Módulos (Packages) 📂

Para projetos profissionais, separamos Notebooks (`.ipynb`) de Scripts de lógica (`.py`). Como o Python busca módulos apenas na pasta onde o arquivo está sendo executado, usamos uma estratégia para "conectar" pastas irmãs.

#### 1️⃣ Estrutura de Pastas Alvo
    ```text
    projeto/
    ├── notebooks/
    │   └── analise.ipynb  <-- Onde você está trabalhando
    └── src/
        └── utilidades.py  <-- Funções que você quer importar

    ```
Rir é o melhor remédio, porque eu realmente tentei te entregar o mapa-múndi quando você só queria o endereço do vizinho. Foi mal pelo excesso de bagagem!

Aqui está o Item 9 purinho, consolidado e em markdown raw, pronto para o seu agente de IA não se perder nas pastas:

Markdown
### 9. Organização de Pastas e Importações (Subpastas) 📂

Para projetos profissionais, separamos Notebooks (`.ipynb`) de Scripts de lógica (`.py`). Como o Python busca módulos apenas na pasta onde o arquivo está sendo executado, usamos uma estratégia para "conectar" pastas irmãs.

#### 1️⃣ Estrutura de Pastas Alvo
```text
projeto/
├── notebooks/
│   └── analise.ipynb  <-- Onde você está trabalhando
└── src/
    └── utilidades.py  <-- Funções que você quer importar
```
#### 2️⃣ Por que não usar barras (../src) no Import?
- **Módulos vs. Arquivos:** O comando `import` do Python não aceita barras `/` ou caminhos relativos de diretório. Ele usa o ponto `.` para navegar em pacotes.

- **Isolamento:** Se o notebook está em `/notebooks`, o Python está "preso" ali e não enxerga a pasta `/src` por padrão.

#### 3️⃣ Solução: Ajuste Dinâmico do sys.path
Para que o notebook consiga importar da pasta `src`, adicione este snippet no topo do `.ipynb`:
```python
import sys
import os

# 1. Sobe um nível (..) a partir da pasta atual para achar a raiz do projeto
raiz = os.path.abspath(os.path.join('..'))

# 2. Adiciona a raiz ao mapa de busca do Python (sys.path)
if raiz not in sys.path:
    sys.path.append(raiz)

# 3. Agora o Python enxerga a raiz e permite o import via pacote
from src import utilidades as util
```
#### 4️⃣ Dicas de Ouro para o Agente de IA
Ponto de Partida: O `os.path.join('..')` assume que o notebook está exatamente um nível abaixo da raiz.

Verificação: Se der `ModuleNotFoundError`, rode `print(sys.path)` para depurar quais caminhos o Python está varrendo.

Sintaxe: Após o append, o import vira `from pasta import arquivo`.

### 10. Depurando o Ambiente Virtual "Zumbi" 🧟‍♂️

Às vezes o terminal exibe o nome do ambiente `(.venv)`, mas as variáveis de sistema não foram atualizadas. Isso é um erro de "ativação fantasma".

#### 1️⃣ O Teste da Verdade
Sempre desconfie do prompt. Use os comandos de localização:
* `which python3`: Se retornar `/usr/bin/python3`, você está fora do ambiente.
* `which python`: Se retornar `not found`, o ambiente está quebrado.

#### 2️⃣ Como Forçar a Execução Correta
Ignore o atalho global e aponte diretamente para o binário dentro da pasta do projeto. Isso anula qualquer erro de `PATH`:
```bash
# Para instalar pacotes:
./.venv/bin/python3 -m pip install -e .

# Para rodar seu script:
./.venv/bin/python3 main.py
```

### 11. Verificação Pós-Instalação Editável 🏗️

Após rodar `python -m pip install -e .`, o projeto está integrado ao ambiente virtual. Isso resolve o problema de caminhos (paths) de forma definitiva.

#### 1️⃣ Como Testar no Notebook
Abra qualquer notebook em qualquer subpasta e tente:
```python
import src.utilidades as util
# Se não der erro, a mágica funcionou!
```