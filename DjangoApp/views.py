from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.contrib.auth import authenticate, login as auth_login
from .form import RegisterForm, loginForm, TaskForm, PersonalAreaForm, AddTaskForm
from .models import Task, Status, User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import logout as auth_logout
from django.shortcuts import redirect

# Create your views here.

def register(request):
    if request.method=="POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
          user=form.save()
          auth_login(request, user)
          return redirect('personal_area')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form':form})

def login(request):
    if request.method == "POST":
        form = loginForm(request.POST)
        if form.is_valid():
            auth_login(request, form.user)
            if request.user.team is None or request.user.role is None:
               return redirect("personal_area")
            else:
               return redirect("home")
    else:
        form = loginForm()
    return render(request, "login.html", {"form": form})


@login_required(login_url="login")
def personal_area(request):
    if request.user.team is not None and request.user.role is not None:
        messages.error(request,"כבר בחרת צוות ותפקיד אין אפשרות לשנות אלא אם כן תירשם מחדש")
        return redirect("home")

    if request.method == 'POST':
        form = PersonalAreaForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect("home")
    else:
        form = PersonalAreaForm(instance=request.user)

    return render(request, 'personalArea.html', {'form': form})

def home(request):
    user=request.user
    if not user.is_authenticated:
        return redirect('login')

    if user.team is None:
        return redirect('personal_area')

    tasks = Task.objects.filter(team=user.team)

#סינון
    status_filter = request.GET.get('status_filter')
    if status_filter:
        tasks = tasks.filter(status=status_filter)
    worker_filter = request.GET.get('worker_filter')
    if worker_filter:
        if worker_filter == "none":
            tasks = tasks.filter(worker__isnull=True)
        else:
            tasks = tasks.filter(worker_id=worker_filter)

    context = {
        'tasks': tasks,
        'status_choices': Status.choices,
        'team_workers': User.objects.filter(team=user.team)
    }

    return render(request, 'home.html', {'tasks': tasks,"status_choices": Status.choices})




#task
@login_required
def add_task(request):
    if request.user.role != 'admin':
        messages.error(request,"רק מנהל יכול להוסיף משימה- ואתה לא כזה😈")
        return redirect('home')

    if request.method == 'POST':

        form = AddTaskForm(request.POST, user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
           # task.status = Status.NEW
            task.created_by = request.user
            task.team = request.user.team
            print("הטופס תקין!")

            if task.worker is not None:
                task.status=Status.ACTIVE
            else:
                task.status = Status.NEW
            task.save()

            messages.success(request, 'המשימה נוספה בהצלחה!')
            return redirect('home')

    else:
        form = AddTaskForm(user=request.user)
    return render(request, 'add-task.html', {'form': form})



@login_required
def delete_task(request, task_id):
    if request.user.role != 'admin':
        messages.error(request,"רק מנהל יכול למחוק משימה- ואתה לא כזה😈")
    if request.method == 'POST':

        task = get_object_or_404(Task, id=task_id)
        if request.user == task.created_by and task.worker is None:
            task.delete()
        else:
            messages.error(request,"אין דבר כזה למחוק משימה של עובד 👹")

    return redirect('home')

@login_required
def assign_to_me(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if request.method == 'POST':
          if task.worker is None:
              task.worker = request.user
              task.status = Status.ACTIVE
              task.save(update_fields=['status', 'worker'])
              messages.success(request, f"המשימה '{task.name}' שויכה אליך בהצלחה!")
          else:
              messages.error(request, "משימה זו כבר שויכה לעובד אחר.")

    return redirect('home')

@login_required
def mark_as_finished(request, task_id):
    if request.method == 'POST':
       task = get_object_or_404(Task, id=task_id)
       if task.worker == request.user:
           task.status = Status.FINISHED
           task.save(update_fields=['status'])
       else:
           if request.user.role != 'admin':
               messages.error(request, "אין אפשרות לשנות סטטוס משימה שכבר משויכת לעובד אחר😢")
    return redirect('home')


@login_required
def edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    if request.user.role != 'admin' or task.created_by != request.user:
        return render(request, 'error.html', {'message': 'אין לך הרשאה לערוך משימה זו'})

    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            if task.worker is None:
                form.save()
            return redirect('home')
    else:
        form = TaskForm(instance=task)

    return render(request, 'edit_task.html', {'form': form, 'task': task})


def allTask(request):
    return render(request, 'allTask.html')

def aaa(request):
    return render(request, 'aaa.html')

