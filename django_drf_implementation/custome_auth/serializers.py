from rest_framework import serializers

from .models import CustomeUser, Role


class RegistrationSerialiser(serializers.ModelSerializer):
    password_repeat = serializers.CharField(write_only = True)

    class Meta:
        model = CustomeUser
        fields = ["username", "email", "password", "password_repeat"]
        extra_kwargs = {
            "password":{"write_only":True}
        }
    
    def validate_email(self, value):
        if CustomeUser.objects.filter(email = value):
            raise serializers.ValidationError("User with this email be created!")
        return value

    def validate(self, data):
        if data["password"] != data["password_repeat"]:
             raise serializers.ValidationError({"password repeat": "passwords dont match"})
        return data
         
    def create(self, validated_data):
        validated_data.pop("password_repeat")
        default_role = Role.objects.filter(name = "User").first()
        user = CustomeUser(**validated_data)
        user.role = default_role
        user.set_password()
        user.save()
        return user
    

class UserSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source = "role.name_role", read_only = True)

    class Meta:
        model = CustomeUser
        fields = ["id", "username", "email", "is_active", "created_at", "role_name"]