from rest_framework import serializers
from assinaturas.models import Assinatura, Categoria


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nome']

    def validate_nome(self, value):
        # Cada usuário não pode ter duas categorias com o mesmo nome.
        nome = value.strip()
        repetidas = Categoria.objects.filter(
            usuario=self.context['request'].user, nome__iexact=nome
        )
        if self.instance:
            repetidas = repetidas.exclude(pk=self.instance.pk)
        if repetidas.exists():
            raise serializers.ValidationError('Você já possui uma categoria com esse nome.')
        return nome


class AssinaturaSerializer(serializers.ModelSerializer):
    categoria_nome = serializers.CharField(source='categoria.nome', read_only=True)

    class Meta:
        model = Assinatura
        fields = [
            'id',
            'nome_servico',
            'valor',
            'moeda',
            'ciclo_cobranca',
            'status',
            'data_renovacao',
            'categoria',
            'categoria_nome',
        ]

    def validate_valor(self, value):
        if value <= 0:
            raise serializers.ValidationError('O valor da assinatura deve ser maior que zero.')
        return value

    def validate_categoria(self, value):
        # A categoria precisa pertencer ao usuário autenticado.
        if value.usuario != self.context['request'].user:
            raise serializers.ValidationError('Categoria inválida.')
        return value
