from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.

class User(AbstractUser):
    pass

    def __str__(self) -> str:
        return f'{self.username}'

    def serialize(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
        }

class UserMemo(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="memo_owner"
    )
    content = models.TextField(blank=False, null=False)
    title = models.CharField(blank=False, null=False, max_length=50, default='')
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)
    image = models.FileField(upload_to='uploads/memos/', null=True, blank=True)
    
    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user.id,
            "username": self.user.username,
            "is_deleted": self.is_deleted,
            "created_at": self.created_at.strftime("%b %d %Y, %I:%M %p"),
            "modified_at": self.created_at.strftime("%b %d %Y, %I:%M %p"),
        }

    def __str__(self) -> str:
        return f'{self.user}: {self.content}'

