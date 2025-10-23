from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .forms import RegisterForm, LoginForm, UserUpdateForm, ProfileUpdateForm
from .models import UserProfile

def home(request):
    """Landing page for non-authenticated users"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'accounts/home.html')

def register_view(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create default categories for new user
            from todolist.models import Category
            Category.objects.create(user=user, name='Personal', color='#3498db')
            Category.objects.create(user=user, name='Work', color='#e74c3c')
            Category.objects.create(user=user, name='Shopping', color='#2ecc71')
            Category.objects.create(user=user, name='Health', color='#9b59b6')
            
            # Log the user in
            login(request, user)
            messages.success(request, f'Welcome {user.username}! Your account has been created successfully.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegisterForm()
    
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})

@login_required
def logout_view(request):
    """User logout view"""
    username = request.user.username
    logout(request)
    messages.info(request, f'Goodbye {username}! You have been logged out.')
    return redirect('accounts:home')

@login_required
def profile_view(request):
    """View and edit user profile"""
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)
    
    # Get user statistics
    total_tasks = request.user.tasks.count()
    completed_tasks = request.user.tasks.filter(completed=True).count()
    active_tasks = request.user.tasks.filter(completed=False).count()
    completion_rate = profile.get_completion_rate()
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'active_tasks': active_tasks,
        'completion_rate': completion_rate,
        'member_since': request.user.date_joined,
    }
    
    return render(request, 'accounts/profile.html', context)

@login_required
def delete_account(request):
    """Delete user account"""
    if request.method == 'POST':
        user = request.user
        username = user.username
        logout(request)
        user.delete()
        messages.success(request, f'Account {username} has been deleted successfully.')
        return redirect('home')
    
    return render(request, 'accounts/delete_account.html')