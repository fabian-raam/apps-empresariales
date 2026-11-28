from rest_framework import serializers

from catalogo.models import Producto
from catalogo.serializers import ProductoSerializer

from .models import Cliente, DetallePedido, Pago, Pedido


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ("id", "nombre", "correo")


class DetallePedidoSerializer(serializers.ModelSerializer):
    producto = ProductoSerializer(read_only=True)

    class Meta:
        model = DetallePedido
        fields = ("id", "producto", "cantidad", "precio_unitario")


class PagoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pago
        fields = ("referencia", "monto", "estado", "creado")


class PedidoSerializer(serializers.ModelSerializer):
    cliente = ClienteSerializer(read_only=True)
    detalles = DetallePedidoSerializer(many=True, read_only=True)
    pago = PagoSerializer(read_only=True, allow_null=True)

    class Meta:
        model = Pedido
        fields = ("id", "cliente", "estado", "total", "creado", "detalles", "pago")


class DetallePedidoEntradaSerializer(serializers.Serializer):
    producto = serializers.PrimaryKeyRelatedField(
        queryset=Producto.objects.filter(activo=True),
    )
    cantidad = serializers.IntegerField(min_value=1, max_value=20)


class PedidoCrearSerializer(serializers.Serializer):
    cliente = serializers.PrimaryKeyRelatedField(
        queryset=Cliente.objects.all(), required=False
    )
    items = DetallePedidoEntradaSerializer(many=True, allow_empty=False)

    def to_internal_value(self, data):
        if hasattr(data, "keys") and "total" in data:
            raise serializers.ValidationError({
                "total": "El total lo calcula el servidor y no se puede enviar."
            })
        return super().to_internal_value(data)

    def validate_items(self, items):
        for item in items:
            producto = item["producto"]
            if not producto.activo:
                raise serializers.ValidationError("El producto no está disponible.")
            if producto.stock < item["cantidad"]:
                raise serializers.ValidationError(
                    f"No hay stock suficiente de {producto.nombre}."
                )
        return items
