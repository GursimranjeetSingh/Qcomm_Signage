import time
from timeit import repeat
from rest_framework import renderers
from datetime import datetime, timedelta
import sys
import json
import uuid 
import os
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet , ViewSet
from rest_framework.response import Response
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import AccessToken
from alerts import settings
from api.models import *
from .serializers import *
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from alerts.settings import BASE_DIR, get_org_tree, set_org_tree
from ldap3 import Server, Connection, ALL, SUBTREE, ALL_ATTRIBUTES, Tls
from utility.background_tasks import create_alert,set_available_alerts_in_alerts_for_users_boolean_list,run_sync, schedule_alert_initiater, send_mail, send_message, send_voice_call, expire_alerts, make_user_online, update_alerts_for_user_table
from functools import reduce
import operator
from django.db.models import Q
from django.utils import timezone
from django.core.cache import cache
from utility.access_control_list_dummy_data import positive_data, negative_data, positive_data_modified
from rest_framework import pagination
import math
from pathlib import Path
import shutil
import requests
import smtplib
import jwt
import clicksend_client
from clicksend_client import VoiceMessage
from utility.utility_functions import *

from main.web.views import major, laksjd






from logging import getLogger

logger = getLogger(__name__)






LDAP_SERVER = "ldap://qcomm.lan"
BIND_USER = "Administrator@qcomm.lan"
BIND_PASSWORD = "~!Q2w3e0987"
BASE_DN = "DC=qcomm,DC=lan"


# class LDAPAuthViewSet(ViewSet):
#     def create(self, request):
#         username = request.data.get("username")
#         password = request.data.get("password")

#         if not username or not password:
#             return Response(
#                 {"status": False,
#                 "message": "Username and password are required."}
#             )

#         try:
#             server = Server(LDAP_SERVER, get_info=ALL)

#             # First bind with admin to search for the user's DN
#             conn = Connection(server, user=BIND_USER, password=BIND_PASSWORD,auto_bind=True)

#             search_filter = f"(sAMAccountName={username})"
#             conn.search(
#                 search_base=BASE_DN,
#                 search_filter=search_filter,
#                 search_scope=SUBTREE,
#                 attributes=["distinguishedName"]
#             )

#             if not conn.entries:
#                 return Response({"status": False, 
#                                  "message": "User not found in LDAP."})

#             user_dn = conn.entries[0].distinguishedName.value

#             # Now try to bind with the user's DN and password
#             user_conn = Connection(server, user=user_dn, password=password, authentication='SIMPLE')

#             if user_conn.bind():
#                 # Create/get Django user
#                 django_username = f"{username}_aduser"
#                 user= User.objects.create(username=django_username)


#                 # Generate JWT token
#                 token = AccessToken.for_user(user)

#                 return Response({
#                     "status": True,
#                     "token": str(token),
#                     "username": django_username
#                 })
#             else:
#                 return Response({"status": False, 
#                                  "message": "Invalid credentials."})

#         except Exception as e:
#             return Response({"status": False,
#                             "message": str(e)})



# class LoginViewSet(ViewSet):
#     def create(self, request, *args, **kwargs):
#         try:
#             username=request.data['username']
#             password=request.data['password']
#             device_id=request.data['device_id']
#             use_ad_auth=request.data.get('ad_user',False)
#             if use_ad_auth:
#                 server = Server(LDAP_SERVER, get_info=ALL)

#                 # First bind with admin to search for the user's DN
#                 conn = Connection(server, user=BIND_USER, password=BIND_PASSWORD,auto_bind=True)

#                 search_filter = f"(sAMAccountName={username})"
#                 conn.search(
#                     search_base=BASE_DN,
#                     search_filter=search_filter,
#                     search_scope=SUBTREE,
#                     attributes=["distinguishedName"]
#                 )

#                 if not conn.entries:
#                     return Response({"status": False, 
#                                     "message": "User not found in LDAP."})

#                 user_dn = conn.entries[0].distinguishedName.value

#                 # Now try to bind with the user's DN and password
#                 user_conn = Connection(server, user=user_dn, password=password, authentication='SIMPLE')

#                 if user_conn.bind():
#                     # Create/get Django user
#                     django_username = f"{username}_aduser"
#                     user= User.objects.get_or_create(username=django_username)
#             else:
#                 # check if user exists in local database
#                 user_exists=User.objects.filter(username=username).exists()
#                 if not user_exists:
#                     return Response({'status':False,'message':'User does not exist in local database.'})
                
#                 #check password
#                 user=User.objects.get(username=username)
#                 if not user.check_password(password):
#                     return Response({'status':False,'message':'Password is incorrect.'})
#                 #update device id
#                 local_user=Local_Users.objects.filter(username=username).exists()
#                 if not local_user:
#                     return Response({'status':False,'message':'User does not exist in local database.'})
                
