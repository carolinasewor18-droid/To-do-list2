from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone
from .models import Task, Category
from .forms import TaskForm, CategoryForm

@login_required
def task_list(request):
    tasks = request.user.tasks.all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        tasks = tasks.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Filter by status
    status_filter = request.GET.get('status', 'all')
    if status_filter == 'completed':
        tasks = tasks.filter(completed=True)
    elif status_filter == 'active':
        tasks = tasks.filter(completed=False)
    elif status_filter == 'overdue':
        tasks = tasks.filter(
            completed=False,
            due_date__lt=timezone.now().date()
        )
    
    # Filter by category
    category_filter = request.GET.get('category', '')
    if category_filter:
        tasks = tasks.filter(category_id=category_filter)
    
    # Filter by priority
    priority_filter = request.GET.get('priority', '')
    if priority_filter:
        tasks = tasks.filter(priority=priority_filter)
    
    # Get user's categories
    categories = request.user.categories.all()
    
    # Statistics
    total_tasks = request.user.tasks.count()
    completed_tasks = request.user.tasks.filter(completed=True).count()
    active_tasks = request.user.tasks.filter(completed=False).count()
    overdue_tasks = request.user.tasks.filter(
        completed=False,
        due_date__lt=timezone.now().date()
    ).count()
    
    context = {
        'tasks': tasks,
        'categories': categories,
        'search_query': search_query,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'priority_filter': priority_filter,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'active_tasks': active_tasks,
        'overdue_tasks': overdue_tasks,
    }
    
    return render(request, 'task/task_list.html', context)

@login_required
def add_task(request):
    if request.method == 'POST':
        form = TaskForm(request.user, request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, 'Task created successfully!')
            return redirect('task_list')
    else:
        form = TaskForm(user=request.user)
    
    return render(request, 'task/task_form.html', {
        'form': form,
        'title': 'Add New Task',
        'button_text': 'Add Task'
    })

@login_required
def edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    
    if request.method == 'POST':
        form = TaskForm(request.user, request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated successfully!')
            return redirect('task_list')
    else:
        form = TaskForm(user=request.user, instance=task)
    
    return render(request, 'task/task_form.html', {
        'form': form,
        'title': 'Edit Task',
        'button_text': 'Update Task',
        'task': task
    })

@login_required
def complete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    task.completed = not task.completed
    task.save()
    return redirect('task_list')

@login_required
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted successfully!')
        return redirect('task_list')
    return render(request, 'task/delete_confirm.html', {'task': task})

@login_required
def category_list(request):
    categories = request.user.categories.annotate(task_count=Count('tasks'))
    return render(request, 'task/category_list.html', {'categories': categories})

@login_required
def add_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            messages.success(request, 'Category created successfully!')
            return redirect('category_list')
    else:
        form = CategoryForm()
    
    return render(request, 'task/category_form.html', {
        'form': form,
        'title': 'Add New Category',
        'button_text': 'Add Category'
    })

@login_required
def delete_category(request, category_id):
    category = get_object_or_404(Category, id=category_id, user=request.user)
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully!')
        return redirect('category_list')
    return render(request, 'task/category_delete_confirm.html', {'category': category})

@login_required
def dashboard(request):
    # Get statistics
    total_tasks = request.user.tasks.count()
    completed_tasks = request.user.tasks.filter(completed=True).count()
    active_tasks = request.user.tasks.filter(completed=False).count()
    overdue_tasks = request.user.tasks.filter(
        completed=False,
        due_date__lt=timezone.now().date()
    ).count()
    
    # Tasks by priority
    high_priority = request.user.tasks.filter(priority='high', completed=False).count()
    medium_priority = request.user.tasks.filter(priority='medium', completed=False).count()
    low_priority = request.user.tasks.filter(priority='low', completed=False).count()
    
    # Tasks by category
    category_stats = request.user.categories.annotate(
        total=Count('tasks'),
        completed=Count('tasks', filter=Q(tasks__completed=True)),
        active=Count('tasks', filter=Q(tasks__completed=False))
    )
    
    # Recent tasks
    recent_tasks = request.user.tasks.order_by('-created_at')[:5]
    
    # Upcoming due tasks
    upcoming_tasks = request.user.tasks.filter(
        completed=False,
        due_date__gte=timezone.now().date()
    ).order_by('due_date')[:5]
    
    context = {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'active_tasks': active_tasks,
        'overdue_tasks': overdue_tasks,
        'high_priority': high_priority,
        'medium_priority': medium_priority,
        'low_priority': low_priority,
        'category_stats': category_stats,
        'recent_tasks': recent_tasks,
        'upcoming_tasks': upcoming_tasks,
        'completion_rate': round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 1),
    }
    
    return render(request, 'task/dashboard.html', context)