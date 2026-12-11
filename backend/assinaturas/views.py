import csv
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login as iniciar_sessao
from django.contrib.auth import logout as encerrar_sessao
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date
from django.utils.timezone import localdate
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from .cotacoes import buscar_cotacoes, calcular_projecao
from .forms import AssinaturaForm, CategoriaForm
from .models import Assinatura, Categoria


# Informa quantos meses há em cada ciclo de cobrança.
MESES_DO_CICLO = {
    Assinatura.Ciclo.MENSAL: 1,
    Assinatura.Ciclo.TRIMESTRAL: 3,
    Assinatura.Ciclo.SEMESTRAL: 6,
    Assinatura.Ciclo.ANUAL: 12,
}


# Calcula o valor mensal equivalente de uma assinatura.
def calcular_valor_mensal(assinatura):
    meses = MESES_DO_CICLO[assinatura.ciclo_cobranca]
    return assinatura.valor / Decimal(meses)


# Retorna somente as assinaturas da pessoa que está conectada.
def assinaturas_do_usuario(request):
    return Assinatura.objects.filter(usuario=request.user).select_related("categoria")


# Aplica os filtros usados na lista e no relatório. (serviço, categoria, status e datas inicial/final de renovação)
def filtrar_assinaturas(request):
    assinaturas = assinaturas_do_usuario(request)

    # Busca pelo nome do serviço ou da categoria.
    busca = request.GET.get("q", "").strip()
    if busca:
        assinaturas = assinaturas.filter(
            Q(nome_servico__icontains=busca) | Q(categoria__nome__icontains=busca)
        )

    # Filtra pela categoria escolhida.
    categoria = request.GET.get("categoria", "")
    if categoria.isdigit():
        assinaturas = assinaturas.filter(categoria_id=categoria)

    # Filtra pelo estado ativo ou inativo.
    status = request.GET.get("status", "")
    if status == "ativa":
        assinaturas = assinaturas.filter(status=True)
    elif status == "inativa":
        assinaturas = assinaturas.filter(status=False)

    # Filtra pelas datas inicial e final de renovação.
    texto_data_inicial = request.GET.get("de", "")
    texto_data_final = request.GET.get("ate", "")

    try:
        data_inicial = parse_date(texto_data_inicial)
    except ValueError:
        data_inicial = None

    try:
        data_final = parse_date(texto_data_final)
    except ValueError:
        data_final = None

    if data_inicial:
        assinaturas = assinaturas.filter(data_renovacao__gte=data_inicial)
    elif texto_data_inicial:
        messages.warning(request, "A data inicial informada não é válida.")

    if data_final:
        assinaturas = assinaturas.filter(data_renovacao__lte=data_final)
    elif texto_data_final:
        messages.warning(request, "A data final informada não é válida.")

    return assinaturas


# Exibe o formulário de login e inicia a sessão quando os dados estão corretos.
@require_http_methods(["GET", "POST"])
def login(request):
    if request.user.is_authenticated:   # se o usuário estiver logado, redireciona para o dashboard
        return redirect("assinaturas:dashboard")

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():    # se a requisição for POST e o formulário for válido, o usuário pode entrar
        iniciar_sessao(request, form.get_user())    # autenticação do django (iniciar_sessao = login do django)
        proximo = request.POST.get("next") or request.GET.get("next")
        if proximo and url_has_allowed_host_and_scheme(
            proximo, allowed_hosts={request.get_host()}
        ):
            return redirect(proximo)
        return redirect("assinaturas:dashboard")

    return render(request, "assinaturas/login.html", {"form": form})


# Cria uma conta usando o formulário de usuário nativo do Django.
@require_http_methods(["GET", "POST"])
def cadastro(request):
    if request.user.is_authenticated:   # se o usuário estiver logado, redireciona para o dashboard
        return redirect("assinaturas:dashboard")
            # formulário nativo do Django
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():    # a requisição for POST e o formulário for válido, Django cria o usuário no banco
        form.save()
        messages.success(request, "Cadastro concluído. Entre com sua conta.") 
        return redirect("assinaturas:login")    # direciona para a tela de login

    return render(request, "assinaturas/cadastro.html", {"form": form})


# Encerra a sessão somente quando o usuário envia o formulário de logout.
@login_required    # exige que o usuário esteja autenticado
@require_POST    # exije requisição POST
def logout(request):
    encerrar_sessao(request)    # encerra a sessão autenticada
    return redirect("assinaturas:login")    # direciona para a tela de login após o logout


