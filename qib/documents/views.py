from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Company, EmployeeProfile, Invoice, Receipt, PaymentVoucher, DeliveryNote
from django import forms
from django.utils import timezone


def is_admin(user: User) -> bool:
    return user.is_superuser or user.is_staff


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ["name", "name_en", "logo", "address", "address_en", "phone", "email"]


class EmployeeForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
    full_name = forms.CharField(max_length=150, required=False, label="اسم الموظف")
    code = forms.RegexField(regex=r"^[A-Za-z]+$", max_length=20, label="رمز الموظف (حروف فقط)")
    phone = forms.CharField(max_length=30, required=False, label="رقم هاتف الموظف")
    email = forms.EmailField(required=False)
    can_create_invoices = forms.BooleanField(required=False, initial=True, label="السماح بإنشاء الفواتير")
    can_create_receipts = forms.BooleanField(required=False, initial=True, label="السماح بإنشاء سندات القبض")
    can_create_payment_vouchers = forms.BooleanField(required=False, initial=True, label="السماح بإنشاء سندات الدفع")
    can_create_delivery_notes = forms.BooleanField(required=False, initial=True, label="السماح بإنشاء سندات الاستلام")


class DocumentFormBase(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        # Set initial company to first or existing one
        if not self.instance.pk and Company.objects.exists():
            self.fields["company"].initial = Company.objects.first()
        # Prefill date with today's local date
        if "date" in self.fields and not self.fields["date"].initial:
            self.fields["date"].initial = timezone.localdate()
        # Set created_by automatically on save using the view
    class Meta:
        fields = ["company", "number", "date", "customer_name", "notes", "total_amount"]


class InvoiceForm(DocumentFormBase):
    class Meta(DocumentFormBase.Meta):
        model = Invoice
        labels = {
            "company": "الشركة",
            "number": "رقم الفاتورة",
            "date": "التاريخ",
            "customer_name": "اسم العميل",
            "notes": "ملاحظات",
            "total_amount": "الإجمالي",
        }


class ReceiptForm(DocumentFormBase):
    class Meta(DocumentFormBase.Meta):
        model = Receipt


class PaymentVoucherForm(DocumentFormBase):
    class Meta(DocumentFormBase.Meta):
        model = PaymentVoucher


class DeliveryNoteForm(DocumentFormBase):
    class Meta(DocumentFormBase.Meta):
        model = DeliveryNote
        fields = DocumentFormBase.Meta.fields + ["receiver_name"]


def render_page(request, title, body_html):
    return render(request, "documents/base_inline.html", {"title": title, "body_html": body_html})


@login_required
def dashboard(request):
    stats = {
        "invoices": Invoice.objects.count(),
        "receipts": Receipt.objects.count(),
        "payments": PaymentVoucher.objects.count(),
        "deliveries": DeliveryNote.objects.count(),
        "employees": User.objects.filter(is_staff=True).count(),
        "company": Company.objects.first(),
    }
    return render(request, "documents/dashboard.html", {"stats": stats})


@login_required
@user_passes_test(is_admin)
def company_settings(request):
    company = Company.objects.first()
    return render(request, "documents/company_settings.html", {"company": company})


@login_required
@user_passes_test(is_admin)
def company_create(request):
    if request.method == "POST":
        form = CompanyForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "تم إضافة الشركة")
            return redirect("documents:company_settings")
    else:
        form = CompanyForm()
    return render(request, "documents/company_form.html", {"form": form, "title": "إضافة شركة"})


@login_required
@user_passes_test(is_admin)
def company_edit(request):
    company = Company.objects.first()
    if not company:
        messages.error(request, "لا توجد شركة لتعديلها، يرجى إضافة شركة أولاً")
        return redirect("documents:company_create")
    if request.method == "POST":
        form = CompanyForm(request.POST, request.FILES, instance=company)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تعديل بيانات الشركة")
            return redirect("documents:company_settings")
    else:
        form = CompanyForm(instance=company)
    return render(request, "documents/company_form.html", {"form": form, "title": "تعديل الشركة"})


@login_required
@user_passes_test(is_admin)
def employee_list(request):
    employees = EmployeeProfile.objects.select_related("user").all()
    return render(request, "documents/employee_list.html", {"employees": employees})


@login_required
@user_passes_test(is_admin)
def employee_create(request):
    if request.method == "POST":
        form = EmployeeForm(request.POST)
        if form.is_valid():
            full_name = form.cleaned_data.get("full_name", "").strip()
            first_name = last_name = ""
            if full_name:
                parts = full_name.split(" ", 1)
                first_name = parts[0]
                last_name = parts[1] if len(parts) > 1 else ""
            user = User.objects.create_user(username=form.cleaned_data["username"], password=form.cleaned_data["password"], first_name=first_name, last_name=last_name, email=form.cleaned_data.get("email", ""))
            user.is_staff = True
            user.save()
            EmployeeProfile.objects.create(user=user, code=form.cleaned_data["code"], phone=form.cleaned_data.get("phone", ""), can_create_invoices=form.cleaned_data.get("can_create_invoices", False), can_create_receipts=form.cleaned_data.get("can_create_receipts", False), can_create_payment_vouchers=form.cleaned_data.get("can_create_payment_vouchers", False), can_create_delivery_notes=form.cleaned_data.get("can_create_delivery_notes", False))
            messages.success(request, "تم إضافة الموظف")
            return redirect("documents:employee_list")
    else:
        form = EmployeeForm()
    return render(request, "documents/employee_create.html", {"form": form})


