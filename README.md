<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/logo-dark.svg">
    <img src="images/logo.svg" alt="Logo do SubTracker" width="480">
  </picture>
</p>

# SubTracker

[![Status](https://img.shields.io/badge/status-fase_2-yellow)]()
[![Versão](https://img.shields.io/badge/versão-1.0.0-blue)]()
[![Python](https://img.shields.io/badge/python-3.12-blue)]()
[![Django](https://img.shields.io/badge/django-5.2-green)]()
[![Licença](https://img.shields.io/badge/licença-acadêmica-lightgrey)]()

**Instituição:** CEUB  
**Curso:** Ciência da Computação  
**Disciplina:** Desenvolvimento Web  
**Turma / Semestre:** 2026.2  
**Professor:** Felippe Pires Ferreira  
**Status do projeto:** Fase 2 (implementação, publicação e segurança)

| Link | Endereço |
| --- | --- |
| Aplicação publicada | `[preencher após o deploy]` |
| Documentação da API (Swagger) | `[preencher após o deploy]/api/docs/` |
| Relatórios de segurança | [`docs/seguranca/`](docs/seguranca/) |

---

## Sumário

- [1. Descrição do projeto](#1-descrição-do-projeto)
- [2. Funcionalidades](#2-funcionalidades)
- [3. Demonstração](#3-demonstração)
- [4. Tecnologias utilizadas](#4-tecnologias-utilizadas)
- [5. Arquitetura](#5-arquitetura)
- [6. Organização dos diretórios](#6-organização-dos-diretórios)
- [7. Participantes](#7-participantes)
- [8. Como executar](#8-como-executar)
- [9. Configuração](#9-configuração)
- [10. Publicação](#10-publicação)
- [11. Testes](#11-testes)
- [12. Segurança](#12-segurança)
- [13. Uso de inteligência artificial](#13-uso-de-inteligência-artificial)
- [14. Contribuição e fluxo de trabalho](#14-contribuição-e-fluxo-de-trabalho)
- [15. Histórico de versões](#15-histórico-de-versões)
- [16. Limitações e próximos passos](#16-limitações-e-próximos-passos)
- [17. Licença, referências e contato](#17-licença-referências-e-contato)

---

## 1. Descrição do projeto

Hoje é comum ter várias assinaturas ao mesmo tempo: streaming, academia, armazenamento em nuvem, servidor, aplicativo de produtividade. Como quase todas renovam sozinhas, a pessoa acaba perdendo a noção de quanto vai sair da conta no mês e de quando cada cobrança cai. Fica tudo espalhado entre fatura do cartão, e-mail e memória.

O SubTracker é uma aplicação web para juntar essas cobranças recorrentes em um lugar só. O usuário cadastra cada assinatura com valor, moeda, ciclo de cobrança e categoria, e o sistema mostra quanto ele gasta por mês e por ano, quais são as próximas renovações e quais serviços estão ativos ou já foram cancelados.

Como muitos serviços cobram em dólar ou euro, o sistema consulta a cotação do dia na AwesomeAPI e converte esses valores para real na hora de montar o relatório. Assim a projeção mostra um total em BRL mais próximo do que realmente vai aparecer na fatura.

O SubTracker não se conecta a banco nem a cartão. Ele serve para organização e planejamento, e os dados são informados pelo próprio usuário.

### Objetivos

- **Objetivo geral:** desenvolver uma aplicação web para cadastrar e acompanhar assinaturas e cobranças recorrentes, com projeção de gastos mensal e anual.
- **Objetivos específicos:**
  - permitir incluir, consultar, editar e excluir/desativar assinaturas;
  - filtrar assinaturas por categoria, status e intervalo de data de renovação;
  - gerar um relatório com a projeção mensal e anual consolidada, que possa ser exportado ou impresso;
  - converter valores em USD e EUR para BRL usando a cotação da AwesomeAPI;
  - disponibilizar uma API REST própria com os dados do usuário em JSON.

### Público-alvo

- pessoas que pagam várias assinaturas e querem controlar o orçamento pessoal;
- freelancers e profissionais de TI que mantêm serviços cobrados em moeda estrangeira (hospedagem, domínios, ferramentas);
- estudantes e jovens adultos começando a organizar as próprias finanças.

---

## 2. Funcionalidades

| Funcionalidade | Descrição | Status |
| --- | --- | --- |
| Autenticação | Cadastro, login e logout; cada usuário vê apenas as próprias assinaturas | Implementada |
| Cadastro de assinaturas | Incluir, consultar, editar e excluir assinaturas (serviço, valor, moeda, ciclo, categoria, status) | Implementada |
| Busca e filtros | Pesquisa por categoria, status (ativa/inativa) e intervalo de data de renovação | Implementada |
| Relatório financeiro | Projeção mensal e anual consolidada em BRL, com exportação em CSV e versão para impressão | Implementada |
| Conversão de moeda | Conversão de USD/EUR para BRL com cotação da AwesomeAPI | Implementada |
| API REST | Endpoints em JSON para assinaturas e projeção financeira, com autenticação JWT e Swagger | Implementada |

### Requisitos não funcionais

- **Segurança:** senhas com hash (padrão do Django), HTTPS em produção, `DEBUG` desligado em produção e segredos fora do repositório.
- **Usabilidade:** interface responsiva para computador e celular.
- **Confiabilidade:** se a AwesomeAPI não responder, o relatório usa a última cotação salva no banco em vez de travar.
- **Disponibilidade:** aplicação publicada em URL pública durante o período de avaliação.

---

## 3. Demonstração

**Aplicação:** `[preencher após o deploy]`

### Conta de teste

| Usuário | Senha |
| --- | --- |
| `[preencher]` | `[preencher]` |

A conta de teste tem apenas dados fictícios.

### Protótipos

| Tela | Descrição |
| --- | --- |
| [Dashboard](docs/prototipos/dashboard.pdf) | Visão geral com total mensal, projeção anual e próximas renovações |
| [Nova assinatura](docs/prototipos/newSubscription.pdf) | Formulário de cadastro de assinatura |
| [Analytics](docs/prototipos/analytics.pdf) | Relatório com gastos por categoria e projeção |

### Identidade visual

**Nome:** SubTracker, de *subscription* + *tracker*. A ideia é ser um nome curto que já diga o que o sistema faz.

**Logotipo:**

<img src="images/logo-icone.svg" alt="Ícone do SubTracker" width="96">

O ícone junta duas ideias do sistema: a seta circular em verde representa a renovação automática das assinaturas, e as barras crescentes no centro representam a projeção de gastos. O fundo azul-marinho e o verde esmeralda são as duas cores principais da paleta. Os arquivos estão em [`images/`](images/), em SVG (versão clara e escura) e PNG.

**Paleta de cores:**

| Cor | Hex | Uso |
| --- | --- | --- |
| Azul-marinho | `#0F172A` | Títulos, botões principais e valores totais |
| Verde esmeralda | `#10B981` | Assinaturas ativas e ações de confirmação |
| Vermelho | `#EF4444` | Assinaturas canceladas, erros e exclusão |
| Âmbar | `#F59E0B` | Renovações próximas e avisos |
| Cinza ardósia | `#64748B` | Textos secundários |
| Fundo | `#F8FAFC` | Fundo das telas |

**Tipografia:** Inter, com números tabulares (`font-variant-numeric: tabular-nums`) nos valores em dinheiro, para os números ficarem alinhados nas tabelas.

A escolha foi por um visual limpo, parecido com aplicativos de banco digital, porque o foco do sistema são números e datas. O guia completo está em [`docs/identidadeVisual/`](docs/identidadeVisual/).

Na aplicação, a identidade fica em [`backend/static/`](backend/static/):

| Arquivo | Uso |
| --- | --- |
| `css/style.css` | Paleta, fonte Inter, botões, cards de métricas, badges de status, tabelas, formulários e estilo de impressão do relatório |
| `img/logo.svg` / `img/logo-dark.svg` | Logotipo completo (fundo claro / fundo escuro) |
| `img/logo-icone.svg` / `img/favicon.svg` | Ícone e favicon |

Classes criadas para os templates: `navbar-st`, `card-st`, `card-metrica`, `metrica`, `metrica-label`, `valor`, `badge-st` + `badge-ativa` / `badge-inativa` / `badge-renovacao` / `badge-moeda`, `table-st`, `pagina-auth`, `rodape-st` e `no-print`.

---

## 4. Tecnologias utilizadas

| Camada | Tecnologia | Versão |
| --- | --- | --- |
| Linguagem | Python | 3.12 |
| Backend | Django | 5.2 |
| API | Django REST Framework + Simple JWT | 3.x / 5.x |
| Documentação da API | drf-spectacular (OpenAPI / Swagger) | 0.2x |
| Frontend | HTML, CSS, Bootstrap (templates do Django) | 5.3 |
| Banco de dados | PostgreSQL (SQLite opcional no ambiente local) | 16 |
| Integração externa | AwesomeAPI (cotação de moedas) + biblioteca `requests` | — |
| Configuração | python-decouple, dj-database-url | — |
| Servidor / estáticos | Gunicorn, WhiteNoise | — |
| Hospedagem | Railway | — |
| Segurança | Bandit, pip-audit (SAST), OWASP ZAP (DAST) | — |
| Modelagem | PlantUML, Astah | — |
| Outras ferramentas | Git, GitHub | — |

---

## 5. Arquitetura

A aplicação segue o padrão MVT do Django em uma arquitetura cliente/servidor. Os models definem as tabelas no PostgreSQL pelo ORM, as views concentram as regras de negócio e a chamada à AwesomeAPI, e os templates montam as telas. A API REST, feita com Django REST Framework, expõe os mesmos dados em JSON.

```text
[Usuário] → [Templates / Navegador] → [Views Django + DRF] → [PostgreSQL]
                                              ↓
                                     [AwesomeAPI - cotação]
```

**Decisões relevantes:**

- Django e DRF porque são exigidos/recomendados na disciplina e já trazem autenticação, ORM e admin prontos.
- PostgreSQL porque os dados têm relacionamentos claros (usuário, categoria, assinatura) e é suportado pela maioria dos serviços de hospedagem.
- A conversão de moeda é feita no backend, no momento do relatório, e a última cotação fica salva para ser usada se a API externa falhar.
- As configurações sensíveis vêm de variáveis de ambiente, então o mesmo código roda local e em produção mudando só o `.env`.
- WhiteNoise serve os arquivos estáticos direto pelo Django, sem precisar de um servidor separado na hospedagem.

Detalhes em [`docs/arquitetura/arquitetura.md`](docs/arquitetura/arquitetura.md) e no [diagrama de componentes](docs/arquitetura/diagrama_componentes.png).

### Endpoints principais

URL-base: `/api/` — versão 1.0.0

| Método | Rota | Descrição | Status de retorno |
| --- | --- | --- | --- |
| `GET` | `/api/assinaturas/` | Lista as assinaturas do usuário | 200 / 401 |
| `POST` | `/api/assinaturas/` | Cadastra uma nova assinatura | 201 / 400 / 401 |
| `GET` | `/api/assinaturas/{id}/` | Mostra os dados de uma assinatura | 200 / 404 |
| `PUT` | `/api/assinaturas/{id}/` | Atualiza uma assinatura existente | 200 / 400 / 404 |
| `DELETE` | `/api/assinaturas/{id}/` | Exclui uma assinatura | 204 / 404 |
| `GET` | `/api/relatorios/projecao/` | Retorna total de assinaturas ativas, gasto mensal em BRL e projeção anual | 200 / 401 |

Exemplo de resposta da projeção:

```json
{
  "total_ativas": 8,
  "gasto_mensal_brl": 450.90,
  "projecao_anual_brl": 5410.80
}
```

**Autenticação:** JWT (`Authorization: Bearer <token>`). A lista completa de rotas, parâmetros, paginação e exemplos está no Swagger em `/api/docs/`.

**Limites de uso:** 60 requisições por hora sem autenticação e 1000 por hora por usuário autenticado. Acima disso a API retorna `429 Too Many Requests`.

Contrato da API: [`docs/api/contrato_api.md`](docs/api/contrato_api.md)  
Plano de integração com a AwesomeAPI: [`docs/api/plano_integracao.md`](docs/api/plano_integracao.md)

---

## 6. Organização dos diretórios

```text
.
├── README.md
├── Procfile                  # Comando de inicialização na hospedagem
├── requirements.txt          # Aponta para requirements/requirements.txt (usado pela hospedagem)
├── .env.example              # Modelo das variáveis de ambiente
├── .gitignore
├── images/                   # Logotipo (SVG e PNG) e figuras do README
├── backend/
│   ├── manage.py
│   ├── subtracker/           # Configuração do projeto (settings, urls, wsgi, asgi)
│   ├── assinaturas/          # App principal: models, forms, views e telas
│   ├── api/                  # API REST (DRF), integração com a AwesomeAPI
│   ├── templates/            # Templates HTML (Bootstrap)
│   └── static/               # Identidade visual: CSS, logotipo e favicon
├── docs/
│   ├── README.md             # Índice da documentação
│   ├── api/                  # Contrato da API e plano de integração externa
│   ├── arquitetura/          # Texto e diagrama de componentes
│   ├── decisoes/             # Registro de decisões do grupo
│   ├── identidadeVisual/     # Nome, paleta, tipografia e logo
│   ├── modelagem/            # Casos de uso e modelo de dados
│   │   └── diagramas/        # Fontes (.puml, .asta, .sql) e exportações (.jpeg)
│   ├── planejamento/         # Backlog, marcos e responsáveis
│   ├── prototipos/           # Protótipos das telas
│   ├── seguranca/            # Relatórios SAST e DAST e relatórios brutos
│   └── visao/                # Documento de visão
├── requirements/
│   ├── requirements.txt      # Dependências da aplicação
│   └── dev.txt               # Dependências extras para análise de segurança
└── tests/                    # Roteiro de testes manuais e coleção de requisições
```

---

## 7. Participantes

| Nome | Matrícula | Função no projeto |
| --- | --- | --- |
| Lucas Abrantes | 22504836 | Infraestrutura e identidade visual: estrutura do projeto Django, configuração, dependências, publicação, identidade visual, SAST e README |
| Daniel Scartezini | 22502206 | Telas e interface web: views, URLs e templates |
| Guilherme Soato | 22507559 | Modelagem e banco: models, migrations, admin, formulários e testes unitários |
| Eduardo Rocha | 22500824 | API REST, autenticação JWT, Swagger e integração com a AwesomeAPI |

**Professor responsável:** Felippe Pires Ferreira

---

## 8. Como executar

### Pré-requisitos

- Git
- Python 3.12+
- PostgreSQL 16 (opcional no ambiente local: sem `DATABASE_URL` o projeto usa SQLite)

### Instalação e execução

```bash
# 1. Clonar o repositório
git clone https://github.com/LucasAbrantes2006/SubTracker.git
cd SubTracker

# 2. Criar o ambiente virtual e instalar as dependências
python -m venv venv
source venv/bin/activate        # no Windows: venv\Scripts\activate
pip install -r requirements/requirements.txt

# 3. Configurar as variáveis de ambiente
cp .env.example .env            # no Windows: copy .env.example .env
# editar o .env (ver seção 9)

# 4. Gerar uma SECRET_KEY e colar no .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# 5. Criar as tabelas, criar um usuário administrador e rodar o servidor
cd backend
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

**Acesso local:**

| Página | Endereço |
| --- | --- |
| Aplicação | http://localhost:8000 |
| Admin do Django | http://localhost:8000/admin/ |
| Swagger da API | http://localhost:8000/api/docs/ |

---

## 9. Configuração

| Variável | Obrigatória | Descrição | Exemplo |
| --- | --- | --- | --- |
| `SECRET_KEY` | Sim | Chave secreta do Django | `[gerar localmente]` |
| `DEBUG` | Não | Modo de depuração. Padrão `False`; usar `True` só no ambiente local | `True` |
| `ALLOWED_HOSTS` | Sim | Domínios aceitos pela aplicação, separados por vírgula | `localhost,127.0.0.1` |
| `CSRF_TRUSTED_ORIGINS` | Produção | Origens confiáveis para formulários, com `https://` | `https://subtracker.up.railway.app` |
| `DATABASE_URL` | Produção | Conexão com o PostgreSQL. Se ficar vazia, usa SQLite local | `postgresql://usuario:senha@localhost:5432/subtracker` |
| `AWESOMEAPI_URL` | Não | URL base da API de cotação | `https://economia.awesomeapi.com.br` |
| `AWESOMEAPI_TOKEN` | Não | Token da AwesomeAPI, se o grupo usar um | `[não versionar]` |
| `AWESOMEAPI_TIMEOUT` | Não | Tempo máximo de espera da AwesomeAPI, em segundos | `5` |

Os valores reais ficam só no `.env` (local) ou nas variáveis da hospedagem. O `.env` está no `.gitignore` e nunca é enviado ao GitHub.

---

## 10. Publicação

A aplicação está hospedada no **Railway**, com PostgreSQL gerenciado e HTTPS no subdomínio `*.up.railway.app`.

| Item | Valor |
| --- | --- |
| URL de produção | `[preencher após o deploy]` |
| Documentação da API publicada | `[preencher após o deploy]/api/docs/` |
| Banco | PostgreSQL do Railway (variável `DATABASE_URL`) |
| Arquivos estáticos | WhiteNoise (`collectstatic` na inicialização) |

O `Procfile` executa as migrations, coleta os arquivos estáticos e sobe o Gunicorn:

```text
web: cd backend && python manage.py migrate --noinput && python manage.py collectstatic --noinput && gunicorn subtracker.wsgi --bind 0.0.0.0:$PORT --workers 2 --log-file -
```

Variáveis configuradas no Railway: `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `DATABASE_URL` e `AWESOMEAPI_URL`.

Com `DEBUG=False`, o `settings.py` liga o redirecionamento para HTTPS, cookies seguros e HSTS.

---

## 11. Testes

| Tipo | Ferramenta | Onde está |
| --- | --- | --- |
| Unitários (models e formulários) | Django TestCase | `backend/assinaturas/tests.py` |
| API | DRF APITestCase | `backend/api/tests.py` |
| Coleção de requisições | Arquivo `.http` (REST Client) | `tests/requisicoes_api.http` |
| Manuais | Roteiro de teste | `tests/roteiro_testes.md` |

Para rodar os testes automatizados:

```bash
cd backend
python manage.py test
```

---

## 12. Segurança

| Análise | Ferramenta | Relatório |
| --- | --- | --- |
| SAST (código) | Bandit | [`docs/seguranca/relatorio_sast.md`](docs/seguranca/relatorio_sast.md) |
| Dependências | pip-audit | [`docs/seguranca/relatorio_sast.md`](docs/seguranca/relatorio_sast.md) |
| DAST (aplicação publicada) | OWASP ZAP | `docs/seguranca/` |

Os relatórios brutos ficam em [`docs/seguranca/sast/`](docs/seguranca/sast/).

Para repetir a análise SAST:

```bash
pip install -r requirements/dev.txt
bandit -r backend -x backend/assinaturas/migrations,backend/api/migrations
pip-audit -r requirements/requirements.txt
```

---

## 13. Uso de inteligência artificial

Este repositório segue a política de uso de IA da disciplina (semáforo pedagógico):

![Política de uso de IA — semáforo](images/semaforo.png)

| Situação | Significado |
| --- | --- |
| **Vermelho — uso proibido** | Atividades de autonomia intelectual (ex.: provas presenciais sem consulta). |
| **Amarelo — uso limitado** | IA pode ser ferramenta auxiliar, desde que haja declaração de uso. |
| **Verde — uso permitido** | Uso livre ao longo da atividade acadêmica. |

### Declaração de uso

- **Houve uso de IA neste projeto?** Sim.
- **Ferramentas utilizadas:** Claude (Anthropic) e Gemini (Google).
- **Fase 1:** a IA foi usada como apoio na escrita e na revisão dos documentos. No README, ajudou a organizar o conteúdo dentro do template da disciplina e a redigir o texto, que depois foi revisado e completado pelo grupo. Também foi usada para gerar o logotipo a partir da paleta e da ideia definidas pelo grupo, para conferir a coerência entre os documentos (por exemplo, rotas do contrato da API que estavam faltando) e para corrigir erros de formatação e de escrita.
- **Fase 2:** a IA foi usada como apoio na configuração do projeto (settings de produção, publicação e estrutura do relatório SAST) e na revisão do README. O código foi revisado, testado e ajustado pelo grupo.
- **O que NÃO foi delegado à IA:** a escolha do tema e do problema, a definição do escopo e das funcionalidades, a escolha das tecnologias e da API externa, a divisão de tarefas entre os integrantes, as decisões de modelagem e de arquitetura, a execução das análises de segurança e a interpretação dos resultados, e a revisão final de todo o material.

---

## 14. Contribuição e fluxo de trabalho

### Branches

- `main`: versão estável, usada nas entregas
- `feat/[nome]`: nova funcionalidade
- `fix/[nome]`: correção
- `docs/[nome]`: alterações de documentação

### Commits

Mensagens curtas, com prefixo:

- `feat: cria estrutura base do projeto Django`
- `fix: corrige cálculo da projeção anual`
- `docs: adiciona relatório SAST`

### Passos

1. Criar uma branch a partir da `main`.
2. Fazer as alterações e testar.
3. Abrir um pull request para outro integrante revisar.
4. Fazer o merge na `main` depois da revisão.

Cada integrante faz commits com a própria conta, para que a contribuição de todos fique registrada.

**Quadro de tarefas:** [`docs/planejamento/planejamento.md`](docs/planejamento/planejamento.md)

---

## 15. Histórico de versões

| Versão | Data | Descrição |
| --- | --- | --- |
| `1.0.0` | `__/__/2026` | Entrega da Fase 2: aplicação publicada, API REST, integração com a AwesomeAPI, testes e relatórios de segurança |
| `0.1.0` | 08/10/2026 | Entrega da Fase 1: documentação, diagramas, protótipos e identidade visual |
| `0.0.1` | 08/10/2026 | Criação do repositório a partir do template e estrutura de pastas |

---

## 16. Limitações e próximos passos

### Limitações conhecidas

- Os valores das assinaturas são informados manualmente; não há integração com banco ou cartão.
- A conversão usa a cotação do momento, então o valor em BRL é uma estimativa e pode diferir da fatura (IOF, spread do cartão).
- Por enquanto só estão previstas as moedas BRL, USD e EUR.

### Roadmap

- [x] Criar repositório e estrutura de documentação
- [x] Documento de visão, casos de uso, DER, arquitetura e contrato da API (CRUD completo)
- [x] Estrutura base do Django, configuração por variáveis de ambiente e identidade visual
- [ ] Implementar models, CRUD e autenticação
- [ ] Implementar busca, filtros e relatório
- [ ] Integrar a AwesomeAPI com tratamento de falhas
- [ ] Publicar a aplicação com HTTPS
- [ ] Rodar SAST e DAST e corrigir os achados

---

## 17. Licença, referências e contato

**Licença:** uso exclusivamente acadêmico.

Projeto feito para a disciplina de Desenvolvimento Web. O código não deve ser reutilizado fora do curso sem autorização do grupo.

### Documentação complementar

- Índice da documentação: [`docs/README.md`](docs/README.md)
- Documento de visão: [`docs/visao/documento_de_visao.md`](docs/visao/documento_de_visao.md)
- Casos de uso: [`docs/modelagem/casos_de_uso.md`](docs/modelagem/casos_de_uso.md)
- Modelo de dados: [`docs/modelagem/modelo_de_dados.md`](docs/modelagem/modelo_de_dados.md)
- Diagramas (fontes e exportações): [`docs/modelagem/diagramas/`](docs/modelagem/diagramas/)
- Arquitetura: [`docs/arquitetura/arquitetura.md`](docs/arquitetura/arquitetura.md)
- Contrato da API: [`docs/api/contrato_api.md`](docs/api/contrato_api.md)
- Plano de integração externa: [`docs/api/plano_integracao.md`](docs/api/plano_integracao.md)
- Protótipos: [`docs/prototipos/`](docs/prototipos/)
- Planejamento: [`docs/planejamento/planejamento.md`](docs/planejamento/planejamento.md)
- Identidade visual: [`docs/identidadeVisual/`](docs/identidadeVisual/)
- Segurança: [`docs/seguranca/`](docs/seguranca/)

### Referências

- Documentação do Django: https://docs.djangoproject.com/
- Checklist de implantação do Django: https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/
- Documentação do Django REST Framework: https://www.django-rest-framework.org/
- Simple JWT: https://django-rest-framework-simplejwt.readthedocs.io/
- drf-spectacular: https://drf-spectacular.readthedocs.io/
- WhiteNoise: https://whitenoise.readthedocs.io/
- Railway: https://docs.railway.com/
- Documentação do PostgreSQL: https://www.postgresql.org/docs/
- AwesomeAPI de cotações: https://docs.awesomeapi.com.br/api-de-moedas
- Fonte Inter: https://rsms.me/inter/
- Bootstrap: https://getbootstrap.com/
- Bandit: https://bandit.readthedocs.io/
- pip-audit: https://github.com/pypa/pip-audit

### Contato

Dúvidas sobre o projeto: abrir uma issue no repositório.