#                 local_user=Local_Users.objects.get(username=username)
#                 local_user.device_id=device_id
#                 local_user.save()
                
#             #generate token
#             token=AccessToken.for_user(user)
#             data={
#                 'status':True,
#                 'message':'Login successful.',
#                 'token':str(token),
#                 'username':username
#             }
#             return Response(data)
#         except Exception as e:
#             data={
#                 'status':False,
#                 'message':'Something went wrong.',
#                 'error': str(e),
#                 'line_no': sys.exc_info()[-1].tb_lineno
#             }
#             logger.error(data)
#             return Response(data)



class LoginViewSet(ViewSet):
    def create(self, request, *args, **kwargs):
        try:
            
            username = request.data['username']
            password = request.data['password']
            device_id = request.data['device_id']
            use_ad_auth = request.data.get('use_ad_auth', False)

            if use_ad_auth == True or use_ad_auth == 'true':
                server = Server(LDAP_SERVER, get_info=ALL)
                conn = Connection(server, user=BIND_USER, password=BIND_PASSWORD, auto_bind=True)

                conn.search(
                    search_base=BASE_DN,
                    search_filter=f"(sAMAccountName={username})",
                    search_scope=SUBTREE,
                    attributes=["distinguishedName"]
                )

                if not conn.entries:
                    return Response({"status": False, "message": "User not found in LDAP."})

                user_dn = conn.entries[0].distinguishedName.value
                user_conn = Connection(server, user=user_dn, password=password, authentication='SIMPLE')

                if user_conn.bind():
                    django_username = f"{username}_aduser"
                    user, _ = User.objects.get_or_create(username=django_username)

            else:
                # check if user exists in local database
                user_exists=User.objects.filter(username=username).exists()
                if not user_exists:
                    return Response({'status':False,'message':'User does not exist in local database.'})
                
                #check password
                user=User.objects.get(username=username)
                if not user.check_password(password):
                    return Response({'status':False,'message':'Password is incorrect.'})
                #update device id
                local_user=Local_Users.objects.filter(username=username).exists()
                if not local_user:
                    return Response({'status':False,'message':'User does not exist in local database.'})
                
                local_user=Local_Users.objects.get(username=username)
                local_user.device_id=device_id
                local_user.save()
                
            #generate token
            token=AccessToken.for_user(user)
            return Response({
                'status': True,
                'message': 'Login successful.',
                'token': str(token),
                'username': username
            })

        except Exception as e:
            error_data = {
                'status': False,
                'message': 'Something went wrong.',
                'error': str(e),
                'line_no': sys.exc_info()[-1].tb_lineno
            }
            logger.error(error_data)
            return Response(error_data)

        

class LogoutViewSet(ViewSet):
    def create(self, request, *args, **kwargs):
        try:

            local_user=Local_Users.objects.filter(user=request.user).exists()
            if not local_user:
                return Response({'status':False,'message':'User does not exist in local database.'})
            
            local_user=Local_Users.objects.get(user=request.user)
            local_user.device_id=''
            local_user.save()

            data={
                'status':True,
                'message':'Logout successful.',
                
            }
            return Response(data)
        except Exception as e:
            data={
                'status':False,
                'error': str(e),
                'message':'Something went wrong.'
            }
            logger.error(data)
            return Response(data)
        


    
