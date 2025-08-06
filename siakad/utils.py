from django.core.mail import send_mail
from datetime import date, timedelta
from .models import OTP, Periode
import random

def generate_otp(user):
    code = random.randint(100000, 999999)
    OTP.objects.create(user=user, code=code, is_used=False)
    return code

def send_otp_via_email(user, code):
    subject = 'Kode OTP Login Anda'
    message = f'Halo {user.username},\n\nKode OTP Anda adalah: {code}\nKode ini berlaku selama 5 menit.'
    from_email = 'noreply@securelogin.com'  # pastikan ini cocok dengan SMTP config kamu
    recipient_list = [user.email]
    send_mail(subject, message, from_email, recipient_list)

# Generate Otomatis Periode Perkembangan Mingguan
def generate_periode_mingguan():
    today = date.today()

    existing = Periode.objects.filter(tanggal_mulai__lte=today, tanggal_selesai__gte=today).first()

    if not existing:
        start_of_week = today - timedelta(days=today.weekday())  # Senin
        end_of_week = start_of_week + timedelta(days=6)  # Minggu

        minggu_str = f"{start_of_week.strftime('%d %b')} - {end_of_week.strftime('%d %b %Y')}"

        Periode.objects.create(
            minggu=minggu_str,
            tanggal_mulai=start_of_week,
            tanggal_selesai=end_of_week
        )
