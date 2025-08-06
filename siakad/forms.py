from django import forms
from django.contrib.auth.models import User
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.forms.widgets import MultiWidget, TextInput
from .models import *
import re

# ----- Form Authentication -----
# FORM REGISTER ORTU
class CustomRegister_Ortu(UserCreationForm):
    default_attrs = {
        'class': 'appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-green-500 focus:border-green-500 sm:text-sm'
    }


    password_attrs = default_attrs.copy()
    password_attrs.update({'data-password-input': True})

    username = forms.CharField(
        label='Username',
        help_text='Username dapat berisi karakter apa pun.',
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Username',
        }),
    )

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('Username ini sudah digunakan. Silakan pilih username lain.')
        return username

    email = forms.EmailField(
        label='Email',
        help_text='Masukkan email yang valid.',
        widget=forms.EmailInput(attrs=default_attrs |{
            'placeholder': 'Email',
        }),
    )

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Email ini sudah digunakan. Silakan gunakan email lain.')
        return email

    full_name = forms.CharField(
        label='Nama Lengkap',
        help_text='Masukkan nama lengkap Anda.',
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nama Lengkap',
        }),
    )
    
    nisn_siswa = forms.CharField(
        label='NISN Siswa',
        max_length=16,
        required=True,
        help_text='Masukkan NISN anak Anda. Pastikan NISN sudah terdaftar.',
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Masukkan NISN anak anda',
        }),
    )
    
    def clean_nisn_siswa(self):
        nisn = self.cleaned_data.get('nisn_siswa')
        try:
            siswa = DataSiswa.objects.get(nisn=nisn)
        except DataSiswa.DoesNotExist:
            raise forms.ValidationError('NISN tidak ditemukan atau belum terdaftar.')

        if OrangTuaMurid.objects.filter(siswa=siswa).exists():
            raise forms.ValidationError('Siswa ini sudah memiliki akun orang tua.')

        return siswa

    password1 = forms.CharField(
        label='Password',
        help_text='Masukkan password yang kuat.',
        required=True,
        widget=forms.PasswordInput(attrs=password_attrs | {
            'placeholder': 'Password',
        }),
    )

    password2 = forms.CharField(
        label='Konfirmasi Password',
        help_text='Masukkan kembali password yang sama.',
        required=True,
        widget=forms.PasswordInput(attrs=password_attrs | {
            'placeholder': 'Masukkan kembali Password',
        }),
    )

    class Meta:
        model = User
        fields = ['username', 'full_name', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)

        # Pecah full_name jadi first_name + last_name
        full_name = self.cleaned_data.get('full_name', '').strip()
        name_parts = full_name.split(' ', 1)
        user.first_name = name_parts[0]
        user.last_name = name_parts[1] if len(name_parts) > 1 else ''

        user.email = self.cleaned_data.get('email')
        if commit:
            user.save()
        return user

# FORM LOGIN ORTU
class LoginForm(AuthenticationForm):
    error_messages = {
        'invalid_login': 'Username atau password salah.',   
        'inactive': 'Akun Anda tidak aktif, segera hubungi admin jika ingin mengakses.',
    }

    default_attrs = {
        'class': 'w-full px-4 py-3 pl-10 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#039f18] focus:border-transparent transition-colors'
    }

    password_attrs = default_attrs.copy()
    password_attrs.update({'data-password-input': True}) 

    # username = forms.CharField(
    #     label='Username, Email atau nomor HP',
    #     widget=forms.TextInput(attrs=default_attrs | {
    #         'placeholder': 'Masukkan Username, Email, atau Nomor HP',
    #     }),
        
    # )

    username = forms.CharField(
        label="Username, Email, atau Nomor HP", # atau "Username"
        widget=forms.TextInput(attrs={
            'class': 'appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-green-500 focus:border-green-500 sm:text-sm',
            'placeholder': 'Masukkan Username, Email, atau Nomor HP'
        })
    )


    # password = forms.CharField(
    #     label='Password',
    #     widget=forms.PasswordInput(attrs=password_attrs | {
    #         'placeholder': 'Masukkan Password',
    #     }),
    # )

    password = forms.CharField(
        label="Kata sandi",
        widget=forms.PasswordInput(attrs={
            'class': 'appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-green-500 focus:border-green-500 sm:text-sm',
            'placeholder': 'Masukkan kata sandi',
            'autocomplete': 'current-password'
        })
    )

