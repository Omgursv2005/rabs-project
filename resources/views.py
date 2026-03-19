from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ResourceForm
from .models import Resource


def is_admin(user):
    return user.is_staff


@login_required
def resource_list(request):
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    resources = Resource.objects.filter(is_available=True)
    if query:
        resources = resources.filter(name__icontains=query)
    if category:
        resources = resources.filter(category=category)
    return render(request, 'resources/resource_list.html', {
        'resources': resources,
        'query': query,
        'category': category,
    })


@login_required
def resource_detail(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    return render(request, 'resources/resource_detail.html', {'resource': resource})


@login_required
@user_passes_test(is_admin)
def resource_create(request):
    if request.method == 'POST':
        form = ResourceForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Resource created successfully.')
            return redirect('resource_list')
    else:
        form = ResourceForm()
    return render(request, 'resources/resource_form.html', {'form': form, 'create': True})


@login_required
@user_passes_test(is_admin)
def resource_edit(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    if request.method == 'POST':
        form = ResourceForm(request.POST, request.FILES, instance=resource)
        if form.is_valid():
            form.save()
            messages.success(request, 'Resource updated successfully.')
            return redirect('resource_list')
    else:
        form = ResourceForm(instance=resource)
    return render(request, 'resources/resource_form.html', {'form': form, 'create': False})


@login_required
@user_passes_test(is_admin)
def resource_delete(request, pk):
    resource = get_object_or_404(Resource, pk=pk)
    resource.delete()
    messages.success(request, 'Resource deleted.')
    return redirect('resource_list')
