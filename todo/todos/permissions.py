from todos.models import RolePermission

def has_permission(user, permission_codename):
    return RolePermission.objects.filter(
        role=user.role,
        permission__codename=permission_codename
    ).exists()