# ----- Form Forgot Password -----
# FORM LUPA PASSWORD
class LupaPasswordForm(forms.Form):
    default_attrs = {
        'class': 'w-full pl-10 pr-3 py-2 border border-gray-300 rounded-lg focus:ring-[#039f18] focus:border-[#039f18] transition'
    }
    
    email = forms.EmailField(
        label="Email",
        max_length=254,
        widget=forms.EmailInput(attrs={
            'autocomplete': 'email',
            'class': 'appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-green-500 focus:border-green-500 sm:text-sm',
            'placeholder': 'Masukkan email terdaftar Anda'
        })
    )

# FORM RESET OTP
class ResetOTPForm(forms.Form):
    otp = forms.CharField(
        label="Kode OTP",
        max_length=6,
        min_length=6,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'block w-full  border border-slate-600 rounded-lg py-4 px-5  text-center text-lg placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-[#039f18] focus:border-[#039f18] transition',
            'inputmode': 'numeric',
            'pattern': '[0-9]*',
            'autocomplete': 'one-time-code',
            'placeholder': 'Masukkan 6 digit kode',
            'maxlength': '6',
            'oninput': 'this.value = this.value.replace(/[^0-9]/g, "").slice(0, 6);'

        }),
        error_messages={
            'required': 'Kode OTP harus diisi.',
            'max_length': 'Kode OTP harus terdiri dari 6 digit.',
            'min_length': 'Kode OTP harus terdiri dari 6 digit.',
        }
    )

    def clean_otp(self):    
        otp = self.cleaned_data['otp']
        if not re.fullmatch(r'\d{6}', otp):
            raise forms.ValidationError("Kode OTP harus terdiri dari 6 digit angka.")
        return otp
    
class OTPInputWidget(MultiWidget):
    def __init__(self, length=6, attrs=None):
        self.length = length
        # Definisikan widget untuk setiap kotak input
        widgets = [
            TextInput(attrs={
                'class': 'otp-input w-12 h-12 text-center text-2xl font-bold border-gray-300 rounded-lg focus:ring-[#039f18] focus:border-[#039f18]',
                'maxlength': '1',
            }) for _ in range(length)
        ]
        super().__init__(widgets, attrs)

    def decompress(self, value):
        # Jika ada nilai awal, pecah menjadi per karakter
        if value:
            return list(value)
        return [''] * self.length

class OTPField(forms.CharField):
    widget = OTPInputWidget

    def __init__(self, length=6, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.length = length

    def clean(self, value):
        # Gabungkan nilai dari semua kotak menjadi satu string
        combined_value = "".join(value)
        if len(combined_value) != self.length or not combined_value.isdigit():
            raise forms.ValidationError(f"Kode harus terdiri dari {self.length} digit angka.", code='invalid_otp')
        return super().clean(combined_value)

class OTPVerificationForm(forms.Form):
    otp = OTPField(label="Kode OTP")

# FORM RESET PASSWORD
class PasswordResetForm(forms.Form):
    # Styling yang sudah disesuaikan (tanpa pl-10)
    widget_attrs = {
        'class': 'appearance-none block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-green-500 focus:border-green-500 sm:text-sm'
    }

    new_password = forms.CharField(
        widget=forms.PasswordInput(attrs=widget_attrs | {'placeholder': 'Masukkan password baru'}),
        label="Password Baru"
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs=widget_attrs | {'placeholder': 'Ulangi password baru'}),
        label="Ulangi Password"
    )
    
    # Method clean Anda sudah benar, tidak perlu diubah
    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('new_password')
        p2 = cleaned_data.get('confirm_password')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Password tidak cocok.")
        return cleaned_data

