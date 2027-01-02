from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone

from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    """A person who logs in to Khata with an email address."""

    email = models.EmailField(
        unique=True,
        error_messages={"unique": "A user with this email already exists."},
    )
    full_name = models.CharField(max_length=150, blank=True)

    is_staff = models.BooleanField(default=False, help_text="Can open the admin site.")
    # Switch this off instead of deleting a user, so old records keep their owner
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now, editable=False)

    objects = UserManager()

    EMAIL_FIELD = "email"
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        constraints = [
            # The database itself refuses capital letters, even if our code has a bug
            models.CheckConstraint(
                condition=models.Q(email=Lower("email")),
                name="user_email_is_lowercase",
            ),
        ]

    def __str__(self):
        return self.email

    def clean(self):
        # Forms call this before the database rule is checked
        super().clean()
        self.email = type(self).objects.normalize_email(self.email)
