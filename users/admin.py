from django.contrib import admin
from .models import User

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["email", "username"]
    fields = ["email", "username", "created_at"]
    list_editable = ["username"]
    readonly_fields = ["email", "created_at"]