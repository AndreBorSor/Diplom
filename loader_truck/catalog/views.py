# catalog/views.py

from django.shortcuts import render, get_object_or_404
from django.views.generic import DetailView, CreateView, UpdateView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.contrib import messages

from .models import Machine, Maintenance, Complaint
from .forms import PublicSearchForm, MachineForm, MaintenanceForm, ComplaintForm
from .mixins import (
    MachineAccessMixin,
    MaintenanceAccessMixin,
    ComplaintAccessMixin,
    CanEditMixin,
    ManagerRequiredMixin,
)


def public_search(request):
    context = {}
    if request.method == "POST":
        form = PublicSearchForm(request.POST)
        if form.is_valid():
            factory_number = form.cleaned_data["factory_number"]
            try:
                machine = Machine.objects.get(factory_number=factory_number)
                context["machine"] = machine
                context["show_details"] = True
            except Machine.DoesNotExist:
                messages.error(
                    request,
                    "Машины с таким заводским номером не найдено",
                )
    else:
        form = PublicSearchForm()
    context["form"] = form
    return render(request, "public_search.html", context)


class CabinetView(LoginRequiredMixin, TemplateView):
    template_name = "cabinet.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        is_manager = (
            getattr(user, "is_manager", lambda: False)()
            or user.is_superuser
            or user.is_staff
        )
        is_service = getattr(user, "is_service", lambda: False)()
        is_client = getattr(user, "is_client", lambda: False)()

        active_tab = self.request.GET.get("tab", "machines")
        context["active_tab"] = active_tab

        if active_tab == "machines":
            if is_manager:
                machines = (
                    Machine.objects.select_related(
                        "machine_model",
                        "engine_model",
                        "transmission_model",
                        "drive_axle_model",
                        "steering_axle_model",
                        "service_company",
                        "client",
                    )
                    .all()
                    .order_by("-shipping_date")
                )
            elif is_client:
                machines = (
                    Machine.objects.select_related(
                        "machine_model",
                        "engine_model",
                        "transmission_model",
                        "drive_axle_model",
                        "steering_axle_model",
                        "service_company",
                        "client",
                    )
                    .filter(client=user)
                    .order_by("-shipping_date")
                )
            elif is_service:
                machines = (
                    Machine.objects.select_related(
                        "machine_model",
                        "engine_model",
                        "transmission_model",
                        "drive_axle_model",
                        "steering_axle_model",
                        "service_company",
                        "client",
                    )
                    .filter(service_company=user)
                    .order_by("-shipping_date")
                )
            else:
                machines = Machine.objects.none()

            machine_model = self.request.GET.get("machine_model")
            engine_model = self.request.GET.get("engine_model")
            transmission_model = self.request.GET.get("transmission_model")
            drive_axle_model = self.request.GET.get("drive_axle_model")
            steering_axle_model = self.request.GET.get("steering_axle_model")

            if machine_model:
                machines = machines.filter(machine_model__name__icontains=machine_model)
            if engine_model:
                machines = machines.filter(engine_model__name__icontains=engine_model)
            if transmission_model:
                machines = machines.filter(
                    transmission_model__name__icontains=transmission_model
                )
            if drive_axle_model:
                machines = machines.filter(
                    drive_axle_model__name__icontains=drive_axle_model
                )
            if steering_axle_model:
                machines = machines.filter(
                    steering_axle_model__name__icontains=steering_axle_model
                )

            context["machines"] = machines

        elif active_tab == "maintenances":
            if is_manager:
                maintenances = (
                    Maintenance.objects.select_related(
                        "machine",
                        "service_company",
                        "type",
                    )
                    .all()
                    .order_by("-date")
                )
            elif is_client:
                maintenances = (
                    Maintenance.objects.select_related(
                        "machine",
                        "service_company",
                        "type",
                    )
                    .filter(machine__client=user)
                    .order_by("-date")
                )
            elif is_service:
                maintenances = (
                    Maintenance.objects.select_related(
                        "machine",
                        "service_company",
                        "type",
                    )
                    .filter(service_company=user)
                    .order_by("-date")
                )
            else:
                maintenances = Maintenance.objects.none()

            maintenance_type = self.request.GET.get("maintenance_type")
            factory_number = self.request.GET.get("factory_number")
            service_company_name = self.request.GET.get("service_company")

            if maintenance_type:
                maintenances = maintenances.filter(type__name__icontains=maintenance_type)
            if factory_number:
                maintenances = maintenances.filter(
                    machine__factory_number__icontains=factory_number
                )
            if service_company_name:
                maintenances = maintenances.filter(
                    service_company__username__icontains=service_company_name
                )

            context["maintenances"] = maintenances
            context["can_edit"] = is_manager or is_client or is_service

        elif active_tab == "complaints":
            if is_manager:
                complaints = (
                    Complaint.objects.select_related(
                        "machine",
                        "service_company",
                        "failure_node",
                        "recovery_method",
                    )
                    .all()
                    .order_by("-failure_date")
                )
            elif is_client:
                complaints = (
                    Complaint.objects.select_related(
                        "machine",
                        "service_company",
                        "failure_node",
                        "recovery_method",
                    )
                    .filter(machine__client=user)
                    .order_by("-failure_date")
                )
            elif is_service:
                complaints = (
                    Complaint.objects.select_related(
                        "machine",
                        "service_company",
                        "failure_node",
                        "recovery_method",
                    )
                    .filter(service_company=user)
                    .order_by("-failure_date")
                )
            else:
                complaints = Complaint.objects.none()

            failure_node = self.request.GET.get("failure_node")
            recovery_method = self.request.GET.get("recovery_method")
            service_company_name = self.request.GET.get("service_company")

            if failure_node:
                complaints = complaints.filter(failure_node__name__icontains=failure_node)
            if recovery_method:
                complaints = complaints.filter(
                    recovery_method__name__icontains=recovery_method
                )
            if service_company_name:
                complaints = complaints.filter(
                    service_company__username__icontains=service_company_name
                )

            context["complaints"] = complaints
            context["can_edit"] = is_manager or is_service

        return context