# Mostra o resumo financeiro e as próximas renovações.
@login_required
def dashboard(request):
    ativas = assinaturas_do_usuario(request).filter(status=True)    # busca apenas por assinaturas ativas
    totais = {}    # cria um dicionário para os totais

    # Soma as projeções mensais sem misturar moedas diferentes.
    for assinatura in ativas:
        if assinatura.moeda not in totais:
            totais[assinatura.moeda] = Decimal("0")
        totais[assinatura.moeda] += calcular_valor_mensal(assinatura)

    projecoes = []
    for moeda in sorted(totais):
        mensal = totais[moeda]
        projecoes.append(
            {
                "moeda": moeda,
                "mensal": mensal,
                "anual": mensal * 12,
            }
        )

    dados = {
        "total_ativas": ativas.count(),
        "projecoes": projecoes,
        "proximas_renovacoes": ativas.filter(
            data_renovacao__gte=localdate()
        )[:5],
    }
    return render(request, "assinaturas/dashboard.html", dados)

# CRUD das assinaturas 

# Lista as assinaturas
@login_required
def assinatura_lista(request):
    assinaturas = filtrar_assinaturas(request)
    pagina = Paginator(assinaturas, 12).get_page(request.GET.get("pagina"))    # mostrando 12 assinaturas por página
    categorias = Categoria.objects.filter(usuario=request.user)
    filtros_url = request.GET.copy()

    # Mantém os filtros selecionados ao trocar de página.
    filtros_url.pop("pagina", None)

    return render(
        request,
        "assinaturas/assinatura_lista.html",
        {
            "pagina": pagina,
            "categorias": categorias,
            "filtros": request.GET,
            "filtros_url": filtros_url.urlencode(),
        },
    )


# Salva uma nova assinatura para a pessoa conectada.
@login_required
@require_http_methods(["GET", "POST"])
def assinatura_criar(request):
    form = AssinaturaForm(request.POST or None, usuario=request.user)    # cria o formulário

    if request.method == "POST" and form.is_valid():    # se a requisição for POST e o formulário for válido: salva a assinatura no banco
        assinatura = form.save(commit=False)
        assinatura.usuario = request.user
        assinatura.save()
        messages.success(request, "Assinatura cadastrada.")
        return redirect("assinaturas:assinatura_lista")

    return render(
        request,
        "assinaturas/assinatura_form.html",
        {"form": form, "titulo": "Nova assinatura"},
    )


