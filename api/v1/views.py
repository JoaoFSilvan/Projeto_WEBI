from django.core.cache import cache
from rest_framework import viewsets
from rest_framework.response import Response
from produtos.models import Produto, Avaliacao
from rest_framework.permissions import IsAuthenticated
from .serializers import ProdutoSerializer, AvaliacaoSerializer

class ProdutoViewSet(viewsets.ModelViewSet):
    queryset = Produto.objects.all()
    serializer_class = ProdutoSerializer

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

class AvaliacaoViewSet(viewsets.ModelViewSet):
    queryset = Avaliacao.objects.all()
    serializer_class = AvaliacaoSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)
