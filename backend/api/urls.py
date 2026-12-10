from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AssinaturaViewSet, CategoriaViewSet, relatorio_projecao, perfil_usuario

router = DefaultRouter()
router.register(r'assinaturas', AssinaturaViewSet, basename='assinatura')
router.register(r'categorias', CategoriaViewSet, basename='categoria')

urlpatterns = [
    path('', include(router.urls)),
    path('relatorios/projecao/', relatorio_projecao, name='api-relatorio-projecao'),
    path('usuario/me/', perfil_usuario, name='api-perfil-usuario'),
]
