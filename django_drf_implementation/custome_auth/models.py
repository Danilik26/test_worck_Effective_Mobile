from django.db import models

from general_dependencies.security import SecuritySettings


class SecureResource(models.Model):
    creator = models.ForeignKey(
        "CustomeUser",
        on_delete = models.SET_NULL,
        null = True,
        related_name = "%(class)s_created"
        )


class Role(models.Model):
    role_name = models.CharField(max_length = 30, unique = True, verbose_name = "role full name")

    def __str__(self):
        return self.role_name
    
    class Meta:
        pass


class CustomeUser(models.Model):
    username = models.CharField(max_length = 255, unique = True, verbose_name = "name you user")
    email = models.EmailField(unique = True, verbose_name = "Email")
    password = models.CharField(max_length = 255, verbose_name = "Password hash")
    is_active = models.BooleanField(default = True, verbose_name = "active")
    created_at = models.DateTimeField(auto_now_add = True, verbose_name = "date create account")

    role = models.ForeignKey(Role, on_delete = models.SET_NULL, null = True)

    def set_password(self):
        self.password = SecuritySettings.hash_password(self.password)
    
    def verify_password(self, row_password) -> bool:
        return SecuritySettings.verify_password(row_password, self.password)
    
    @property
    def is_authenticated(self):
        return True

    def __str__(self):
        return f"{self.email} ({self.role.role_name if self.role else 'No role'})"
    
    class Meta:
        pass
    
    
class Permission(models.Model):
    role = models.ForeignKey(Role, on_delete = models.CASCADE, related_name = "premission")
    resource = models.CharField(max_length = 100, help_text = "name resourse")
    user = models.ForeignKey(CustomeUser, on_delete = models.CASCADE, null = True, blank = True)
    resource_id = models.IntegerField(null = True, blank = True)
    action = models.CharField(max_length = 50, help_text = "actioin: view, create, edit, delete")

    class Meta:
        pass