from rest_framework import serializers
from produtos.models import Produto, Avaliacao,  HistoricoAvaliacao

class ProdutoSerializer(serializers.ModelSerializer):

    class Meta:
        model = Produto
        fields = '__all__'
        read_only_fields = (
            'id',
            'criado_em',
            'alterado_em',
            'excluido',
        )

class AvaliacaoSerializer(serializers.ModelSerializer):
 
    class Meta:
        model = Avaliacao
        fields = '__all__'
        read_only_fields = ('usuario',)

class HistoricoAvaliacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistoricoAvaliacao
        fields = '__all__'
        read_only_fields = (
            'id',
            'avaliacao',
            'nota_anterior',
            'nova_nota',
            'criado_em',
            'alterado_em',
            'excluido',
        )