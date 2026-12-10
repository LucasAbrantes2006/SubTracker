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
    # (edita por chave primária da assinatura)
    path("assinaturas/", views.assinatura_lista, name="assinatura_lista"),
    path("assinaturas/nova/", views.assinatura_criar, name="assinatura_criar"),
    path("assinaturas/<int:pk>/editar/", views.assinatura_editar, name="assinatura_editar",),
    path("assinaturas/<int:pk>/excluir/",views.assinatura_excluir,name="assinatura_excluir",),

    # Páginas para listar, criar, editar e excluir categorias.
    # (edita por chave primária da categoria)
    path("categorias/", views.categoria_lista, name="categoria_lista"),
    path("categorias/nova/", views.categoria_criar, name="categoria_criar"),
    path("categorias/<int:pk>/editar/", views.categoria_editar, name="categoria_editar",),
    path("categorias/<int:pk>/excluir/",views.categoria_excluir,name="categoria_excluir",),

    # Relatório na página e exportação dos dados para CSV.
    path("relatorio/", views.relatorio, name="relatorio"),
    path("relatorio/csv/", views.relatorio_csv, name="relatorio_csv"),
]


'''
Endereço	                View	                Finalidade

/	                        dashboard	            Painel principal
/login/	                    login	                Entrar na conta
/cadastro/	                cadastro	            Criar conta
/logout/	                logout	                Sair
/assinaturas/	            assinatura_lista	    Listar
/assinaturas/nova/	        assinatura_criar	    Criar
/assinaturas/ID/editar/	    assinatura_editar	    Editar
/assinaturas/ID/excluir/    assinatura_excluir	    Excluir
/categorias/	            categoria_lista	        Listar categorias
/categorias/nova/	        categoria_criar	        Criar categoria
/categorias/ID/editar/	    categoria_editar	    Editar categoria
/categorias/ID/excluir/	    categoria_excluir	    Excluir categoria
/relatorio/	                relatorio	            Visualizar relatório
/relatorio/csv/	            relatorio_csv	        Baixar CSV

'''