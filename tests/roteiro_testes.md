# Roteiro de Testes Manuais — SubTracker

Responsável: Guilherme (Parte 2 — modelagem e banco)

## Preparação

```bash
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Testes automatizados: `python manage.py test assinaturas`

| ID | Passo | Resultado esperado | OK? |
|---|---|---|---|
| CT01 | Acessar `/admin/` e entrar com o superusuário | Painel mostra Categorias, Assinaturas e Cotações | |
| CT02 | No admin, criar uma Categoria "Streaming" | Categoria salva e listada | |
| CT03 | No admin, criar outra Categoria "streaming" para o mesmo usuário | Erro de nome duplicado (banco rejeita) | |
| CT04 | No site, cadastrar categoria com nome já existente | Mensagem "Você já possui uma categoria com esse nome." | |
| CT05 | Cadastrar assinatura com todos os campos válidos | Assinatura salva e exibida na lista | |
| CT06 | Cadastrar assinatura com valor `0` | Erro "O valor deve ser maior que zero." | |
| CT07 | Cadastrar assinatura com valor negativo | Erro de validação no campo valor | |
| CT08 | Cadastrar assinatura com valor `10.999` | Erro: no máximo 2 casas decimais | |
| CT09 | Cadastrar assinatura sem data de renovação | Erro de campo obrigatório | |
| CT10 | Abrir o formulário de assinatura com dois usuários diferentes | Cada usuário vê só as próprias categorias | |
| CT11 | Excluir categoria que possui assinaturas | Exclusão bloqueada (`PROTECT`) | |
| CT12 | Excluir categoria sem assinaturas | Categoria removida | |
| CT13 | Editar uma assinatura e desmarcar "status" | Assinatura passa a inativa | |
| CT14 | No admin, filtrar assinaturas por status, moeda e ciclo | Lista filtrada corretamente | |
| CT15 | No admin, criar uma Cotação USD com valor em BRL | Cotação salva com data de atualização; criar outra USD é bloqueado (uma por moeda) | |
