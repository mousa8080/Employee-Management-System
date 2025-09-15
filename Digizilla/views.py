from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.http import HttpResponse, JsonResponse
from django.template.loader import get_template
from django.db.models import Q
try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
from io import BytesIO
import json
from .models import DigizillaEmployee, Country, Company, Customer, Tag, ChangeLog
from .forms import DigizillaEmployeeForm

class EmployeeListView(ListView):
    model = DigizillaEmployee
    template_name = 'digizilla/employee_list.html'
    context_object_name = 'employees'
    paginate_by = 10
    
    def get_queryset(self):
        queryset = DigizillaEmployee.objects.select_related('country', 'company').prefetch_related('tags', 'customers')
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(company__name__icontains=search) |
                Q(country__name__icontains=search)
            )
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search'] = self.request.GET.get('search', '')
        return context

class EmployeeKanbanView(ListView):
    model = DigizillaEmployee
    template_name = 'digizilla/employee_kanban.html'
    context_object_name = 'employees'
    
    def get_queryset(self):
        return DigizillaEmployee.objects.select_related('country', 'company').prefetch_related('tags', 'customers')

class EmployeeDetailView(DetailView):
    model = DigizillaEmployee
    template_name = 'digizilla/employee_detail.html'
    context_object_name = 'employee'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['change_logs'] = self.object.change_logs.all()[:10]  # Last 10 changes
        return context

class EmployeeCreateView(CreateView):
    model = DigizillaEmployee
    form_class = DigizillaEmployeeForm
    template_name = 'digizilla/employee_form.html'
    success_url = reverse_lazy('digizilla:employee_list')
    
    def form_valid(self, form):
        form.instance._current_user = self.request.user if self.request.user.is_authenticated else None
        messages.success(self.request, f'Employee "{form.instance.name}" created successfully!')
        return super().form_valid(form)

class EmployeeUpdateView(UpdateView):
    model = DigizillaEmployee
    form_class = DigizillaEmployeeForm
    template_name = 'digizilla/employee_form.html'
    
    def form_valid(self, form):
        form.instance._current_user = self.request.user if self.request.user.is_authenticated else None
        messages.success(self.request, f'Employee "{form.instance.name}" updated successfully!')
        return super().form_valid(form)

class EmployeeDeleteView(DeleteView):
    model = DigizillaEmployee
    template_name = 'digizilla/employee_confirm_delete.html'
    success_url = reverse_lazy('digizilla:employee_list')
    
    def delete(self, request, *args, **kwargs):
        employee = self.get_object()
        # Log deletion
        ChangeLog.objects.create(
            employee=employee,
            action='DELETE',
            changes=f"Employee '{employee.name}' deleted",
            user=request.user if request.user.is_authenticated else None
        )
        messages.success(request, f'Employee "{employee.name}" deleted successfully!')
        return super().delete(request, *args, **kwargs)

def employee_pdf_report(request, pk):
    """Generate PDF report for a specific employee"""
    employee = get_object_or_404(DigizillaEmployee, pk=pk)
    
    if not REPORTLAB_AVAILABLE:
        # Fallback to HTML response if reportlab is not available
        response = HttpResponse(content_type='text/html')
        html_content = f"""
        <html>
        <head>
            <title>Employee Report - {employee.name}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                h1 {{ color: #333; text-align: center; }}
                .section {{ margin: 20px 0; }}
            </style>
        </head>
        <body>
            <h1>Digizilla Employee Report</h1>
            <div class="section">
                <h2>Employee Information</h2>
                <table>
                    <tr><th>Field</th><th>Value</th></tr>
                    <tr><td>Name</td><td>{employee.name}</td></tr>
                    <tr><td>Gender</td><td>{employee.get_gender_display() if employee.gender else 'Not specified'}</td></tr>
                    <tr><td>Country</td><td>{employee.country.name if employee.country else 'Not specified'}</td></tr>
                    <tr><td>Joining Date</td><td>{employee.joining_date if employee.joining_date else 'Not specified'}</td></tr>
                    <tr><td>Company</td><td>{employee.company.name}</td></tr>
        """
        
        if employee.tags.exists():
            tags_list = ', '.join([tag.name for tag in employee.tags.all()])
            html_content += f"<tr><td>Tags</td><td>{tags_list}</td></tr>"
        
        if employee.customers.exists():
            customers_list = ', '.join([customer.name for customer in employee.customers.all()])
            html_content += f"<tr><td>Customers</td><td>{customers_list}</td></tr>"
        
        html_content += "</table></div>"
        
        if employee.notes:
            html_content += f'<div class="section"><h2>Notes</h2><div>{employee.notes}</div></div>'
        
        if employee.comments:
            html_content += f'<div class="section"><h2>Comments</h2><div>{employee.comments}</div></div>'
        
        html_content += """
            <script>
                window.onload = function() {
                    window.print();
                }
            </script>
        </body>
        </html>
        """
        
        response.write(html_content)
        return response
    
    # Original PDF generation code when reportlab is available
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="employee_{employee.name}_report.pdf"'
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=1,
        textColor=colors.darkblue
    )
    story.append(Paragraph("Digizilla Employee Report", title_style))
    story.append(Spacer(1, 20))
    
    data = [
        ['Field', 'Value'],
        ['Name', employee.name],
        ['Gender', employee.get_gender_display() if employee.gender else 'Not specified'],
        ['Country', str(employee.country) if employee.country else 'Not specified'],
        ['Joining Date', employee.joining_date.strftime('%Y-%m-%d') if employee.joining_date else 'Not specified'],
        ['Company', str(employee.company)],
    ]
    
    if employee.tags.exists():
        tags_list = ', '.join([tag.name for tag in employee.tags.all()])
        data.append(['Tags', tags_list])
    
    if employee.customers.exists():
        customers_list = ', '.join([customer.name for customer in employee.customers.all()])
        data.append(['Customers', customers_list])
    
    table = Table(data, colWidths=[2*inch, 4*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(table)
    story.append(Spacer(1, 20))
    
    if employee.notes:
        story.append(Paragraph("Notes", styles['Heading2']))
        story.append(Paragraph(employee.notes, styles['Normal']))
        story.append(Spacer(1, 12))
    
    if employee.comments:
        story.append(Paragraph("Comments", styles['Heading2']))
        story.append(Paragraph(employee.comments, styles['Normal']))
        story.append(Spacer(1, 12))
    
    doc.build(story)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    
    return response

def get_change_logs(request, pk):
    """AJAX endpoint to get change logs for an employee"""
    employee = get_object_or_404(DigizillaEmployee, pk=pk)
    logs = employee.change_logs.all()[:20]  # Last 20 changes
    
    logs_data = []
    for log in logs:
        logs_data.append({
            'action': log.get_action_display(),
            'changes': log.changes,
            'timestamp': log.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'user': log.user.username if log.user else 'System'
        })
    
    return JsonResponse({'logs': logs_data})

# Dashboard view
def dashboard(request):
    """Dashboard with statistics"""
    context = {
        'total_employees': DigizillaEmployee.objects.count(),
        'total_companies': Company.objects.count(),
        'total_customers': Customer.objects.count(),
        'recent_employees': DigizillaEmployee.objects.order_by('-created_at')[:5],
        'recent_changes': ChangeLog.objects.order_by('-timestamp')[:10],
    }
    return render(request, 'digizilla/dashboard.html', context)
