# Relatório de Segurança (SAST e DAST) — SubTracker

## 1. Análise Estática (SAST)

- **Ferramenta e versão:** Bandit `1.9.4` (Python 3.12.3)
- **Data de execução:** 10/12/2026
- **Branch / commit base analisado:** `feat/ajustes-finais-fase2` (a partir da `main` em `f052759`)
- **Alvo / escopo:** Pasta `backend/` (todo o código Python do projeto Django — 1.255 linhas de código analisadas)
- **Comando inicial:** `bandit -r backend -f txt -o docs/seguranca/bandit_relatorio.txt`
- **Relatório bruto inicial:** [`bandit_relatorio.txt`](bandit_relatorio.txt)

### Resumo dos achados (varredura completa)

| Severidade | Quantidade |
|---|---|
| High | 0 |
| Medium | 0 |
| Low | 6 |

### Análise e triagem

- Todos os **6 achados de severidade Low** correspondem à regra `B106 (hardcoded_password_funcarg)` nos arquivos `backend/api/tests.py` e `backend/assinaturas/tests.py`.
- **Classificação:** **Falso positivo** — são senhas fictícias usadas apenas para criar usuários temporários em banco de dados em memória durante a execução dos testes automatizados (`python manage.py test`). Nenhuma senha ou credencial real está no código.
- Nenhum achado foi identificado nos arquivos de código da aplicação (`settings.py`, `models.py`, `forms.py`, `views.py`, `cotacoes.py`, `admin.py`, `api/views.py`, `api/serializers.py`).

### Verificação posterior (código de produção)

Executamos uma segunda varredura focada apenas no código da aplicação (excluindo os arquivos de teste — 1.018 linhas analisadas):

- **Comando:** `bandit -r backend --exclude backend/api/tests.py,backend/assinaturas/tests.py -f txt -o docs/seguranca/bandit_producao.txt`
- **Relatório bruto:** [`bandit_producao.txt`](bandit_producao.txt)
- **Resultado:** **0 achados** (High: 0, Medium: 0, Low: 0).

### Boas práticas já aplicadas no código

- `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` e `DATABASE_URL` carregados por variáveis de ambiente (`.env` listado no `.gitignore`).
- Quando `DEBUG=False`, habilita `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_CONTENT_TYPE_NOSNIFF` e `X_FRAME_OPTIONS = 'DENY'`.
- Proteção contra CSRF ativa em todos os formulários HTML (`{% csrf_token %}`).
- Proteção contra SQL Injection usando exclusivamente o ORM do Django.
- Timeout explícito (`timeout=5`) e tratamento de exceções nas chamadas à AwesomeAPI.
- Isolamento de dados: todas as consultas filtram por `usuario=request.user`.

---

## 2. Análise Dinâmica (DAST) — Preencher após publicação

> **Regra obrigatória:** executar o OWASP ZAP **somente** contra a URL pública publicada pelo próprio grupo (ex.: Render / Railway / PythonAnywhere).

- **Ferramenta e versão:** OWASP ZAP (ex.: 2.15.x)
- **Data de execução:** *(preencher após o deploy)*
- **URL alvo (própria do grupo):** *(inserir URL HTTPS publicada)*
- **Tipo de varredura:** Baseline Scan / Automated Scan
- **Relatório bruto:** *(salvar em `docs/seguranca/zap_relatorio.html`)*

### Resumo dos achados DAST

| Risco | Quantidade inicial | Quantidade após correções |
|---|---|---|
| High | — | — |
| Medium | — | — |
| Low | — | — |
| Informational | — | — |

### Correções, falsos positivos e riscos aceitos

*(Descrever aqui os alertas encontrados pelo ZAP, o que foi corrigido no `settings.py`/cabeçalhos e o resultado da nova varredura.)*
