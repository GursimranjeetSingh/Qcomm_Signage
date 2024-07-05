from django.contrib import admin

# Register your models here.

from .models import *

admin.site.register(Local_Groups)
admin.site.register(Local_OU)
admin.site.register(Local_Users)
admin.site.register(AlertSkins)
admin.site.register(AlertsDataBase)
admin.site.register(PopupAlert)
admin.site.register(AlertsForUser)
admin.site.register(ClientsList)
admin.site.register(AD_Users)
admin.site.register(AD_OU)
admin.site.register(AD_Groups)
admin.site.register(Synchronization)
admin.site.register(PostponeAlerts)
admin.site.register(LockscreenAlert)
admin.site.register(OTPModel)
admin.site.register(WallpaperAlert)
admin.site.register(Survey)