# ----- FORM EDIT PROFILE USER -----
# FORM EDIT USER
class EditUserForm(forms.ModelForm):
    default_attrs = {
        'class': 'w-full px-4 py-3 pl-10 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#039f18] focus:border-transparent transition-colors'
    }
        
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs=default_attrs | {
            'placeholder': 'Email',
            }),
    )

    full_name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nama Lengkap',
            }),
    )


    class Meta:
        model = User
        fields = ['full_name', 'email']

    def __init__(self, *args, **kwargs):
        instance = kwargs.get('instance')
        super().__init__(*args, **kwargs)

        if instance:
            self.fields['full_name'].initial = f"{instance.first_name} {instance.last_name}".strip()

    def save(self, commit=True):
        user = super().save(commit=False)

        full_name = self.cleaned_data.get('full_name', '').strip()
        name_parts = full_name.split(' ', 1) 
        user.first_name = name_parts[0] if name_parts else ''
        user.last_name = name_parts[1] if len(name_parts) > 1 else ''

        user.email = self.cleaned_data.get('email')
        
        if commit:
            user.save()
        return user

# FORM EDIT ProFILE ORANG TUA
class EditOrtuProfileForm(forms.ModelForm):
    nomor_hp = forms.CharField(
        label='Nomor HP Aktif',
        max_length=255,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Nomor HP Aktif',
            'class': "w-full px-4 py-3 pl-10 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#039f18] focus:border-transparent transition-colors"
        })
    )

    alamat = forms.CharField(
        label='Alamat Rumah',
        max_length=255,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'Alamat Rumah',
            'class': "w-full px-4 py-3 pl-10 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#039f18] focus:border-transparent transition-colors"
        })
    )

    class Meta:
        model = OrangTuaMurid
        fields = ['nomor_hp', 'alamat']

# ----- Form Guru -----
# FORM ADD GURU
class AddGuruForm(forms.ModelForm):
    default_attrs = {
        'class': "w-full px-4 py-3 pl-10 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#039f18] focus:border-transparent transition-colors"
    }

    nuptk = forms.CharField(
        label='NUPTK',
        max_length=16,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'NUPTK Guru',
            'type': 'text',  
            'inputmode': 'numeric', 
            'pattern': '[0-9]*',  
            'maxlength': '16',  
        }),
    )
    
    def clean_nuptk(self):
        data = self.cleaned_data['nuptk']
        if not data.isdigit():
            raise forms.ValidationError('NUPTK hanya boleh berupa angka.')
        if len(data) != 16:
            raise forms.ValidationError('NUPTK harus terdiri dari 16 digit angka.')
        return data

    full_name = forms.CharField(
        label='Nama Lengkap',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nama Lengkap Guru',
        }),
    )

    tempat_lahir = forms.CharField(
        label='Tempat Lahir',
        max_length=225,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Tempat Lahir Guru',
        }),
    )

    tanggal_lahir = forms.DateField(
        label='Tanggal Lahir',
        required=True,
        widget=forms.DateInput(attrs=default_attrs | {
            'type': 'date',
            
        }),
    )

    pendidikan_terakhir = forms.ChoiceField(
        label='Pendidikan Terakhir',
        choices=[('', '----------')] + list(ProfileGuru.PENDIDIKAN_CHOICES),
        required=True,
                error_messages={
            'required': 'Silakan pilih pendidikan terakhir.'
        },
        widget=forms.Select(attrs=default_attrs),
    )

    jabatan = forms.ChoiceField(
        label='Jabatan',
        choices=[('', '----------')] + list(ProfileGuru.JABATAN_CHOICES),
        required=True,
        error_messages={
            'required': 'Silakan pilih jabatan.'
        },
        widget=forms.Select(attrs=default_attrs),
    )

    email = forms.EmailField(
        label='Email',
        required=True,
        widget=forms.EmailInput(attrs=default_attrs | {
            'placeholder': 'Email Aktif Guru',
        }),
    )

    nomor_hp = forms.CharField(
        label='Nomor HP',
        max_length=13,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nomor HP Aktif Guru',
        }),
    )

    tmt = forms.DateField(
        label='TMT',
        required=True,
        widget=forms.DateInput(attrs=default_attrs | {
            'type': 'date',
        }),
    )

    username = forms.CharField(
        label='Username',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Username Baru Guru',
        }),
    )

    password = forms.CharField(
        label='Password',
        required=True,
        widget=forms.PasswordInput(attrs=default_attrs | {
            'placeholder': 'Password Baru Guru',
        }),
    )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = True  # Tandai sebagai staff (guru)

        full_name = self.cleaned_data['full_name']
        name_parts = full_name.strip().split(' ', 1)
        user.first_name = name_parts[0]
        user.last_name = name_parts[1] if len(name_parts) > 1 else ''

        user.email = self.cleaned_data['email']
        user.username = self.cleaned_data['username']
        user.set_password(self.cleaned_data['password'])

        if commit:
            user.save()
        return user

    class Meta:
        model = User
        fields = [
            'nuptk', 'full_name', 'tempat_lahir', 'tanggal_lahir',
            'nomor_hp', 'tmt', 'email', 'username', 'password'
        ]

