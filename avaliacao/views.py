from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import (
    AvaliacaoDesempenho,
    Colaborador,
    ItemAvaliacaoDesempenho,
    TipoItemAvaliacaoDesempenho,
)
from .serializers import (
    AvaliacaoCreateSerializer,
    AvaliacaoDetailSerializer,
    AvaliacaoListSerializer,
    AvaliacaoUpdateSerializer,
    ColaboradorSerializer,
    ItemSerializer,
    TipoItemSerializer,
)


class ColaboradorViewSet(viewsets.ModelViewSet):
    queryset = Colaborador.objects.all().order_by("id")
    serializer_class = ColaboradorSerializer


class TipoItemViewSet(viewsets.ModelViewSet):
    queryset = TipoItemAvaliacaoDesempenho.objects.all().order_by("id")
    serializer_class = TipoItemSerializer


class ItemViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = ItemAvaliacaoDesempenho.objects.select_related(
        "avaliacao", "tipoItemAvaliacaoDesempenho"
    ).order_by("id")
    serializer_class = ItemSerializer


class AvaliacaoViewSet(viewsets.ModelViewSet):
    queryset = AvaliacaoDesempenho.objects.all().order_by("-mesCompetencia", "-id")

    def get_serializer_class(self):
        if self.action == "create":
            return AvaliacaoCreateSerializer
        if self.action in {"update", "partial_update"}:
            return AvaliacaoUpdateSerializer
        if self.action == "list":
            return AvaliacaoListSerializer
        return AvaliacaoDetailSerializer

    @action(detail=True, methods=["post"])
    def iniciar(self, request, pk=None):
        obj = self.get_object()
        try:
            obj.iniciar()
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"statusAvaliacao": obj.statusAvaliacao})

    @action(detail=True, methods=["post"], url_path="dar-feedback")
    def dar_feedback(self, request, pk=None):
        obj = self.get_object()
        try:
            obj.darFeedback()
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"statusAvaliacao": obj.statusAvaliacao})

    @action(detail=True, methods=["post"])
    def concluir(self, request, pk=None):
        obj = self.get_object()
        try:
            obj.concluir()
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"statusAvaliacao": obj.statusAvaliacao})