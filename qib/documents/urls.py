from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = "documents"

urlpatterns = [
    path("", auth_views.LoginView.as_view(template_name="registration/login.html"), name="home_login"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("company/", views.company_settings, name="company_settings"),
    path("company/new/", views.company_create, name="company_create"),
    path("company/edit/", views.company_edit, name="company_edit"),
    path("employees/", views.employee_list, name="employee_list"),
    path("employees/new/", views.employee_create, name="employee_create"),

    path("invoices/", views.invoice_list, name="invoice_list"),
    path("invoices/new/", views.invoice_create, name="invoice_create"),
    path("invoices/<int:pk>/", views.invoice_detail, name="invoice_detail"),
    path("invoices/<int:pk>/print/", views.invoice_print, name="invoice_print"),

    path("receipts/", views.receipt_list, name="receipt_list"),
    path("receipts/new/", views.receipt_create, name="receipt_create"),
    path("receipts/<int:pk>/", views.receipt_detail, name="receipt_detail"),

    path("payments/", views.payment_list, name="payment_list"),
    path("payments/new/", views.payment_create, name="payment_create"),
    path("payments/<int:pk>/", views.payment_detail, name="payment_detail"),

    path("deliveries/", views.delivery_list, name="delivery_list"),
    path("deliveries/new/", views.delivery_create, name="delivery_create"),
    path("deliveries/<int:pk>/", views.delivery_detail, name="delivery_detail"),
    path("profile/", views.profile_view, name="profile"),
]