# FORM EDIT GURU
class EditGuruForm(forms.ModelForm):
    default_attrs = {
        'class': "w-full px-4 py-3 pl-10 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#039f18] focus:border-transparent transition-colors"
    }

    full_name = forms.CharField(
        label='Nama Lengkap',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nama Lengkap Guru',
        }),
    )

    nuptk = forms.CharField(
        label='NUPTK',
        max_length=16,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'NUPTK Guru',
        }),
    )

    tempat_lahir = forms.CharField(
        label='Tempat Lahir',
        max_length=225,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Tempat Lahir Guru',
        }),
    )

    tanggal_lahir = forms.DateField(
        label='Tanggal Lahir',
        widget=forms.DateInput(attrs=default_attrs | {
            'type': 'date',
        }, format='%Y-%m-%d'),
        input_formats=['%Y-%m-%d'],
    )

    pendidikan_terakhir = forms.ChoiceField(
        label='Pendidikan Terakhir',
        choices=ProfileGuru.PENDIDIKAN_CHOICES,
        required=True,
        widget=forms.Select(attrs=default_attrs),
    )

    jabatan = forms.ChoiceField(
        label='Jabatan',
        choices=ProfileGuru.JABATAN_CHOICES,
        required=True,
        widget=forms.Select(attrs=default_attrs),
    )

    email = forms.EmailField(
        label='Email',
        required=True,
        widget=forms.EmailInput(attrs=default_attrs | {
            'placeholder': 'Email Aktif Guru',
        }),
    )

    nomor_hp = forms.CharField(
        label='Nomor HP',
        max_length=13,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nomor HP Aktif Guru',
        }),
    )

    tmt = forms.DateField(
        label='TMT',
        widget=forms.DateInput(attrs=default_attrs | {
            'type': 'date',
        }, format='%Y-%m-%d'),
        input_formats=['%Y-%m-%d'],
    )

    username = forms.CharField(
        label='Username',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Username Baru Guru',
        }),
    )

    class Meta:
        model = User
        fields = ['username', 'email']

    def clean_nomor_hp(self):
        no_hp = self.cleaned_data.get('nomor_hp')
        if no_hp and no_hp.startswith('0'):
            no_hp = '62' + no_hp[1:]
        return no_hp

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = True

        full_name = self.cleaned_data['full_name']
        parts = full_name.strip().split(' ', 1)
        user.first_name = parts[0]
        user.last_name = parts[1] if len(parts) > 1 else ''

        if commit:
            user.save()
        return user

