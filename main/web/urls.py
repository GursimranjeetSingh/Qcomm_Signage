from rest_framework.routers import SimpleRouter
from .views import *

router=SimpleRouter()

router.register(r'policies',PoliciesViewSet)
router.register(r'publishers',PublishersViewSet)
router.register(r'settings',SettingsViewSet)
router.register(r'default_settings',DefaultSettingsViewSet)
router.register(r'alert_language_settings',AlertLanguagesViewSet)

router.register(r'reports',ReportsViewSet)


router.register(r'main_logs',MainLogsViewSet,'main_logs')


router.register(r'login',LoginViewSet,'login')
router.register(r'logout',LogoutViewSet,'logout')

router.register(r'info',Info,'info')
