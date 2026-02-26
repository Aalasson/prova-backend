from __future__ import annotations

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction
from django.db.models import Sum


class Colaborador(models.Model):
    nome = models.CharField(max_length=150)

    def __str__(self) -> str:
        return self.nome


class DimensaoItemAvaliacao(models.TextChoices):
    COMPORTAMENTO = "Comportamento", "Comportamento"
    ENTREGAS = "Entregas", "Entregas"
    TRABALHO_EM_EQUIPE = "Trabalho em equipe", "Trabalho em equipe"


class StatusAvaliacao(models.TextChoices):
    CRIADA = "Criada", "Criada"
    EM_ELABORACAO = "Em elaboração", "Em elaboração"
    EM_AVALIACAO = "Em avaliação", "Em avaliação"
    CONCLUIDA = "Concluída", "Concluída"


class TipoItemAvaliacaoDesempenho(models.Model):
    dimensao = models.CharField(max_length=30, choices=DimensaoItemAvaliacao.choices)
    tipoItemAvaliacaoDesempenho = models.CharField(max_length=120)
    descricao = models.TextField()

    def __str__(self) -> str:
        return f"{self.dimensao} - {self.tipoItemAvaliacaoDesempenho}"


class AvaliacaoDesempenho(models.Model):
    colaborador = models.ForeignKey(
        Colaborador,
        on_delete=models.PROTECT,
        related_name="avaliacoes_como_colaborador",
    )
    supervisor = models.ForeignKey(
        Colaborador,
        on_delete=models.PROTECT,
        related_name="avaliacoes_como_supervisor",
    )

    mesCompetencia = models.DateField(
        help_text="Representa o mês; o dia é normalizado para 01 (ex: 2026-02-01)."
    )

    statusAvaliacao = models.CharField(
        max_length=20,
        choices=StatusAvaliacao.choices,
        default=StatusAvaliacao.CRIADA,
    )

    sugestoesSupervisor = models.TextField(blank=True)
    observacoesAvaliado = models.TextField(blank=True)

    nota = models.FloatField(default=0.0, editable=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["colaborador", "mesCompetencia"],
                name="uniq_colaborador_mes_competencia",
            )
        ]

    def __str__(self) -> str:
        return f"{self.colaborador} - {self.mesCompetencia:%Y-%m}"

    def save(self, *args, **kwargs):
        if self.mesCompetencia:
            self.mesCompetencia = self.mesCompetencia.replace(day=1)
        super().save(*args, **kwargs)

    # -------- Máquina de estados --------
    def iniciar(self) -> None:
        if self.statusAvaliacao != StatusAvaliacao.CRIADA:
            raise ValueError("Só é possível iniciar quando o status está 'Criada'.")
        self.statusAvaliacao = StatusAvaliacao.EM_ELABORACAO
        self.save(update_fields=["statusAvaliacao"])

    def darFeedback(self) -> None:
        if self.statusAvaliacao != StatusAvaliacao.EM_ELABORACAO:
            raise ValueError("Só é possível dar feedback quando está 'Em elaboração'.")
        self.statusAvaliacao = StatusAvaliacao.EM_AVALIACAO
        self.save(update_fields=["statusAvaliacao"])

    def concluir(self) -> None:
        if self.statusAvaliacao != StatusAvaliacao.EM_AVALIACAO:
            raise ValueError("Só é possível concluir quando está 'Em avaliação'.")
        self.statusAvaliacao = StatusAvaliacao.CONCLUIDA
        self.save(update_fields=["statusAvaliacao"])

    def pode_editar_avaliacao(self) -> bool:
        return self.statusAvaliacao in {
            StatusAvaliacao.EM_ELABORACAO,
            StatusAvaliacao.EM_AVALIACAO,
        }

    def pode_editar_itens(self) -> bool:
        return self.statusAvaliacao == StatusAvaliacao.EM_ELABORACAO

    # -------- Nota --------
    def atualizarNota(self, commit: bool = True) -> float:
        soma = self.itens.aggregate(total=Sum("nota"))["total"] or 0
        total_tipos = TipoItemAvaliacaoDesempenho.objects.count()

        self.nota = 0.0 if total_tipos == 0 else (float(soma) / (total_tipos * 5)) * 100

        if commit:
            self.save(update_fields=["nota"])
        return self.nota

    @classmethod
    def cadastrar(cls, **data) -> "AvaliacaoDesempenho":
        with transaction.atomic():
            avaliacao = cls.objects.create(**data)

            tipos = list(TipoItemAvaliacaoDesempenho.objects.all().order_by("id"))
            itens = [
                ItemAvaliacaoDesempenho(
                    avaliacao=avaliacao,
                    tipoItemAvaliacaoDesempenho=tipo,
                    nota=1,
                )
                for tipo in tipos
            ]
            ItemAvaliacaoDesempenho.objects.bulk_create(itens)
            avaliacao.atualizarNota(commit=True)
            return avaliacao


class ItemAvaliacaoDesempenho(models.Model):
    avaliacao = models.ForeignKey(
        AvaliacaoDesempenho,
        on_delete=models.CASCADE,
        related_name="itens",
    )
    tipoItemAvaliacaoDesempenho = models.ForeignKey(
        TipoItemAvaliacaoDesempenho,
        on_delete=models.PROTECT,
        related_name="itens",
    )

    nota = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    observacoes = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["avaliacao", "tipoItemAvaliacaoDesempenho"],
                name="uniq_avaliacao_tipo_item",
            )
        ]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.avaliacao.atualizarNota(commit=True)

    def __str__(self) -> str:
        return f"Item {self.id} - Avaliação {self.avaliacao_id}"