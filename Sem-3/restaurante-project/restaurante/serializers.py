from rest_framework import serializers
from django.utils import timezone

from .models import (
    Categoria,
    Cliente,
    DetalleReserva,
    FichaReserva,
    Mesa,
    Persona,
    Plato,
    Reserva,
    SolicitudReserva,
)


class PlatoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plato
        fields = ("plato_id", "categoria", "nombre", "precio", "existencias", "img_url")

    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError("El precio debe ser mayor que cero.")
        return value


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ("categoria_id", "nombre", "activa")


class MesaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mesa
        fields = ("mesa_id", "numero", "capacidad", "disponible")

    def validate_capacidad(self, value):
        if value < 1:
            raise serializers.ValidationError("La capacidad debe ser al menos uno.")
        return value


class PersonaResumenSerializer(serializers.ModelSerializer):
    class Meta:
        model = Persona
        fields = ("nombres", "apellidos")


class ClienteResumenSerializer(serializers.ModelSerializer):
    persona = PersonaResumenSerializer(read_only=True)

    class Meta:
        model = Cliente
        fields = ("cliente_id", "persona")


class PlatoResumenSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plato
        fields = ("plato_id", "nombre", "precio")


class FichaReservaSerializer(serializers.ModelSerializer):
    class Meta:
        model = FichaReserva
        fields = ("ocasion", "observaciones")


class SolicitudReservaSerializer(serializers.ModelSerializer):
    class Meta:
        model = SolicitudReserva
        fields = ("descripcion", "atendida")


class DetalleReservaReadSerializer(serializers.ModelSerializer):
    plato = PlatoResumenSerializer(read_only=True)

    class Meta:
        model = DetalleReserva
        fields = ("detalle_id", "plato", "cantidad", "precio_unitario")


class ReservaReadSerializer(serializers.ModelSerializer):
    cliente = ClienteResumenSerializer(read_only=True)
    ficha = FichaReservaSerializer(read_only=True, allow_null=True)
    solicitudes = SolicitudReservaSerializer(many=True, read_only=True)
    detalles = DetalleReservaReadSerializer(many=True, read_only=True)

    class Meta:
        model = Reserva
        fields = (
            "reserva_id", "cliente", "mesa", "fecha", "hora",
            "cantidad_personas", "estado", "ficha", "solicitudes", "detalles",
        )
        read_only_fields = ("reserva_id", "cliente", "estado", "ficha", "solicitudes", "detalles")

    def to_internal_value(self, data):
        protegidos = {"reserva_id", "cliente", "estado", "total"}
        alterados = protegidos.intersection(data.keys()) if hasattr(data, "keys") else set()
        if alterados:
            raise serializers.ValidationError({
                campo: "Este dato lo determina el servidor y no se puede enviar."
                for campo in sorted(alterados)
            })
        return super().to_internal_value(data)

    def validate_fecha(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError("La fecha no puede estar en el pasado.")
        return value

    def validate_cantidad_personas(self, value):
        if not 1 <= value <= 20:
            raise serializers.ValidationError("La cantidad debe estar entre 1 y 20 personas.")
        return value

    def validate(self, attrs):
        mesa = attrs.get("mesa", getattr(self.instance, "mesa", None))
        fecha = attrs.get("fecha", getattr(self.instance, "fecha", None))
        hora = attrs.get("hora", getattr(self.instance, "hora", None))
        cantidad = attrs.get(
            "cantidad_personas", getattr(self.instance, "cantidad_personas", None)
        )
        if mesa and cantidad and cantidad > mesa.capacidad:
            raise serializers.ValidationError({
                "cantidad_personas": "La cantidad supera la capacidad de la mesa."
            })
        if mesa and fecha and hora:
            existentes = Reserva.objects.filter(mesa=mesa, fecha=fecha, hora=hora)
            if self.instance:
                existentes = existentes.exclude(pk=self.instance.pk)
            if existentes.exists():
                raise serializers.ValidationError({"hora": "La mesa ya está reservada a esa hora."})
        if self.instance is None and mesa and not mesa.disponible:
            raise serializers.ValidationError({"mesa": "La mesa no está disponible."})
        return attrs
