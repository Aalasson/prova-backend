from __future__ import annotations

from rest_framework import serializers

from .models import (
    AvaliacaoDesempenho,
    Colaborador,
    ItemAvaliacaoDesempenho,
    TipoItemAvaliacaoDesempenho,
)


class MesCompetenciaField(serializers.DateField):
    def to_internal_value(self, value):
        if isinstance(value, str) and len(value) == 7 and value.count("-") == 1:
            value = f"{value}-01"
        data = super().to_internal_value(value)
        return data.replace(day=1)


class ColaboradorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Colaborador
        fields = ("id", "nome")


class TipoItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoItemAvaliacaoDesempenho
        fields = ("id", "dimensao", "tipoItemAvaliacaoDesempenho", "descricao")


class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemAvaliacaoDesempenho
        fields = ("id", "avaliacao", "tipoItemAvaliacaoDesempenho", "nota", "observacoes")
        read_only_fields = ("avaliacao", "tipoItemAvaliacaoDesempenho")

    def validate(self, attrs):
        instance = getattr(self, "instance", None)
        if instance and not instance.avaliacao.pode_editar_itens():
            raise serializers.ValidationError(
                "Itens só podem ser editados quando a avaliação está 'Em elaboração'."
            )
        return attrs


class AvaliacaoListSerializer(serializers.ModelSerializer):
    mesCompetencia = MesCompetenciaField()

    class Meta:
        model = AvaliacaoDesempenho
        fields = ("id", "colaborador", "supervisor", "mesCompetencia", "statusAvaliacao", "nota")


class AvaliacaoDetailSerializer(serializers.ModelSerializer):
    itens = ItemSerializer(many=True, read_only=True)
    mesCompetencia = MesCompetenciaField()

    class Meta:
        model = AvaliacaoDesempenho
        fields = (
            "id",
            "colaborador",
            "supervisor",
            "mesCompetencia",
            "statusAvaliacao",
            "nota",
            "sugestoesSupervisor",
            "observacoesAvaliado",
            "itens",
        )


class AvaliacaoCreateSerializer(serializers.ModelSerializer):
    mesCompetencia = MesCompetenciaField()

    class Meta:
        model = AvaliacaoDesempenho
        fields = ("id", "colaborador", "supervisor", "mesCompetencia")

    def create(self, validated_data):
        return AvaliacaoDesempenho.cadastrar(**validated_data)


class AvaliacaoUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AvaliacaoDesempenho
        fields = ("sugestoesSupervisor", "observacoesAvaliado")

    def validate(self, attrs):
        instance: AvaliacaoDesempenho = self.instance
        if not instance.pode_editar_avaliacao():
            raise serializers.ValidationError(
                "A avaliação só pode ser editada em 'Em elaboração' ou 'Em avaliação'."
            )
        return attrs