from rest_framework_simplejwt.tokens import AccessToken
import uuid
from main.Integrations.serializers import *
from rest_framework.viewsets import ModelViewSet,ViewSet
from rest_framework.response import Response
from utility.utility_functions import *
import math
import json
from api.models import *
from rest_framework.decorators import action
import sys
from django.db.models import Q
from alerts.settings import BASE_DIR
from datetime import datetime, timedelta
from main.web.views import token_refresh
from .intozi_integration_utilities import send_cctv_alerts,send_security_alerts



class CctvAlertsViewSet(ModelViewSet):
    queryset = CctvAlerts.objects.all()
    serializer_class = CctvAlertsSerializer
    def create(self, request):
        try:
            # id=request.data.get('id')
            data = request.data
            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            data = serializer.data
            id=data['id']
            admin_user_id=Publishers.objects.filter(id=1)
            if admin_user_id.exists():
                admin_user_id=admin_user_id.first().user.id
            else:
                admin_user_id=None
            return Response(send_cctv_alerts(id,request,admin_user_id))
            data={
                'status': 'True',
                'message': 'Cctv Alert Created Successfully',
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
        
    def list(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            count=queryset.count()
            queryset= self.paginate_queryset(queryset)
            serializer = self.get_serializer(queryset, many=True)
            data={
                'status': 'True',
                'count': count,
                'message': 'Cctv Alert Fetched Successfully',
                'data': serializer.data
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
        



class IntegrationAlertsViewSet(ModelViewSet):
    queryset = Integration.objects.all()
    serializer_class = IntegrationSerializer



    def list(self, request, *args, **kwargs):
        try:
            queryset, created = Integration.objects.get_or_create(id=1)
            serializer = IntegrationSerializer(queryset)
            data={
                'status': True,
                'message': 'Integration Alert Fetched Successfully',
                'data': serializer.data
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
    def create(self, request):
        try:
            data = request.data
            queryset = self.get_queryset().get(id=1)
            serializer = IntegrationSerializer(queryset , data=data, partial=True)
            if serializer.is_valid():
                serializer.save()
                data={
                    'status': True,
                    'token' : token_refresh(request),
                    'message': 'Integration Alert Created Successfully',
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
        

class SecurityAlertsViewSet(ViewSet):
    def create(self, request):
        try:
            # id=request.data.get('id')
            data = request.data
            id=data['id']
            body=data['body']
            admin_user_id=Publishers.objects.filter(id=1)
            if admin_user_id.exists():
                admin_user_id=admin_user_id.first().user.id
            else:
                admin_user_id=None
            return Response(send_security_alerts(body,request,admin_user_id))
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        
    def list(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            count=queryset.count()
            queryset= self.paginate_queryset(queryset)
            serializer = self.get_serializer(queryset, many=True)
            data={
                'status': 'True',
                'count': count,
                'message': 'Cctv Alert Fetched Successfully',
                'data': serializer.data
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