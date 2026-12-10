from django.contrib import admin

from .models import Assinatura, Categoria, Cotacao


# Mostra as categorias no painel administrativo.
@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ["nome", "usuario"]
    search_fields = ["nome"]


# Mostra as assinaturas com filtros e busca no painel administrativo.
@admin.register(Assinatura)
class AssinaturaAdmin(admin.ModelAdmin):
    list_display = [
        "nome_servico",
        "valor",
        "moeda",
        "ciclo_cobranca",
        "data_renovacao",
        "status",
        "categoria",
        "usuario",
    ]
    list_filter = ["status", "moeda", "ciclo_cobranca", "categoria"]
    search_fields = ["nome_servico"]


# Mostra as cotações consultadas no painel administrativo.
@admin.register(Cotacao)
class CotacaoAdmin(admin.ModelAdmin):
    list_display = ["moeda", "valor_brl", "atualizado_em"]
    list_filter = ["moeda"]
