from django.contrib import admin
from .models import Company, EmployeeProfile, Invoice, Receipt, PaymentVoucher, DeliveryNote


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name",)


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "code", "phone", "can_create_invoices", "can_create_receipts", "can_create_payment_vouchers", "can_create_delivery_notes")
    search_fields = ("user__username", "code")
    list_filter = ("can_create_invoices", "can_create_receipts", "can_create_payment_vouchers", "can_create_delivery_notes")


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("number", "date", "customer_name", "total_amount", "company")
    search_fields = ("number", "customer_name")
    list_filter = ("company", "date")


@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):
    list_display = ("number", "date", "customer_name", "total_amount", "company")
    search_fields = ("number", "customer_name")
    list_filter = ("company", "date")


@admin.register(PaymentVoucher)
class PaymentVoucherAdmin(admin.ModelAdmin):
    list_display = ("number", "date", "customer_name", "total_amount", "company")
    search_fields = ("number", "customer_name")
    list_filter = ("company", "date")


@admin.register(DeliveryNote)
class DeliveryNoteAdmin(admin.ModelAdmin):
    list_display = ("number", "date", "customer_name", "receiver_name", "company")
    search_fields = ("number", "customer_name", "receiver_name")
    list_filter = ("company", "date")

# Register your models here.
