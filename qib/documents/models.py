from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator


class Company(models.Model):
    name = models.CharField(max_length=255)
    name_en = models.CharField(max_length=255, blank=True)
    logo = models.ImageField(upload_to="company_logos/", blank=True, null=True)
    address = models.CharField(max_length=255, blank=True)
    address_en = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)

    def __str__(self) -> str:
        return self.name


class EmployeeProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="employee_profile")
    code = models.CharField(max_length=20, blank=True, null=True, validators=[RegexValidator(regex=r"^[A-Za-z]+$", message="Letters only")])
    phone = models.CharField(max_length=30, blank=True)
    can_create_invoices = models.BooleanField(default=True)
    can_create_receipts = models.BooleanField(default=True)
    can_create_payment_vouchers = models.BooleanField(default=True)
    can_create_delivery_notes = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.user.get_full_name() or self.user.username


class BaseDocument(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="%(class)ss")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_%(class)ss")
    number = models.CharField(max_length=50, unique=True)
    date = models.DateField()
    customer_name = models.CharField(max_length=255)
    notes = models.TextField(blank=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True
        ordering = ["-date", "-id"]


class Invoice(BaseDocument):
    items = models.JSONField(default=list, blank=True)


class Receipt(BaseDocument):
    pass


class PaymentVoucher(BaseDocument):
    pass


class DeliveryNote(BaseDocument):
    receiver_name = models.CharField(max_length=255, blank=True)

# Create your models here.
