from rest_framework.routers import SimpleRouter
from .views import *

router=SimpleRouter()
router.register(r'uuid',GenerateRandomUUIDForSignageDeviceViewSet,'uuid')