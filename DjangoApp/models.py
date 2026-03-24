from django.db import models
from  django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models


# Create your models here.

class Role(models.TextChoices):
    ADMIN = 'admin','Admin'
    USER = 'user','User'

class User(AbstractUser):
    role=models.CharField(max_length=50,choices=Role.choices,default=Role.USER)
    team=models.ForeignKey('Team',on_delete=models.CASCADE,null=True,blank=True)

    def __str__(self):
        return self.username+" "+self.role


class Team(models.Model):
       name=models.CharField(max_length=255)
       admin=models.OneToOneField('User',on_delete=models.CASCADE,related_name='team_admin',null=True,blank=True)
       def __str__(self):
           return self.name


class Status(models.TextChoices):
    NEW = 'new','New'
    ACTIVE = 'active','Active'
    FINISHED = 'finished','Finished'

class Task(models.Model):
    name=models.CharField(max_length=255)
    description=models.TextField(null=True,blank=True)
    finishDate=models.DateField()
    status=models.CharField(max_length=50,choices=Status.choices,default=Status.NEW)
    worker=models.ForeignKey('User',on_delete=models.CASCADE,related_name='task_worker',blank=True,null=True)
    created_by=models.ForeignKey('User',on_delete=models.CASCADE)
    team=models.ForeignKey('Team',on_delete=models.CASCADE)
    def __str__(self):
        return self.team.name + " " + self.team.admin.username

