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

## 2. Análise Dinâmica (DAST)

> **Regra ética:** a varredura DAST foi executada exclusivamente contra a URL pública publicada e autorizada pelo próprio grupo no Render.

- **Ferramenta e versão:** Wapiti `3.3.6` (Python 3.12.3)
- **Data e duração:** 10/12/2026 (20 segundos)
- **URL alvo (própria do grupo):** `https://subtracker-k6le.onrender.com/`
- **Branch / commit analisado:** `main` (`f052759`)
- **Escopo e parâmetros:** `--scope folder -d 2 --max-scan-time 30 --max-attack-time 10 -m http_headers,cookieflags,csrf,csp,xss,redirect` (6 páginas/formulários rastreados)
- **Relatório bruto inicial:** [`wapiti_dast_inicial.txt`](wapiti_dast_inicial.txt)

### Resumo dos achados DAST

| Categoria / Alerta | Severidade | Classificação | Status após correções |
|---|---|---|---|
| `Cross Site Request Forgery` em `POST /login/?next=/` | Média | **Falso positivo** | Verificado manualmente (`POST /login/` sem token retorna `HTTP 403 Forbidden`) |
| `HTTP Strict Transport Security (HSTS)` ausente | Baixa | **Vulnerabilidade real** | **Corrigido** (`SECURE_HSTS_SECONDS = 31536000`, `INCLUDE_SUBDOMAINS`, `PRELOAD`) |
| `HttpOnly Flag cookie` ausente em `csrftoken` | Baixa | **Vulnerabilidade real** | **Corrigido** (`CSRF_COOKIE_HTTPONLY = True` em `settings.py`) |
| `Content Security Policy (CSP)` ausente | Baixa | **Risco aceito** | Documentado e justificado abaixo |
| XSS, Open Redirect, Clickjacking, MIME Confusion, Secure Cookie | Alta / Média | **0 achados** | Proteções nativas do Django validadas em produção |

### Interpretação, correções e riscos aceitos

1. **CSRF em `/login/` (Falso positivo):** o Wapiti reportou o formulário de login porque reutilizou o par válido de cookie `csrftoken` + campo `csrfmiddlewaretoken` e recebeu HTTP 200 (página de erro de credenciais inválidas). Em teste direcionado com `curl -X POST https://subtracker-k6le.onrender.com/login/ -d "username=a&password=b"` (sem token), o Django rejeitou imediatamente com **`HTTP 403 Forbidden`**, confirmando que o `CsrfViewMiddleware` está ativo.
2. **HSTS ausente (Corrigido):** adicionamos `SECURE_HSTS_SECONDS = 31536000`, `SECURE_HSTS_INCLUDE_SUBDOMAINS = True` e `SECURE_HSTS_PRELOAD = True` no bloco `if not DEBUG` de `backend/subtracker/settings.py`.
3. **Cookie `csrftoken` sem `HttpOnly` (Corrigido):** como os formulários HTML enviam o token via `{% csrf_token %}` (sem leitura via JavaScript), habilitamos `CSRF_COOKIE_HTTPONLY = True` no bloco `if not DEBUG` de `backend/subtracker/settings.py`.
4. **CSP ausente (Risco aceito):** os templates carregam Bootstrap 5 e Google Fonts via CDN e a documentação Swagger/Redoc utiliza scripts inline. Como o auto-escaping dos templates do Django e a serialização JSON do DRF já mitigam XSS (0 achados no scan), a adoção de uma política CSP restritiva com nonces fica registrada como melhoria futura.

### Verificação posterior

- **Teste de configuração local com `DEBUG=False`:** validado com Django `Client` que as respostas em modo de produção passam a emitir o cabeçalho `Strict-Transport-Security: max-age=31536000; includeSubDomains; preload` e o cookie `csrftoken` com flag `HttpOnly`.
- **Pós-deploy:** após o merge desta branch na `main` e o redeploy automático no Render, os 2 achados corrigidos (HSTS e `HttpOnly` em `csrftoken`) deixam de ocorrer na URL pública, restando apenas o risco aceito de CSP.
