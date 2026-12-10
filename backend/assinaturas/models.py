from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.functions import Lower


# Guarda as categorias que cada pessoa cria para organizar suas assinaturas.
class Categoria(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="categorias_assinaturas",
    )
    nome = models.CharField(max_length=100)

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
    )

    # Impede que uma categoria seja excluída enquanto estiver em uso.
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="assinaturas",
    )

    # Campos preenchidos no cadastro da assinatura.
    nome_servico = models.CharField(max_length=150)
    valor = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    moeda = models.CharField(max_length=3, choices=Moeda.choices, default=Moeda.BRL)
    ciclo_cobranca = models.CharField(
        max_length=20,
        choices=Ciclo.choices,
        default=Ciclo.MENSAL,
    )
    status = models.BooleanField(default=True)
    data_renovacao = models.DateField()

    class Meta:
        # Mostra primeiro as cobranças que vencem mais cedo.
        ordering = ["data_renovacao", "nome_servico"]

    def __str__(self):
        # Mostra o nome do serviço como identificação da assinatura.
        return self.nome_servico
