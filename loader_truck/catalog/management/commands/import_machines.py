import pandas as pd
from django.core.management.base import BaseCommand
from django.conf import settings
from accounts.models import User
from catalog.models import (
    MachineModel, EngineModel, TransmissionModel, DriveAxleModel, SteeringAxleModel,
    MaintenanceType, FailureNode, RecoveryMethod, ServiceCompany,
    Machine, Maintenance, Complaint
)
from datetime import datetime
import os


class Command(BaseCommand):
    help = 'Импорт данных из Excel файла'

    def handle(self, *args, **options):
        file_path = 'data_machine.xlsx'
        
        try:
            # Чтение листов Excel
            machines_df = pd.read_excel(file_path, sheet_name='машины', header=2)
            maintenance_df = pd.read_excel(file_path, sheet_name='ТО output')
            complaints_df = pd.read_excel(file_path, sheet_name='рекламация output', header=1)
            
            self.stdout.write(self.style.SUCCESS(f'Файл успешно прочитан'))
            
            # Очистка данных
            machines_df = machines_df.dropna(subset=['Зав. № \nмашины'])
            maintenance_df = maintenance_df.dropna(subset=['Зав. № машины'])
            complaints_df = complaints_df.dropna(subset=['Зав. № машины'])
            
            # Создаем или получаем пользователей
            self.create_users(machines_df)
            
            # Создаем справочники
            self.create_references(machines_df, maintenance_df, complaints_df)
            
            # Импорт машин
            self.import_machines(machines_df)
            
            # Импорт ТО
            self.import_maintenance(maintenance_df)
            
            # Импорт рекламаций
            self.import_complaints(complaints_df)
            
            self.stdout.write(self.style.SUCCESS('Импорт завершен успешно'))
            
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f'Файл {file_path} не найден'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Ошибка при импорте: {str(e)}'))
            import traceback
            traceback.print_exc()

    def create_users(self, df):
        """Создание пользователей на основе данных из Excel"""
        # Уникальные клиенты
        clients = df['Покупатель'].dropna().unique()
        for client_name in clients:
            username = f'client_{str(client_name)[:20].replace(" ", "_").replace(".", "_").lower()}'
            username = ''.join(c for c in username if c.isalnum() or c in '_-')
            
            User.objects.get_or_create(
                username=username,
                defaults={
                    'role': settings.CLIENT,
                    'company': str(client_name),
                    'is_active': True
                }
            )
        
        # Уникальные сервисные компании
        service_companies = df['Сервисная компания'].dropna().unique()
        for company_name in service_companies:
            username = f'service_{str(company_name)[:20].replace(" ", "_").replace(".", "_").lower()}'
            username = ''.join(c for c in username if c.isalnum() or c in '_-')
            
            User.objects.get_or_create(
                username=username,
                defaults={
                    'role': settings.SERVICE,
                    'company': str(company_name),
                    'is_active': True
                }
            )
        
        # Менеджер
        User.objects.get_or_create(
            username='manager',
            defaults={
                'role': settings.MANAGER,
                'company': 'ЧЗСА',
                'is_active': True,
                'is_staff': True,
                'is_superuser': True
            }
        )
        
        self.stdout.write(self.style.SUCCESS('Пользователи созданы'))

    def create_references(self, machines_df, maintenance_df, complaints_df):
        """Создание записей в справочниках"""
        
        # Модели техники
        machine_models = machines_df['Модель \nтехники'].dropna().unique()
        for name in machine_models:
            MachineModel.objects.get_or_create(name=str(name).strip())
        
        # Модели двигателей
        engine_models = machines_df['Модель\nдвигателя'].dropna().unique()
        for name in engine_models:
            EngineModel.objects.get_or_create(name=str(name).strip())
        
        # Модели трансмиссий
        transmission_models = machines_df['Модель трансмиссии\n(производитель, артикул)'].dropna().unique()
        for name in transmission_models:
            TransmissionModel.objects.get_or_create(name=str(name).strip())
        
        # Модели ведущих мостов
        drive_axle_models = machines_df['Модель\nведущего моста'].dropna().unique()
        for name in drive_axle_models:
            DriveAxleModel.objects.get_or_create(name=str(name).strip())
        
        # Модели управляемых мостов
        steering_axle_models = machines_df['Модель управляемого моста'].dropna().unique()
        for name in steering_axle_models:
            SteeringAxleModel.objects.get_or_create(name=str(name).strip())
        
        # Виды ТО
        maintenance_types = maintenance_df['Вид ТО'].dropna().unique()
        for name in maintenance_types:
            MaintenanceType.objects.get_or_create(name=str(name).strip())
        
        # Узлы отказа
        failure_nodes = complaints_df['Узел отказа'].dropna().unique()
        for name in failure_nodes:
            FailureNode.objects.get_or_create(name=str(name).strip())
        
        # Способы восстановления
        recovery_methods = complaints_df['Способ восстановления'].dropna().unique()
        for name in recovery_methods:
            RecoveryMethod.objects.get_or_create(name=str(name).strip())
        
        # Сервисные компании (как справочник)
        service_companies = maintenance_df['Организация, проводившая ТО'].dropna().unique()
        for name in service_companies:
            ServiceCompany.objects.get_or_create(name=str(name).strip())
        
        self.stdout.write(self.style.SUCCESS('Справочники созданы'))

    def import_machines(self, df):
        """Импорт машин"""
        count = 0
        for _, row in df.iterrows():
            try:
                factory_number = str(row['Зав. № \nмашины']).split('.')[0].strip()
                if not factory_number or factory_number == 'nan':
                    continue
                
                # Получаем или создаем связанные объекты
                machine_model_name = str(row['Модель \nтехники']).strip()
                engine_model_name = str(row['Модель\nдвигателя']).strip()
                transmission_model_name = str(row['Модель трансмиссии\n(производитель, артикул)']).strip()
                drive_axle_model_name = str(row['Модель\nведущего моста']).strip()
                steering_axle_model_name = str(row['Модель управляемого моста']).strip()
                
                machine_model = MachineModel.objects.get(name=machine_model_name)
                engine_model = EngineModel.objects.get(name=engine_model_name)
                transmission_model = TransmissionModel.objects.get(name=transmission_model_name)
                drive_axle_model = DriveAxleModel.objects.get(name=drive_axle_model_name)
                steering_axle_model = SteeringAxleModel.objects.get(name=steering_axle_model_name)
                
                # Получаем пользователей
                client_name = str(row['Покупатель']).strip()
                client_username = f"client_{client_name.replace(' ', '_').replace('.', '_').lower()[:20]}"
                client_username = ''.join(c for c in client_username if c.isalnum() or c in '_-')
                
                service_name = str(row['Сервисная компания']).strip()
                service_username = f"service_{service_name.replace(' ', '_').replace('.', '_').lower()[:20]}"
                service_username = ''.join(c for c in service_username if c.isalnum() or c in '_-')
                
                client = User.objects.get(username=client_username)
                service_company = User.objects.get(username=service_username)
                
                # Создаем машину
                machine, created = Machine.objects.update_or_create(
                    factory_number=factory_number,
                    defaults={
                        'machine_model': machine_model,
                        'engine_model': engine_model,
                        'engine_factory_number': str(row['Зав. № двигателя']).strip(),
                        'transmission_model': transmission_model,
                        'transmission_factory_number': str(row['Зав. № трансмиссии']).strip(),
                        'drive_axle_model': drive_axle_model,
                        'drive_axle_factory_number': str(row['Зав. № ведущего моста']).strip(),
                        'steering_axle_model': steering_axle_model,
                        'steering_axle_factory_number': str(row['Зав. № управляемого моста']).strip(),
                        'supply_contract': '',
                        'shipping_date': row['Дата \nотгрузки\nс завода'].date(),
                        'consignee': str(row['Грузополучатель\n(конечный потребитель)']).strip(),
                        'delivery_address': str(row['Адрес поставки\n(эксплуатации)']).strip(),
                        'equipment': str(row['Комплектация \n(доп. опции)']).strip(),
                        'client': client,
                        'service_company': service_company,
                    }
                )
                
                if created:
                    count += 1
                    self.stdout.write(f'Создана машина: {factory_number}')
                    
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Ошибка при импорте машины {row.get("Зав. № \nмашины", "N/A")}: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS(f'Импортировано машин: {count}'))

    def import_maintenance(self, df):
        """Импорт ТО"""
        count = 0
        for _, row in df.iterrows():
            try:
                factory_number = str(row['Зав. № машины']).strip()
                if not factory_number or factory_number == 'nan':
                    continue
                
                # Находим машину
                machine = Machine.objects.get(factory_number=factory_number)
                
                # Получаем вид ТО
                maintenance_type_name = str(row['Вид ТО']).strip()
                maintenance_type = MaintenanceType.objects.get(name=maintenance_type_name)
                
                # Получаем сервисную компанию
                service_name = str(row['Организация, проводившая ТО']).strip()
                
                # Для "самостоятельно" создаем специального пользователя
                if service_name == 'самостоятельно':
                    service_user, _ = User.objects.get_or_create(
                        username='service_samostoyatelno',
                        defaults={
                            'role': settings.SERVICE,
                            'company': 'Самостоятельно',
                            'is_active': True
                        }
                    )
                else:
                    service_username = f"service_{service_name.replace(' ', '_').replace('.', '_').lower()[:20]}"
                    service_username = ''.join(c for c in service_username if c.isalnum() or c in '_-')
                    service_user = User.objects.get(username=service_username)
                
                # Создаем ТО
                maintenance, created = Maintenance.objects.update_or_create(
                    machine=machine,
                    type=maintenance_type,
                    date=row['Дата проведения ТО'].date(),
                    defaults={
                        'operating_time': int(float(row['Наработка, м/час'])),
                        'order_number': str(row['№ заказ-наряда']).strip(),
                        'order_date': row['дата заказ-наряда'].date(),
                        'service_company': service_user,
                    }
                )
                
                if created:
                    count += 1
                    self.stdout.write(f'Создано ТО для машины: {factory_number}')
                    
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Ошибка при импорте ТО для {row.get("Зав. № машины", "N/A")}: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS(f'Импортировано ТО: {count}'))

    def import_complaints(self, df):
        """Импорт рекламаций"""
        count = 0
        for _, row in df.iterrows():
            try:
                factory_number = str(row['Зав. № машины']).strip()
                if not factory_number or factory_number == 'nan':
                    continue
                
                # Находим машину
                machine = Machine.objects.get(factory_number=factory_number)
                
                # Получаем узел отказа и способ восстановления
                failure_node_name = str(row['Узел отказа']).strip()
                recovery_method_name = str(row['Способ восстановления']).strip()
                
                failure_node = FailureNode.objects.get(name=failure_node_name)
                recovery_method = RecoveryMethod.objects.get(name=recovery_method_name)
                
                # Получаем сервисную компанию (берем из машины)
                service_company = machine.service_company
                
                # Создаем рекламацию
                complaint, created = Complaint.objects.update_or_create(
                    machine=machine,
                    failure_date=row['Дата отказа'],
                    defaults={
                        'operating_time': int(float(row['Наработка, м/час'])),
                        'failure_node': failure_node,
                        'description': str(row['Описание отказа']).strip(),
                        'recovery_method': recovery_method,
                        'spare_parts': str(row['Используемые запасные части']).strip(),
                        'recovery_date': row['Дата восстановления'],
                        'service_company': service_company,
                    }
                )
                
                if created:
                    count += 1
                    self.stdout.write(f'Создана рекламация для машины: {factory_number}')
                    
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Ошибка при импорте рекламации для {row.get("Зав. № машины", "N/A")}: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS(f'Импортировано рекламаций: {count}'))