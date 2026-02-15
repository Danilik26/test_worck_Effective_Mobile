from django.db import models


class Role(models.Model):
    role_name = models.CharField(max_length = 30)

    def __str__(self):
        return self.role_name


class CustomeUser(models.Model):
    username = models.CharField(max_length = 255, unique = True)
    email = models.EmailField(unique = True)
    password = models.CharField(max_length = 255)
    is_active = models.BooleanField(default = True)
    created_at = models.DateTimeField(auto_now_add = True)

    role = models.ForeignKey(Role, on_delete = models.SET_NULL, null = True)

    def __str__(self):
        return self.email
    
    
class Premission(models.Model):
    role = models.ForeignKey(Role, on_delete = models.CASCADE, related_name = "premission")
    resourse = models.CharField(max_length = 100)
    action = models.CharField(max_length = 50)