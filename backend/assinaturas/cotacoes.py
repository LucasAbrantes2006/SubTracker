from decimal import Decimal
import requests
from django.conf import settings
from django.utils import timezone
from .models import Cotacao


def buscar_cotacoes():
    taxas = {'BRL': Decimal('1.0')}
    url = settings.AWESOMEAPI_URL + '/last/USD-BRL,EUR-BRL'

    try:
        resposta = requests.get(url, timeout=5)
        if resposta.status_code == 200:
            dados = resposta.json()
            usd_bid = Decimal(dados['USDBRL']['bid'])
            eur_bid = Decimal(dados['EURBRL']['bid'])

            if usd_bid > 0 and eur_bid > 0:
                Cotacao.objects.update_or_create(moeda='USD', defaults={'valor_brl': usd_bid})
                Cotacao.objects.update_or_create(moeda='EUR', defaults={'valor_brl': eur_bid})

                taxas['USD'] = usd_bid
                taxas['EUR'] = eur_bid
                return {
                    'taxas': taxas,
                    'origem': 'ao_vivo',
                    'atualizado_em': timezone.now(),
                    'aviso': None,
                }
    except (requests.exceptions.RequestException, KeyError, ValueError):
        erro_api = True

    cotacoes_salvas = Cotacao.objects.filter(moeda__in=['USD', 'EUR'])
    ultima_data = None
    for item in cotacoes_salvas:
        taxas[item.moeda] = item.valor_brl
        if ultima_data is None or item.atualizado_em > ultima_data:
            ultima_data = item.atualizado_em

    if 'USD' in taxas and 'EUR' in taxas:
        return {
            'taxas': taxas,
            'origem': 'banco',
            'atualizado_em': ultima_data,
            'aviso': 'AwesomeAPI indisponível no momento. Usando a última cotação salva no banco.',
        }

    return {
        'taxas': taxas,
        'origem': 'indisponivel',
        'atualizado_em': None,
        'aviso': 'Não foi possível obter a cotação de USD/EUR. Valores em moeda estrangeira não foram convertidos.',
    }


def calcular_projecao(assinaturas, taxas):
    total_ativas = 0
    total_inativas = 0
    gasto_mensal_brl = Decimal('0.00')
    por_categoria = {}
    por_moeda = {}
    itens_detalhados = []

    for assinatura in assinaturas:
        if not assinatura.status:
            total_inativas += 1
            continue

        total_ativas += 1
        mensal_original = assinatura.valor_mensal_original()
        taxa = taxas.get(assinatura.moeda)

        if taxa is not None:
            mensal_brl = round(mensal_original * taxa, 2)
            gasto_mensal_brl += mensal_brl
        else:
            mensal_brl = None

        nome_cat = assinatura.categoria.nome
        if nome_cat not in por_categoria:
            por_categoria[nome_cat] = {'quantidade': 0, 'mensal_brl': Decimal('0.00')}
        por_categoria[nome_cat]['quantidade'] += 1
        if mensal_brl is not None:
            por_categoria[nome_cat]['mensal_brl'] += mensal_brl

        moeda = assinatura.moeda
        if moeda not in por_moeda:
            por_moeda[moeda] = {'quantidade': 0, 'mensal_original': Decimal('0.00')}
        por_moeda[moeda]['quantidade'] += 1
        por_moeda[moeda]['mensal_original'] += round(mensal_original, 2)

        itens_detalhados.append({
            'assinatura': assinatura,
            'mensal_original': round(mensal_original, 2),
            'mensal_brl': mensal_brl,
        })

    gasto_mensal_brl = round(gasto_mensal_brl, 2)
    projecao_anual_brl = round(gasto_mensal_brl * 12, 2)

    return {
        'total_ativas': total_ativas,
        'total_inativas': total_inativas,
        'gasto_mensal_brl': gasto_mensal_brl,
        'projecao_anual_brl': projecao_anual_brl,
        'por_categoria': por_categoria,
        'por_moeda': por_moeda,
        'itens_detalhados': itens_detalhados,
    }
