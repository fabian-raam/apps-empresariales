from rest_framework import filters, viewsets
from rest_framework.permissions import AllowAny

from .models import Categoria, Producto
from .serializers import CategoriaSerializer, ProductoSerializer


class CategoriaCafeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Categoria.objects.filter(activa=True)
    serializer_class = CategoriaSerializer
    permission_classes = (AllowAny,)


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.select_related("categoria").filter(activo=True)
    serializer_class = ProductoSerializer
    permission_classes = (AllowAny,)
    filter_backends = (filters.SearchFilter, filters.OrderingFilter)
    search_fields = ("nombre", "categoria__nombre")
    ordering_fields = ("nombre", "precio", "stock")
    ordering = ("nombre",)
