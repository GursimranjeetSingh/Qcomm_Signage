from rest_framework.routers import SimpleRouter
from .views import *


router=SimpleRouter()

router.register('cctv',CctvAlertsViewSet,basename='cctv')
router.register('integration',IntegrationAlertsViewSet,basename='integration')
router.register('securityintegration',SecurityAlertsViewSet,basename='securityintegration')