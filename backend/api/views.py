from drf_spectacular.utils import extend_schema
from django.db.models import ProtectedError
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from assinaturas.cotacoes import buscar_cotacoes, calcular_projecao
from assinaturas.models import Assinatura, Categoria
from .serializers import AssinaturaSerializer, CategoriaSerializer


class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Cada usuário vê apenas as próprias categorias.
        if not self.request.user.is_authenticated:
            return Categoria.objects.none()
        return Categoria.objects.filter(usuario=self.request.user)

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)

    def destroy(self, request, *args, **kwargs):
        # Categoria com assinaturas vinculadas não pode ser excluída (PROTECT).
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {'detail': 'Não é possível excluir uma categoria que possui assinaturas.'},
                status=status.HTTP_409_CONFLICT,
            )


class AssinaturaViewSet(viewsets.ModelViewSet):
    queryset = Assinatura.objects.all()
    serializer_class = AssinaturaSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Assinatura.objects.none()

        queryset = Assinatura.objects.filter(usuario=self.request.user)

        categoria = self.request.query_params.get('categoria')
        status_param = self.request.query_params.get('status')
        moeda = self.request.query_params.get('moeda')
        busca = self.request.query_params.get('busca')

        if categoria is not None and categoria != '':
            queryset = queryset.filter(categoria_id=categoria)

        if status_param is not None:
            if status_param.lower() in ('true', '1', 'ativa'):
                queryset = queryset.filter(status=True)
            elif status_param.lower() in ('false', '0', 'inativa'):
                queryset = queryset.filter(status=False)

        if moeda is not None and moeda != '':
            queryset = queryset.filter(moeda__iexact=moeda)

        if busca is not None and busca != '':
            queryset = queryset.filter(nome_servico__icontains=busca)

        return queryset

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)

    @action(detail=True, methods=['post'])
    def desativar(self, request, pk=None):
        assinatura = self.get_object()
        assinatura.status = False
        assinatura.save()
        return Response({'status': f'A assinatura "{assinatura.nome_servico}" foi desativada.'})


@extend_schema(
    summary='Projeção financeira das assinaturas ativas',
    description='Retorna o total de assinaturas ativas, o gasto mensal estimado em BRL e a projeção anual.',
    responses={200: dict},
)
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def relatorio_projecao(request):
    assinaturas = Assinatura.objects.filter(usuario=request.user)
    info_cotacao = buscar_cotacoes()
    projecao = calcular_projecao(assinaturas, info_cotacao['taxas'])

    cotacoes_json = {}
    if 'USD' in info_cotacao['taxas']:
        cotacoes_json['USD'] = float(info_cotacao['taxas']['USD'])
    if 'EUR' in info_cotacao['taxas']:
        cotacoes_json['EUR'] = float(info_cotacao['taxas']['EUR'])

    dados = {
        'total_ativas': projecao['total_ativas'],
        'gasto_mensal_brl': float(projecao['gasto_mensal_brl']),
        'projecao_anual_brl': float(projecao['projecao_anual_brl']),
        'origem_cotacao': info_cotacao['origem'],
        'cotacoes': cotacoes_json,
        'aviso': info_cotacao['aviso'],
    }
    return Response(dados)


@extend_schema(
    summary='Dados do usuário autenticado',
    description='Retorna os dados básicos do usuário logado.',
    responses={200: dict},
)
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def perfil_usuario(request):
    return Response({
        'id': request.user.id,
        'username': request.user.username,
        'email': request.user.email,
    })
