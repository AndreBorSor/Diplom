from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    CLIENT = 'client'
    SERVICE = 'service'
    MANAGER = 'manager'

    ROLE_CHOICES = (
        (CLIENT, 'Клиент'),
        (SERVICE, 'Сервисный центр'),
        (MANAGER, 'Менеджер'),
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=CLIENT,
        verbose_name='Роль'
    )

    company = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Компания'
    )

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'

    def is_client(self):
        return self.role == self.CLIENT

    def is_service(self):
        return self.role == self.SERVICE

    def is_manager(self):
        return self.role == self.MANAGER
