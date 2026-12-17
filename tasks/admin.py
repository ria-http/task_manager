from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    fields = ['title', 'description', 'owner', 'priority', 'due_date', 'completed']
    list_display = ['title', 'get_owner_email', 'priority', 'date_added', 'due_date', 'completed']
    list_filter = ['priority', 'completed', 'date_added', 'due_date']
    search_fields = ['title', 'description']
    list_per_page = 25

    @admin.display(ordering='owner__email', description='Email владельца')
    def get_owner_email(self, obj):
        return obj.owner.email
