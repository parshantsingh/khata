from django.contrib.auth.base_user import BaseUserManager


class UserManager(BaseUserManager):
    """Creates and finds users by email instead of username."""

    use_in_migrations = True

    @classmethod
    def normalize_email(cls, email):
        # Ravi@Shop.com and ravi@shop.com must be the same account
        return (email or "").strip().lower()

    def get_by_natural_key(self, email):
        # Django calls this at login, so capital letters do not matter there
        return self.get(email=self.normalize_email(email))

    def _create_user(self, email, password, **extra_fields):
        email = self.normalize_email(email)
        if not email:
            raise ValueError("An email address is required.")

        user = self.model(email=email, **extra_fields)
        # Stores a hash, never the real password
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if not extra_fields["is_staff"] or not extra_fields["is_superuser"]:
            raise ValueError("A superuser must have is_staff=True and is_superuser=True.")
        return self._create_user(email, password, **extra_fields)