class ClientPollingViewSet(ViewSet):

    def create(self, request):
        try:
            logon_name=request.user.username
            if logon_name.endswith('_aduser'):
                logon_name = logon_name[:-7]
                ad_user=AD_Users.objects.get(username=logon_name)
                unobtrusive_mode=ad_user.unobtrusive_mode
            else:
                local_user=Local_Users.objects.get(username=logon_name)
                unobtrusive_mode=local_user.unobtrusive_mode

            polling_time=100
            if Settings.objects.filter(id=1).exists():
                polling_time=Settings.objects.get(id=1).client_polling_interval
            

            if logon_name==None:
                data={
                    'status': False,
                    'message': 'Logon Name or Machine Name not provided',
                    'token':request.auth,
                    'logon_name':logon_name,
                    'polling_time':polling_time,
                }
                return Response(data)
            
            if logon_name.endswith('$'):
                return Response({'status': False, 'message': 'Machine name provided instead of logon name'})
            

            client=ClientsList.objects.filter(logon_name=logon_name).values_list("id", "has_alert","last_online_time")
            if len(client)>0:

                id_has_alert=client[0]
                id=id_has_alert[0]
                has_alert=id_has_alert[1]
                last_online_time=id_has_alert[2]


                if last_online_time==None or timezone.localtime(timezone.now())-last_online_time>timedelta(minutes=4):
                    ClientsList.objects.filter(id=id).update(last_online_time=timezone.localtime(timezone.now()))
                
        
            else:
                client=ClientsList.objects.create(logon_name=logon_name,last_online_time=timezone.localtime(timezone.now()))
                client.save()
            

            # #checking postpone_alerts
            # postpone_alerts=PostponeAlerts.objects.filter(username=logon_name,postpone_upto__lte=timezone.localtime(timezone.now()))
            # if len(postpone_alerts)>0:
            #     alert_id=postpone_alerts[0].alert_id
            #     postpone_alerts[0].delete()
            #     queryset=AlertsDataBase.objects.filter(id=alert_id)

            # else:
            #     queryset=AlertsDataBase.objects.filter(status__icontains='Distributing',approved_status='Approved')
            #     queryset=queryset.filter(Q(eligible_users_list__contains='-'+logon_name+'-') | Q(eligible_users_list__contains='-'+'Mobile Device'+'-') | Q(broadcast=True)).exclude(displayed_users_list__contains='-'+logon_name+'-'+'Mobile Device'+'-')
            #     queryset=queryset.filter(Q(once_start_date=None,once_end_date=None) | Q(once_start_date__lte=timezone.localtime(timezone.now()),once_end_date__gte=timezone.localtime(timezone.now())))

            count=''

            queryset=AlertsDataBase.objects.filter(status__icontains='Distributing',approved_status='Approved')
            queryset=queryset.filter(Q(eligible_users_list__contains='-'+logon_name+'-') | Q(eligible_users_list__contains='-'+'Mobile Device'+'-') | Q(broadcast=True)).exclude(displayed_users_list__contains='-'+logon_name+'-'+'Mobile Device'+'-')
            queryset=queryset.filter(Q(once_start_date=None,once_end_date=None) | Q(once_start_date__lte=timezone.localtime(timezone.now()),once_end_date__gte=timezone.localtime(timezone.now())))
            data_to_send=[]

            postpone_alert_exists=PostponeAlerts.objects.filter(username=logon_name).exists()

            if len(queryset)==0 and not postpone_alert_exists:
                ClientsList.objects.filter(logon_name=logon_name).update(has_alert_mobile=False)
                AlertsForUser.objects.filter(username=logon_name).update(alert_id_list='[]')
                data={
                    'status': False,
                    'message': 'No Alerts',
                    'polling_time':polling_time,
                    # 'alerts_to_stop': alerts_to_stop
                }
                return Response(data)
            
            if len(queryset)==0:
                data={
                    'status': False,
                    'message': 'No Alerts',
                    'polling_time':polling_time,
                    # 'alerts_to_stop': alerts_to_stop
                }
                return Response(data)
            

            alert_ids=[]
            for item in queryset:
                alert_ids.append(item.id)
                count=str(item.id)

                if item.popup_alert:
                    serializer=PopupAlertFullSerializerForClient(item.popup_alert,context={'request': request})
                    serializer_data=serializer.data
                    
                    if serializer_data['high_priority']==False:
                        if unobtrusive_mode==True:
                            continue
                    
                    if item.popup_alert.scheduled_data==None or item.popup_alert.scheduled_data=='null':
                        pass
                    else:
                        if item.popup_alert.scheduled_data.enabled:
                            if item.popup_alert.scheduled_data.schedule_choice=='once':
                                if item.popup_alert.scheduled_data.once_start_date and item.popup_alert.scheduled_data.once_end_date:
                                    if item.popup_alert.scheduled_data.once_start_date>timezone.localtime(timezone.now()):
                                        continue
                                    if item.popup_alert.scheduled_data.once_end_date<timezone.localtime(timezone.now()):
                                        continue
                                else:
                                    continue

                    # serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),'Mobile Device')+'''<style>
                    # body {
                    #     margin:0px;
                    #     }                                                                                                                                                             
                    # </style>'''+serializer_data['html']
                
                elif item.ticker_alert:
                    
                    serializer=TickerAlertFullForClientSerializer(item.ticker_alert,context={'request': request})
                    serializer_data=serializer.data
                    if serializer_data['high_priority']==False:
                        if unobtrusive_mode==True:
                            continue
                    
                    if item.ticker_alert.scheduled_data==None or item.ticker_alert.scheduled_data=='null':
                        pass
                    else:
                        if item.ticker_alert.scheduled_data.enabled:
                            if item.ticker_alert.scheduled_data.schedule_choice=='once':
                                if item.ticker_alert.scheduled_data.once_start_date and item.ticker_alert.scheduled_data.once_end_date:
                                    if item.ticker_alert.scheduled_data.once_start_date>timezone.localtime(timezone.now()):
                                        continue
                                    if item.ticker_alert.scheduled_data.once_end_date<timezone.localtime(timezone.now()):
                                        continue
                                else:
                                    continue

                    # serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),'Mobile Device')+'''<style>
                    # body {
                    #     margin:0px;
                    #     }                                                                                                                                                        
                    # </style>'''+serializer_data['html']
                    
                elif item.rsvp_alert:
                    
                    serializer=RsvpAlertFullForClientSerializer(item.rsvp_alert,context={'request': request})
                    serializer_data=serializer.data
                    if serializer_data['high_priority']==False:
                        if unobtrusive_mode==True:
                            continue

                    if item.rsvp_alert.scheduled_data==None or item.rsvp_alert.scheduled_data=='null':
                        pass
                    else:
                        if item.rsvp_alert.scheduled_data.enabled:
                            if item.rsvp_alert.scheduled_data.schedule_choice=='once':
                                if item.rsvp_alert.scheduled_data.once_start_date and item.rsvp_alert.scheduled_data.once_end_date:
                                    if item.rsvp_alert.scheduled_data.once_start_date>timezone.localtime(timezone.now()):
                                        continue
                                    if item.rsvp_alert.scheduled_data.once_end_date<timezone.localtime(timezone.now()):
                                        continue
                                else:
                                    continue
                                    
                    # serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),'Mobile Device')+'''<style>
                    # body {
                    #     margin:0px;
                    #     }                                                                                                                                                        
                    # </style>'''+serializer_data['html']
                    
                elif item.survey_alert:
                    
                    serializer=SurveyAlertFullForClientSerializer(item.survey_alert,context={'request': request})
                    serializer_data=serializer.data
                    if item.survey_alert.scheduled==True:
                        if item.survey_alert.schedule_start_date and item.survey_alert.schedule_end_date:
                            if item.survey_alert.schedule_start_date>timezone.localtime(timezone.now()):
                                continue
                            if item.survey_alert.schedule_end_date<timezone.localtime(timezone.now()):
                                continue

                    # serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),'Mobile Device')+serializer_data['html']

                elif item.video_alert:
                    
                    serializer=VideoAlertForClientSerializer(item.video_alert,context={'request': request})
                    serializer_data=serializer.data
                    if serializer_data['high_priority']==False:
                        if unobtrusive_mode==True:
                            continue
                    serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),'Mobile Device')+'''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                        
                    </style>'''+serializer_data['html']
                
                serializer_data['alert_id']=item.id
                data={
                    'alert_id': item.id,
                    'alert_details': serializer_data,
                    }
                count=data
                data_to_send.append(data)


                if len(data_to_send)>0:
                    break

            
            
            data={
                'status': True,
                'message': 'Success',
                'logon_name':logon_name,
                'machine_name':'Mobile Device',
                'alert_ids': alert_ids,
                'polling_time':polling_time,
                'data': data_to_send
            }
            return Response(data)

        except Exception as e:
            polling_time=100
            logger.info(get_ip_from_request(request)+" Exception in client polling exception: "+str(e))
            data={
                'status': False,
                'message': 'Some Error Occured',
                'polling_time':polling_time,
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)





