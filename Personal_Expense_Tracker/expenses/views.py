from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum
from decimal import Decimal
from .models import Expense, Income, Budget
from .forms import ExpenseForm, IncomeForm, BudgetForm
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from datetime import date, datetime
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect
@login_required
def home(request):
    expenses = Expense.objects.all().order_by('-date')
    incomes = Income.objects.all().order_by('-date')

    search_query = request.GET.get('search', '')
    if search_query:
        expenses = expenses.filter(title__icontains=search_query)

    category_filter = request.GET.get('category', '')
    if category_filter:
        expenses = expenses.filter(category__iexact=category_filter)

    date_filter = request.GET.get('date', '')
    if date_filter:
        expenses = expenses.filter(date=date_filter)

    total_income = Income.objects.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    total_expenses = Expense.objects.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    balance = total_income - total_expenses

    monthly_expense_total = Expense.objects.filter(
        date__year=date.today().year,
        date__month=date.today().month
    ).aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')
    monthly_income_total = Income.objects.filter(
      date__year=date.today().year,
      date__month=date.today().month
    ).aggregate(
       total=Sum('amount')
)['total'] or Decimal('0.00')
    monthly_balance = monthly_income_total - monthly_expense_total

    monthly_savings = monthly_income_total - monthly_expense_total
    savings_percentage = (
       (monthly_savings / monthly_income_total) * 100
        if monthly_income_total > 0 else 0
    )

    comparison_labels = ['Income', 'Expenses']
    comparison_values = [
        float(total_income),
        float(total_expenses)
    ]

    monthly_income = Income.objects.values('date__month').annotate(
        total=Sum('amount')
    )

    monthly_income_labels = [
        str(item['date__month']) for item in monthly_income
    ]

    monthly_income_values = [
        float(item['total']) for item in monthly_income
    ]

    monthly_expense_chart = Expense.objects.values('date__month').annotate(
        total=Sum('amount')
    )

    monthly_expense_labels = [
        str(item['date__month']) for item in monthly_expense_chart
    ]

    monthly_expense_values = [
        float(item['total']) for item in monthly_expense_chart
    ]

    category_data = Expense.objects.values('category').annotate(
        total=Sum('amount')
    )

    chart_labels = [
        item['category'] for item in category_data
    ]

    chart_values = [
        float(item['total']) for item in category_data
    ]

    return render(request, 'expenses/home.html', {
        'expenses': expenses,
        'recent_transactions': expenses[:5],
        'incomes': incomes,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
        'monthly_expense_total': monthly_expense_total,
        'monthly_income_total': monthly_income_total,
        'monthly_balance': monthly_balance,
        'current_month': date.today().strftime('%B %Y'),
        'monthly_savings': monthly_savings,
        'savings_percentage': savings_percentage,
        'chart_labels': chart_labels,
        'chart_values': chart_values,
        'comparison_labels': comparison_labels,
        'comparison_values': comparison_values,
        'monthly_income_labels': monthly_income_labels,
        'monthly_income_values': monthly_income_values,
        'monthly_expense_labels': monthly_expense_labels,
        'monthly_expense_values': monthly_expense_values,
        'expense_form': ExpenseForm(),
        'income_form': IncomeForm(),
    })
def add_expense(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('home')
        else:
            messages.error(
             request,
            f"Invalid expense: {form.errors.as_text()}"
            )

    return redirect('home')


def add_income(request):
    if request.method == 'POST':
        form = IncomeForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('home')
        else:
            messages.error(
                request,
                "Invalid income! Amount must be greater than zero."
            )

    return redirect('home')
def edit_expense(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id)

    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = ExpenseForm(instance=expense)

    return render(request, 'expenses/edit_expense.html', {
        'form': form
    })
def delete_expense(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id)

    if request.method == 'POST':
        expense.delete()
        return redirect('home')

    return render(request, 'expenses/delete_expense.html', {
        'expense': expense
    })
def edit_income(request, income_id):
    income = get_object_or_404(Income, id=income_id)

    if request.method == 'POST':
        form = IncomeForm(request.POST, instance=income)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
            
        form = IncomeForm(instance=income)

    return render(request, 'expenses/edit_income.html', {
        'form': form
    })
def delete_income(request, income_id):
    income = get_object_or_404(Income, id=income_id)

    if request.method == 'POST':
        income.delete()
        return redirect('home')

    return render(request, 'expenses/delete_income.html', {
        'income': income
    })

def monthly_report(request):
    month = request.GET.get('month', '')

    expenses = Expense.objects.all()

    if month:
        expenses = expenses.filter(date__startswith=month)

    monthly_total = expenses.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    return render(request, 'expenses/monthly_report.html', {
        'expenses': expenses,
        'monthly_total': monthly_total,
        'month': month,
    })

def budget_page(request):
    if request.method == 'POST':
        form = BudgetForm(request.POST)

        if form.is_valid():
            new_budget = form.save(commit=False)

            existing_budget = Budget.objects.filter(
                month=new_budget.month
            ).first()

            if existing_budget:
                existing_budget.amount = new_budget.amount
                existing_budget.save()
            else:
                new_budget.save()

            return redirect('budget_page')

    else:
        form = BudgetForm()

    budgets = Budget.objects.all().order_by('-month')
    selected_budget = budgets.first()

    remaining_budget = Decimal('0.00')
    total_month_expenses = Decimal('0.00')
    budget_percentage = 0

    if selected_budget:
        budget_month = datetime.strptime(
          selected_budget.month, '%Y-%m'
        )
        total_month_expenses = Expense.objects.filter(
            date__year=budget_month.year,
            date__month=budget_month.month
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

        remaining_budget = (
            selected_budget.amount - total_month_expenses
        )

        if selected_budget.amount > 0:
            budget_percentage = (
                total_month_expenses / selected_budget.amount
            ) * 100

    return render(request, 'expenses/budget.html', {
        'form': form,
        'budgets': budgets,
        'selected_budget': selected_budget,
        'total_month_expenses': total_month_expenses,
        'remaining_budget': remaining_budget,
        'budget_percentage': budget_percentage,
    })
def download_expense_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="expense_report.pdf"'

    pdf = canvas.Canvas(response)

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(180, 800, "Expense Report")
    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 770, f"Report Date: {date.today()}")

    pdf.setFont("Helvetica", 12)
    y = 700

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(50, y, "Date")
    pdf.drawString(150, y, "Title")
    pdf.drawString(280, y, "Amount")
    pdf.drawString(400, y, "Category")

    y -= 25
    pdf.setFont("Helvetica", 10)

    expenses = Expense.objects.all().order_by('-date')
    total_expenses = sum(expense.amount for expense in expenses)

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, 735, f"Total Expenses: Rs. {total_expenses}")

    for expense in expenses:
        pdf.drawString(50, y, str(expense.date))
        pdf.drawString(150, y, expense.title[:18])
        pdf.drawString(280, y, f"Rs. {expense.amount}")
        pdf.drawString(400, y, expense.category[:15])
        y -= 25

        if y < 50:
            pdf.showPage()
            y = 750
            pdf.setFont("Helvetica-Bold", 11)
            pdf.drawString(50, y, "Date")
            pdf.drawString(150, y, "Title")
            pdf.drawString(280, y, "Amount")
            pdf.drawString(400, y, "Category")
            y -= 25
            pdf.setFont("Helvetica", 10)

    pdf.save()
    return response
