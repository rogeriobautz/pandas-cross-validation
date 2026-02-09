# Dicas rápidas: `.venv` e Auto Reload

## Usando corretamente o `.venv`

### O que é
O `.venv` é um **ambiente virtual do Python**. Ele garante que:
- As dependências do projeto não misturem com as do sistema
- Você saiba exatamente **qual Python e qual pip** estão sendo usados

### Boas práticas
- Sempre crie o ambiente virtual dentro do projeto:
  ```bash
  python -m venv .venv
Ative o .venv antes de instalar ou rodar qualquer coisa:

source .venv/bin/activate   # Linux / macOS
.venv\Scripts\activate      # Windows
Como saber qual pip está sendo usado
Depois de ativar o .venv, rode:

which pip        # Linux / macOS
where pip        # Windows
O caminho deve apontar para .venv.
Exemplo:

/meu-projeto/.venv/bin/pip
Se não apontar, o ambiente virtual não está ativo.

Auto Reload (recarregar automaticamente ao salvar)
O que é
Auto reload faz a aplicação reiniciar sozinha quando você altera um arquivo de código.
Isso acelera muito o desenvolvimento.

Exemplos comuns
FastAPI
uvicorn main:app --reload
Flask
flask run --debug
Python genérico (watchfiles)
watchfiles 'python main.py'
Atenção
Nunca use auto reload em produção

Ele consome mais recursos e pode causar múltiplos processos

Quando usar
✅ Desenvolvimento local
❌ Produção / containers finais

Resumo rápido
Sempre ative o .venv antes de usar pip

Confirme o pip com which pip / where pip

Use auto reload só em ambiente de desenvolvimento


Se quiser, depois a gente pode:
- enxugar ainda mais (estilo README minimalista)
- adaptar pra FastAPI / Flask / Django especificamente
- adicionar um checklist de debug 👀
