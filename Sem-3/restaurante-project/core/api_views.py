from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


@api_view(("GET",))
@permission_classes((IsAuthenticated,))
def usuario_actual(request):
    return Response({
        "id": request.user.pk,
        "username": request.user.get_username(),
        "is_staff": request.user.is_staff,
        "groups": list(request.user.groups.values_list("name", flat=True)),
    })
