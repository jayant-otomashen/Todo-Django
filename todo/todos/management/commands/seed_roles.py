from django.core.management.base import BaseCommand
from todos.models import Role, Permission, RolePermission

class Command(BaseCommand):
    help = 'Seed roles and permissions'

    def handle(self, *args, **kwargs):
        admin, _ = Role.objects.get_or_create(name='admin')
        user, _ = Role.objects.get_or_create(name='user')

        perms = [
            'todo_create',
            'todo_read',
            'todo_update',
            'todo_delete'
        ]

        perm_objects = {}
        for p in perms:
            perm_objects[p], _ = Permission.objects.get_or_create(codename=p)

        # Admin gets all permissions
        for perm in perm_objects.values():
            RolePermission.objects.get_or_create(
                role=admin,
                permission=perm
            )

        # User permissions
        for p in ['todo_create', 'todo_read', 'todo_update']:
            RolePermission.objects.get_or_create(
                role=user,
                permission=perm_objects[p]
            )

        self.stdout.write(self.style.SUCCESS('Roles & permissions seeded'))
