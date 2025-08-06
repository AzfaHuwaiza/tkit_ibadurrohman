from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .controller.akademik import *

# Views Akses
def pilih_akses(request):
    if request.user.is_authenticated:
        return redirect('home')
        
    return render(request, 'access.html')

# Views Dashboard
def dashboard(request):
    pengumuman_terbaru = Pengumuman.objects.order_by('-created_at')[:3]
    return render(request, 'dashboard.html', {'pengumuman_terbaru': pengumuman_terbaru})

# Views Home
@login_required
def home_view(request):
    pengumuman_terbaru = Pengumuman.objects.order_by('-created_at')[:3]
    return render(request, 'home.html', {'pengumuman_terbaru': pengumuman_terbaru})

# Views Akademik          
@login_required
def pilih_menu(request):
    return render(request, 'akademik/menu.html')

# Views Data
@login_required
def menu_data(request):
    if request.user.is_superuser:
        return render(request, 'data/menu.html')
    else:
        return redirect('home')