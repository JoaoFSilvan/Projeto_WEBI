from django.core.cache import cache
from rest_framework import viewsets
from rest_framework.response import Response
from produtos.models import Produto, Avaliacao, HistoricoAvaliacao
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from .serializers import ProdutoSerializer, AvaliacaoSerializer, HistoricoAvaliacaoSerializer

@extend_schema_view(
    list=extend_schema(
        parameters=[
            OpenApiParameter(
                name='nome',
                type=str,
                location=OpenApiParameter.QUERY,
                description='Pesquisar produtos pelo nome'
            ),
        ]
    )
)
class ProdutoViewSet(viewsets.ModelViewSet):
    queryset = Produto.objects.all()
    serializer_class = ProdutoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Produto.objects.all()

        nome = self.request.query_params.get('nome')

        if nome:
            queryset = queryset.filter(nome__icontains=nome)

        return queryset

    def perform_create(self, serializer):
        serializer.save()
        cache.clear()

    def perform_update(self, serializer):
        serializer.save()
        cache.clear()

    def perform_destroy(self, instance):
        instance.delete()
        cache.clear()

    def list(self, request, *args, **kwargs):
        nome = request.query_params.get('nome', '')
        pagina = request.query_params.get('page', '1')
        cache_key = f'teste_lista_produtos_{nome}_{pagina}'
        dados = cache.get(cache_key)

        if dados is not None:
            return Response(dados)

        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            response = self.get_paginated_response(serializer.data)
        else:
            serializer = self.get_serializer(queryset, many=True)
            response = Response(serializer.data)

        cache.set(cache_key, response.data, 300)
        return response


@extend_schema_view(
    list=extend_schema(
        parameters=[
            OpenApiParameter(
                name='produto',
                type=int,
                location=OpenApiParameter.QUERY,
                description='Filtrar pelo ID do produto'
            ),
            OpenApiParameter(
                name='nota',
                type=int,
                location=OpenApiParameter.QUERY,
                description='Filtrar pela nota da avaliação'
            ),
            OpenApiParameter(
                name='usuario',
                type=int,
                location=OpenApiParameter.QUERY,
                description='Filtrar pelo ID do usuário'
            ),
        ]
    )
)
class AvaliacaoViewSet(viewsets.ModelViewSet):
    serializer_class = AvaliacaoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Avaliacao.objects.all()

        produto = self.request.query_params.get('produto')
        nota = self.request.query_params.get('nota')
        usuario = self.request.query_params.get('usuario')

        if produto:
            queryset = queryset.filter(produto_id=produto)

        if nota:
            queryset = queryset.filter(nota=nota)

        if usuario:
            queryset = queryset.filter(usuario_id=usuario)

        return queryset

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)

@extend_schema_view(
    list=extend_schema(
        parameters=[
            OpenApiParameter(
                name='avaliacao',
                type=int,
                location=OpenApiParameter.QUERY,
                description='Filtrar pelo ID da avaliação'
            ),
            OpenApiParameter(
                name='nota_anterior',
                type=int,
                location=OpenApiParameter.QUERY,
                description='Filtrar pela nota anterior'
            ),
            OpenApiParameter(
                name='nova_nota',
                type=int,
                location=OpenApiParameter.QUERY,
                description='Filtrar pela nova nota'
            ),
        ]
    )
)
class HistoricoAvaliacaoViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = HistoricoAvaliacaoSerializer
    permission_classes = [IsAuthenticated] 

    def get_queryset(self):
        queryset = HistoricoAvaliacao.objects.all()

        avaliacao = self.request.query_params.get('avaliacao')
        nota_anterior = self.request.query_params.get('nota_anterior')
        nova_nota = self.request.query_params.get('nova_nota')

        if avaliacao:
            queryset = queryset.filter(avaliacao_id=avaliacao)

        if nota_anterior:
            queryset = queryset.filter(nota_anterior=nota_anterior)

        if nova_nota:
            queryset = queryset.filter(nova_nota=nova_nota)

        return queryset
