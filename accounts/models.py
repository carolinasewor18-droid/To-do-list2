from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    THEME_CHOICES = [
        ('default', 'Default'),
        ('dark', 'Dark'),
        ('light', 'Light'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='accounts_tasks')
    bio = models.TextField(blank=True, null=True, max_length=500)
    avatar = models.CharField(max_length=10, default='👤')
    theme = models.CharField(max_length=20, choices=THEME_CHOICES, default='default')
    email_notifications = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def get_completion_rate(self):
        total = self.user.tasks.count()
        if total == 0:
            return 0
        completed = self.user.tasks.filter(completed=True).count()
        return round((completed / total) * 100, 1)

# Signal to automatically create profile when user is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()