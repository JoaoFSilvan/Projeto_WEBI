from django.db.models.signals import pre_save
from django.dispatch import receiver

from .models import Avaliacao, HistoricoAvaliacao


@receiver(pre_save, sender=Avaliacao)
def registrar_alteracao(sender, instance, **kwargs):

    if not instance.pk:
        return

    try:
        avaliacao_antiga = Avaliacao.objects.get(pk=instance.pk)
    except Avaliacao.DoesNotExist:
        return

    if avaliacao_antiga.nota != instance.nota:

        HistoricoAvaliacao.objects.create(
            avaliacao=instance,
            nota_anterior=avaliacao_antiga.nota,
            nova_nota=instance.nota
        )