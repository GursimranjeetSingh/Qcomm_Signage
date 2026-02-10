from django.urls import include, path
from django.contrib import admin
from api.views import *
from rest_framework.routers import SimpleRouter
from alerts import settings
from django.conf.urls.static import static

# from main.client.urls import router as client_router
# from main.app.urls import router as app_router
from main.web.urls import router as web_router
# from main.manual_client.urls import router as manual_client_router

from main.web_signage.urls import router as web_signage_router
from main.screen.urls import router as screen_router

from main.signage_v2.urls import router as signage_v2_router

# from main.Integrations.urls import router as integrations_router



urlpatterns = [
    path('', include(web_router.urls),name='web side urls'),
    # path('', include(client_router.urls),name='client side urls'),
    # path('app/', include(app_router.urls),name='app side urls'),
    # path('manual_client/', include(manual_client_router.urls),name='manual client side urls'),

    path('', include(web_signage_router.urls),name='web signage side urls'),
    path('', include(screen_router.urls),name='screen side urls'),

    path('signage/', include(signage_v2_router.urls),name='signage v2 side urls'),

    # path('intozi/', include(integrations_router.urls),name='integration side urls'),
    
    path('vmMRFvLhAd/', admin.site.urls),
    
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)+ static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