class ClientHistoryViewSet(ViewSet):
    
    def list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search')
            type=request.GET.get('type','All')
            important=request.GET.get('important','false')
            page_size=10

            logged_in_user=request.user
            username=logged_in_user.username

            if username.endswith('_aduser'):
                username = username[:-7]
                user=AD_Users.objects.get(username=username)
                # return  Response(logged_in_user)
            else:
                user=Local_Users.objects.get(user=logged_in_user)

            if user.history=="":
                data={
                    'status': True,
                    'message': 'No History Found',
                    'data': []
                }
                return Response(data)
            history=json.loads(user.history)
            if search:
                temp_history=[]
                for i in history:
                    if search.lower() in i['alert_name'].lower():
                        temp_history.append(i)
                history=temp_history
            if type!='All':
                temp_history=[]
                for i in history:
                    if i['alert_type']==type:
                        temp_history.append(i)
                history=temp_history
            
            if important=='true' or important==True or important=='True':
                temp_history=[]
                for i in history:
                    if i.get('important',False)==True:
                        temp_history.append(i)
                history=temp_history


            count=len(history)
            history.reverse()
            page_count=math.ceil(count/page_size)
            history=paginate_list(history,request,page_size)
            data={
                'status': True,
                'message': 'Success',
                'count': count,
                'page_count': page_count,
                'data': history
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': str(e),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        



        
    def retrieve(self, request, *args, **kwargs):
        try:
            item = AlertsDataBase.objects.get(id=kwargs['pk'])
            logon_name=request.user.username
            machine_name='Mobile Device'
            if item.popup_alert:
                serializer=PopupAlertFullSerializerForClient(item.popup_alert,context={'request': request})
                serializer_data=serializer.data
                # serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+serializer_data['html']
            
            elif item.ticker_alert:
                serializer=TickerAlertFullForClientSerializer(item.ticker_alert,context={'request': request})
                serializer_data=serializer.data
                # serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+serializer_data['html']
                
            elif item.rsvp_alert:
                serializer=RsvpAlertFullForClientSerializer(item.rsvp_alert,context={'request': request})
                serializer_data=serializer.data
                # serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+serializer_data['html']
                
            elif item.survey_alert:
                serializer=SurveyAlertFullForClientSerializer(item.survey_alert,context={'request': request})
                serializer_data=serializer.data
                # serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+serializer_data['html']

            elif item.video_alert:
                serializer=VideoAlertForClientSerializer(item.video_alert,context={'request': request})
                serializer_data=serializer.data
                # serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+serializer_data['html']
            
            data={
                'alert_id': item.id,
                'alert_details': serializer_data,
                }
            data={
                'status': True,
                'message': 'Success',
                'data': [data]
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
        



        
    def destroy(self, request, *args, **kwargs):
        try:
            user=Local_Users.objects.get(user=request.user)
            
            history=json.loads(user.history)
            for i in history:
                if int(i['alert_id'])==int(kwargs['pk']):
                    history.remove(i)
                    break
            user.history=json.dumps(history)
            user.save()
            data={
                'status': True,
                'message': 'Success',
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
         
    

    @action(detail=False, methods=['post'])
    def toggle_important(self, request, *args, **kwargs):
        alert_id = request.data.get('alert_id')
        username=request.user.username

        try:
            user = Local_Users.objects.get(username=username)
            history = json.loads(user.history)

            for alert in history:
                if alert['alert_id'] == alert_id:
                    alert['important'] = not alert.get('important', False)
                    break

            user.history = json.dumps(history)
            user.save()

            data = {
                'status': True,
                'message': 'Success',
                'data': 'Important Toggled'
            }
            return Response(data)

        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)





class ClientAlertDisplayedViewSet(ViewSet):
    
    def create(self, request, *args, **kwargs):
        try:
            alert_id=request.data.get('alert_id')
            username=request.user.username


            if username.endswith('_aduser'):
                username = username[:-7]
                user=AD_Users.objects.get(username=username)
            else:
                user=Local_Users.objects.get(user=request.user)
                # return  Response(logged_in_user)

            # if username=='Gurpreet':
            #     return Response({'status': False, 'message': 'User not allowed to display alerts'})

            machine_name='Mobile Device'
            alert=AlertsDataBase.objects.get(id=int(alert_id))

            # user=Local_Users.objects.get(user=request.user)
            alert_type=alert.alert_type
            if alert_type=='PopupAlert':
                self_distructive=alert.popup_alert.self_distructive
                body_text=alert.popup_alert.body_text
                body=alert.popup_alert.body
                
            elif alert_type=='TickerAlert':
                self_distructive=alert.ticker_alert.self_distructive
                body_text=alert.ticker_alert.body_text
                body=alert.ticker_alert.body
                
            elif alert_type=='RsvpAlert':
                # self_distructive=alert.rsvp_alert.self_distructive
                self_distructive=True
                body_text=''
                
            elif alert_type=='SurveyAlert':
                self_distructive=True
                body_text=''
                
            elif alert_type=='VideoAlert':
                self_distructive=alert.video_alert.self_distructive
                body_text=''
                
            

            displayed_users_list=alert.displayed_users_list
            if '-'+username+'-'+machine_name+'-' in displayed_users_list:
                data={
                    'status': True,
                    'message': 'Already Displayed',
                    'data': 'Alert Already Displayed'
                }
                return Response(data)
            else:
                displayed_users_list=displayed_users_list.split(',')
                try:
                    displayed_users_list.remove('')
                except ValueError:
                    pass
                displayed_users_list.append('-'+username+'-'+machine_name+'-')
                displayed_users_list=",".join(displayed_users_list)
                alert.displayed_users_list=displayed_users_list
                alert.save()


                alerts_for_user=AlertsForUser.objects.filter(username=username)
                for temp_user in alerts_for_user:
                    alert_id_list=json.loads(temp_user.alert_id_list)
                    if alert.id in alert_id_list:
                        alert_id_list.remove(alert.id)
                        postpone_alert_exists=PostponeAlerts.objects.filter(username=username).exists()
                        if len(alert_id_list)==0 and not postpone_alert_exists:
                            ClientsList.objects.filter(logon_name=username).update(has_alert_mobile=False)
                        temp_user.alert_id_list=json.dumps(alert_id_list)
                        temp_user.save()
                        
                    
                date_time=timezone.localtime(timezone.now())
                date_time=date_time.strftime("%d/%m/%y %H:%M")
                if self_distructive==False:
                    data={
                        'alert_id': alert_id,
                        'alert_name': alert.name,
                        'alert_type': alert.alert_type,
                        'body_text': body_text,
                        'body': body,
                        'machine_name': machine_name,
                        'time' : str(date_time),
                        'important': False,
                    }
                    history=json.loads(user.history)
                    history.append(data)
                    user.history=json.dumps(history)
                    user.save()
                data={
                    'status': True,
                    'message': 'Success',
                    'data': 'Alert Displayed'
                }
                logger.info(f"{get_ip_from_request(request)} Alert displayed in App: {alert_id} for user: {username} on machine: {machine_name}")
                return Response(data)
            
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)



class ClientProfile(ViewSet):
    def create(self, request, *args, **kwargs):
        try:
            # logon_name=request.user.username
            client_version=request.data.get('clientVersion',None)
            play_sound=request.data.get('playSound',None)
            unobtrusive_mode=request.data.get('unobtrusive_mode',None)
            

            if unobtrusive_mode=='true' or unobtrusive_mode=='True' or unobtrusive_mode==True or unobtrusive_mode=='TRUE':
                unobtrusive_mode=True
            
            if unobtrusive_mode=='false' or unobtrusive_mode=='False' or unobtrusive_mode==False or unobtrusive_mode=='FALSE':
                unobtrusive_mode=False

            try:
                user=Local_Users.objects.get(user=request.user)
                user.client_version=client_version
                user.unobtrusive_mode=unobtrusive_mode
                user.play_sound=play_sound
                user.save()
            except Exception as e:
                raise Exception('User not found')
        
            data={
                'status': True,
                'message': 'Profile updated successfully'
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
            logon_name=request.user.username
            user=Local_Users.objects.get(user=request.user)
            data={
                'status': True,
                'message': 'Success',
                'client_version': user.client_version,
                'play_sound': user.play_sound,
                'unobtrusive_mode': user.unobtrusive_mode,
                'logon_name': logon_name,
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'User not found',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        


class ClientAlertAcknowledgeViewSet(ViewSet):
    def create(self, request):
        logon_name=request.data.get('logon_name')
        alert_id=request.data.get('alert_id')
        machine_name=request.data.get('machine_name')

        try:
            alert=AlertsDataBase.objects.get(id=int(alert_id))
            acknowledged_users_list=alert.acknowledged_users_list.split(',')
            try:
                acknowledged_users_list.remove('')
            except ValueError:
                pass
            if '-'+logon_name+'-'+machine_name+'-' in acknowledged_users_list:
                return Response({'status': False, 'message': 'User already acknowledged the alert'})
            acknowledged_users_list.append('-'+logon_name+'-'+machine_name+'-')
            alert.acknowledged_users_list=','.join(acknowledged_users_list)
            alert.save()
            data={
                'status':True,
                'message':'Acknowledged'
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
        



class ClientAlertLikeViewSet(ViewSet):
    def create(self, request):
        logon_name=request.data.get('logon_name')
        alert_id=request.data.get('alert_id')
        machine_name=request.data.get('machine_name')

        try:
            alert=AlertsDataBase.objects.get(id=int(alert_id))
            liked_users_list=alert.liked_users_list.split(',')
            try:
                liked_users_list.remove('')
            except ValueError:
                pass
            if '-'+logon_name+'-'+machine_name+'-' in liked_users_list:
                return Response({'status': False, 'message': 'User already Liked the alert'})
            liked_users_list.append('-'+logon_name+'-'+machine_name+'-')
            alert.liked_users_list=','.join(liked_users_list)
            alert.save()
            data={
                'status':True,
                'message':'Liked'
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
        







class SurveySubmitViewSet(ViewSet):

    def create(self,request,*args,**kwargs):
        try:
            # return Response(request.data)
            alert_id=request.data.get('alert_id')
            user_response=request.data.get('user_response')
            logon_name=request.data.get('logon_name')
            machine_name=request.data.get('machine_name')

            alert=AlertsDataBase.objects.get(id=alert_id)

            if alert.survey_alert.anonymous_survey:
                logon_name='Anonymous_'+str(uuid.uuid4().hex[:7].upper())
                machine_name='Anonymous_'+str(uuid.uuid4().hex[:7].upper())
                
            
            if alert.survey_answers == '':
                survey_answers={}
            else:
                survey_answers=json.loads(alert.survey_answers)

            username='-'+logon_name+'-'+machine_name+'-'

            if username in survey_answers:
                data={
                    'status': False,
                    'message': 'You have already submitted the survey.'
                }
                return Response(data)
            else:
                survey_answers[username]=user_response
                alert.survey_answers=json.dumps(survey_answers)
                alert.save()
                
                if alert.survey_alert.type=='poll':
                    survey_answers=json.loads(alert.survey_answers)
                    result=[]
                    questions=json.loads(alert.survey_alert.questions)  
                    question_count=0
                    for question in questions:
                        if question['choice']=='single-choice':
                            data={
                                "question" : question['question'],
                                "options" : []
                            }
                            for username in survey_answers:
                                user_response=survey_answers[username]
                                question_response=user_response[question_count]
                                data['options'].append(question_response['answer_text'])
                            
                            options_list=[]
                            options=[]
                            row_ans_index=0
                            for option in question['rowAns']:
                                if row_ans_index not in options_list:
                                    options_list.append(str(row_ans_index))
                                row_ans_index+=1
                            
                            for option in options_list:
                                option_ocuurence=data['options'].count(option)
                                total_ocuurence=len(data['options'])
                                percentage=option_ocuurence/total_ocuurence*100
                                answer_text=question['rowAns'][int(option)]['answer1']
                                image_url=question['rowAns'][int(option)]['Url']
                                options.append({
                                    'option': option,
                                    'answer_text': answer_text,
                                    'image_url': image_url,
                                    'count' :str(int(percentage))
                                })

                            data['options']=options
                            result.append(data)
                            question_count+=1

                        elif question['choice']=='multiple-choice':
                            data={
                                "question" : question['question'],
                                "options" : []
                            }
                            for username in survey_answers:
                                user_response=survey_answers[username]
                                question_response=user_response[question_count]
                                data['options']+=question_response['answer_text']

                            
                            options_list=[]
                            options=[]
                            row_ans_index=0
                            for option in question['rowAns']:
                                if row_ans_index not in options_list:
                                    options_list.append(str(row_ans_index))
                                row_ans_index+=1
                            
                            for option in options_list:
                                option_ocuurence=data['options'].count(option)
                                total_ocuurence=len(data['options'])
                                percentage=option_ocuurence/total_ocuurence*100
                                answer_text=question['rowAns'][int(option)].get('answer1')
                                image_url=question['rowAns'][int(option)].get('Url')
                                options.append({
                                    'option': option,
                                    'answer_text': answer_text,
                                    'image_url': image_url,
                                    'count' :str(int(percentage))
                                })

                            data['options']=options
                            result.append(data)
                            question_count+=1

                            
                            
                        elif question['choice']=='intermediary-step':
                            # data={
                            #     "question" : question['question'],
                            #     "options" : [
                            #         {
                            #             "option" : question['intermAnswer'],
                            #             "count" : str(0)
                            #         }
                            #     ]
                            # }

                            # result.append(data)
                            # question_count+=1
                            pass

                        elif question['choice']=='linear-scale':
                            data={
                                "question" : question['question'],
                                "options" : []
                            }
                            for username in survey_answers:
                                user_response=survey_answers[username]
                                question_response=user_response[question_count]
                                data['options'].append(int(question_response['answer_text']))

                            options=[
                                {
                                    "option" : "Average Answer",
                                    "answer_text" : "Average Answer",
                                    "image_url" : "",
                                    "count" : str(sum(data['options']) / len(data['options']))
                                }
                            ]
                            data['options']=options
                            result.append(data)
                            question_count+=1

                            
                        elif question['choice']=='early-survey-finish':
                            data={
                                "question" : question['question'],
                                "options" : []
                            }
                            for username in survey_answers:
                                user_response=survey_answers[username]
                                question_response=user_response[question_count]
                                data['options'].append(question_response['answer_text'])
                            
                            options_list=[]
                            options=[]
                            row_ans_index=0
                            for option in question['rowAns']:
                                if row_ans_index not in options_list:
                                    options_list.append(str(row_ans_index))
                                row_ans_index+=1
                            
                            for option in options_list:
                                option_ocuurence=data['options'].count(option)
                                total_ocuurence=len(data['options'])
                                percentage=option_ocuurence/total_ocuurence*100
                                answer_text=question['rowAns'][int(option)].get('answer1')
                                image_url=question['rowAns'][int(option)].get('Url')
                                options.append({
                                    'option': option,
                                    'answer_text': answer_text,
                                    'image_url': image_url,
                                    'count' :str(int(percentage))
                                })

                            data['options']=options
                            result.append(data)
                            question_count+=1

                            
                        elif question['choice']=='free-answer':
                            # data={
                            #     "question" : question['question'],
                            #     "options" : [
                            #         {
                            #             "option" :"Custom Answers",
                            #             "count" : str(100)
                            #         }
                            #     ]
                            # }
                            question_count+=1
                            
                            
                        elif question['choice']=='Submitted':
                            pass

                    data={
                        "status" : True,
                        'result' : result
                    }        
                    return Response(data)
                else:
                    data={
                        'status': True,
                        'message': 'Success'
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





class RsvpAlertAnswerViewSet(ViewSet):
    def create(self, request, *args, **kwargs):
        try:
            logon_name=request.data.get('logon_name', None)
            machine_name=request.data.get('machine_name', None)
            alert_id=request.data.get('alert_id', None)
            option_selected=request.data.get('option_selected', None)
            option_value=request.data.get('option_value', None)
            second_answer=request.data.get('second_answer', None)

            alert=AlertsDataBase.objects.filter(id=int(alert_id)).first()
            if alert.rsvp_answers== '':
                rsvp_answers={}
            else:
                rsvp_answers=json.loads(alert.rsvp_answers)

            name='-'+logon_name+'-'+machine_name+'-'
            if name in rsvp_answers:
                data={
                    'status': False,
                    'message': 'You have already answered this alert',
                }
                return Response(data)
            data={
                    'option_value':option_value,
                    'option_selected':option_selected,
                    'second_answer':second_answer
                }
            rsvp_answers[name]=data
            alert.rsvp_answers=json.dumps(rsvp_answers)
            alert.save()
            data={
                'status': True,
                'message': 'Opinion Alert answer saved',
                'data': rsvp_answers
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some error occured.',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        



class PostponeAlert(ViewSet):
    def create(self, request, *args, **kwargs):
        logon_name=request.data.get('logon_name', None)
        alert_id=request.data.get('alert_id', None)
        postpone_value=request.data.get('pospone_value', 0)

        try:
            current_datetime=timezone.localtime(timezone.now())
            postpone_upto=current_datetime+timedelta(seconds=int(postpone_value))
            if alert_id:
                alert_id=int(alert_id)

            data={
                'username':logon_name,
                'alert_id':alert_id,
                'postpone_upto':postpone_upto
            }
            postpone_serializer=PostponeAlertsSerializer(data=data)
            if postpone_serializer.is_valid():
                postpone_serializer.save()
                ClientsList.objects.filter(logon_name=logon_name).update(has_alert=True)
                data={
                    'status': True,
                    'message': 'Alert postponed successfully.'
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': 'Alert not postponed.',
                    'error': postpone_serializer.errors
                }
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some error occured.',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        


class StatisticDashboard(ViewSet):
    def list(self, request, *args, **kwargs):
        try:
            logged_in_user = request.user.username 

            if logged_in_user.endswith('_aduser'):
                logged_in_user = logged_in_user[:-7]
                # return  Response(logged_in_user)
                ad_user = AD_Users.objects.get(username=logged_in_user)
                user_alerts_history = json.loads(ad_user.history)
            else:
                local_user = Local_Users.objects.get(user=request.user)
                user_alerts_history = json.loads(local_user.history)

            unique_identifier = '-' + logged_in_user + '-' 
            

            sent_count = AlertsDataBase.objects.filter(eligible_users_list__icontains=unique_identifier).count()
            like_count = AlertsDataBase.objects.filter(liked_users_list__icontains=unique_identifier).count()
            received_count = AlertsDataBase.objects.filter(displayed_users_list__icontains=unique_identifier).count()
            # total_alerts_count = len(user_alerts_history)
            not_received_count = sent_count - received_count

            important_count = 0
            for alert in user_alerts_history:  
                if alert.get('important', False):
                    important_count += 1

            alert_box_count = AlertsDataBase.objects.filter(alert_type='PopupAlert', eligible_users_list__icontains=unique_identifier).count()
            alert_bar_count = AlertsDataBase.objects.filter(alert_type='TickerAlert', eligible_users_list__icontains=unique_identifier).count()
            opinion_alert_count = AlertsDataBase.objects.filter(alert_type='RsvpAlert', eligible_users_list__icontains=unique_identifier).count()
            feedback_alert_count = AlertsDataBase.objects.filter(alert_type='SurveyAlert', eligible_users_list__icontains=unique_identifier).count()

            all_counts = {
                'sent_count': sent_count,
                'liked_count': like_count,
                'received_count': received_count,
                'not_received_count': not_received_count,
                'important': important_count,
                'alert_bar_count': alert_bar_count,
                'alert_box_count': alert_box_count,
                'opinion_alert_count': opinion_alert_count,
                'feedback_alert_count': feedback_alert_count
            }


            data = {
                'status': True,
                'message': 'All counts retrieved successfully.',
                'alert_counts': all_counts
            }
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Some error occurred.',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)



