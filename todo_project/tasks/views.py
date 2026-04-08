from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import Task
from .forms import TaskForm

def index(request):
    visited = request.COOKIES.get('visited', False)
    tasks = Task.objects.all()
    completed_filter = request.GET.get('completed')
    if completed_filter == 'true':
        tasks = tasks.filter(is_completed=True)
    elif completed_filter == 'false':
        tasks = tasks.filter(is_completed=False)
    
    completed_count = Task.objects.filter(is_completed=True).count()
    pending_count = Task.objects.filter(is_completed=False).count()
    
    context = {
        'visited_message': visited,
        'tasks': tasks,
        'current_filter': completed_filter,
        'completed_count': completed_count,
        'pending_count': pending_count,
    }
    response = render(request, 'tasks/index.html', context)
    if not visited:
        response.set_cookie('visited', 'true', max_age=31536000)
    return response

def task_detail(request, id):
    task = get_object_or_404(Task, id=id)
    return render(request, 'tasks/detail.html', {'task': task})

def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save()
            return redirect('task_detail', id=task.id)
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Создать задачу'})

def task_edit(request, id):
    task = get_object_or_404(Task, id=id)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect('task_detail', id=task.id)
    else:
        form = TaskForm(instance=task)
    return render(request, 'tasks/task_form.html', {'form': form, 'title': 'Редактировать задачу'})

def task_delete(request, id):
    task = get_object_or_404(Task, id=id)
    if request.method == 'POST':
        task.delete()
        return redirect('index')
    return render(request, 'tasks/tasks_confirm_delete.html', {'task': task})

def task_list_json(request):
    tasks = Task.objects.all().values('id', 'title', 'description', 'is_completed', 'created_at')
    task_list = []
    for task in tasks:
        task['created_at'] = task['created_at'].isoformat()
        task_list.append(task)
    return JsonResponse(task_list, safe=False)