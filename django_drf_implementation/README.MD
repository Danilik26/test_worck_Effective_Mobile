Here will be a description of the project and solutions.

The auth system was built on the basis of JWT access and refresh, both tokens are stored in redis and are checked for each request that is subject to auth verification, the solution for storing and accessing the token in redis was for instant user logout.
The user logic is extremely standard. The permissions logic is as follows: there is a role assigned to the user, there are certain resources, and resources can be either specific models or custom resource names.
Saving permissions for resources over models occurs automatically via Django signals. Custom resources can be added via admin endpoints. Roles and their permissions can also be added via admin.
There is also a binding of the permission of any created resource based on the model to the user who created it; he can change it, but others cannot, except for the admin.
The rights check is performed by means of a checker class and a decorator that decorates the methods of the view classes.
The consequence of this decision is a slight loss of the brevity of django/drf, since with such an implementation and automation it is necessary that the models inherit not from models.Model, but from the meta_model SecureResource, but a fairly flexible permissions system appears where you only need to specify the action
I think I've covered everything here. Below you'll find all the API endpoints.

auth/register/  <- for register new user for post
auth/login/ <- for login by email and password for post
auth/logout/ <- for logout for post
auth/refresh/ <- for refresh bu refresh token post
auth/user/me/ <- for info user for get, chenge data for patch, delete for delere

mock_bisness/products/ <- for test permission mock have get and patch
mock_bisness/products/<int:pk>/ <- for for test permission mock have patch
mock_bisness/setdata/ <-for set start data

admin_api/admin/permissions/ <- for view premmission on get and create for post
admin_api/admin/permissions/<int:pk>/ <- for update on patch and delete for delete