# Localiza uma assinatura da pessoa conectada e salva as alterações.
@login_required
@require_http_methods(["GET", "POST"])
def assinatura_editar(request, pk):
    assinatura = get_object_or_404(assinaturas_do_usuario(request), pk=pk)    # se não encontrar a própria assinatura, retorna 404
    form = AssinaturaForm(
        request.POST or None,
        instance=assinatura,
        usuario=request.user,
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Assinatura atualizada.")
        return redirect("assinaturas:assinatura_lista")

    return render(
        request,
        "assinaturas/assinatura_form.html",
        {"form": form, "titulo": "Editar assinatura"},
    )


# Mostra a confirmação e exclui a assinatura após o envio do formulário.
@login_required
@require_http_methods(["GET", "POST"])
def assinatura_excluir(request, pk):
    assinatura = get_object_or_404(assinaturas_do_usuario(request), pk=pk)    # localiza a assinatura

    if request.method == "POST":
        assinatura.delete()
        messages.success(request, "Assinatura excluída.")
        return redirect("assinaturas:assinatura_lista")

    return render(
        request,
        "assinaturas/assinatura_confirmar_exclusao.html",
        {"assinatura": assinatura},
    )


# Lista somente as categorias da pessoa conectada.
@login_required
def categoria_lista(request):
    categorias = Categoria.objects.filter(usuario=request.user)
    return render(
        request,
        "assinaturas/categoria_lista.html",
        {"categorias": categorias},
    )

# CRUD das categorias

# Cria uma categoria vinculada à pessoa conectada.
@login_required
@require_http_methods(["GET", "POST"])
def categoria_criar(request):
    form = CategoriaForm(request.POST or None, usuario=request.user)    # o formulário recebe o usuário

    if request.method == "POST" and form.is_valid():    # se a requisição for POST e o usuário for válido, salva a categoria no banco
        categoria = form.save(commit=False)
        categoria.usuario = request.user
        categoria.save()
        messages.success(request, "Categoria criada.")
        return redirect("assinaturas:categoria_lista")

    return render(
        request,
        "assinaturas/categoria_form.html",
        {"form": form, "titulo": "Nova categoria"},
    )


# Localiza e altera uma categoria da pessoa conectada.
@login_required
@require_http_methods(["GET", "POST"])
def categoria_editar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk, usuario=request.user)    # localiza a categoria da pessoa ou 404 se não encontrar
    form = CategoriaForm(
        request.POST or None,
        instance=categoria,
        usuario=request.user,
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Categoria atualizada.")
        return redirect("assinaturas:categoria_lista")

    return render(
        request,
        "assinaturas/categoria_form.html",
        {"form": form, "titulo": "Editar categoria"},
    )


# Exclui a categoria se nenhuma assinatura estiver usando-a.
@login_required
@require_http_methods(["GET", "POST"])
def categoria_excluir(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk, usuario=request.user)

    if request.method == "POST":
        if categoria.assinaturas.exists():    # verifica se a categoria tem assinaturas vinculadas antes de excluir
            messages.error(
                request,
                "Esta categoria possui assinaturas vinculadas e não pode ser excluída.",
            )
        else:
            categoria.delete()
            messages.success(request, "Categoria excluída.")
        return redirect("assinaturas:categoria_lista")

    return render(
        request,
        "assinaturas/categoria_confirmar_exclusao.html",
        {"categoria": categoria},
    )


# Mostra as projeções mensais e anuais das assinaturas ativas.
@login_required
def relatorio(request):
    assinaturas = filtrar_assinaturas(request)
    ativas = assinaturas.filter(status=True)
    totais = {}
    gastos_por_categoria = {}

    # Soma valores por moeda e por categoria.
    for assinatura in ativas:
        mensal = calcular_valor_mensal(assinatura)

        if assinatura.moeda not in totais:
            totais[assinatura.moeda] = Decimal("0")
        totais[assinatura.moeda] += mensal

        chave = (assinatura.categoria.nome, assinatura.moeda)
        if chave not in gastos_por_categoria:
            gastos_por_categoria[chave] = Decimal("0")
        gastos_por_categoria[chave] += mensal

    projecoes = []
    for moeda in sorted(totais):
        mensal = totais[moeda]
        projecoes.append(
            {
                "moeda": moeda,
                "mensal": mensal,
                "anual": mensal * 12,
            }
        )

    categorias = []
    for chave in sorted(gastos_por_categoria):
        mensal = gastos_por_categoria[chave]
        categorias.append(
            {
                "categoria": chave[0],
                "moeda": chave[1],
                "mensal": mensal,
            }
        )

    info_cotacao = buscar_cotacoes()
    projecao_brl = calcular_projecao(assinaturas, info_cotacao["taxas"])

    return render(
        request,
        "assinaturas/relatorio.html",
        {
            "assinaturas": assinaturas,
            "totais": projecoes,
            "por_categoria": categorias,
            "projecao_brl": projecao_brl,
            "info_cotacao": info_cotacao,
            "categorias": Categoria.objects.filter(usuario=request.user),
            "filtros": request.GET,
        },
    )


# Evita que valores exportados sejam interpretados como fórmulas em planilhas.
def proteger_texto_csv(valor):
    texto = str(valor)
    if texto.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + texto
    return texto


# Gera um arquivo CSV com os resultados encontrados pelos filtros.
@login_required
def relatorio_csv(request):
    assinaturas = filtrar_assinaturas(request)
    resposta = HttpResponse(content_type="text/csv; charset=utf-8")    # resposta HTTP com o conteudo CSV
    resposta["Content-Disposition"] = (
        'attachment; filename="relatorio-assinaturas.csv"'
    )
    resposta.write("\ufeff")

    escritor = csv.writer(resposta)    # escreve os dados no CSV
    # percorre as colunas do CSV e escreve o cabeçalho com os nomes das colunas
    escritor.writerow(
        [
            "Serviço",
            "Categoria",
            "Valor",
            "Moeda",
            "Ciclo",
            "Status",
            "Próxima renovação",
        ]
    )

    # Escreve uma linha para cada assinatura encontrada.
    for assinatura in assinaturas:
        escritor.writerow(
            [
                proteger_texto_csv(assinatura.nome_servico),
                proteger_texto_csv(assinatura.categoria.nome),
                assinatura.valor,
                assinatura.moeda,
                assinatura.get_ciclo_cobranca_display(),
                "Ativa" if assinatura.status else "Inativa",
                assinatura.data_renovacao,
            ]
        )

    return resposta
