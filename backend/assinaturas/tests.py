from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase

from .forms import AssinaturaForm, CategoriaForm
from .models import Assinatura, Categoria, Cotacao

User = get_user_model()


# Testes dos models: criação, __str__, ordenação e relacionamentos.
class ModelsTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(username="ana", password="senha12345")
        self.categoria = Categoria.objects.create(usuario=self.usuario, nome="Streaming")

    def criar_assinatura(self, **dados):
        base = {
            "usuario": self.usuario,
            "categoria": self.categoria,
            "nome_servico": "Netflix",
            "valor": Decimal("39.90"),
            "data_renovacao": date(2026, 1, 10),
        }
        base.update(dados)
        return Assinatura.objects.create(**base)

    def test_str_dos_models(self):
        assinatura = self.criar_assinatura()
        cotacao = Cotacao.objects.create(moeda="USD", valor_brl=Decimal("5.1234"))
        self.assertEqual(str(self.categoria), "Streaming")
        self.assertEqual(str(assinatura), "Netflix")
        self.assertEqual(str(cotacao), "USD - R$5.1234")

    def test_valores_padrao_da_assinatura(self):
        assinatura = self.criar_assinatura()
        self.assertEqual(assinatura.moeda, "BRL")
        self.assertEqual(assinatura.ciclo_cobranca, "mensal")
        self.assertTrue(assinatura.status)

    def test_valor_zero_nao_passa_na_validacao_do_model(self):
        assinatura = self.criar_assinatura(valor=Decimal("0.00"))
        with self.assertRaises(ValidationError):
            assinatura.full_clean()

    def test_assinaturas_ordenadas_pela_data_de_renovacao(self):
        self.criar_assinatura(nome_servico="B", data_renovacao=date(2026, 3, 1))
        self.criar_assinatura(nome_servico="A", data_renovacao=date(2026, 2, 1))
        nomes = [a.nome_servico for a in Assinatura.objects.all()]
        self.assertEqual(nomes, ["A", "B"])

    def test_categoria_nao_pode_repetir_nome_para_o_mesmo_usuario(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Categoria.objects.create(usuario=self.usuario, nome="streaming")

    def test_outro_usuario_pode_usar_o_mesmo_nome_de_categoria(self):
        outro = User.objects.create_user(username="beto", password="senha12345")
        Categoria.objects.create(usuario=outro, nome="Streaming")
        self.assertEqual(Categoria.objects.filter(nome="Streaming").count(), 2)

    def test_categoria_em_uso_nao_pode_ser_excluida(self):
        self.criar_assinatura()
        with self.assertRaises(ProtectedError):
            self.categoria.delete()

    def test_valor_mensal_original_divide_pelo_ciclo(self):
        assinatura = self.criar_assinatura(valor=Decimal("120.00"), ciclo_cobranca="anual")
        self.assertEqual(assinatura.valor_mensal_original(), Decimal("10"))

    def test_cotacao_tem_uma_linha_por_moeda(self):
        Cotacao.objects.update_or_create(moeda="USD", defaults={"valor_brl": Decimal("5.00")})
        Cotacao.objects.update_or_create(moeda="USD", defaults={"valor_brl": Decimal("5.50")})
        self.assertEqual(Cotacao.objects.count(), 1)
        self.assertEqual(Cotacao.objects.get().valor_brl, Decimal("5.50"))


# Testes dos formulários, incluindo a validação clean_valor.
class FormsTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(username="ana", password="senha12345")
        self.outro = User.objects.create_user(username="beto", password="senha12345")
        self.categoria = Categoria.objects.create(usuario=self.usuario, nome="Streaming")
        self.categoria_outro = Categoria.objects.create(usuario=self.outro, nome="Jogos")

    def dados(self, **extra):
        dados = {
            "nome_servico": "Spotify",
            "valor": "21.90",
            "moeda": "BRL",
            "ciclo_cobranca": "mensal",
            "data_renovacao": "2026-01-15",
            "categoria": self.categoria.pk,
            "status": "on",
        }
        dados.update(extra)
        return dados

    def test_formulario_valido(self):
        form = AssinaturaForm(self.dados(), usuario=self.usuario)
        self.assertTrue(form.is_valid(), form.errors)

    def test_clean_valor_rejeita_zero(self):
        form = AssinaturaForm(self.dados(valor="0"), usuario=self.usuario)
        self.assertFalse(form.is_valid())
        self.assertIn("valor", form.errors)

    def test_clean_valor_rejeita_negativo(self):
        form = AssinaturaForm(self.dados(valor="-5"), usuario=self.usuario)
        self.assertFalse(form.is_valid())
        self.assertIn("valor", form.errors)

    def test_valor_com_mais_de_duas_casas_e_rejeitado(self):
        form = AssinaturaForm(self.dados(valor="10.999"), usuario=self.usuario)
        self.assertFalse(form.is_valid())
        self.assertIn("valor", form.errors)

    def test_moeda_invalida_e_rejeitada(self):
        form = AssinaturaForm(self.dados(moeda="XYZ"), usuario=self.usuario)
        self.assertFalse(form.is_valid())
        self.assertIn("moeda", form.errors)

    def test_nao_aceita_categoria_de_outro_usuario(self):
        form = AssinaturaForm(
            self.dados(categoria=self.categoria_outro.pk), usuario=self.usuario
        )
        self.assertFalse(form.is_valid())
        self.assertIn("categoria", form.errors)

    def test_categoria_form_rejeita_nome_repetido(self):
        form = CategoriaForm({"nome": " streaming "}, usuario=self.usuario)
        self.assertFalse(form.is_valid())
        self.assertIn("nome", form.errors)

    def test_categoria_form_permite_editar_sem_conflitar_consigo_mesma(self):
        form = CategoriaForm(
            {"nome": "Streaming"}, usuario=self.usuario, instance=self.categoria
        )
        self.assertTrue(form.is_valid(), form.errors)
