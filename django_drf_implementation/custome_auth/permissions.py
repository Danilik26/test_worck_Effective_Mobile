from functools import wraps

from rest_framework.exceptions import PermissionDenied, AuthenticationFailed
from django.db.models import Q
from .models import Permission


class AccessChecker:

    @staticmethod
    def verify(user, resource: str, action: str, resource_id: int = None):
        if not user or not user.is_authenticated:
            raise AuthenticationFailed("Authentication credentials were not provided or are invalid.")
        if not user.is_active:
            raise PermissionDenied("This account has been deleted or deactivated.")
        if user.role and user.role.role_name == "Admin":
            return True
        permission_query = Q(
            resource = resource,
            action__in = [action, "full_access"]
        )
        if resource_id is not None:
            permission_query &= Q(resource_id = resource_id)
        
        identity_query = Q(user = user)
        if user.role:
            identity_query |= Q(role=user.role)

        has_perm = Permission.objects.filter(permission_query & identity_query).exists()

        if not has_perm:
            raise PermissionDenied(f"You do not have permission to {action} this {resource}.")
        return True
    
def check_access(action: str):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapper_view(instance, request, *args, **kwargs):
            model = getattr(instance, "model", None)
            if model:
                resource = model._meta.model_name
            else:
                resource = getattr(instance, 'resource_name', None)
            if not resource:
                raise AttributeError(
                    f"In class {instance.__class__.__name__} do not attr 'model' or 'resource_name'"
                )
            res_id = kwargs.get('pk') or kwargs.get('id')
            AccessChecker.verify(request.user, resource, action, res_id)
            return view_func(instance, request, *args, **kwargs)
        return _wrapper_view
    return decorator