from django.urls import path

from . import views


# Define o nome usado para acessar estas rotas nos templates.
app_name = "assinaturas"

# Liga cada endereço do site à view que atende aquela página.
urlpatterns = [
    # Login, cadastro e saída da conta.
    path("", views.dashboard, name="dashboard"),
    path("login/", views.login, name="login"),
    path("cadastro/", views.cadastro, name="cadastro"),
    path("logout/", views.logout, name="logout"),

    # Páginas para listar, criar, editar e excluir assinaturas.
    path("assinaturas/", views.assinatura_lista, name="assinatura_lista"),
    path("assinaturas/nova/", views.assinatura_criar, name="assinatura_criar"),
    path(
        "assinaturas/<int:pk>/editar/",
        views.assinatura_editar,
        name="assinatura_editar",
    ),
    path(
        "assinaturas/<int:pk>/excluir/",
        views.assinatura_excluir,
        name="assinatura_excluir",
    ),

    # Páginas para listar, criar, editar e excluir categorias.
    path("categorias/", views.categoria_lista, name="categoria_lista"),
    path("categorias/nova/", views.categoria_criar, name="categoria_criar"),
    path(
        "categorias/<int:pk>/editar/",
        views.categoria_editar,
        name="categoria_editar",
    ),
    path(
        "categorias/<int:pk>/excluir/",
        views.categoria_excluir,
        name="categoria_excluir",
    ),

    # Relatório na página e exportação dos dados para CSV.
    path("relatorio/", views.relatorio, name="relatorio"),
    path("relatorio/csv/", views.relatorio_csv, name="relatorio_csv"),
]