# ----- Form Siswa -----
# FORM ADD SISWA
class AddSiswaForm(forms.ModelForm):
    default_attrs = {
        'class': "w-full px-4 py-3 pl-10 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#039f18] focus:border-transparent transition-colors"
    }

    nis = forms.CharField(
        label='NIS',
        max_length=5,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nomor Induk Siswa',
            'inputmode': 'numeric',
            'pattern': '[0-9]*',
            'maxlength': '5',
        }),
    )

    nisn = forms.CharField(
        label='NISN',
        max_length=10,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nomor Induk Siswa Nasional',
            'inputmode': 'numeric',
            'pattern': '[0-9]*',
            'maxlength': '10',
        }),
    )

    nama_lengkap = forms.CharField(
        label='Nama Lengkap',
        max_length=255,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nama Lengkap Siswa',
        }),
    )

    jenis_kelamin = forms.ChoiceField(
        label='Jenis Kelamin',
        choices=[('', '----------'), ('Laki-laki', 'Laki-laki'), ('Perempuan', 'Perempuan')],
        widget=forms.Select(attrs=default_attrs),
    )

    tempat_lahir = forms.CharField(
        label='Tempat Lahir',
        max_length=255,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Tempat Lahir Siswa',
        }),
    )

    tanggal_lahir = forms.DateField(
        label='Tanggal Lahir',
        widget=forms.DateInput(attrs=default_attrs | {
            'type': 'date',
        }),
    )

    nama_orang_tua = forms.CharField(
        label='Nama Orang Tua',
        max_length=255,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nama Orang Tua/Wali',
        }),
    )

    alamat = forms.CharField(
        label='Alamat',
        max_length=255,
        widget=forms.Textarea(attrs=default_attrs | {
            'placeholder': 'Alamat Lengkap',
            'rows': 3,
        }),
    )

    no_hp_ortu = forms.CharField(
        label='Nomor HP Orang Tua',
        max_length=14,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nomor HP Orang Tua/Wali',
            'inputmode': 'numeric',
            'pattern': '[0-9]*',
            'maxlength': '14',
        }),
    )

    kelas = forms.ModelChoiceField(
        label='Kelas',
        queryset=None,  # akan diset di __init__
        empty_label="Pilih Kelas",
        widget=forms.Select(attrs=default_attrs),
    )

    tanggal_masuk = forms.DateField(
        label='Tanggal Masuk',
        widget=forms.DateInput(attrs=default_attrs | {
            'type': 'date',
        }),
    )

    foto = forms.ImageField(
        label='Foto Siswa',
        required=False,
        widget=forms.ClearableFileInput(attrs=default_attrs),
    )

    status = forms.ChoiceField(
        label='Status',
        choices=[('', '----------'), ('Aktif', 'Aktif'), ('Tidak Aktif', 'Tidak Aktif')],
        widget=forms.Select(attrs=default_attrs),
    )

    class Meta:
        model = DataSiswa
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['kelas'].queryset = Kelas.objects.all()  # Set queryset di sini

# FORM EDIT SISWA
class EditSiswaForm(forms.ModelForm):
    default_attrs = {
        'class': "w-full px-4 py-3 pl-10 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#039f18] focus:border-transparent transition-colors"
    }

    nis = forms.CharField(
        label='NIS',
        max_length=5,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nomor Induk Siswa',
            'inputmode': 'numeric',
            'pattern': '[0-9]*',
            'maxlength': '5',
        }),
    )

    nisn = forms.CharField(
        label='NISN',
        max_length=10,
        required=True,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nomor Induk Siswa Nasional',
            'inputmode': 'numeric',
            'pattern': '[0-9]*',
            'maxlength': '10',
        }),
    )

    nama_lengkap = forms.CharField(
        label='Nama Lengkap',
        max_length=255,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nama Lengkap Siswa',
        }),
    )

    jenis_kelamin = forms.ChoiceField(
        label='Jenis Kelamin',
        choices=[('Laki-laki', 'Laki-laki'), ('Perempuan', 'Perempuan')],
        widget=forms.Select(attrs=default_attrs),
    )

    tempat_lahir = forms.CharField(
        label='Tempat Lahir',
        max_length=255,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Tempat Lahir Siswa',
        }),
    )

    tanggal_lahir = forms.DateField(
        label='Tanggal Lahir',
        widget=forms.DateInput(attrs=default_attrs | {
            'type': 'date',
        }, format='%Y-%m-%d'),
        input_formats=['%Y-%m-%d'],
    )

    nama_orang_tua = forms.CharField(
        label='Nama Orang Tua',
        max_length=255,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nama Orang Tua/Wali',
        }),
    )

    alamat = forms.CharField(
        label='Alamat',
        max_length=255,
        widget=forms.Textarea(attrs=default_attrs | {
            'placeholder': 'Alamat Lengkap',
            'rows': 3,
        }),
    )

    no_hp_ortu = forms.CharField(
        label='Nomor HP Orang Tua',
        max_length=14,
        widget=forms.TextInput(attrs=default_attrs | {
            'placeholder': 'Nomor HP Aktif Orang Tua/Wali',
            'inputmode': 'numeric',
            'pattern': '[0-9]*',
            'maxlength': '14',
        }),
    )

    kelas = forms.ModelChoiceField(
        label='Kelas',
        queryset=Kelas.objects.all(),
        empty_label="Pilih Kelas",
        widget=forms.Select(attrs=default_attrs),
    )

    tanggal_masuk = forms.DateField(
        label='Tanggal Masuk',
        widget=forms.DateInput(attrs=default_attrs | {
            'type': 'date',
        }, format='%Y-%m-%d'),
        input_formats=['%Y-%m-%d'],
    )

    foto = forms.ImageField(
        label='Foto Siswa',
        required=False,
        widget=forms.ClearableFileInput(attrs=default_attrs),
    )

    status = forms.ChoiceField(
        label='Status',
        choices=[('Aktif', 'Aktif'), ('Tidak Aktif', 'Tidak Aktif')],
        widget=forms.Select(attrs=default_attrs),
    )

    class Meta:
        model = DataSiswa
        fields = [
            'nis', 'nisn', 'nama_lengkap', 'jenis_kelamin', 'tempat_lahir', 'tanggal_lahir',
            'nama_orang_tua', 'alamat', 'no_hp_ortu', 'kelas',
            'tanggal_masuk', 'foto', 'status'
        ]

    def clean_no_hp_ortu(self):
        no_hp = self.cleaned_data.get('no_hp_ortu')
        if no_hp and no_hp.startswith('0'):
            no_hp = '62' + no_hp[1:]
        return no_hp