class MachineDetailView(MachineAccessMixin, DetailView):
    model = Machine
    template_name = "machine_detail.html"
    context_object_name = "machine"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        machine = self.object
        active_tab = self.request.GET.get("tab", "info")
        context["active_tab"] = active_tab
        context["maintenances"] = machine.maintenances.all().order_by("-date")
        context["complaints"] = machine.complaints.all().order_by("-failure_date")
        context["is_manager"] = (
            getattr(self.request.user, "is_manager", lambda: False)()
            or self.request.user.is_superuser
            or self.request.user.is_staff
        )
        context["hide_footer"] = True
        return context


class MaintenanceDetailView(MaintenanceAccessMixin, DetailView):
    model = Maintenance
    template_name = "maintenance_detail.html"
    context_object_name = "maintenance"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        maintenance = self.object
        context["machine"] = maintenance.machine
        context["hide_footer"] = True
        return context


class PropertyDetailView(LoginRequiredMixin, TemplateView):
    template_name = "property_detail.html"

    LABELS = {
        "machine_model": "Модель техники",
        "engine_model": "Модель двигателя",
        "transmission_model": "Модель трансмиссии",
        "drive_axle_model": "Модель ведущего моста",
        "steering_axle_model": "Модель управляемого моста",
    }

    ALLOWED = set(LABELS.keys())

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        prop_type = self.kwargs["prop_type"]
        pk = self.kwargs["pk"]

        if prop_type not in self.ALLOWED:
            obj = None
            context["property_name"] = "Свойство"
            context["property_value"] = ""
        else:
            field = Machine._meta.get_field(prop_type)
            model_class = field.remote_field.model
            obj = get_object_or_404(model_class, pk=pk)
            context["property_name"] = self.LABELS[prop_type]
            context["property_value"] = getattr(obj, "name", str(obj))

        next_url = self.request.GET.get("next")
        if next_url:
            context["back_url"] = next_url
        else:
            context["back_url"] = reverse("catalog:cabinet") + "?tab=machines"

        context["object"] = obj
        context["hide_footer"] = True
        return context


class MachineCreateView(ManagerRequiredMixin, CreateView):
    model = Machine
    form_class = MachineForm
    template_name = "forms/machine_form.html"
    success_url = reverse_lazy("catalog:cabinet")

    def form_valid(self, form):
        messages.success(self.request, "Машина успешно добавлена")
        return super().form_valid(form)


class MachineUpdateView(ManagerRequiredMixin, UpdateView):
    model = Machine
    form_class = MachineForm
    template_name = "forms/machine_form.html"
    success_url = reverse_lazy("catalog:cabinet")

    def form_valid(self, form):
        messages.success(self.request, "Данные машины успешно обновлены")
        return super().form_valid(form)


class MaintenanceCreateView(CanEditMixin, CreateView):
    model = Maintenance
    form_class = MaintenanceForm
    template_name = "forms/maintenance_form.html"
    success_url = reverse_lazy("catalog:cabinet")

    def get_initial(self):
        initial = super().get_initial()
        machine_id = self.request.GET.get("machine")
        if machine_id:
            try:
                machine = Machine.objects.get(pk=machine_id)
                initial["machine"] = machine
            except Machine.DoesNotExist:
                pass
        return initial

    def form_valid(self, form):
        messages.success(self.request, "ТО успешно добавлено")
        return super().form_valid(form)


class MaintenanceUpdateView(MaintenanceAccessMixin, CanEditMixin, UpdateView):
    model = Maintenance
    form_class = MaintenanceForm
    template_name = "forms/maintenance_form.html"
    success_url = reverse_lazy("catalog:cabinet")

    def form_valid(self, form):
        messages.success(self.request, "Данные ТО успешно обновлены")
        return super().form_valid(form)


class ComplaintCreateView(CanEditMixin, CreateView):
    model = Complaint
    form_class = ComplaintForm
    template_name = "forms/complaint_form.html"
    success_url = reverse_lazy("catalog:cabinet")

    def get_initial(self):
        initial = super().get_initial()
        machine_id = self.request.GET.get("machine")
        if machine_id:
            try:
                machine = Machine.objects.get(pk=machine_id)
                initial["machine"] = machine
            except Machine.DoesNotExist:
                pass
        return initial

    def form_valid(self, form):
        messages.success(self.request, "Рекламация успешно добавлена")
        return super().form_valid(form)


class ComplaintUpdateView(ComplaintAccessMixin, CanEditMixin, UpdateView):
    model = Complaint
    form_class = ComplaintForm
    template_name = "forms/complaint_form.html"
    success_url = reverse_lazy("catalog:cabinet")

    def form_valid(self, form):
        messages.success(self.request, "Данные рекламации успешно обновлены")
        return super().form_valid(form)
