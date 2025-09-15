from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
import logging

logger = logging.getLogger(__name__)

class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=3, unique=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Countries"

class Company(models.Model):
    name = models.CharField(max_length=200, unique=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Companies"

class Customer(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return self.name

class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    color = models.CharField(max_length=7, default='#007bff')  # Hex color
    
    def __str__(self):
        return self.name

class DigizillaEmployee(models.Model):
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]
    
    # Required fields
    name = models.CharField(max_length=200, help_text="Employee full name")
    company = models.ForeignKey(Company, on_delete=models.CASCADE, help_text="Company where employee works")
    
    # Optional fields
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True, null=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True, help_text="Employee's country")
    joining_date = models.DateField(blank=True, null=True, help_text="Date when employee joined the company")
    
    # Many-to-many relationships
    tags = models.ManyToManyField(Tag, blank=True, help_text="Tags to categorize employees")
    customers = models.ManyToManyField(Customer, blank=True, help_text="Customers associated with this employee")
    
    # Tab fields
    notes = models.TextField(blank=True, null=True, help_text="Additional notes about the employee")
    comments = models.TextField(blank=True, null=True, help_text="Comments about the employee")
    
    # Tracking fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_employees')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_employees')
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('digizilla:employee_detail', kwargs={'pk': self.pk})
    
    def save(self, *args, **kwargs):
        # Track changes for logging
        if self.pk:  # If updating existing record
            old_instance = DigizillaEmployee.objects.get(pk=self.pk)
            changes = []
            
            # Check for field changes
            fields_to_track = ['name', 'gender', 'country', 'joining_date', 'company', 'notes', 'comments']
            for field in fields_to_track:
                old_value = getattr(old_instance, field)
                new_value = getattr(self, field)
                if old_value != new_value:
                    changes.append(f"{field}: '{old_value}' → '{new_value}'")
            
            if changes:
                logger.info(f"Employee {self.name} updated: {', '.join(changes)}")
                # Create change log entry
                ChangeLog.objects.create(
                    employee=self,
                    action='UPDATE',
                    changes='; '.join(changes),
                    user=getattr(self, '_current_user', None)
                )
        else:  # If creating new record
            logger.info(f"New employee created: {self.name}")
        
        super().save(*args, **kwargs)
        
        # Log creation after save (when pk is available)
        if not hasattr(self, '_logged_creation'):
            if not ChangeLog.objects.filter(employee=self, action='CREATE').exists():
                ChangeLog.objects.create(
                    employee=self,
                    action='CREATE',
                    changes=f"Employee '{self.name}' created",
                    user=getattr(self, '_current_user', None)
                )
                self._logged_creation = True
    
    class Meta:
        verbose_name = "Digizilla Employee"
        verbose_name_plural = "Digizilla Employees"
        ordering = ['-created_at']

class ChangeLog(models.Model):
    ACTION_CHOICES = [
        ('CREATE', 'Created'),
        ('UPDATE', 'Updated'),
        ('DELETE', 'Deleted'),
    ]
    
    employee = models.ForeignKey(DigizillaEmployee, on_delete=models.CASCADE, related_name='change_logs')
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    changes = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f"{self.employee.name} - {self.action} - {self.timestamp}"
    
    class Meta:
        ordering = ['-timestamp']
