from django.contrib import admin
from siakad.models import *

# Register your models here.
class ProfileGuruAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'nuptk', 'tempat_lahir', 'tanggal_lahir',
        'pendidikan_terakhir', 'nomor_hp', 'jabatan', 'tmt'
    ]
    list_filter = [
        'jabatan', 'pendidikan_terakhir', 'tmt'
    ]
    search_fields = [
        'user__username', 'nuptk', 'tempat_lahir',
        'tanggal_lahir', 'pendidikan_terakhir', 'nomor_hp', 'jabatan'
    ]

class KelasAdmin(admin.ModelAdmin):
    list_display = ['nama_kelas', 'wali_kelas']
    search_fields = ['nama_kelas', 'wali_kelas__username'] 
    list_filter = ['wali_kelas']

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "wali_kelas": 
            kwargs["queryset"] = User.objects.filter(profileguru__jabatan='Guru')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
  
class DataSiswaAdmin(admin.ModelAdmin):
    list_display = ('nis', 'nama_lengkap', 'kelas', 'status', 'no_hp_ortu', 'tanggal_masuk')
    list_filter = ('kelas', 'status', 'jenis_kelamin', 'tanggal_masuk')
    search_fields = ('nis', 'nisn', 'nama_lengkap', 'nama_orang_tua', 'no_hp_ortu')

class OrangTuaMuridAdmin(admin.ModelAdmin):
    list_display = ('user', 'nomor_hp', 'siswa', 'alamat')
    list_filter = ('siswa__kelas', )
    search_fields = ('user__username', 'nomor_hp', 'siswa__nama_lengkap')


admin.site.register(OrangTuaMurid, OrangTuaMuridAdmin)
admin.site.register(ProfileGuru, ProfileGuruAdmin)
admin.site.register(Kelas, KelasAdmin)
admin.site.register(DataSiswa, DataSiswaAdmin)
admin.site.register(Pengumuman)
# admin.site.register(OTP)