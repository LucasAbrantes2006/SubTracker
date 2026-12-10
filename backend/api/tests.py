from datetime import date
from decimal import Decimal
from unittest.mock import patch
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from assinaturas.models import Assinatura, Categoria


class ApiSubTrackerTest(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(username='api_user_a', password='TestPassword123!')
        self.user_b = User.objects.create_user(username='api_user_b', password='TestPassword123!')
        self.categoria, _ = Categoria.objects.get_or_create(usuario=self.user_a, nome='Nuvem')

    def obter_token(self, username, password):
        resp = self.client.post('/api/token/', {'username': username, 'password': password}, format='json')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        return resp.data['access']

    def test_rota_protegida_sem_token_retorna_401(self):
        resp = self.client.get('/api/assinaturas/')
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_crud_completo_com_jwt(self):
        token = self.obter_token('api_user_a', 'TestPassword123!')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        payload = {
            'nome_servico': 'DigitalOcean',
            'valor': '15.00',
            'moeda': 'USD',
            'ciclo_cobranca': 'mensal',
            'status': True,
            'data_renovacao': '2026-12-20',
            'categoria': self.categoria.id,
        }
        resp_post = self.client.post('/api/assinaturas/', payload, format='json')
        self.assertEqual(resp_post.status_code, status.HTTP_201_CREATED)
        id_criado = resp_post.data['id']

        payload_invalido = dict(payload, valor='-5.00')
        resp_invalido = self.client.post('/api/assinaturas/', payload_invalido, format='json')
        self.assertEqual(resp_invalido.status_code, status.HTTP_400_BAD_REQUEST)

        resp_lista = self.client.get('/api/assinaturas/?moeda=USD')
        self.assertEqual(resp_lista.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_lista.data), 1)

        resp_det = self.client.get(f'/api/assinaturas/{id_criado}/')
        self.assertEqual(resp_det.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_det.data['nome_servico'], 'DigitalOcean')

        payload['valor'] = '20.00'
        resp_put = self.client.put(f'/api/assinaturas/{id_criado}/', payload, format='json')
        self.assertEqual(resp_put.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_put.data['valor'], '20.00')

        resp_desativar = self.client.post(f'/api/assinaturas/{id_criado}/desativar/')
        self.assertEqual(resp_desativar.status_code, status.HTTP_200_OK)
        self.assertFalse(Assinatura.objects.get(pk=id_criado).status)

        resp_del = self.client.delete(f'/api/assinaturas/{id_criado}/')
        self.assertEqual(resp_del.status_code, status.HTTP_204_NO_CONTENT)

    def test_categorias_isoladas_por_usuario_e_protegidas(self):
        token = self.obter_token('api_user_a', 'TestPassword123!')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        resp = self.client.post('/api/categorias/', {'nome': 'Jogos'}, format='json')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        resp_dup = self.client.post('/api/categorias/', {'nome': 'jogos'}, format='json')
        self.assertEqual(resp_dup.status_code, status.HTTP_400_BAD_REQUEST)

        Assinatura.objects.create(
            usuario=self.user_a, categoria=self.categoria, nome_servico='AWS',
            valor=Decimal('30.00'), moeda='USD', ciclo_cobranca='mensal',
            status=True, data_renovacao=date(2026, 12, 22),
        )
        resp_del = self.client.delete(f'/api/categorias/{self.categoria.id}/')
        self.assertEqual(resp_del.status_code, status.HTTP_409_CONFLICT)

        token_b = self.obter_token('api_user_b', 'TestPassword123!')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token_b}')
        resp_b = self.client.get('/api/categorias/')
        self.assertEqual(len(resp_b.data), 0)
        payload = {
            'nome_servico': 'X', 'valor': '5.00', 'moeda': 'BRL', 'ciclo_cobranca': 'mensal',
            'status': True, 'data_renovacao': '2026-12-20', 'categoria': self.categoria.id,
        }
        resp_cat = self.client.post('/api/assinaturas/', payload, format='json')
        self.assertEqual(resp_cat.status_code, status.HTTP_400_BAD_REQUEST)

    def test_usuario_nao_acessa_assinatura_de_outro_na_api(self):
        assinatura = Assinatura.objects.create(
            usuario=self.user_a,
            categoria=self.categoria,
            nome_servico='AWS',
            valor=Decimal('30.00'),
            moeda='USD',
            ciclo_cobranca='mensal',
            status=True,
            data_renovacao=date(2026, 12, 22),
        )
        token_b = self.obter_token('api_user_b', 'TestPassword123!')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token_b}')

        resp = self.client.get(f'/api/assinaturas/{assinatura.id}/')
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    @patch('api.views.buscar_cotacoes')
    def test_relatorio_projecao_api(self, mock_cotacoes):
        mock_cotacoes.return_value = {
            'taxas': {'BRL': Decimal('1.0'), 'USD': Decimal('5.00'), 'EUR': Decimal('6.00')},
            'origem': 'ao_vivo',
            'atualizado_em': None,
            'aviso': None,
        }
        Assinatura.objects.create(
            usuario=self.user_a,
            categoria=self.categoria,
            nome_servico='DigitalOcean',
            valor=Decimal('10.00'),
            moeda='USD',
            ciclo_cobranca='mensal',
            status=True,
            data_renovacao=date(2026, 12, 22),
        )

        token = self.obter_token('api_user_a', 'TestPassword123!')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        resp = self.client.get('/api/relatorios/projecao/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['total_ativas'], 1)
        self.assertEqual(resp.data['gasto_mensal_brl'], 50.0)
        self.assertEqual(resp.data['projecao_anual_brl'], 600.0)

    def test_documentacao_swagger_disponivel(self):
        resp_schema = self.client.get('/api/schema/')
        self.assertEqual(resp_schema.status_code, status.HTTP_200_OK)
        resp_swagger = self.client.get('/api/docs/swagger/')
        self.assertEqual(resp_swagger.status_code, status.HTTP_200_OK)
