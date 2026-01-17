from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError

from accounts.models import User


class ReferenceModel(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')
    
    class Meta:
        abstract = True
        ordering = ['name']
    
    def __str__(self):
        return self.name


class MachineModel(ReferenceModel):
    class Meta:
        verbose_name = 'Модель техники'
        verbose_name_plural = 'Модели техники'


class EngineModel(ReferenceModel):
    class Meta:
        verbose_name = 'Модель двигателя'
        verbose_name_plural = 'Модели двигателей'


class TransmissionModel(ReferenceModel):
    class Meta:
        verbose_name = 'Модель трансмиссии'
        verbose_name_plural = 'Модели трансмиссий'


class DriveAxleModel(ReferenceModel):
    class Meta:
        verbose_name = 'Модель ведущего моста'
        verbose_name_plural = 'Модели ведущих мостов'


class SteeringAxleModel(ReferenceModel):
    class Meta:
        verbose_name = 'Модель управляемого моста'
        verbose_name_plural = 'Модели управляемых мостов'


class MaintenanceType(ReferenceModel):
    class Meta:
        verbose_name = 'Вид ТО'
        verbose_name_plural = 'Виды ТО'


class FailureNode(ReferenceModel):
    class Meta:
        verbose_name = 'Узел отказа'
        verbose_name_plural = 'Узлы отказа'


class RecoveryMethod(ReferenceModel):
    class Meta:
        verbose_name = 'Способ восстановления'
        verbose_name_plural = 'Способы восстановления'


class ServiceCompany(ReferenceModel):
    class Meta:
        verbose_name = 'Сервисная компания'
        verbose_name_plural = 'Сервисные компании'


class Machine(models.Model):
    factory_number = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name='Заводской номер'
    )
    machine_model = models.ForeignKey(
        MachineModel,
        on_delete=models.PROTECT,
        verbose_name='Модель техники'
    )
    engine_model = models.ForeignKey(
        EngineModel,
        on_delete=models.PROTECT,
        verbose_name='Модель двигателя'
    )
    engine_factory_number = models.CharField(
        max_length=50,
        verbose_name='Заводской номер двигателя'
    )
    transmission_model = models.ForeignKey(
        TransmissionModel,
        on_delete=models.PROTECT,
        verbose_name='Модель трансмиссии'
    )
    transmission_factory_number = models.CharField(
        max_length=50,
        verbose_name='Заводской номер трансмиссии'
    )
    drive_axle_model = models.ForeignKey(
        DriveAxleModel,
        on_delete=models.PROTECT,
        verbose_name='Модель ведущего моста'
    )
    drive_axle_factory_number = models.CharField(
        max_length=50,
        verbose_name='Заводской номер ведущего моста'
    )
    steering_axle_model = models.ForeignKey(
        SteeringAxleModel,
        on_delete=models.PROTECT,
        verbose_name='Модель управляемого моста'
    )
    steering_axle_factory_number = models.CharField(
        max_length=50,
        verbose_name='Заводской номер управляемого моста'
    )
    supply_contract = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='Договор поставки №, дата'
    )
    shipping_date = models.DateField(verbose_name='Дата отгрузки с завода')
    consignee = models.CharField(
        max_length=200,
        verbose_name='Грузополучатель (конечный потребитель)'
    )
    delivery_address = models.CharField(
        max_length=200,
        verbose_name='Адрес поставки (эксплуатации)'
    )
    equipment = models.TextField(
        blank=True,
        verbose_name='Комплектация (доп. опции)'
    )

    client = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        limit_choices_to={'role': User.CLIENT},
        related_name='machines_as_client',
        verbose_name='Клиент'
    )

    service_company = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        limit_choices_to={'role': User.SERVICE},
        related_name='machines_as_service',
        verbose_name='Сервисная компания'
    )
    
    class Meta:
        verbose_name = 'Машина'
        verbose_name_plural = 'Машины'
        ordering = ['-shipping_date']
    
    def __str__(self):
        return f'{self.factory_number} ({self.machine_model})'
    
    def clean(self):
        if self.client and self.client.role != User.CLIENT:
            raise ValidationError({'client': 'Клиентом может быть только пользователь с ролью CLIENT'})
        if self.service_company and self.service_company.role != User.SERVICE:
            raise ValidationError({'service_company': 'Сервисной компанией может быть только пользователь с ролью SERVICE'})


class Maintenance(models.Model):
    machine = models.ForeignKey(
        Machine,
        on_delete=models.CASCADE,
        related_name='maintenances',
        verbose_name='Машина'
    )
    type = models.ForeignKey(
        MaintenanceType,
        on_delete=models.PROTECT,
        verbose_name='Вид ТО'
    )
    date = models.DateField(verbose_name='Дата проведения ТО')
    operating_time = models.IntegerField(verbose_name='Наработка, м/час')
    order_number = models.CharField(max_length=50, verbose_name='№ заказ-наряда')
    order_date = models.DateField(verbose_name='Дата заказ-наряда')

    service_company = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        limit_choices_to={'role': User.SERVICE},
        verbose_name='Организация, проводившая ТО'
    )
    
    class Meta:
        verbose_name = 'Техническое обслуживание'
        verbose_name_plural = 'Технические обслуживания'
        ordering = ['-date']
    
    def __str__(self):
        return f'ТО {self.type} для {self.machine}'
    
    def clean(self):
        if self.service_company and self.service_company.role != User.SERVICE:
            raise ValidationError({'service_company': 'Сервисной компанией может быть только пользователь с ролью SERVICE'})


class Complaint(models.Model):
    machine = models.ForeignKey(
        Machine,
        on_delete=models.CASCADE,
        related_name='complaints',
        verbose_name='Машина'
    )
    failure_date = models.DateTimeField(verbose_name='Дата отказа')
    operating_time = models.IntegerField(verbose_name='Наработка, м/час')
    failure_node = models.ForeignKey(
        FailureNode,
        on_delete=models.PROTECT,
        verbose_name='Узел отказа'
    )
    description = models.TextField(verbose_name='Описание отказа')
    recovery_method = models.ForeignKey(
        RecoveryMethod,
        on_delete=models.PROTECT,
        verbose_name='Способ восстановления'
    )
    spare_parts = models.TextField(
        blank=True,
        verbose_name='Используемые запасные части'
    )
    recovery_date = models.DateTimeField(verbose_name='Дата восстановления')

    service_company = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        limit_choices_to={'role': User.SERVICE},
        verbose_name='Сервисная компания'
    )
    
    class Meta:
        verbose_name = 'Рекламация'
        verbose_name_plural = 'Рекламации'
        ordering = ['-failure_date']
    
    def __str__(self):
        return f'Рекламация {self.machine} от {self.failure_date.date()}'
    
    @property
    def downtime(self):
        """Время простоя техники в днях"""
        if self.failure_date and self.recovery_date:
            return (self.recovery_date - self.failure_date).days
        return 0
    
    def clean(self):
        if self.service_company and self.service_company.role != User.SERVICE:
            raise ValidationError({'service_company': 'Сервисной компанией может быть только пользователь с ролью SERVICE'})

        if self.recovery_date < self.failure_date:
            raise ValidationError('Дата восстановления не может быть раньше даты отказа')
