from django.contrib import admin
from .models import Task, Category

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'color', 'task_count', 'created_at']
    list_filter = ['user', 'created_at']
    search_fields = ['name', 'user__username']
    
    def task_count(self, obj):
        return obj.tasks.count()
    task_count.short_description = 'Number of Tasks'

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'category', 'priority', 'due_date', 'completed', 'created_at']
    list_filter = ['completed', 'priority', 'category', 'due_date', 'user']
    search_fields = ['title', 'description', 'user__username']
    list_editable = ['completed']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('User & Basic Information', {
            'fields': ('user', 'title', 'description')
        }),
        ('Organization', {
            'fields': ('category', 'priority')
        }),
        ('Dates', {
            'fields': ('due_date', 'completed', 'completed_at')
        }),
    )
    readonly_fields = ['completed_at']