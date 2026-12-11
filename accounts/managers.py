from django.contrib.auth.base_user import BaseUserManager


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, username, password=None, **extra_fields):
        if not username:
            raise ValueError('Login bo\'sh bo\'lishi mumkin emas')
        user = self.model(username=self.model.normalize_username(username), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('rol', self.model.Rol.ADMIN)
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Xodim statusi ochiq bo\'lishi shart')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser statusi ochiq bo\'lishi shart')
        return self.create_user(username, password, **extra_fields)
