from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Sum
from django.http import HttpResponse
import csv
from .models import CustomUser, Guest, ExpenseType, Expense, Income, Note, FinancialTarget
from .forms import GuestForm, ExpenseTypeForm, ExpenseForm, CustomUserCreationForm, CustomUserChangeForm, IncomeForm, NoteForm, FinancialTargetForm, ProfileEditForm
from django.utils.dateparse import parse_date
# Helper
def is_admin(user):
    return user.is_superuser or user.usertype == 'admin'

@login_required
def dashboard(request):
    # Quick dashboard context
    guests = Guest.objects.all().order_by('-check_in')[:5]
    guest_revenue = sum(g.computed_income for g in Guest.objects.all())
    manual_income = Income.objects.aggregate(Sum('amount'))['amount__sum'] or 0
    total_revenue = float(guest_revenue) + float(manual_income)
    total_expenses = Expense.objects.aggregate(Sum('amount'))['amount__sum'] or 0
    net_profit = total_revenue - float(total_expenses)
    notes = Note.objects.all().order_by('-date')[:5]
    user_targets = FinancialTarget.objects.filter(users=request.user)
    
    context = {
        'guests': guests,
        'total_revenue': total_revenue,
        'total_expenses': total_expenses,
        'net_profit': net_profit,
        'recent_notes': notes,
        'user_targets': user_targets,
    }
    return render(request, 'core/dashboard.html', context)

@login_required
def export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="resort_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Type', 'Date/Check-In', 'Name', 'Amount'])

    guests = Guest.objects.all().order_by('-check_in')
    for guest in guests:
        writer.writerow(['Guest Revenue', guest.check_in.strftime('%Y-%m-%d %H:%M'), guest.name, guest.computed_income])
    
    incomes = Income.objects.all().order_by('-date')
    for inc in incomes:
        writer.writerow(['Manual Income', inc.date.strftime('%Y-%m-%d %H:%M'), inc.name, inc.amount])

    expenses = Expense.objects.all().order_by('-date')
    for expense in expenses:
        writer.writerow(['Expense', expense.date.strftime('%Y-%m-%d %H:%M'), expense.name, -expense.amount])

    return response

# --- Guest CRUD ---
@login_required
def guest_list(request):
    guests = Guest.objects.all().order_by('-check_in')
    return render(request, 'core/guest_list.html', {'guests': guests})

@login_required
def guest_create(request):
    if request.method == 'POST':
        form = GuestForm(request.POST)
        if form.is_valid():
            guest = form.save(commit=False)
            guest.created_by = request.user
            guest.save()
            messages.success(request, 'Guest added successfully.')
            return redirect('guest_list')
    else:
        form = GuestForm()
    return render(request, 'core/guest_form.html', {'form': form})

@login_required
def guest_update(request, pk):
    guest = get_object_or_404(Guest, pk=pk)
    if request.method == 'POST':
        form = GuestForm(request.POST, instance=guest)
        if form.is_valid():
            form.save()
            messages.success(request, 'Guest updated successfully.')
            return redirect('guest_list')
    else:
        form = GuestForm(instance=guest)
    return render(request, 'core/guest_form.html', {'form': form, 'is_update': True})

@login_required
def guest_delete(request, pk):
    guest = get_object_or_404(Guest, pk=pk)
    if request.method == 'POST':
        guest.delete()
        messages.success(request, 'Guest deleted successfully.')
        return redirect('guest_list')
    return render(request, 'core/guest_confirm_delete.html', {'guest': guest})

# --- ExpenseType CRUD ---
@login_required
def expense_type_list(request):
    types = ExpenseType.objects.all()
    return render(request, 'core/expense_type_list.html', {'types': types})

@login_required
def expense_type_create(request):
    if request.method == 'POST':
        form = ExpenseTypeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Expense type added successfully.')
            return redirect('expense_type_list')
    else:
        form = ExpenseTypeForm()
    return render(request, 'core/expense_type_form.html', {'form': form})

@login_required
def expense_type_update(request, pk):
    obj = get_object_or_404(ExpenseType, pk=pk)
    if request.method == 'POST':
        form = ExpenseTypeForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Expense type updated.')
            return redirect('expense_type_list')
    else:
        form = ExpenseTypeForm(instance=obj)
    return render(request, 'core/expense_type_form.html', {'form': form, 'is_update': True})

