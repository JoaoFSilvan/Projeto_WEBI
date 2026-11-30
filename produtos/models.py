from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.db.models import Avg


class AtivosManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(excluido=False)

class BaseModel(models.Model):
    criado_em = models.DateTimeField(auto_now_add=True)
    alterado_em = models.DateTimeField(auto_now=True)
    excluido = models.BooleanField(default=False)

    objects = AtivosManager()

    class Meta: 
        abstract = True

    def restore(self):
        self.excluido = False
        self.save()

    def delete(self, *args, **kwargs):
        self.excluido = True
        self.save()

    def hard_delete(self, *args, **kwargs):
        super().delete(*args, **kwargs)

class Produto(BaseModel):
    nome = models.CharField(max_length=200)

    descricao = models.TextField()

    preco = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return self.nome

    @property
    def media_avaliacoes(self):
        media = self.avaliacoes.aggregate(
            media=Avg('nota')
        )['media']

        return media or 0

class Avaliacao(BaseModel):

    produto = models.ForeignKey(
        Produto,
        on_delete=models.CASCADE,
        related_name='avaliacoes'
    )

    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    nota = models.PositiveIntegerField()

    comentario = models.TextField(
        blank=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['produto', 'usuario'],
                name='avaliacao_unica_por_usuario'
            )
        ]

    def __str__(self):
        return f'{self.usuario.username} - {self.produto.nome}'

class HistoricoAvaliacao(BaseModel):
    avaliacao = models.ForeignKey(
        Avaliacao,
        on_delete=models.CASCADE,
        related_name='historico'
    )

    nota_anterior = models.IntegerField()
    nova_nota = models.IntegerField()

    def __str__(self):
        data = self.alterado_em.strftime('%d/%m/%Y')

        return (
            f'{self.avaliacao.usuario.username} - '
            f'{self.avaliacao.produto.nome}: '
            f'{self.nota_anterior} → {self.nova_nota} alteração feita em {data}'
        )