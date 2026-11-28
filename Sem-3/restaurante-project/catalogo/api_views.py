from rest_framework import filters, viewsets
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.permissions import SAFE_METHODS

from .models import Categoria, Producto
from .serializers import CategoriaSerializer, ProductoSerializer


class CategoriaCafeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Categoria.objects.filter(activa=True)
    serializer_class = CategoriaSerializer
    permission_classes = (AllowAny,)


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.select_related("categoria").filter(activo=True)
    serializer_class = ProductoSerializer
    def get_permissions(self):
        # El catálogo se puede consultar sin cuenta; solo staff modifica productos.
        permission = AllowAny if self.request.method in SAFE_METHODS else IsAdminUser
        return [permission()]
    filter_backends = (filters.SearchFilter, filters.OrderingFilter)
    search_fields = ("nombre", "categoria__nombre")
    ordering_fields = ("nombre", "precio", "stock")
    ordering = ("nombre",)