@login_required
def expense_type_delete(request, pk):
    obj = get_object_or_404(ExpenseType, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Expense type deleted.')
        return redirect('expense_type_list')
    return render(request, 'core/generic_confirm_delete.html', {'obj': obj, 'cancel_url': 'expense_type_list'})

# --- Expense CRUD ---
@login_required
def expense_list(request):
    expenses = Expense.objects.all().order_by('-date')
    return render(request, 'core/expense_list.html', {'expenses': expenses})

@login_required
def expense_create(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.created_by = request.user
            expense.save()
            messages.success(request, 'Expense added successfully.')
            return redirect('expense_list')
    else:
        form = ExpenseForm()
    return render(request, 'core/expense_form.html', {'form': form})

@login_required
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    if request.method == 'POST':
        expense.delete()
        messages.success(request, 'Expense deleted successfully.')
        return redirect('expense_list')
    return render(request, 'core/generic_confirm_delete.html', {'obj': expense, 'cancel_url': 'expense_list'})

@login_required
def expense_update(request, pk):
    obj = get_object_or_404(Expense, pk=pk)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Expense updated.')
            return redirect('expense_list')
    else:
        form = ExpenseForm(instance=obj)
    return render(request, 'core/expense_form.html', {'form': form, 'is_update': True})

# --- User CRUD (Admin Only) ---
@login_required
@user_passes_test(is_admin)
def user_list(request):
    users = CustomUser.objects.all()
    return render(request, 'core/user_list.html', {'users': users})

@login_required
@user_passes_test(is_admin)
def user_create(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'User created successfully.')
            return redirect('user_list')
    else:
        form = CustomUserCreationForm()
    return render(request, 'core/user_form.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def user_update(request, pk):
    obj = get_object_or_404(CustomUser, pk=pk)
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'User updated.')
            return redirect('user_list')
    else:
        form = CustomUserChangeForm(instance=obj)
    return render(request, 'core/user_form.html', {'form': form, 'is_update': True})

@login_required
@user_passes_test(is_admin)
def user_delete(request, pk):
    obj = get_object_or_404(CustomUser, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'User deleted.')
        return redirect('user_list')
    return render(request, 'core/generic_confirm_delete.html', {'obj': obj, 'cancel_url': 'user_list'})

# --- Income CRUD ---
@login_required
def income_list(request):
    incomes = Income.objects.all().order_by('-date')
    return render(request, 'core/income_list.html', {'incomes': incomes})

@login_required
def income_create(request):
    if request.method == 'POST':
        form = IncomeForm(request.POST)
        if form.is_valid():
            income = form.save(commit=False)
            income.created_by = request.user
            income.save()
            messages.success(request, 'Income added successfully.')
            return redirect('income_list')
    else:
        form = IncomeForm()
    return render(request, 'core/income_form.html', {'form': form})

@login_required
def income_update(request, pk):
    obj = get_object_or_404(Income, pk=pk)
    if request.method == 'POST':
        form = IncomeForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Income updated.')
            return redirect('income_list')
    else:
        form = IncomeForm(instance=obj)
    return render(request, 'core/income_form.html', {'form': form, 'is_update': True})

@login_required
def income_delete(request, pk):
    obj = get_object_or_404(Income, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Income deleted.')
        return redirect('income_list')
    return render(request, 'core/generic_confirm_delete.html', {'obj': obj, 'cancel_url': 'income_list'})

# --- Note CRUD ---
@login_required
def note_list(request):
    notes = Note.objects.all().order_by('-date')
    return render(request, 'core/note_list.html', {'notes': notes})

@login_required
def note_create(request):
    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.created_by = request.user
            note.save()
            messages.success(request, 'Note added successfully.')
            return redirect('note_list')
    else:
        form = NoteForm()
    return render(request, 'core/note_form.html', {'form': form})

@login_required
def note_update(request, pk):
    obj = get_object_or_404(Note, pk=pk)
    if request.method == 'POST':
        form = NoteForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Note updated.')
            return redirect('note_list')
    else:
        form = NoteForm(instance=obj)
    return render(request, 'core/note_form.html', {'form': form, 'is_update': True})

@login_required
def note_delete(request, pk):
    obj = get_object_or_404(Note, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Note deleted.')
        return redirect('note_list')
    return render(request, 'core/generic_confirm_delete.html', {'obj': obj, 'cancel_url': 'note_list'})

# --- FinancialTarget CRUD ---
@login_required
@user_passes_test(is_admin)
def target_list(request):
    targets = FinancialTarget.objects.all()
    return render(request, 'core/target_list.html', {'targets': targets})

@login_required
@user_passes_test(is_admin)
def target_create(request):
    if request.method == 'POST':
        form = FinancialTargetForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Target added successfully.')
            return redirect('target_list')
    else:
        form = FinancialTargetForm()
    return render(request, 'core/target_form.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def target_update(request, pk):
    obj = get_object_or_404(FinancialTarget, pk=pk)
    if request.method == 'POST':
        form = FinancialTargetForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Target updated.')
            return redirect('target_list')
    else:
        form = FinancialTargetForm(instance=obj)
    return render(request, 'core/target_form.html', {'form': form, 'is_update': True})

@login_required
@user_passes_test(is_admin)
def target_delete(request, pk):
    obj = get_object_or_404(FinancialTarget, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Target deleted.')
        return redirect('target_list')
    return render(request, 'core/generic_confirm_delete.html', {'obj': obj, 'cancel_url': 'target_list'})

# --- Profile Edit ---
@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('dashboard')
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, 'core/profile_edit.html', {'form': form})

# --- Advanced Tracker ---
@login_required
def tracker(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    period = request.GET.get('period', 'monthly') # daily, weekly, monthly, yearly
    
    guests_q = Guest.objects.all()
    incomes_q = Income.objects.all()
    expenses_q = Expense.objects.all()

    if start_date:
        guests_q = guests_q.filter(check_in__gte=start_date)
        incomes_q = incomes_q.filter(date__gte=start_date)
        expenses_q = expenses_q.filter(date__gte=start_date)
    if end_date:
        guests_q = guests_q.filter(check_in__lte=end_date)
        incomes_q = incomes_q.filter(date__lte=end_date)
        expenses_q = expenses_q.filter(date__lte=end_date)

    guest_revenue = sum(g.computed_income for g in guests_q)
    manual_income = incomes_q.aggregate(Sum('amount'))['amount__sum'] or 0
    total_income = float(guest_revenue) + float(manual_income)
    total_expense = expenses_q.aggregate(Sum('amount'))['amount__sum'] or 0
    
    user_targets = FinancialTarget.objects.filter(users=request.user, period=period)
    
    context = {
        'total_income': total_income,
        'total_expense': total_expense,
        'net_profit': total_income - float(total_expense),
        'guests': guests_q.order_by('-check_in'),
        'incomes': incomes_q.order_by('-date'),
        'expenses': expenses_q.order_by('-date'),
        'user_targets': user_targets,
        'period': period,
    }
    return render(request, 'core/tracker.html', context)
