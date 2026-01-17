from django.contrib import admin
from .models import (
    MachineModel, EngineModel, TransmissionModel, 
    DriveAxleModel, SteeringAxleModel, MaintenanceType,
    FailureNode, RecoveryMethod, ServiceCompany,
    Machine, Maintenance, Complaint
)


@admin.register(MachineModel)
class MachineModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(EngineModel)
class EngineModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(TransmissionModel)
class TransmissionModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(DriveAxleModel)
class DriveAxleModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(SteeringAxleModel)
class SteeringAxleModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(MaintenanceType)
class MaintenanceTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(FailureNode)
class FailureNodeAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(RecoveryMethod)
class RecoveryMethodAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(ServiceCompany)
class ServiceCompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


class MaintenanceInline(admin.TabularInline):
    model = Maintenance
    extra = 0
    readonly_fields = ('machine', 'type', 'date', 'operating_time', 'order_number', 'order_date', 'service_company')


class ComplaintInline(admin.TabularInline):
    model = Complaint
    extra = 0
    readonly_fields = ('machine', 'failure_date', 'operating_time', 'failure_node', 'description', 
                      'recovery_method', 'spare_parts', 'recovery_date', 'service_company', 'downtime_display')
    
    def downtime_display(self, obj):
        return f'{obj.downtime} дн.'
    downtime_display.short_description = 'Время простоя'


@admin.register(Machine)
class MachineAdmin(admin.ModelAdmin):
    list_display = (
        'factory_number', 'machine_model', 'engine_model',
        'transmission_model', 'drive_axle_model', 'steering_axle_model',
        'client', 'service_company'
    )
    list_filter = (
        'machine_model', 'engine_model', 'transmission_model',
        'drive_axle_model', 'steering_axle_model'
    )
    search_fields = ('factory_number', 'engine_factory_number')
    inlines = [MaintenanceInline, ComplaintInline]


@admin.register(Maintenance)
class MaintenanceAdmin(admin.ModelAdmin):
    list_display = (
        'machine', 'type', 'date', 'operating_time',
        'order_number', 'order_date', 'service_company'
    )
    list_filter = ('type', 'service_company')
    search_fields = ('machine__factory_number', 'order_number')
    date_hierarchy = 'date'


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = (
        'machine', 'failure_date', 'operating_time',
        'failure_node', 'recovery_method', 'recovery_date', 'downtime_display'
    )
    list_filter = ('failure_node', 'recovery_method')
    search_fields = ('machine__factory_number', 'description')
    date_hierarchy = 'failure_date'
    
    def downtime_display(self, obj):
        return f'{obj.downtime} дн.'
    downtime_display.short_description = 'Время простоя'