# ----- Form Wali Kelas -----
# FORM WALI KELAS
class EditWaliKelasForm(forms.ModelForm):
    wali_kelas = forms.ModelChoiceField(
        label='Wali Kelas',
        queryset=User.objects.filter(is_staff=True).order_by('first_name'),
        required=False,
        empty_label="Pilih Wali Kelas",
        widget=forms.Select(attrs={
            'class': "w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#039f18] focus:border-transparent transition-colors"
        }),
    )

    class Meta:
        model = Kelas
        fields = ['wali_kelas']

# ------------------------------------------------------
# FORM INPUT PENGUMUMAN
class PengumumanForm(forms.ModelForm):
    default_attrs = {
        'class': 'mt-1 shadow-sm rounded-md w-full px-3 py-2 border border-gray-300 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500'
    }

    tipe = forms.ChoiceField(
        choices=Pengumuman.TIPE_CHOICES,
        label='Tipe Pengumuman',
        required=True,
        widget=forms.Select(attrs=default_attrs | {
            'placeholder': 'Pilih tipe Pengumuman',
        })
    )

    subjek = forms.CharField(
        label='Subjek',
        required=True,
        widget=forms.TextInput(attrs=default_attrs |{
            'placeholder': 'Masukkan subjek Pengumuman',
        })
    )

    deskripsi = forms.CharField(
        label='Deskripsi',
        required=True,
        widget=forms.Textarea(attrs=default_attrs |{
            'rows': 4,
            'placeholder': 'Masukkan deskripsi Pengumuman',
        })
    )

    file_surat = forms.FileField(
        label='File Surat',
        required=False,
        widget=forms.ClearableFileInput(attrs=default_attrs |{
            'accept': '.pdf,.doc,.docx',
        }),
        help_text='PDF, DOC, atau DOCX hingga 10MB'
    )

    class Meta:
        model = Pengumuman
        fields = ['tipe', 'subjek', 'deskripsi', 'file_surat']

    def clean_file_surat(self):
        file = self.cleaned_data.get('file_surat', False)
        if file:
            # Cek ukuran file (10MB = 10*1024*1024 bytes)
            if file.size > 10 * 1024 * 1024:
                raise ValidationError("Ukuran file maksimal 10MB.")

            # Cek ekstensi file
            valid_extensions = ['.pdf', '.doc', '.docx']
            import os
            ext = os.path.splitext(file.name)[1].lower()
            if ext not in valid_extensions:
                raise ValidationError("Format file harus PDF, DOC, atau DOCX.")
        
        return file