def _save_document_form(request, form_class, template_name, permission_attr):
    profile = None
    if request.user.is_authenticated:
        profile = getattr(request.user, "employee_profile", None)
    if request.method == "POST":
        form = form_class(request.POST, user=request.user)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.created_by = request.user if request.user.is_authenticated else None
            doc.save()
            messages.success(request, "تم الحفظ")
            return redirect(template_name.replace("_create", "_list").replace("documents/", "documents:"))
    else:
        form = form_class(user=request.user)
    return render(request, template_name, {"form": form, "profile": profile})


def invoice_list(request):
    items = Invoice.objects.all()
    return render(request, "documents/invoice_list.html", {"items": items})


def invoice_create(request):
    def generate_next_number(model_cls, user: User) -> str:
        profile = getattr(user, "employee_profile", None)
        code = (getattr(profile, "code", None) or "EMP").upper()
        prefix = f"{code}-"
        latest_numbers = model_cls.objects.filter(number__startswith=prefix).values_list("number", flat=True)
        max_suffix = 0
        for num in latest_numbers:
            try:
                suffix = num.replace(prefix, "")
                val = int(suffix)
                if val > max_suffix:
                    max_suffix = val
            except Exception:
                continue
        next_val = max_suffix + 1
        return f"{prefix}{str(next_val).zfill(4)}"

    if request.method == "POST":
        form = InvoiceForm(request.POST, user=request.user)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.number = generate_next_number(Invoice, request.user)
            # Parse items JSON payload and compute totals server-side for safety
            import json
            items_payload = request.POST.get("items_payload", "[]")
            try:
                items = json.loads(items_payload)
                # sanitize and compute
                clean_items = []
                total = 0
                for it in items:
                    name = str(it.get("name", "")).strip()
                    qty = float(it.get("qty", 0) or 0)
                    price = float(it.get("price", 0) or 0)
                    line = round(qty * price, 2)
                    total += line
                    clean_items.append({"name": name, "qty": qty, "price": price, "total": line})
                doc.items = clean_items
                doc.total_amount = total
            except Exception:
                doc.items = []
            doc.created_by = request.user if request.user.is_authenticated else None
            doc.save()
            messages.success(request, "تم حفظ الفاتورة")
            return redirect("documents:invoice_print", pk=doc.pk)
    else:
        initial = {
            "number": generate_next_number(Invoice, request.user),
            "date": timezone.localdate(),
        }
        form = InvoiceForm(initial=initial, user=request.user)
        # Make number read-only in the UI
        if "number" in form.fields:
            form.fields["number"].widget.attrs["readonly"] = "readonly"
    # companies for logo preview
    company_map = {c.id: (c.logo.url if c.logo else "") for c in Company.objects.all()}
    return render(request, "documents/invoice_create.html", {"form": form, "company_map": company_map})


def invoice_print(request, pk: int):
    item = get_object_or_404(Invoice, pk=pk)
    employee_name = request.user.get_full_name() or request.user.username if request.user.is_authenticated else "-"
    return render(request, "documents/invoice_print.html", {"item": item, "employee_name": employee_name})


def invoice_detail(request, pk: int):
    item = get_object_or_404(Invoice, pk=pk)
    return render(request, "documents/invoice_detail.html", {"item": item})


def receipt_list(request):
    items = Receipt.objects.all()
    return render(request, "documents/receipt_list.html", {"items": items})


def receipt_create(request):
    return _save_document_form(request, ReceiptForm, "documents/receipt_create.html", "can_create_receipts")


def receipt_detail(request, pk: int):
    item = get_object_or_404(Receipt, pk=pk)
    return render(request, "documents/receipt_detail.html", {"item": item})


def payment_list(request):
    items = PaymentVoucher.objects.all()
    return render(request, "documents/payment_list.html", {"items": items})


def payment_create(request):
    return _save_document_form(request, PaymentVoucherForm, "documents/payment_create.html", "can_create_payment_vouchers")


def payment_detail(request, pk: int):
    item = get_object_or_404(PaymentVoucher, pk=pk)
    return render(request, "documents/payment_detail.html", {"item": item})


def delivery_list(request):
    items = DeliveryNote.objects.all()
    return render(request, "documents/delivery_list.html", {"items": items})


def delivery_create(request):
    return _save_document_form(request, DeliveryNoteForm, "documents/delivery_create.html", "can_create_delivery_notes")


def delivery_detail(request, pk: int):
    item = get_object_or_404(DeliveryNote, pk=pk)
    return render(request, "documents/delivery_detail.html", {"item": item})


@login_required
def profile_view(request):
    profile = getattr(request.user, "employee_profile", None)
    return render(request, "documents/profile.html", {"profile": profile})


# Create your views here.
