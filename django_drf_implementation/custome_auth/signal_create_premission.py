from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Permission, Role, SecureResource

@receiver(post_save)
def autho_create_resource_permissions(sender, instance, created, **kwargs):
    ignored_models = ['Permission', 'Role', 'CustomeUser']
    if created and sender.__name__ not in ignored_models:
        resource_name = instance._meta.model_name
        if created and isinstance(instance, SecureResource):
            resource_name = instance._meta.model_name
            resource_id = instance.pk
            if instance.creator:
                Permission.objects.create(
                    user = instance.creator,
                    recource = resource_name,
                    resource_id = resource_id,
                    action = "full_access"
                )
            user_role = Role.objects.filter(role_name = "User").first()
            if user_role:
                Permission.objects.create(
                    role = user_role,
                    resource = resource_name,
                    resource_id = resource_id,
                    action = "view"
                )