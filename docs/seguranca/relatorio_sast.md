# Relatório SAST — SubTracker

**Responsável:** Lucas Abrantes  
**Tipo de análise:** SAST (análise estática do código-fonte) + análise de dependências  
**Relatórios brutos:** [`docs/seguranca/sast/`](sast/)

---

## 1. Antes da análise

### 1.1 Escopo

| Item | Valor |
| --- | --- |
| Repositório | https://github.com/LucasAbrantes2006/SubTracker |
| Branch | `main` |
| Commit analisado (análise inicial) | `____` |
| Commit analisado (reanálise) | `____` |
| Pastas analisadas | `backend/` (apps `assinaturas`, `api` e projeto `subtracker`) |
| Pastas excluídas | `backend/*/migrations/`, `venv/`, `backend/staticfiles/` |
| Dependências analisadas | `requirements/requirements.txt` |

As migrations foram excluídas porque são geradas automaticamente pelo Django e não têm lógica escrita pelo grupo. A pasta `venv/` tem código de terceiros, que é verificado separadamente pela análise de dependências.

O código analisado pertence ao grupo e está no repositório do próprio projeto. A análise estática não executa a aplicação nem acessa sistemas de terceiros.

### 1.2 Ferramentas

| Ferramenta | Versão | Finalidade |
| --- | --- | --- |
| Bandit | `____` | SAST do código Python (padrões inseguros: senhas fixas, `eval`, requisições sem timeout, etc.) |
| pip-audit | `____` | Verificação de vulnerabilidades conhecidas (CVE) nas dependências do `requirements.txt` |
| `manage.py check --deploy` | Django `____` | Verificação das configurações de segurança do Django para produção |

O pip-audit e o `check --deploy` complementam o Bandit, mas não substituem a análise estática do código.

---

## 2. Durante a análise

### 2.1 Comandos executados

Executados na raiz do repositório, com o ambiente virtual ativado:

```bash
pip install -r requirements/dev.txt

bandit --version
bandit -r backend -x backend/assinaturas/migrations,backend/api/migrations -f txt -o docs/seguranca/sast/bandit_inicial.txt
bandit -r backend -x backend/assinaturas/migrations,backend/api/migrations -f json -o docs/seguranca/sast/bandit_inicial.json

pip-audit --version
pip-audit -r requirements/requirements.txt -f markdown -o docs/seguranca/sast/pip_audit_inicial.md

cd backend
python manage.py check --deploy > ../docs/seguranca/sast/check_deploy_inicial.txt 2>&1
```

O `check --deploy` foi executado com `DEBUG=False` no `.env` local, para simular o ambiente de produção.

### 2.2 Registro da execução

| Ferramenta | Data | Duração | Parâmetros | Arquivo gerado |
| --- | --- | --- | --- | --- |
| Bandit | `__/__/____` | `____` | `-r backend -x migrations` (todas as severidades e confianças) | `sast/bandit_inicial.txt` e `.json` |
| pip-audit | `__/__/____` | `____` | `-r requirements/requirements.txt` | `sast/pip_audit_inicial.md` |
| check --deploy | `__/__/____` | `____` | `DEBUG=False` | `sast/check_deploy_inicial.txt` |

---

## 3. Depois da análise

### 3.1 Resumo dos achados iniciais

| Ferramenta | Alta | Média | Baixa | Total |
| --- | --- | --- | --- | --- |
| Bandit | `__` | `__` | `__` | `__` |
| pip-audit | `__` | `__` | `__` | `__` |
| check --deploy | — | — | — | `__` avisos |

Linhas de código analisadas pelo Bandit: `____` (campo `Total lines of code` do relatório).

### 3.2 Classificação dos achados

Critério de prioridade: **severidade** (impacto se for explorado) combinada com a **probabilidade** de exploração no contexto do SubTracker (aplicação pública, com login, sem dados bancários).

| ID | Ferramenta / regra | Arquivo:linha | Severidade | Probabilidade | Prioridade | Situação |
| --- | --- | --- | --- | --- | --- | --- |
| S-01 | `____` | `____` | `____` | `____` | `____` | Corrigido / Falso positivo / Risco aceito |
| S-02 | `____` | `____` | `____` | `____` | `____` | `____` |
| S-03 | `____` | `____` | `____` | `____` | `____` | `____` |

### 3.3 Falsos positivos

| ID | Motivo |
| --- | --- |
| `____` | `____` |

### 3.4 Correções realizadas

| ID | O que foi alterado | Commit da correção |
| --- | --- | --- |
| `____` | `____` | `____` |

### 3.5 Riscos aceitos

| ID | Justificativa |
| --- | --- |
| `____` | `____` |

### 3.6 Medidas de segurança já previstas na configuração

Estas medidas estão em `backend/subtracker/settings.py` e foram conferidas pelo `check --deploy`:

| Medida | Configuração |
| --- | --- |
| Segredos fora do código | `SECRET_KEY`, `DATABASE_URL` e token da AwesomeAPI lidos do `.env` / variáveis de ambiente (`python-decouple`) |
| `.env` não versionado | `.gitignore` ignora `.env` e mantém apenas o `.env.example` |
| DEBUG desligado em produção | `DEBUG` vem da variável de ambiente e o padrão é `False` |
| Hosts restritos | `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS` só com o domínio publicado |
| HTTPS obrigatório | `SECURE_SSL_REDIRECT`, `SECURE_PROXY_SSL_HEADER` e HSTS de 1 ano quando `DEBUG=False` |
| Cookies seguros | `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` e `SESSION_COOKIE_HTTPONLY` |
| Proteção contra clickjacking | `X_FRAME_OPTIONS = "DENY"` |
| Cabeçalhos | `SECURE_CONTENT_TYPE_NOSNIFF` e `SECURE_REFERRER_POLICY = "same-origin"` |
| API protegida | Permissão padrão `IsAuthenticated`, JWT com expiração de 30 min e limite de requisições (`60/hour` anônimo, `1000/hour` autenticado) |
| Senhas | Hash padrão do Django e os quatro validadores de senha ativos |

---

## 4. Verificação após as correções

### 4.1 Comandos da reanálise

```bash
bandit -r backend -x backend/assinaturas/migrations,backend/api/migrations -f txt -o docs/seguranca/sast/bandit_final.txt
bandit -r backend -x backend/assinaturas/migrations,backend/api/migrations -f json -o docs/seguranca/sast/bandit_final.json
pip-audit -r requirements/requirements.txt -f markdown -o docs/seguranca/sast/pip_audit_final.md
cd backend
python manage.py check --deploy > ../docs/seguranca/sast/check_deploy_final.txt 2>&1
```

### 4.2 Comparação inicial × final

| Ferramenta | Achados iniciais | Achados finais | Diferença |
| --- | --- | --- | --- |
| Bandit | `__` | `__` | `__` |
| pip-audit | `__` | `__` | `__` |
| check --deploy | `__` | `__` | `__` |

### 4.3 Conclusão

`____`

---

## 5. Referências

- Bandit: https://bandit.readthedocs.io/
- pip-audit: https://github.com/pypa/pip-audit
- Checklist de implantação do Django: https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/
- OWASP Top 10: https://owasp.org/www-project-top-ten/
