from rest_framework import serializers
from assinaturas.models import Assinatura, Categoria


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id_categoria', 'nome']


class AssinaturaSerializer(serializers.ModelSerializer):
    categoria_nome = serializers.CharField(source='categoria.nome', read_only=True)

    class Meta:
        model = Assinatura
        fields = [
            'id_assinatura',
            'nome_servico',
            'valor',
            'moeda',
            'ciclo_cobranca',
            'status',
            'data_renovacao',
            'categoria',
            'categoria_nome',
            'observacoes',
        ]

    def validate_valor(self, value):
        if value <= 0:
            raise serializers.ValidationError('O valor da assinatura deve ser maior que zero.')
        return value
