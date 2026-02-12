from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import authenticate
from django.contrib.auth import logout 
from django.contrib.auth.decorators import login_required
from datetime import date, timedelta
from .models import Habit, HabitLog

# Create your views here.
def home(request):
    return render(request,'home.html')

def signup_view(request):
    if request.method == "POST":
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('signup')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        login(request, user)
        return redirect('home')

    return render(request, 'signup.html')

def login_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')  # or dashboard
        else:
            messages.error(request, "Invalid username or password")
            return redirect('login')

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def dashboard(request):
    today = date.today()

    # 10 days list
    dates = [today - timedelta(days=i) for i in range(9, -1, -1)]

    habits = Habit.objects.filter(user=request.user)

    logs = HabitLog.objects.filter(
        habit__user=request.user,
        date__in=dates
    )

    # Create dictionary like:
    # {(habit_id, date): status}
    log_dict = {}
    for log in logs:
        log_dict[(log.habit.id, log.date)] = log.status

    context = {
        "dates": dates,
        "habits": habits,
        "log_dict": log_dict,
        "today": today
    }

    return render(request, "dashboard.html", context)