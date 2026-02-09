from rest_framework.routers import SimpleRouter
from .views import *

router=SimpleRouter()

router.register(r'media_upload',MediaDatabaseViewPage)
# router.register(r'app',AppViewSet)
router.register(r'layout',LayoutViewSet)




