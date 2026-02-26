from rest_framework.routers import DefaultRouter
from .views import AvaliacaoViewSet, ColaboradorViewSet, ItemViewSet, TipoItemViewSet

router = DefaultRouter()
router.register(r"colaboradores", ColaboradorViewSet)
router.register(r"tipos-itens", TipoItemViewSet)
router.register(r"avaliacoes", AvaliacaoViewSet)
router.register(r"itens", ItemViewSet)

urlpatterns = router.urls