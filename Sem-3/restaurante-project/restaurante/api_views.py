from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Categoria, Mesa, Plato, Reserva
from .serializers import (
    CategoriaSerializer,
    MesaSerializer,
    PlatoSerializer,
    ReservaReadSerializer,
)
from .permissions import IsAdminOrOperator


class PlatoViewSet(viewsets.ModelViewSet):
    queryset = Plato.objects.select_related("categoria").all()
    serializer_class = PlatoSerializer
    permission_classes = (IsAdminOrOperator,)
    filter_backends = (filters.SearchFilter, filters.OrderingFilter)
    search_fields = ("nombre", "categoria__nombre")
    ordering_fields = ("nombre", "precio", "existencias")
    ordering = ("nombre",)


class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    permission_classes = (IsAdminOrOperator,)


class MesaViewSet(viewsets.ModelViewSet):
    queryset = Mesa.objects.all()
    serializer_class = MesaSerializer
    permission_classes = (IsAdminOrOperator,)


class ReservaReadOnlyViewSet(viewsets.ModelViewSet):
    serializer_class = ReservaReadSerializer

    def get_permissions(self):
        if self.request.method in ("GET", "HEAD", "OPTIONS", "POST"):
            return [IsAuthenticated()]
        return [IsAdminOrOperator()]

    def get_queryset(self):
        queryset = (
            Reserva.objects.select_related("cliente__persona", "mesa", "ficha")
            .prefetch_related("solicitudes", "detalles__plato")
            .all()
        )
        user = self.request.user
        if not user.is_staff and not user.groups.filter(name="Operador").exists():
            queryset = queryset.filter(cliente__usuario=user)
        queryset = queryset.con_estado(self.request.query_params.get("estado"))
        return queryset.del_mes_actual(self.request.query_params.get("mes") == "actual")

    def perform_create(self, serializer):
        from .models import Cliente

        cliente = Cliente.objects.filter(usuario=self.request.user).first()
        if cliente is None:
            raise PermissionDenied("Tu usuario no está vinculado a un cliente del restaurante.")
        serializer.save(cliente=cliente)

    @action(detail=False, methods=("get",), url_path="mes-actual")
    def mes_actual(self, request):
        reservas = self.get_queryset().del_mes_actual(True)
        serializer = self.get_serializer(reservas, many=True)
        return Response(serializer.data)
