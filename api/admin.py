from django.contrib import admin

# Register your models here.

from .models import *





admin.site.register(AlertSkins)

admin.site.register(Schedule)
admin.site.register(PopupAlert)

admin.site.register(TickerAlert)
admin.site.register(RsvpAlert)
admin.site.register(VideoAlert)
admin.site.register(Synchronization)
admin.site.register(AD_OU)
admin.site.register(AD_Users)
admin.site.register(AD_Groups)
admin.site.register(Local_Company_Branch)
admin.site.register(Local_OU)
admin.site.register(Local_Groups)
admin.site.register(Local_Users)

admin.site.register(ImportLocalUsers)
admin.site.register(LocalImport)
admin.site.register(WallpaperAlert)

admin.site.register(LockscreenAlert)

admin.site.register(ScreenSaverAlert)

admin.site.register(Survey)

admin.site.register(AlertsDataBase)

admin.site.register(ImageDatabase)

admin.site.register(VideoDatabase)
admin.site.register(Policies)
admin.site.register(Publishers)

admin.site.register(Settings)
admin.site.register(DefaultSettings)
admin.site.register(AlertLanguages)
admin.site.register(AdminProfile)
admin.site.register(ColorCode)
admin.site.register(EmergencyPopup)

admin.site.register(EmergencyTicker)

admin.site.register(DummyModel)
admin.site.register(Subscriptions)
admin.site.register(Templates)
admin.site.register(Client)
admin.site.register(ClientsList)
admin.site.register(AlertsForUser)
admin.site.register(PostponeAlerts)
admin.site.register(OTPModel)
admin.site.register(GridContent)
admin.site.register(Grid)
admin.site.register(DeviceGroup)
admin.site.register(DigitialSignageUsers)
admin.site.register(ScrollerMedia)
admin.site.register(ContentSchedule)
admin.site.register(CustomAlert)
admin.site.register(ContentPlaylist)
admin.site.register(ScreenContentHistory)
admin.site.register(ScreensInactivityPeriod)