def download_income_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="income_report.pdf"'

    pdf = canvas.Canvas(response)

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(200, 800, "Income Report")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 770, f"Report Date: {date.today()}")

    incomes = Income.objects.all().order_by('-date')

    total_income = sum(income.amount for income in incomes)

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, 735, f"Total Income: Rs. {total_income}")

    y = 700

    pdf.drawString(50, y, "Date")
    pdf.drawString(150, y, "Title")
    pdf.drawString(280, y, "Amount")
    pdf.drawString(400, y, "Source")

    y -= 25
    pdf.setFont("Helvetica", 10)

    for income in incomes:
        pdf.drawString(50, y, str(income.date))
        pdf.drawString(150, y, income.title[:18])
        pdf.drawString(280, y, f"Rs. {income.amount}")
        pdf.drawString(400, y, income.source[:15])

        y -= 25

        if y < 50:
            pdf.showPage()
            y = 750
            pdf.setFont("Helvetica", 10)

    pdf.save()
    return response
def download_expense_excel(request):
    from openpyxl import Workbook

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Expense Records"

    sheet.append(["Date", "Title", "Amount", "Category", "Description"])

    expenses = Expense.objects.all().order_by('-date')

    for expense in expenses:
        sheet.append([
            str(expense.date),
            expense.title,
            float(expense.amount),
            expense.category,
            expense.description
        ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = 'attachment; filename="expense_report.xlsx"'

    workbook.save(response)

    return response
def download_income_excel(request):
    from openpyxl import Workbook

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Income Records"

    sheet.append(["Date", "Title", "Amount", "Source", "Description"])

    incomes = Income.objects.all().order_by('-date')

    for income in incomes:
        sheet.append([
            str(income.date),
            income.title,
            float(income.amount),
            income.source,
            income.description
        ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = 'attachment; filename="income_report.xlsx"'

    workbook.save(response)

    return response
def download_summary_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="financial_summary.pdf"'

    pdf = canvas.Canvas(response)

    total_income = Income.objects.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    total_expenses = Expense.objects.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    balance = total_income - total_expenses

    savings_percentage = (
        (balance / total_income) * 100
        if total_income > 0 else 0
    )

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(150, 780, "Financial Summary Report")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 730, f"Report Date: {date.today()}")
    pdf.drawString(50, 680, f"Total Income: Rs. {total_income}")
    pdf.drawString(50, 640, f"Total Expenses: Rs. {total_expenses}")
    pdf.drawString(50, 600, f"Remaining Balance: Rs. {balance}")
    pdf.drawString(50, 560, f"Savings Percentage: {savings_percentage:.2f}%")

    pdf.save()

    return response
def monthly_comparison_report(request):
    from django.db.models.functions import TruncMonth

    income_data = Income.objects.annotate(
        month=TruncMonth('date')
    ).values('month').annotate(
        total=Sum('amount')
    ).order_by('month')

    expense_data = Expense.objects.annotate(
        month=TruncMonth('date')
    ).values('month').annotate(
        total=Sum('amount')
    ).order_by('month')

    income_dict = {
        item['month']: item['total'] for item in income_data
    }

    expense_dict = {
        item['month']: item['total'] for item in expense_data
    }

    all_months = sorted(set(income_dict) | set(expense_dict))

    report = []

    for month in all_months:
        income = income_dict.get(month, Decimal('0.00'))
        expenses = expense_dict.get(month, Decimal('0.00'))

        report.append({
            'month': month.strftime('%B %Y'),
            'income': income,
            'expenses': expenses,
            'balance': income - expenses,
        })

    return render(
        request,
        'expenses/monthly_comparison.html',
        {'report': report}
    )
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            user.email = request.POST.get('email')
            user.save()

            messages.success(
                request,
                'Account created successfully! Please log in.'
            )
            return redirect('login')

    else:
        form = UserCreationForm()

    return render(
        request,
        'registration/register.html',
        {'form': form}
    )