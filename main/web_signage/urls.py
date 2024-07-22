from rest_framework.routers import SimpleRouter
from .views import *

router=SimpleRouter()
# router.register(r'login',LoginViewSet,'login')
# router.register(r'logout',LogoutViewSet,'logout')



router.register(r'digital_signage',DigitialSignageViewSet)
router.register(r'scoller_media',ScrollerMediaViewSet)
router.register(r'device_groups',DeviceGroupViewSet)
router.register(r'video_stream',VideoStreamViewSet,'video_stream')
router.register(r'playlist',PlaylistViewPage,'playlist')
router.register(r'weather',WeatherWidgetViewSet,'weather')
# router.register(r'publisher',PublisherViewSet,'publisher')
# router.register(r'policy',PoliciesViewSet,'policy')
router.register(r'widget',WidgetViewSet,'widget')
# router.register(r'info',Info,'info')
