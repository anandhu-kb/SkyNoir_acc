from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = (
        ('admin', 'Admin'),
        ('member', 'Member'),
    )
    usertype = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='member')
    join_date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.username} ({self.get_usertype_display()})"


class Guest(models.Model):
    name = models.CharField(max_length=255)
    check_in = models.DateTimeField(verbose_name="From")
    check_out = models.DateTimeField(verbose_name="To")
    rate_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    advance = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, default=0.00)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_checked_out = models.BooleanField(default=False)
    note = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='guests')

    def save(self, *args, **kwargs):
        if self.check_in and self.check_out:
            duration = self.check_out - self.check_in
            nights = max(duration.days, 1) # Minimum 1 night
            self.total = self.rate_per_night * nights
            
        if self.is_checked_out:
            self.total_paid = self.total
        else:
            self.total_paid = self.advance if self.advance else 0
            
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    @property
    def computed_income(self):
        if self.total_paid and self.total_paid > 0:
            return float(self.total_paid)
        if self.is_checked_out:
            return float(self.total)
        if self.advance and self.advance > 0:
            return float(self.advance)
        return 0.00


class ExpenseType(models.Model):
    name = models.CharField(max_length=255)
    description = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.name


class Expense(models.Model):
    name = models.CharField(max_length=255)
    expense_type = models.ForeignKey(ExpenseType, on_delete=models.CASCADE, related_name='expenses')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    note = models.TextField(blank=True, null=True)
    date = models.DateTimeField(default=timezone.now)
    created_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='expenses')

    def __str__(self):
        return self.name

class Income(models.Model):
    name = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    note = models.TextField(blank=True, null=True)
    date = models.DateTimeField(default=timezone.now)
    created_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='incomes')

    def __str__(self):
        return self.name

class Note(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    date = models.DateTimeField(default=timezone.now)
    created_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='notes')

    def __str__(self):
        return self.title

class FinancialTarget(models.Model):
    PERIOD_CHOICES = (
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    )
    users = models.ManyToManyField(CustomUser, related_name='targets')
    period = models.CharField(max_length=10, choices=PERIOD_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.get_period_display()} Target: {self.amount}"
