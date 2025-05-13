from rest_framework.viewsets import ViewSet,ModelViewSet
from rest_framework.response import Response
from api.models import *
from utility.signage_utility_functions import *
from .serializers import *
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import AccessToken
import sys
import json
from rest_framework.decorators import action

from django.db.models import Q
from rest_framework.permissions import IsAuthenticated

        
import uuid
class GenerateRandomUUIDForSignageDeviceViewSet(ViewSet):
    def create(self, request, *args, **kwargs):
        try:
            while True:
                uid=uuid.uuid4().hex[:6]
                is_available=DigitialSignageUsers.objects.filter(unique_code=uid).exists()
                if is_available==False:
                    break
                # Fetch default settings (get first instance)
            default_settings = DefaultSettings.objects.first()
            signage_background_url = ""
            if default_settings and default_settings.signage_default_background_image:
                signage_background_url = request.build_absolute_uri(default_settings.signage_default_background_image.url)
            data={
                'status': True,
                'message': 'Unique Code Generated Successfully',
                'uid': uid,
                'signage_default_background_image': signage_background_url
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)