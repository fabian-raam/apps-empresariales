from decimal import Decimal
from uuid import uuid4

from django.db import transaction
from django.db.models import F
from rest_framework import filters, status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from catalogo.models import Producto

from .models import Cliente, DetallePedido, Pago, Pedido
from .serializers import PedidoCrearSerializer, PedidoSerializer


class PedidoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = (
        Pedido.objects.select_related("cliente", "pago")
        .prefetch_related("detalles__producto__categoria")
        .all()
        .distinct()
    )
    serializer_class = PedidoSerializer
    permission_classes = (IsAuthenticated,)
    filter_backends = (filters.SearchFilter,)
    search_fields = ("cliente__nombre", "estado", "detalles__producto__nombre")

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if user.is_staff or user.groups.filter(name="Operador").exists():
            return queryset
        return queryset.filter(cliente__usuario=user)


@api_view(("POST",))
@permission_classes((IsAuthenticated,))
def crear_pedido(request):
    """Crea pedido y pago simulado, descontando stock como una sola operación."""
    entrada = PedidoCrearSerializer(data=request.data)
    entrada.is_valid(raise_exception=True)
    datos = entrada.validated_data
    es_operador = request.user.groups.filter(name="Operador").exists()
    if request.user.is_staff or es_operador:
        cliente = datos.get("cliente")
        if cliente is None:
            raise ValidationError({"cliente": "Administración debe indicar el cliente."})
    else:
        cliente = Cliente.objects.filter(usuario=request.user).first()
        if cliente is None:
            raise PermissionDenied("Tu usuario no está vinculado a un cliente de cafetería.")
        if datos.get("cliente") and datos["cliente"].pk != cliente.pk:
            raise PermissionDenied("Solo puedes registrar un pedido para tu propio cliente.")

    try:
        with transaction.atomic():
            pedido = Pedido.objects.create(
                cliente=cliente,
                estado=Pedido.Estado.PENDIENTE,
                total=Decimal("0.00"),
            )
            total = Decimal("0.00")

            for item in datos["items"]:
                producto = item["producto"]
                cantidad = item["cantidad"]
                actualizado = Producto.objects.filter(
                    pk=producto.pk,
                    activo=True,
                    stock__gte=cantidad,
                ).update(stock=F("stock") - cantidad)
                if not actualizado:
                    raise ValidationError({
                        "stock": f"No hay existencias suficientes de {producto.nombre}."
                    })

                # El precio se vuelve a leer de la base de datos; nunca se acepta del cliente.
                producto.refresh_from_db(fields=("precio", "stock", "activo", "nombre"))
                DetallePedido.objects.create(
                    pedido=pedido,
                    producto=producto,
                    cantidad=cantidad,
                    precio_unitario=producto.precio,
                )
                total += producto.precio * cantidad

            pedido.total = total
            pedido.estado = Pedido.Estado.PAGADO
            pedido.save(update_fields=("total", "estado"))
            Pago.objects.create(
                pedido=pedido,
                referencia=f"SIMULADO-{uuid4().hex[:16].upper()}",
                monto=total,
                estado=Pago.Estado.PAGADO,
            )
    except ValidationError as error:
        return Response(error.detail, status=status.HTTP_400_BAD_REQUEST)

    pedido = Pedido.objects.select_related("cliente", "pago").prefetch_related(
        "detalles__producto__categoria"
    ).get(pk=pedido.pk)
    return Response(PedidoSerializer(pedido).data, status=status.HTTP_201_CREATED)
