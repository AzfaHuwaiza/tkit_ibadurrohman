from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from siakad.forms import *
from siakad.models import *
import random

# View: Register Orang Tua
def register_ortu(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = CustomRegister_Ortu(request.POST)
        if form.is_valid():
            user = form.save()
            siswa = form.cleaned_data.get('nisn_siswa')
            nomor_hp = form.cleaned_data.get('nomor_hp')
            alamat = form.cleaned_data.get('alamat')

            OrangTuaMurid.objects.create(
                user=user,
                nomor_hp=nomor_hp,
                alamat=alamat,
                siswa=siswa
            )

            messages.success(request, 'Akun berhasil dibuat! Silakan login.')
            return redirect('login_ortu')
        else:
            messages.error(request, 'Terjadi kesalahan pada pendaftaran.')
    else:
        form = CustomRegister_Ortu()

    return render(request, 'auth/register_ortu.html', {'form': form})
 
 # View: Login Orang Tua

def login_ortu(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username_or_email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')

            user = authenticate(request, username=username_or_email, password=password)
            if user is not None:
                if hasattr(user, 'orangtuamurid'):
                    login(request, user)
                    next_url = request.GET.get('next')

                    if next_url:
                        return redirect(next_url)
                    else:
                        return redirect('home')
                else:
                    form.add_error('username', "Akun ini bukan Orang Tua.")  
    else:
        form = LoginForm()

    return render(request, 'auth/login_ortu.html', {'form': form})

def login_guru(request):
    if request.user.is_authenticated:
        return redirect('home')  

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username_or_email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')

            user = authenticate(request, username=username_or_email, password=password)
            if user is not None:
                # Cek apakah user punya profileguru
                if not hasattr(user, 'orangtuamurid'):
                    login(request, user)

                    next_url = request.GET.get('next')

                    if next_url:
                        return redirect(next_url)
                    else:
                        return redirect('home')
                else:
                    form.add_error('username', "Akun ini bukan Guru/Staff.")

    else:
        form = LoginForm()

    return render(request, 'auth/login_guru.html', {'form': form})

# View: Logout
def logout_view(request):
    logout(request)
    return redirect('akses')  # Ganti dengan URL login yang sesuai

def lupa_password(request):
    if request.method == 'POST':
        form = LupaPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                messages.error(request, 'Email tidak ditemukan.')
                return redirect('lupa_password')

            # Buat OTP
            code = ''.join([str(random.randint(0, 9)) for _ in range(6)])
            OTP.objects.create(user=user, code=code)

            # Simpan user id di session untuk verifikasi selanjutnya
            request.session['reset_user_id'] = user.id

            # Kirim OTP via email
            send_mail(
                'Kode OTP Reset Password',
                f'Kode OTP kamu: {code}',
                'no-reply@example.com',
                [email],
                fail_silently=False,
            )

            messages.success(request, 'Kode OTP telah dikirim ke email.')
            return redirect('verifikasi_otp')
    else:
        form = LupaPasswordForm()
    return render(request, 'auth/lupa_password.html', {'form': form})

def verifikasi_otp(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        messages.warning(request, 'Silakan mulai dari halaman lupa password.')
        return redirect('lupa_password')

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, 'User tidak ditemukan.')
        request.session.pop('reset_user_id', None)
        return redirect('lupa_password')

    if request.method == 'POST':
        form = ResetOTPForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data['otp']
            otp = OTP.objects.filter(user=user, code=code, is_used=False).last()
            if otp and otp.is_valid():
                otp.is_used = True
                otp.save()
                request.session['otp_verified'] = True  # tambahkan flag ini
                return redirect('reset_password')
            else:
                messages.error(request, 'Kode OTP tidak valid.')
    else:
        form = ResetOTPForm()
    return render(request, 'auth/verifikasi_otp.html', {'form': form})


def reset_password(request):
    user_id = request.session.get('reset_user_id')
    otp_verified = request.session.get('otp_verified', False)

    if not user_id or not otp_verified:
        messages.warning(request, 'Akses tidak sah. Ikuti alur yang benar.')
        return redirect('lupa_password')

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, 'User tidak ditemukan.')
        request.session.flush()
        return redirect('lupa_password')

    if request.method == 'POST':
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            user.set_password(form.cleaned_data['new_password'])
            user.save()
            request.session.flush()  # hapus semua session
            messages.success(request, 'Password berhasil direset. Silakan login.')
            return redirect('akses')
    else:
        form = PasswordResetForm()
    return render(request, 'auth/reset_password.html', {'form': form})
