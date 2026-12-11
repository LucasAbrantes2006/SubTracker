from django import forms    # importa o ModelForm, recurso do Django que cria formulários a partir de modelos

from .models import Assinatura, Categoria


# Formulário de cadastro e edição de uma assinatura.
class AssinaturaForm(forms.ModelForm):
    class Meta:
        model = Assinatura
        fields = [    # define o modelo usado no formulário (fields)
            "nome_servico",
            "valor",
            "moeda",
            "ciclo_cobranca",
            "data_renovacao",
            "categoria",
            "status",
        ]
        labels = {
            "nome_servico": "Nome do serviço",
            "valor": "Valor",
            "moeda": "Moeda",
            "ciclo_cobranca": "Ciclo de cobrança",
            "data_renovacao": "Data de renovação",
            "categoria": "Categoria",
            "status": "Assinatura ativa",
        }
        widgets = {
            "nome_servico": forms.TextInput(attrs={"class": "form-control"}),
            "valor": forms.NumberInput(
                attrs={"class": "form-control", "min": "0.01", "step": "0.01"}
            ),
            "moeda": forms.Select(attrs={"class": "form-select"}),
            "ciclo_cobranca": forms.Select(attrs={"class": "form-select"}),
            "data_renovacao": forms.DateInput(
                attrs={"class": "form-control", "type": "date"},
                format="%Y-%m-%d",
            ),
            "categoria": forms.Select(attrs={"class": "form-select"}),
            "status": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, usuario, **kwargs):
        # Só mostra as categorias que pertencem à pessoa autenticada.
        super().__init__(*args, **kwargs)
        self.fields["categoria"].queryset = Categoria.objects.filter(usuario=usuario)

    def clean_valor(self):
        # O valor da assinatura precisa ser maior que zero.
        valor = self.cleaned_data["valor"]

        if valor <= 0:
            raise forms.ValidationError("O valor deve ser maior que zero.")

        return valor


# Formulário simples para criar ou alterar uma categoria.
class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ["nome"]
        labels = {
            "nome": "Nome",
        }
        widgets = {
            "nome": forms.TextInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, usuario, **kwargs):
        # Guarda a pessoa para validar os nomes dentro da conta dela.
        super().__init__(*args, **kwargs)
        self.usuario = usuario

    def clean_nome(self):
        # Não permite que uma pessoa tenha duas categorias com o mesmo nome.
        nome = self.cleaned_data["nome"].strip()
        repetidas = Categoria.objects.filter(
            usuario=self.usuario,
            nome__iexact=nome,
        )

        # Ao editar, não compara a categoria com ela mesma.
        if self.instance.pk:
            repetidas = repetidas.exclude(pk=self.instance.pk)

        if repetidas.exists():
            raise forms.ValidationError("Você já possui uma categoria com esse nome.")

        return nome
