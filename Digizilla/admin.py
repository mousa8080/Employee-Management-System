from django.contrib import admin
from .models import DigizillaEmployee, Country, Company, Customer, Tag, ChangeLog

@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']
    search_fields = ['name', 'code']
    ordering = ['name']

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'phone']
    search_fields = ['name', 'email']
    ordering = ['name']

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'phone', 'country']
    list_filter = ['country']
    search_fields = ['name', 'email']
    ordering = ['name']

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'color']
    search_fields = ['name']
    ordering = ['name']

@admin.register(DigizillaEmployee)
class DigizillaEmployeeAdmin(admin.ModelAdmin):
    list_display = ['name', 'gender', 'country', 'company', 'joining_date', 'created_at']
    list_filter = ['gender', 'country', 'company', 'created_at', 'tags']
    search_fields = ['name', 'company__name', 'country__name']
    filter_horizontal = ['tags', 'customers']
    readonly_fields = ['created_at', 'updated_at', 'created_by', 'updated_by']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'gender', 'country', 'joining_date', 'company')
        }),
        ('Relationships', {
            'fields': ('tags', 'customers')
        }),
        ('Additional Information', {
            'fields': ('notes', 'comments'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:  # Creating new object
            obj.created_by = request.user
        obj.updated_by = request.user
        obj._current_user = request.user
        super().save_model(request, obj, form, change)

@admin.register(ChangeLog)
class ChangeLogAdmin(admin.ModelAdmin):
    list_display = ['employee', 'action', 'timestamp', 'user']
    list_filter = ['action', 'timestamp', 'user']
    search_fields = ['employee__name', 'changes']
    readonly_fields = ['employee', 'action', 'changes', 'timestamp', 'user']
    ordering = ['-timestamp']
    
    def has_add_permission(self, request):
        return False  # Prevent manual creation of change logs
    
    def has_change_permission(self, request, obj=None):
        return False  # Prevent editing of change logs
