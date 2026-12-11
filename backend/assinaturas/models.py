from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.functions import Lower

# Define a estrutura dos dados armazenados no banco 
    # Categoria: nome, pessoa que criou
    # Assinatura: moeda, valor, ciclo de cobrança
    # Cotacao: moeda, valor, data da ultima atualização

# Guarda as categorias que cada pessoa cria para organizar suas assinaturas.
class Categoria(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="categorias_assinaturas",
        verbose_name="Usuário",
    )
    nome = models.CharField("Nome", max_length=100)

    class Meta:
        # Ordena as categorias pelo nome e evita nomes repetidos para a mesma pessoa.
        ordering = ["nome"]
        constraints = [
            models.UniqueConstraint(
                Lower("nome"),
                "usuario",
                name="categoria_nome_unico_por_usuario",
            )
        ]

    def __str__(self):
        # Mostra o nome da categoria no admin e em listas do Django.
        return self.nome


# Guarda as informações principais de uma assinatura recorrente.
class Assinatura(models.Model):
    # Define as moedas que podem ser selecionadas no formulário.
    class Moeda(models.TextChoices):
        BRL = "BRL", "Real brasileiro (BRL)"
        USD = "USD", "Dólar americano (USD)"
        EUR = "EUR", "Euro (EUR)"

    # Define os ciclos de cobrança aceitos pelo sistema.
    class Ciclo(models.TextChoices):
        MENSAL = "mensal", "Mensal"
        TRIMESTRAL = "trimestral", "Trimestral"
        SEMESTRAL = "semestral", "Semestral"
        ANUAL = "anual", "Anual"

    # Relaciona a assinatura com a pessoa que a cadastrou.
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assinaturas",
        verbose_name="Usuário",
    )

    # Impede que uma categoria seja excluída enquanto estiver em uso.
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="assinaturas",
        verbose_name="Categoria",
    )

    # Campos preenchidos no cadastro da assinatura.
    nome_servico = models.CharField("Nome do serviço", max_length=150)
    valor = models.DecimalField(
        "Valor",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    moeda = models.CharField(
        "Moeda", max_length=3, choices=Moeda.choices, default=Moeda.BRL
    )
    ciclo_cobranca = models.CharField(
        "Ciclo de cobrança",
        max_length=20,
        choices=Ciclo.choices,
        default=Ciclo.MENSAL,
    )
    status = models.BooleanField("Ativa", default=True)
    data_renovacao = models.DateField("Data de renovação")

    class Meta:
        # Mostra primeiro as cobranças que vencem mais cedo.
        ordering = ["data_renovacao", "nome_servico"]

    def __str__(self):
        # Mostra o nome do serviço como identificação da assinatura.
        return self.nome_servico

    def valor_mensal_original(self):
        # Converte o valor do ciclo para o equivalente mensal, na moeda original.
        meses = {
            self.Ciclo.MENSAL: 1,
            self.Ciclo.TRIMESTRAL: 3,
            self.Ciclo.SEMESTRAL: 6,
            self.Ciclo.ANUAL: 12,
        }[self.ciclo_cobranca]
        return self.valor / Decimal(meses)


# Guarda a última cotação consultada de uma moeda estrangeira em relação ao real.
class Cotacao(models.Model):
    # Só moedas estrangeiras têm cotação, pois o BRL já é a moeda base.
    class Moeda(models.TextChoices):
        USD = "USD", "Dólar americano (USD)"
        EUR = "EUR", "Euro (EUR)"

    # Guarda uma única cotação por moeda, atualizada a cada consulta.
    moeda = models.CharField(
        "Moeda", max_length=3, choices=Moeda.choices, unique=True
    )
    # Quanto vale 1 unidade da moeda, em reais.
    valor_brl = models.DecimalField(
        "Valor em BRL",
        max_digits=10,
        decimal_places=4,
        validators=[MinValueValidator(0.0001)],
    )
    atualizado_em = models.DateTimeField("Atualizado em", auto_now=True)

    class Meta:
        # Mostra as cotações em ordem de moeda.
        ordering = ["moeda"]
        verbose_name = "Cotação"
        verbose_name_plural = "Cotações"

    def __str__(self):
        # Mostra a moeda e o valor em reais.
        return f"{self.moeda} - R${self.valor_brl}"
