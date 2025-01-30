from datetime import timedelta
import os
# import datetime
# from datetime import datetime, timedelta
from django.http import HttpResponse, StreamingHttpResponse
import feedparser
from PIL import Image
from rest_framework.viewsets import ViewSet,ModelViewSet
from rest_framework.response import Response
from alerts.settings import BASE_DIR
from api.models import *
from main.signage_v2.serializers import LayoutSerializer
from utility.signage_utility_functions import *
from .serializers import *
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import AccessToken
import sys
import json
from rest_framework.decorators import action

from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
# from django.contrib.auth.hashers import make_password


import requests

from utility.access_control_list import positive_data, negative_data, positive_data_modified

from django.utils import timezone

import ssl
from background_task.models import Task
import pytz
from logging import getLogger

from utility.generate_survey_report_pdf import generate_screen_report

logger = getLogger(__name__)


# data = iimage(str(os.path.join(BASE_DIR, 'media', 'logos', 'logou.png')))
# logo_data = data
# data = data.split(' ')
# majors = int(data[0])
# major = int(data[1])
# date = data[2].split('-')
# laksjd = datetime(int(date[2]), int(date[1]), int(date[0]))





# Paths to the three different images
majors_image_path = os.path.join(BASE_DIR, 'media', 'logos', 'logos.png')
major_image_path = os.path.join(BASE_DIR, 'media', 'logos', 'logou.png')
date_image_path = os.path.join(BASE_DIR, 'media', 'logos', 'logod.png')

# Initialize variables
majors = 0
major = 0
laksjd = None 

# Check if the majors image exists and process it
if os.path.exists(majors_image_path):
    majors_data = iimage(str(majors_image_path))
    majors = int(majors_data.split(' ')[0])  # Process majors data if the path exists

# Check if the major image exists and process it
if os.path.exists(major_image_path):
    major_data = iimage(str(major_image_path))
    major = int(major_data.split(' ')[0])  # Process major data if the path exists
    

# Check if the date image exists and process it
if os.path.exists(date_image_path):
    date_data = iimage(str(date_image_path))
    date_parts = date_data.split('-')
    laksjd = datetime(int(date_parts[2]), int(date_parts[1]), int(date_parts[0]))  # Process date data if the path exists
    


def log_error(data,request):
    try:
        data.pop('token', None)
        json_data = json.dumps(data)
        logger.error(json_data)
        return {
            'status': True,
            'message': 'Error logged successfully'
        }
    except Exception as e:
        # print(f'Error logging the message: {e}')
        return {
            'status': False,
            'message': 'Failed to log the error',
            'line_number': sys.exc_info()[-1].tb_lineno,
            'error': str(e)
        }


def log_info(data):
    try:
        data.pop('token', None)
        json_data = json.dumps(data)
        logger.info(json_data)
        return {
            'status': True,
            'message': 'Info logged successfully'
        }
    except Exception as e:
        return {
            'status': False,
            'message': 'Failed to log the info ',
            'line_number': sys.exc_info()[-1].tb_lineno,
            'error': str(e)
        }
    

def log_warning(data):
    try:
        data.pop('token', None)
        json_data = json.dumps(data)
        logger.warning(json_data)
        return {
            'status': True,
            'message': 'Warning logged successfully'
        }
    except Exception as e:
        return {
            'status': False,
            'message': 'Failed to log the warning ',
            'line_number': sys.exc_info()[-1].tb_lineno,
            'error': str(e)
        }




# class Info(ViewSet):
#     def list(self, request, *args, **kwargs):
#         # logger.info(get_ip_from_request(request)+" - "+request.user.username+" - "+"Info")
#         try:
#             show_popup=False
#             user_limit_crossed=False
#             global_screens_count=DigitialSignageUsers.objects.all().count()
#             screen_count=global_screens_count
#             count=str(screen_count)+'/'+str(major)
#             available_count=screen_count
#             total_count=major

#             diffrence=laksjd-datetime.now()
#             diffrence=diffrence.days
#             if diffrence<30:
#                 show_popup=True
            
#             if diffrence<60:
#                 difference='Your license will expire in '+ str(diffrence) +' days'
#             else:
#                 difference=''
            
#             working=True
#             if int(available_count)>major or int(diffrence)<0:
#                 show_popup=True
#                 working=False
#                 difference='Your license has expired'
            
#             if int(available_count)>major:
#                 difference='User limit exceeded, please update your license'
#                 user_limit_crossed=True
                

#             data={
#                 'screens_count': count,
#                 'logo_data': logo_data,
#                 #'client_serializers': client_serializers,
#                 'available_count': available_count,
#                 'total_count': total_count,
#                 'difference': difference,
#                 'working': working,
#                 'show_popup':show_popup,
#                 'user_limit_crossed': user_limit_crossed,
#             }
#             return Response(data)
#         except Exception as e:
#             data={
#                 'status': False,
#                 'message': 'Some Error Occured',
#                 'line_number':sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#             return Response(data)


def token_refresh(request):

    try:
        if request.auth==None or request.auth=='' or request.auth=='null' or request.auth=='undefined' or request.auth=='None' or request.auth=='none' or request.auth=='NULL' or request.auth=='UNDEFINED':
            # print('Working',request.auth)
            return ''
        user=request.user
        new_token=AccessToken.for_user(user)

        diffrence=laksjd-datetime.now()
        diffrence=diffrence.days
        if int(diffrence)<0:
            new_token.set_exp(lifetime=timedelta(seconds=5))
            
        return (str(new_token))

    except Exception as e:
        data={
            'message':'Token refresh failed',
            'error':str(e),
            'line':str(sys.exc_info()[-1].tb_lineno)
        }
        raise Exception(data)
        







class LogoutViewSet(ViewSet):
    def create(self, request):
        try:
            if request.auth==None:
                data={
                    'success':False,
                    'message':'You are not logged in.'
                }
                return Response(data)

            data={
                'success':True,
                'message':'You are logged out.'
            }
            return Response(data)
        except Exception as e:
            data={
                'success':False,
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error':str(e),
                'message':'Something went wrong.'
            }
            return Response(data)
        

def check_empty_database(username,password):
    skip_otp=False
    policy_length=Policies.objects.all().count()
    if policy_length==0:
        policy=Policies()
        policy.name='Default'
        policy.access_control_list=json.dumps(positive_data)
        policy.save()


    user_length=User.objects.all().count()
    if user_length==0:
        user=User()
        user.username=username
        user.email='sample@sample.com'
        user.set_password(password)
        skip_otp=True
        user.save()

        publisher=Publishers()
        publisher.user=user
        publisher.name=username
        publisher.policy=Policies.objects.all().first()
        publisher.save()
    
    return skip_otp




class LoginViewSet(ViewSet):

    def list(self, request):  #send otp to user
        try:
            username = request.GET.get('username')
            username= base64ToString(username)

            if User.objects.count()==0:
                data={
                'status':True,
                'message':'Creating Admin Account'
                }
                return Response(data)
            

            #check if username exists
            user=User.objects.filter(username=username).exists()
            if user==False:
                return Response({'status': False, 'message': 'User does not exist'})
        
            user=User.objects.get(username=username)
            email=user.email
            if email==None or email=='':
                return Response({'status': False, 'message': 'Email not found for this user. Please contact your administrator.'})
            
            otp=generate_otp()
            otp_model=OTPModel.objects.filter(user=user.id).first()
            if otp_model==None:
                OTPModel.objects.create(
                    user=user,
                    otp=otp,
                    last_sent=timezone.now()
                    )
            else:
                OTPModel.objects.filter(user=user.id).update(otp=otp,last_sent=timezone.now())
            send_otp_email(email,otp)
            data={
                'status':True,
                'message':'OTP sent to your registered email.'
            }
            return Response(data)

        except Exception as e:
            data={
                'status':False,
                'message':'Something went wrong',
                'error':str(e)
            }
            return Response(data)

    def create(self, request):
        try:
            username = request.data.get('username')
            password = request.data.get('password')
            otp=request.data.get('otp','123456')
            otp=str(otp)
            is_ascii = request.data.get('is_ascii', 'true')
            if is_ascii == 'true':
                username = base64.b64decode(username).decode('ascii')
                password = base64.b64decode(password).decode('ascii')
            
            skip_otp=check_empty_database(username,password)
            show_popup=False
            user_limit_crossed=False
            global_screens_count=DigitialSignageUsers.objects.all().count()
            screen_count=global_screens_count
            count=str(screen_count)+'/'+str(major)
            available_count=screen_count
            total_count=major

            diffrence=laksjd-datetime.now()
            diffrence=diffrence.days
            if diffrence<30:
                show_popup=True
            
            if diffrence<60:
                difference='Your license will expire in '+ str(diffrence) +' days'
            else:
                difference=''
            
            working=True
            if int(available_count)>major or int(diffrence)<0:
                show_popup=True
                working=False
                difference='Your license has expired'
            
            if int(available_count)>major:
                difference='User limit exceeded, please update your license'
                user_limit_crossed=True
                

            info_data={
                'screens_count': count,
                'logo_data': logo_data,
                #'client_serializers': client_serializers,
                'available_count': available_count,
                'total_count': total_count,
                'difference': difference,
                'working': working,
                'show_popup':show_popup,
                'user_limit_crossed': user_limit_crossed,
            }

           
            user_exists = User.objects.filter(username=username).exists()
            if user_exists:
                user = User.objects.get(username=username)

                if user.id==1 and skip_otp:
                    pass
                else:
                    otp_model=OTPModel.objects.filter(user=user.id).first()
                    if otp_model==None:
                        return Response({'status': False, 'message': 'OTP not found. Please try again.'})
                    if otp_model.otp!=otp :
                        return Response({'status': False, 'message': 'Invalid OTP. Please try again.'})
                    if otp_model.last_sent+timedelta(minutes=10)<timezone.now():
                        return Response({
                            'status': False, 
                            'message': 'OTP expired. Please try again.',
                            })



                publisher_exists = Publishers.objects.filter(user=user).exists()
                if publisher_exists:
                    # Publisher login
                    publisher = Publishers.objects.get(user=user)
                    disable = publisher.disabled
                    if not disable:
                        if user.check_password(password):
                            #license check 
                            diffrence=laksjd-datetime.now()
                            diffrence=diffrence.days
                            working=True
                            if int(diffrence)<0:
                                working=False
                            if working==False:
                                data={
                                    'success':False,
                                    'message':'''Your license has expired. 
                                    Please contact 2b Innovations for renewal.
                                    Email: dildeeps@2binnovations.com''',
                                    }
                                return Response(data)
                            publisher.succesfull_login_attempt += 1
                            publisher.last_login_time = timezone.now()
                            publisher.save()

                            token = AccessToken.for_user(user)
                            token = str(token)
                            
                            policy_info = None
                            if publisher.policy:
                                policy_info = {
                                    'policy_name': publisher.policy.name,
                                    'policy_role': publisher.policy.role,
                                    'policy_device_group': publisher.policy.device_group,
                                    'policy_access_control_list': publisher.policy.access_control_list,
                                    'created_date': publisher.policy.created_date,
                                    'updated_date': publisher.policy.updated_date
                                }

                            data = {
                                'status': True,
                                'message': 'Login success',
                                'token': token,
                                'username': username,
                                'publisher_name': publisher.name,
                                'policy': policy_info,
                                'info':info_data
                            }
                        else:
                            publisher.failed_login_attempts += 1
                            publisher.save()

                            data = {
                                'status': False,
                                'message': 'Password not valid',
                                'is_admin': False
                            }
                    else:
                        data = {
                            'status': False,
                            'message': 'Your account has been disabled by admin',
                            'is_admin': False
                        }
                else:
                    token = AccessToken.for_user(user)
                    token = str(token)
                    policy_info=json.dumps(positive_data_modified)
                    data = {
                        'status': True,
                        'message': 'Admin login success',
                        'token': token,
                        'username': username,
                        'policy': policy_info,
                        'is_admin': True,
                        'info':info_data
                    }
            else:
                data = {
                    'status': False,
                    'message': 'User not found',
                    'is_admin': False
                }
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'is_admin': False
            }
            return Response(data)







class DigitialSignageViewSet(ModelViewSet):
    queryset = DigitialSignageUsers.objects.all()
    serializer_class = DigitialSignageUsersSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        try:
            search=request.query_params.get('search', None)
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None
            queryset = self.get_queryset()
            if search:
                queryset=queryset.filter(name__icontains=search)
            count=queryset.count()
            queryset=self.paginate_queryset(queryset)
            serializer = self.get_serializer(queryset, many=True)
            data={
                'status': True,
                'message': 'Success',
                'count': count,
                'token' : token_refresh(request),
                'result': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data={}
            for item in request.data:
                data[item]=request.data[item]
            
            if 'media' in data:
                data['media']=json.dumps(list(map(lambda x: x['id'], json.loads(data['media']))))
            
            if 'refresh_time_choice' in data:
                if data['refresh_time_choice']=='seconds' or data['refresh_time_choice']=='second':
                    data['refresh_time_seconds']=int(data['refresh_time'])
                elif data['refresh_time_choice']=='minutes' or data['refresh_time_choice']=='minute':
                    data['refresh_time_seconds']=int(data['refresh_time'])*60
                elif data['refresh_time_choice']=='hours' or data['refresh_time_choice']=='hour':
                    data['refresh_time_seconds']=int(data['refresh_time'])*60*60
            serializer = self.get_serializer(instance, data=data)
            if serializer.is_valid():
                serializer.save()
                logger.info(get_ip_from_request(request)+"A digital signage user has been updated with name "+serializer.data['name']+ " by "+request.user.username)
                data={
                    'status': True,
                    'token' : token_refresh(request),
                    'message': 'Success'
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'Some Error Occured',
                    'error': serializer.errors
                }
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    

    def create(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                if request.data[item]=='null' or request.data[item]=='undefined' or request.data[item]=='None' or request.data[item]=='none' or request.data[item]=='NULL' or request.data[item]=='UNDEFINED':
                    data[item]=None
                else:
                    data[item]=request.data[item]

            
            user=request.user
            if DigitialSignageUsers.objects.filter(created_by=user).count() >= 5:
                data={
                    'status': False,
                    'message': 'You can not create more than 5 screens',
                    'token': token_refresh(request),
                }
                return Response(data)


            # print(data)
            # Check if the same name or unique code already exists
            if DigitialSignageUsers.objects.filter(name=data.get('name')).exists():
                data = {
                    'status': False,
                    'message': f"User with the name '{data.get('name')}' already exists.",
                    'token': token_refresh(request),
                }
                log_warning(data)
                return Response(data)

            if DigitialSignageUsers.objects.filter(unique_code=data.get('unique_code')).exists():
                data = {
                    'status': False,
                    'message': f"User with the unique code '{data.get('unique_code')}' already exists.",
                    'token': token_refresh(request),
                }
                log_warning(data)
                return Response(data)
            count = DigitialSignageUsers.objects.all().count()
            if count >= majors:
                data = {
                    'status': False,
                    'message': 'More screens are not allowed. Please contact admin',
                    'token': token_refresh(request),
                }
                log_warning(data)
                return Response(data)
            serializer = self.get_serializer(data=data)
            if serializer.is_valid():
                serializer.save()
                data = {
                    'status': True,
                    'message': 'Success',
                    'token': token_refresh(request),
                    'data': serializer.data
                }
                logger.info(get_ip_from_request(request)+"A digital signage user has been created with name "+serializer.data['name']+ " by "+request.user.username)
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': "Some Error Occured",
                    'token' : token_refresh(request),
                    'error': serializer.errors
                }
                return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    
    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer = self.get_serializer(instance).data
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
    
    def destroy(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            name=instance.name
            data={
                'logon_name': name,
                'machine_name': 'Digital Signage',
            }
            logger.info(get_ip_from_request(request) + "A digital signage user has been deleted with name " + name + " id " + str(instance.id) + " by " + request.user.username)
            instance.delete()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success'
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)


    @action(detail=False, methods=['get'])
    def users_names_list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None
            
            queryset = self.get_queryset()
            if search:
                queryset=queryset.filter(name__icontains=search)
            count=queryset.count()
            queryset=self.paginate_queryset(queryset)
            serializer = DigitialSignageUsersNamesSerializer(queryset, many=True)
            data={
                'status': True,
                'message': 'Success',
                'count': count,
                'token' : token_refresh(request),
                'result': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    
    @action(detail=False, methods=['get'],permission_classes=[])
    def user_polling_list(self, request, *args, **kwargs):
        
        try:
            default_data={
                            "id": 0,
                            "media": [],
                            "ticker_text": "",
                            "ticker_text_color": "",
                            "ticker_visibility":"",
                            "ticker_position":"top",
                            "ticker_font_size":10,
                            "ticker_background_color": "",
                            "youtube_video_link": "",
                            "rss_feed_link": "",
                            "marquee_content_type": "ticker",
                            # "group_name":DeviceGroup.objects.filter(grid=grid).first().name
                        }
            
            unique_code=request.query_params.get('unique_code', None)
            is_available=DigitialSignageUsers.objects.filter(unique_code=unique_code).exists()
            if  not is_available:
                data={
                    'status': False,
                    'message': 'User not found',
                }
                return Response(data)
            user=DigitialSignageUsers.objects.get(unique_code=unique_code)
            track_inactivity(user)
            user.last_active=timezone.now()
            reload=user.reload
            user.save()
            
            # group=user.groups.order_by('-grid__last_updated').first()
            group=user.group
            if group==None:
                data={
                    'status': False,
                    'message': 'No content available for this user 1',
                }
                return Response(data)
            content_schedule = ContentSchedule.objects.filter(device_group=group).first()
            
            current_time = datetime.now(pytz.utc)

            selected_template_id = None
            if content_schedule:
                schedule_data = json.loads(content_schedule.schedule_data)
                
                for schedule in schedule_data:
                    date_start = datetime.strptime(schedule['dateStart'], "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=pytz.UTC)
                    date_end = datetime.strptime(schedule['dateEnd'], "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=pytz.UTC)
                    if date_start <= current_time <= date_end:
                        selected_template_id = schedule['template']
                        break
            if selected_template_id is None:
                default_playlist=group.default_playlist
                if default_playlist:
                    selected_template_id=default_playlist.id
                else:
                    return Response({'status': False, 'message': 'No content available for the current time'})
            
            
                

            if selected_template_id is None:
                record_history(user,None)
                return Response({
                    'status': False,
                    'message': 'No content available for the current time',
                    'dateStart': date_start.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                    'dateEnd': date_end.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                    'currentTime': current_time.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
                    'templateId': selected_template_id 
                    })
            
            content=ContentPlaylist.objects.filter(id=selected_template_id).first()

            #record history of that
            record_history(user,content)

            if content is None:
                return Response({'status': False, 'message': 'No content available'})
            

            grid=content.grid
            zones_data=grid.layout
            zones_data=LayoutSerializer(zones_data, context={'request': request}).data
            # group_name=content.name
            orientation=content.orientation
            refresh_time=group.refresh_time
            refresh_time_choice=group.refresh_time_choice
            refresh_time_seconds=group.refresh_time_seconds
            widget=grid.widget
            widget_position=grid.widget_position
            city=grid.city
            if widget == 'weather_widget':
                type='weather_widget'
                # weather_api_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid=54e936161b7776efef5c73399f516d01"
                # response = requests.get(weather_api_url,timeout=5)
                # weather_data = response.json()

                # # Extracting specific fields from weather data
                # temperature_celsius = int(round(weather_data.get('main', {}).get('temp', 0) - 273.15, 2))  
                # wind_speed = weather_data.get('wind', {}).get('speed', 0)
                # humidity = weather_data.get('main', {}).get('humidity', 0)
                # city_name = weather_data.get('name', '')
                # weather_icon = weather_data.get('weather', [{}])[0].get('icon', '')
                # # print(weather_icon)

                # # Constructing URL for weather icon
                # weather_icon_url = f"http://openweathermap.org/img/wn/{weather_icon}.png"

                # # Constructing widget data
                # widget_data = {
                #     'temperature': temperature_celsius,
                #     'wind_speed': wind_speed,
                #     'humidity': humidity,
                #     'city_name': city_name,
                #     'weather_icon_url': weather_icon_url,
                #     'weather_data':weather_data
                # }

                # Try to retrieve the weather data from the database
                try:
                    # Retrieve the weather record for the given city
                    weather_record = WeatherData.objects.get(city=city)
                    
                    # Check if the cached data is not older than 15 minutes
                    if timezone.now() - weather_record.last_updated < timedelta(minutes=15):
                        # Return the cached data if it's within the last 15 minutes
                        widget_data = {
                                "temperature": weather_record.temperature,
                                "wind_speed": weather_record.wind_speed,
                                "humidity": weather_record.humidity,
                                "city_name": weather_record.city,  # Use 'city' instead of 'city_name'
                                "weather_icon_url": weather_record.weather_icon_url,
                                "message": "Data retrieved from the cache",
                            }
                except WeatherData.DoesNotExist:
                    # If no cached data exists, proceed to fetch new data
                    pass

                # Fetch new data from the weather API
                try:
                    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid=54e936161b7776efef5c73399f516d01"
                    response = requests.get(url, timeout=5)
                    response.raise_for_status()  # Raises an exception for HTTP errors

                    weather_data = response.json()

                    # Process the data received from the API
                    widget_data = {
                        "temperature":int(round(weather_data.get('main', {}).get('temp', 0) - 273.15, 2)),
                        "wind_speed": weather_data.get("wind", {}).get("speed", 0),
                        "humidity": weather_data.get("main", {}).get("humidity", 0),
                        "city_name": weather_data.get("name", ""),
                        "weather_icon_url": f"http://openweathermap.org/img/wn/{weather_data.get('weather', [{}])[0].get('icon', '')}.png",
                        "message": "Data retrieved from the API",
                        'date':datetime.now(),
                        'timezome':timezone.now(),
                        'last updated':weather_record.last_updated

                    }

                    # Store the new data in the database or update the existing data
                    weather_record, created = WeatherData.objects.update_or_create(
                        city=city,  # Use 'city' instead of 'city_name'
                        defaults={
                            "temperature": widget_data["temperature"],
                            "wind_speed": widget_data["wind_speed"],
                            "humidity": widget_data["humidity"],
                            "weather_icon_url": widget_data["weather_icon_url"],
                            "last_updated": timezone.now(),  # Update the timestamp
                        }
                    )

                except requests.RequestException:
                    # Return an empty dict in case of an error (e.g., network issue)
                    return {}

            elif widget=='clock_widget':
                type='clock_widget'
                widget_data= {}
            else:
                type='no_widget'
                widget_data=''


            if grid==None:
                data={
                    'status': False,
                    'message': 'No content available for this user',
                }
                return Response(data)
            
            content_1=grid.content_1
            content_2=grid.content_2
            content_3=grid.content_3
            content_4=grid.content_4
            content_5=grid.content_5

            if content_1==None:
                content_1=default_data
            else:
                content_1=GridContentSerializer(content_1, context={'request': request}).data
                media=content_1['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_1['media']=media
                # content_1['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

                # youtube_video_link=content_1['youtube_video_link']
                # youtube_video_link=get_embedded_link(youtube_video_link)
                # content_1['youtube_video_link']=youtube_video_link

                if content_1['rss_feed_link']!='':
                    rss_feed_content=feedparser.parse(content_1['rss_feed_link'])
                else:
                    rss_feed_content={}

                data_to_send=[]
                for each in rss_feed_content.get('entries',[]):
                    if each.get('title','')!='':
                        data_to_send.append(each.get('title',''))


                data_to_send=data_to_send[:10]
                data_to_send='   ◦◦◦   '.join(data_to_send)


                marquee_content_type=content_1['marquee_content_type']

                if marquee_content_type=='ticker':
                    ticker_text=content_1['ticker_text']
                else:
                    ticker_text=data_to_send

                content_1['ticker_text']=ticker_text

            if content_2==None:
                content_2=default_data
            else:
                content_2=GridContentSerializer(content_2, context={'request': request}).data
                media=content_2['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_2['media']=media
                # content_2['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

                # youtube_video_link=content_2['youtube_video_link']
                # youtube_video_link=get_embedded_link(youtube_video_link)
                # content_2['youtube_video_link']=youtube_video_link

                if content_2['rss_feed_link']!='':
                    rss_feed_content=feedparser.parse(content_2['rss_feed_link'])
                else:
                    rss_feed_content={}

                data_to_send=[]
                for each in rss_feed_content.get('entries',[]):
                    if each.get('title','')!='':
                        data_to_send.append(each.get('title',''))


                data_to_send=data_to_send[:10]
                data_to_send='   ◦◦◦   '.join(data_to_send)


                marquee_content_type=content_2['marquee_content_type']

                if marquee_content_type=='ticker':
                    ticker_text=content_2['ticker_text']
                else:
                    ticker_text=data_to_send

                content_2['ticker_text']=ticker_text

            if content_3==None:
                content_3=default_data
            else:
                content_3=GridContentSerializer(content_3, context={'request': request}).data
                media=content_3['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_3['media']=media
                # content_3['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

                # youtube_video_link=content_3['youtube_video_link']
                # youtube_video_link=get_embedded_link(youtube_video_link)
                # content_3['youtube_video_link']=youtube_video_link

                if content_3['rss_feed_link']!='':
                    rss_feed_content=feedparser.parse(content_3['rss_feed_link'])
                else:
                    rss_feed_content={}

                data_to_send=[]
                for each in rss_feed_content.get('entries',[]):
                    if each.get('title','')!='':
                        data_to_send.append(each.get('title',''))


                data_to_send=data_to_send[:10]
                data_to_send='   ◦◦◦   '.join(data_to_send)


                marquee_content_type=content_3['marquee_content_type']

                if marquee_content_type=='ticker':
                    ticker_text=content_3['ticker_text']
                else:
                    ticker_text=data_to_send

                content_3['ticker_text']=ticker_text

            if content_4==None:
                content_4=default_data
            else:
                content_4=GridContentSerializer(content_4, context={'request': request}).data
                media=content_4['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_4['media']=media
                # content_4['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

                # youtube_video_link=content_4['youtube_video_link']
                # youtube_video_link=get_embedded_link(youtube_video_link)
                # content_4['youtube_video_link']=youtube_video_link

                if content_4['rss_feed_link']!='':
                    rss_feed_content=feedparser.parse(content_4['rss_feed_link'])
                else:
                    rss_feed_content={}

                data_to_send=[]
                for each in rss_feed_content.get('entries',[]):
                    if each.get('title','')!='':
                        data_to_send.append(each.get('title',''))


                data_to_send=data_to_send[:10]
                data_to_send='   ◦◦◦   '.join(data_to_send)


                marquee_content_type=content_4['marquee_content_type']

                if marquee_content_type=='ticker':
                    ticker_text=content_4['ticker_text']
                else:
                    ticker_text=data_to_send

                content_4['ticker_text']=ticker_text

            
            if content_5==None:
                content_5=default_data
            else:
                content_5=GridContentSerializer(content_5, context={'request': request}).data
                media=content_5['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_5['media']=media
                # content_5['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

                # youtube_video_link=content_5['youtube_video_link']
                # youtube_video_link=get_embedded_link(youtube_video_link)
                # content_5['youtube_video_link']=youtube_video_link

                if content_5['rss_feed_link']!='':
                    rss_feed_content=feedparser.parse(content_5['rss_feed_link'])
                else:
                    rss_feed_content={}

                data_to_send=[]
                for each in rss_feed_content.get('entries',[]):
                    if each.get('title','')!='':
                        data_to_send.append(each.get('title',''))


                data_to_send=data_to_send[:10]
                data_to_send='   ◦◦◦   '.join(data_to_send)


                marquee_content_type=content_5['marquee_content_type']

                if marquee_content_type=='ticker':
                    ticker_text=content_5['ticker_text']
                else:
                    ticker_text=data_to_send

                content_5['ticker_text']=ticker_text

            
            data={
                'status': True,
                'message': 'Success',
                'data': {
                    'grid_type':grid.type,
                    'zones_data': zones_data['zones_data'],
                    'orientation':orientation,
                    'refresh_time':refresh_time,
                    'refresh_time_choice':refresh_time_choice,
                    'refresh_time_seconds':refresh_time_seconds,
                    'content_1':content_1,
                    'content_2':content_2,
                    'content_3':content_3,
                    'content_4':content_4,
                    'content_5':content_5,
                    'ticker_text':grid.ticker_text,
                    'ticker_text_color':grid.ticker_text_color,
                    'ticker_visibility':grid.ticker_visibility,
                    'ticker_position':grid.ticker_position,
                    'ticker_font_size':grid.ticker_font_size,
                    'ticker_background_color':grid.ticker_background_color,
                    'ticker_font':grid.ticker_font,
                    'rss_feed_link':grid.rss_feed_link,
                    'marquee_content_type':grid.marquee_content_type,
                    'type':type,
                    'widget_data':widget_data,
                    'widget_position':widget_position,
                    'reload':reload,

                }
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


    @action(detail=False, methods=['get'],permission_classes=[])
    def test_api(self, request, *args, **kwargs):
        data={
            'timezone':timezone.now(),
            'datetime':datetime.now(),
            'date_start':timezone.make_aware(datetime.strptime('2024-08-22T11:29:23.965040Z', "%Y-%m-%dT%H:%M:%S.%fZ")),
            'date_end':datetime.strptime('2024-08-22T11:29:23.965040Z', "%Y-%m-%dT%H:%M:%S.%fZ")
        }
        return Response(data)


    @action(detail=False, methods=['get'])
    def reload_screens(self, request, *args, **kwargs):
        #change reload variable to true of every screen
        screen=DigitialSignageUsers.objects.all().update(reload=True)
        data={
            'status': True,
            'message': 'Success',
            'token' : token_refresh(request),
        }
        return Response(data)
    
    @action(detail=False, methods=['post'])
    def screen_reloaded(self, request, *args, **kwargs):
        unique_code=request.data.get('unique_code',None)
        if unique_code==None:
            data={
                'status': False,
                'message': 'Unique code not found',
                'token' : token_refresh(request),
            }
            return Response(data)
        DigitialSignageUsers.objects.filter(unique_code=unique_code).update(reload=False)
        data={
            'status': True,
            'message': 'Success',
            'token' : token_refresh(request),
        }
        return Response(data)


    @action(detail=True, methods=['get'])
    def get_report(self, request, *args, **kwargs):
        user=self.get_object()
        history=ScreenContentHistory.objects.filter(user=user)
        history=self.paginate_queryset(history)
        history=ScreenContentHistorySerializer(history, many=True,context={'request': request}).data
        data={
            'status':True,
            'data':history,
            'token':token_refresh(request),
        }
        return Response(data)
    

    @action(detail=True,methods=['get'])
    def get_inactivity_report(self,request, *args,**kwargs):
        try:
            user=self.get_object()
            screens_inactive=ScreensInactivityPeriod.objects.filter(user=user)
            serializer = ScreensInactivityPeriodSerializer(screens_inactive, many=True)
            data={
                "status": True,
                "message": "Screens Inactivity Periods Retrieved Successfully",
                'data':serializer.data
            }
            return Response(data)

        except Exception as e:
            data = {
                'status': False,
                'token': token_refresh(request),
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)



class ScrollerMediaViewSet(ModelViewSet):
    queryset=ScrollerMedia.objects.all()
    serializer_class = ScrollerMediaSerializer
    permission_classes = [IsAuthenticated]


    def update(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                data[item]=request.data[item]
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=data, partial=True,context={'request': request})
            if serializer.is_valid():
                serializer.save()
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': serializer.data
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': 'Some Error Occured',
                    'token' : token_refresh(request),
                    'line_number':sys.exc_info()[-1].tb_lineno
                }
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        
    def create(self, request, *args, **kwargs):
        try:
            data = {}
            for item in request.data:
                data[item] = request.data[item]
            
            serializer = ScrollerMediaCreateSerializer(data=data, context={'request': request})
            if serializer.is_valid():
                serializer.save()
                scroller_media_id = serializer.data['id']
                

                grid_id = request.data.get('grid_id', None)
                quadrant_id = int(request.data.get('qudarant_id', '1'))
                if grid_id and Grid.objects.filter(id=int(grid_id)).exists():
                    
                    grid = Grid.objects.get(id=int(grid_id))
                    grid.updated_by = request.user
                    
                    # Update GridContent in the specified quadrant with ScrollerMedia ID
                    if quadrant_id == 1:
                        grid_content = grid.content_1
                    elif quadrant_id == 2:
                        grid_content = grid.content_2
                    elif quadrant_id == 3:
                        grid_content = grid.content_3
                    elif quadrant_id == 4:
                        grid_content = grid.content_4
                    elif quadrant_id == 5:
                        grid_content = grid.content_5
                    
                    if grid_content:
                        media_list = json.loads(grid_content.media)
                        media_list.append(scroller_media_id)
                        grid_content.media = json.dumps(media_list)
                        grid_content.save()
                        grid.approved_status=False
                        grid.save()
                    else:
                        grid_content = GridContent.objects.create(media=json.dumps([scroller_media_id]))
                        if quadrant_id == 1:
                            grid.content_1 = grid_content
                        elif quadrant_id == 2:
                            grid.content_2 = grid_content
                        elif quadrant_id == 3:
                            grid.content_3 = grid_content
                        elif quadrant_id == 4:
                            grid.content_4 = grid_content
                        elif quadrant_id == 5:
                            grid.content_5 = grid_content
                        grid.approved_status=False
                        grid.save()
                    # grid_content=GridContentSerializer(grid_content, context={'request': request}).data
                
                # Return success response

            else:
                data={
                    'status': False,
                    'message': 'Some Error Occured',
                    'token' : token_refresh(request),
                    'erorr': str(serializer.errors)
                }
                return Response(data)

            scroller=ScrollerMedia.objects.get(id=scroller_media_id)
            scroller=ScrollerMediaSerializer(scroller, context={'request': request}).data
            response_data = {
                'status': True,
                'message': 'ScrollerMedia created and GridContent updated successfully',
                'token': token_refresh(request),
                'data': scroller,
                # 'grid_content': grid_content
            }
            return Response(response_data)
        except Exception as e:
            response_data = {
                'status': False,
                'message': 'Some Error Occurred',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(response_data)
    


    
    # def create(self, request, *args, **kwargs):
    #     try:
    #         data = {}
    #         for item in request.data:
    #             data[item] = request.data[item]
            
    #         serializer = ScrollerMediaCreateSerializer(data=data, context={'request': request})
    #         if serializer.is_valid():
    #             serializer.save()
    #             scroller_media_id = serializer.data['id']
                

    #             grid_id = request.data.get('grid_id', None)
    #             quadrant_id = int(request.data.get('qudarant_id', '1'))
    #             if grid_id and Grid.objects.filter(id=int(grid_id)).exists():
                    
    #                 grid = Grid.objects.get(id=int(grid_id))
    #                 grid.updated_by = request.user
                    
    #                 # Update GridContent in the specified quadrant with ScrollerMedia ID
    #                 if quadrant_id == 1:
    #                     grid_content = grid.unapproved_content_1
    #                 elif quadrant_id == 2:
    #                     grid_content = grid.unapproved_content_2
    #                 elif quadrant_id == 3:
    #                     grid_content = grid.unapproved_content_3
    #                 elif quadrant_id == 4:
    #                     grid_content = grid.unapproved_content_4
    #                 elif quadrant_id == 5:
    #                     grid_content = grid.unapproved_content_5
                    
    #                 if grid_content:
    #                     media_list = json.loads(grid_content.media)
    #                     media_list.append(scroller_media_id)
    #                     grid_content.media = json.dumps(media_list)
    #                     grid_content.save()
    #                     grid.approved_status=False
    #                     grid.save()
    #                 else:
    #                     grid_content = GridContent.objects.create(media=json.dumps([scroller_media_id]))
    #                     if quadrant_id == 1:
    #                         grid.unapproved_content_1 = grid_content
    #                     elif quadrant_id == 2:
    #                         grid.unapproved_content_2 = grid_content
    #                     elif quadrant_id == 3:
    #                         grid.unapproved_content_3 = grid_content
    #                     elif quadrant_id == 4:
    #                         grid.unapproved_content_4 = grid_content
    #                     elif quadrant_id == 5:
    #                         grid.unapproved_content_5 = grid_content
    #                     grid.approved_status=False
    #                     grid.save()
    #                 # grid_content=GridContentSerializer(grid_content, context={'request': request}).data
                
    #             # Return success response

    #         else:
    #             data={
    #                 'status': False,
    #                 'message': 'Some Error Occured',
    #                 'token' : token_refresh(request),
    #                 'erorr': str(serializer.errors)
    #             }
    #             return Response(data)

    #         scroller=ScrollerMedia.objects.get(id=scroller_media_id)
    #         scroller=ScrollerMediaSerializer(scroller, context={'request': request}).data
    #         response_data = {
    #             'status': True,
    #             'message': 'ScrollerMedia created and GridContent updated successfully',
    #             'token': token_refresh(request),
    #             'data': scroller,
    #             # 'grid_content': grid_content
    #         }
    #         return Response(response_data)
    #     except Exception as e:
    #         response_data = {
    #             'status': False,
    #             'message': 'Some Error Occurred',
    #             'token': token_refresh(request),
    #             'line_number': sys.exc_info()[-1].tb_lineno,
    #             'error': str(e)
    #         }
    #         return Response(response_data)
        

    def destroy(self, request, *args, **kwargs):
        try:
            # instance=self.get_object()
            # instance.media_file.delete()
            # instance.delete()

            id=self.kwargs['pk']
            grid_id=request.GET.get('grid_id', None)
            quadrant_id=request.GET.get('qudarant_id',None)

            if grid_id and quadrant_id:
                grid=Grid.objects.get(id=grid_id)
                grid.updated_by=request.user

                # Update GridContent in the specified quadrant with ScrollerMedia ID
                if int(quadrant_id) == 1:
                    grid_content = grid.content_1
                elif int(quadrant_id) == 2:
                    grid_content = grid.content_2
                elif int(quadrant_id) == 3:
                    grid_content = grid.content_3
                elif int(quadrant_id) == 4:
                    grid_content = grid.content_4
                elif int(quadrant_id) == 5:
                    grid_content = grid.content_5

                if grid_content:
                    media_list = json.loads(grid_content.media)
                    media_list.remove(int(id))
                    grid_content.media = json.dumps(media_list)
                    grid_content.save()
                    grid.approved_status=False
                    grid.save()
                

            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot delete this media.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)


    # def destroy(self, request, *args, **kwargs):
    #     try:
    #         # instance=self.get_object()
    #         # instance.media_file.delete()
    #         # instance.delete()

    #         id=self.kwargs['pk']
    #         grid_id=request.GET.get('grid_id', None)
    #         quadrant_id=request.GET.get('qudarant_id',None)

    #         if grid_id and quadrant_id:
    #             grid=Grid.objects.get(id=grid_id)
    #             grid.updated_by=request.user

    #             # Update GridContent in the specified quadrant with ScrollerMedia ID
    #             if int(quadrant_id) == 1:
    #                 grid_content = grid.unapproved_content_1
    #             elif int(quadrant_id) == 2:
    #                 grid_content = grid.unapproved_content_2
    #             elif int(quadrant_id) == 3:
    #                 grid_content = grid.unapproved_content_3
    #             elif int(quadrant_id) == 4:
    #                 grid_content = grid.unapproved_content_4
    #             elif int(quadrant_id) == 5:
    #                 grid_content = grid.unapproved_content_5

    #             if grid_content:
    #                 media_list = json.loads(grid_content.media)
    #                 media_list.remove(int(id))
    #                 grid_content.media = json.dumps(media_list)
    #                 grid_content.save()
    #                 grid.approved_status=False
    #                 grid.save()
                

    #         data={
    #             'status': True,
    #             'message': 'Success',
    #             'token' : token_refresh(request),
    #         }
    #         return Response(data)
    #     except Exception as e:
    #         data={
    #             'status': False,
    #             'message': 'Cannot delete this media.',
    #             'token' : token_refresh(request),
    #             'line_number':sys.exc_info()[-1].tb_lineno,
    #             'error': str(e)
    #         }
    #         return Response(data)




class DeviceGroupViewSet(ModelViewSet):
    queryset=DeviceGroup.objects.all()
    serializer_class = DeviceGroupSerializer
    permission_classes = [IsAuthenticated]


    def update(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                if request.data[item]=='null' or request.data[item]=='undefined' or request.data[item]=='None' or request.data[item]=='none' or request.data[item]=='NULL' or request.data[item]=='UNDEFINED':
                    data[item]=None
                else:
                    data[item]=request.data[item]
                        
            if data['refresh_time_choice']=='seconds' or data['refresh_time_choice']=='second':
                data['refresh_time_seconds']=int(data['refresh_time'])
            elif data['refresh_time_choice']=='minutes' or data['refresh_time_choice']=='minute':
                data['refresh_time_seconds']=int(data['refresh_time'])*60
            elif data['refresh_time_choice']=='hours' or data['refresh_time_choice']=='hour':
                data['refresh_time_seconds']=int(data['refresh_time'])*60*60
            instance = self.get_object()

            serializer = DeviceGroupUpdateSerializer(instance, data=data, partial=True,context={'request': request})
            if serializer.is_valid():
                serializer.save()
                logger.info(f"{get_ip_from_request(request)}: Device group with ID {str(serializer.data['id'])} and name '{str(serializer.data['name']) }' updated by {request.user.username}")
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': serializer.data
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': serializer.errors,
                    'token' : token_refresh(request),
                    
                }
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    def create(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                if request.data[item]=='null' or request.data[item]=='undefined' or request.data[item]=='None' or request.data[item]=='none' or request.data[item]=='NULL' or request.data[item]=='UNDEFINED':
                    data[item]=None
                else:
                    data[item]=request.data[item]
                        
            if data['refresh_time_choice']=='seconds' or data['refresh_time_choice']=='second':
                data['refresh_time_seconds']=int(data['refresh_time'])
            elif data['refresh_time_choice']=='minutes' or data['refresh_time_choice']=='minute':
                data['refresh_time_seconds']=int(data['refresh_time'])*60
            elif data['refresh_time_choice']=='hours' or data['refresh_time_choice']=='hour':
                data['refresh_time_seconds']=int(data['refresh_time'])*60*60

            data['created_by'] = request.user.id

            serializer = DeviceGroupUpdateSerializer(data=data,context={'request': request})
            if serializer.is_valid():
                serializer.save()
                logger.info(f"{get_ip_from_request(request)}: Device group with ID {str(serializer.data['id'])} and name '{str(serializer.data['name']) }' created by {request.user.username}")

                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': serializer.data
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': 'Some Error Occured',
                    'token' : token_refresh(request),
                    'error': serializer.errors
                }
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)
        
    def destroy(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            id=instance.id
            if_child_exists=DeviceGroup.objects.filter(parent__id=id).exists()
            if if_child_exists:
                data={
                    'status': False,
                    'message': 'Remove all child groups first.',
                    'token' : token_refresh(request),
                }
                log_warning(data)
                return Response(data)
            exists=DigitialSignageUsers.objects.filter(group__id=id).exists()
            if exists:
                data={
                    'status': False,
                    'message': 'Remove all screens from this group first.',
                    'token' : token_refresh(request),
                }
                log_warning(data)
                return Response(data)
            instance.delete()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success'
            }
            logger.info(f"{get_ip_from_request(request)}: Device group with ID {id} deleted by {request.user.username}")
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot delete this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)
        
    def list(self, request, *args, **kwargs):
        try:
            search=request.query_params.get('search', None)
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None
            queryset = self.get_queryset()
            if search:
                queryset=queryset.filter(name__icontains=search)
            count=queryset.count()
            queryset=self.paginate_queryset(queryset)
            serializer = self.get_serializer(queryset, many=True)
            data={
                'status': True,
                'message': 'Success',
                'count': count,
                'token' : token_refresh(request),
                'result': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        
    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer = DeviceGroupWithIDSerializer(instance).data
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot retrieve this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        


   

    @action(detail=False, methods=['get'])
    def dashboard_list(self, request, *args, **kwargs):
        try:
            search = request.GET.get('search', '')
            queryset = DeviceGroup.objects.all()

            if search != '':
                queryset = queryset.filter(Q(name__icontains=search) | Q(name=search))

            # Apply filtering based on user role
            publisher = Publishers.objects.filter(user=request.user).first()
            role = publisher.policy.role
            if role != 'administrator':
                device_groups = json.loads(publisher.policy.device_group)
                ids_list = [item["id"] for item in device_groups]
                queryset = queryset.filter(id__in=ids_list)

            # Sort queryset to have parents first, then children
            queryset = queryset.order_by('parent', 'id')

            count = queryset.count()
            queryset = self.paginate_queryset(queryset)
            serializers = DeviceGroupSerializer(queryset, many=True)
            data = {
                'status': True,
                'message': 'Success',
                'count': count,
                'token': token_refresh(request),
                'data': serializers.data
            }
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

        

    @action(detail=False, methods=['get'])
    def group_list(self, request, *args, **kwargs):
        try:
            publisher=Publishers.objects.filter(user=request.user).first()
            role=publisher.policy.role
            queryset=DeviceGroup.objects.all()
            if role!='administrator':
                device_groups=json.loads(publisher.policy.device_group)
                ids_list = [item["id"] for item in device_groups]
                queryset=queryset.filter(id__in=ids_list)
            serializers=DeviceGroupSerializer(queryset, many=True)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'role':role,
                'data': serializers.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Error Occured .',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        
  



    @action(detail=True, methods=['get'])
    def get_group_media(self, request, *args, **kwargs):
        try:
            default_data={
                            "id": 0,
                            "media": [],
                            "ticker_text": "",
                            "ticker_text_color": "",
                            "ticker_visibility":"",
                            "ticker_position":"top",
                            "ticker_font_size":10,
                            "ticker_background_color": "",
                            "youtube_video_link": "",
                            "rss_feed_link": "",
                            "marquee_content_type": "ticker",
                            "group_name": group_name
                        }
            pk=kwargs['pk']
            instance=DeviceGroup.objects.get(id=int(pk))
            group_name=instance.name
            content=instance.content
            if content==None:
                data={
                    'data':default_data,
                    'status': True,
                    'message': 'No content found',
                    'token' : token_refresh(request),
                }
                return Response(data)
            content=GroupContent.objects.get(id=content.id)
            content=GroupContentSerializer(content, context={'request': request}).data
            media=content['media']
            media=json.loads(media)
            media=ScrollerMedia.objects.filter(id__in=media)
            media=ScrollerMediaSerializer(media, many=True,context={'request':request} ).data
            content['media']=media
            content['group_name']=group_name
            
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': content
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot delete this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        
    @action(detail=True, methods=['post'])
    def set_group_media(self, request, *args, **kwargs):
        try:
            pk=kwargs['pk']
            data={}
            for item in request.data:
                data[item]=request.data[item]
            instance=DeviceGroup.objects.get(id=int(pk))
            if 'media' in data:
                data['media']=json.dumps(list(map(lambda x: x['id'], json.loads(data['media']))))
            serializer=GroupContentSerializer(data=data, context={'request': request})
            if serializer.is_valid():
                serializer.save()
                instance.content=GroupContent.objects.get(id=serializer.data['id'])
                instance.save()
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': serializer.data
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': 'Some Error Occured',
                    'token' : token_refresh(request),
                    'error': serializer.errors
                }
                return Response(data)
            
        except Exception as e:
            data={
                'status': False,
                'message': 'Some error occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)




    #apis for groups list main page
    
    @action(detail=False, methods=['get'])
    def get_users_list_in_group(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search', '')
            selected_group_ids=[]
            if len(selected_group_ids)>0:
                users=DigitialSignageUsers.objects.filter(groups__in=selected_group_ids)
            else:
                users=DigitialSignageUsers.objects.all()
            
            if search!='':
                users=users.filter(Q(name__icontains=search) | Q(name=search))
            
            count=users.count()
            users=self.paginate_queryset(users)
            serializers=DigitialSignageUsersSerializer(users, many=True)
            data={
                'status': True,
                'message': 'Success',
                'count': count,
                'token' : token_refresh(request),
                'data': serializers.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot delete this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)    
    
    @action(detail=False, methods=['get'])
    def nested_groups_tree(self, request, *args, **kwargs):
        try:
            
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': get_group_tree()
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot delete this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

       
    def get_children(self, parent_id, data):
        children=[]
        for each in data:
            if each['parent']==parent_id:
                children.append(each)
        for each in children:
            each['children']=self.get_children(each['id'], data)
        return children
    

    #apis to add or remove users in group
    @action(detail=True, methods=['get'])
    def get_users_in_group(self, request, *args, **kwargs):
        try:
            pk=kwargs['pk']
            # instance=DeviceGroup.objects.get(id=int(pk))
            users=DigitialSignageUsers.objects.filter(group__id=int(pk))
            serializers=DigitialSignageUsersSerializer(users, many=True)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializers.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot delete this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        
    @action(detail=True, methods=['post'])
    def add_users_in_group(self, request, *args, **kwargs):
        try:
            pk = kwargs['pk']
            DigitialSignageUsers.objects.filter(group__id=int(pk)).update(group=None)

            #adding users to this group
            instance=DeviceGroup.objects.get(id=int(pk))
            users=request.data['users']
            users=json.loads(users)
            user_ids=[each['id'] for each in users]
            DigitialSignageUsers.objects.filter(id__in=user_ids).update(group=instance)

            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
            }
            return Response(data)

        except Exception as e:
            data = {
                'status': False,
                'message': 'Cannot add users to this group.',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)            

    @action(detail=True, methods=['post'])
    def create_grid(self, request, *args, **kwargs):
        try:
            pk=kwargs['pk']
            layout_id=request.data['layout_id']
            instance=DeviceGroup.objects.get(id=int(pk))
            
            grid=Grid.objects.create(layout=int(layout_id))
            grid.save()
            instance.grid=grid
            instance.save()
            data={
                'status': True,
                'message': 'Success',
                'grid_id': grid.id,
                'token' : token_refresh(request),
            }
            logger.info(f"{get_ip_from_request(request)}: Grid with ID {grid.id} created  by {request.user.username}")
            return Response(data)
        
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot add users in this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)



    @action(detail=False, methods=['post'])
    def save_content(self, request, *args, **kwargs):
        try:
            
            data={}
            grid_id=request.data.get('grid_id', None)
            if grid_id=='' or grid_id==None or grid_id=='null' or grid_id=='undefined':
                grid_id=None

            if grid_id==None:
                data={
                    'status': False,
                    'message': 'Please select a grid first.',
                    'token' : token_refresh(request),
                    'error': 'Please select a grid first.'
                }
                log_warning(data)
                return Response(data)
            qudarant_id=request.data.get('qudarant_id', '1')
            qudarant_id=int(qudarant_id)
            orientation=ContentPlaylist.objects.filter(grid__id=int(grid_id)).first().orientation
            for item in request.data:
                data[item]=request.data[item]

            if 'media' in data:
                data['media']=json.dumps(list(map(lambda x: x['id'], json.loads(data['media']))))


            serializer=GridContentSerializer(data=data, context={'request': request})
            if serializer.is_valid():
                serializer.save()
                id=serializer.data['id']

                grid=Grid.objects.get(id=int(grid_id))
                if qudarant_id==1:
                    grid.content_1=GridContent.objects.get(id=int(id))
                elif qudarant_id==2:
                    grid.content_2=GridContent.objects.get(id=int(id))
                elif qudarant_id==3:
                    grid.content_3=GridContent.objects.get(id=int(id))
                elif qudarant_id==4:
                    grid.content_4=GridContent.objects.get(id=int(id))
                elif qudarant_id==5:
                    grid.content_5=GridContent.objects.get(id=int(id))

                grid.save()

            
                
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'type':grid.type,
                    'orientation': orientation,
                    'data': serializer.data
                }
                logger.info(f"{get_ip_from_request(request)}: Content with ID {id} saved in quadrant {qudarant_id} of grid with ID {grid_id} by {request.user.username}")
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': 'Some Error Occured',
                    'token' : token_refresh(request),
                    'error': serializer.errors
                }
                return Response(data)
            
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot add users in this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)

            return Response(data)
        


    @action(detail=True, methods=['get'])
    def get_grid_content(self, request, *args, **kwargs):
        try:
           
            id=kwargs['pk']
            qudarant_id=request.GET.get('qudarant_id', '1')
            qudarant_id=int(qudarant_id)
            grid=Grid.objects.get(id=int(id))
            grid_content=None
            default_data={
                            "id": 0,
                            "media": [],
                            "ticker_text": "",
                            "ticker_text_color": "",
                            "ticker_visibility":"",
                            "ticker_position":"top",
                            "ticker_font_size":10,
                            "ticker_background_color": "",
                            "youtube_video_link": "",
                            "rss_feed_link": "",
                            "marquee_content_type": "ticker",
                            "group_name": ContentPlaylist.objects.filter(grid=grid).first().name
                        }
            if qudarant_id==1:
                grid_content=grid.content_1
            elif qudarant_id==2:
                grid_content=grid.content_2
            elif qudarant_id==3:
                grid_content=grid.content_3
            elif qudarant_id==4:
                grid_content=grid.content_4
            elif qudarant_id==5:
                grid_content=grid.content_5
            
            if grid_content==None:
                data={
                    'data':default_data,
                    'status': True,
                    'message': 'No content found',
                    'token' : token_refresh(request),
                }
                return Response(data)

            # print(grid_content)
            content=GridContentSerializer(grid_content, context={'request': request}).data
            media=content['media']
            media=json.loads(media)
            media=ScrollerMedia.objects.filter(id__in=media)
            media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data

            # youtube_video_link=content['youtube_video_link']
            # youtube_video_link=get_embedded_link(youtube_video_link)
            # content['youtube_video_link']=youtube_video_link


            content['media']=media
            content['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name



            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': content
            }
            return Response(data)
        
        except Exception as e:
            data={
                'status': False,
                'message': 'Error in getting grid content.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }

            return Response(data)


 

    @action(detail=True, methods=['get'])
    def set_grid_from_template(self, request, *args, **kwargs):
        try:
            id=kwargs['pk']
            qudarant_id=request.GET.get('qudarant_id', '1')
            qudarant_id=int(qudarant_id)
            template_id=request.GET.get('template_id','')
            if template_id=='' or template_id==None or template_id=='null' or template_id=='undefined':
                template_id=None

            if template_id==None:
                data={
                    'status': False,
                    'message': 'Template ID is required',
                    'token' : token_refresh(request),
                    'error': 'Template ID is required'
                }
                log_warning(data)
                return Response(data)

            template_id=int(template_id)
            grid=Grid.objects.get(id=int(id))
            template=GridContent.objects.get(id=template_id)

            #duplicate this template with new id and template false variable
            template=GridContent.objects.get(id=template_id)
            template.id=None
            template.template=False
            template.save()
            


            if qudarant_id==1:
                grid.content_1=template
            elif qudarant_id==2:
                grid.content_2=template
            elif qudarant_id==3:
                grid.content_3=template
            elif qudarant_id==4:
                grid.content_4=template
            elif qudarant_id==5:
                grid.content_5=template


            grid.save()
            data={
                'status':True,
                'message':"Content has been updated successfully",
                'token' : token_refresh(request)
                }
            logger.info(f"{get_ip_from_request(request)}: Grid with ID {grid.id} quadrant {qudarant_id} set with new content from template ID {template_id} by {request.user.username}")
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Error in getting grid content.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)       
   
    @action(detail=True, methods=['post'])
    def set_schedule_content(self, request, *args, **kwargs):
        try:
            pk=kwargs['pk']
            schedule_data=request.data.get('schedule_data', '[]')
            parsed_schedule_data=json.loads(schedule_data)
            for each in parsed_schedule_data:
                # check template in each dictionary
                if 'template' in each:
                    pass
                else:
                    data={
                        'status': False,
                        'message': 'Schedule Not Correct',
                        'token' : token_refresh(request),
                    }
                    return Response(data)
            content=ContentSchedule.objects.filter(device_group__id=int(pk)).first()
            if content==None:
                data={
                    'device_group': int(pk),
                    'schedule_data':schedule_data
                }
                serializer=ContentScheduleSerializer(data=data, context={'request': request})
                if serializer.is_valid():
                    serializer.save()
                    data={
                        'status': True,
                        'message': 'Success',
                        'token' : token_refresh(request),
                        'data': serializer.data
                    }
                    return Response(data)
                else:
                    data={
                        'status': False,
                        'message': 'Some Error Occured',
                        'token' : token_refresh(request),
                        'error': serializer.errors
                    }
                    return Response(data)
            else:
                schedule_data=request.data.get('schedule_data', '[]')
                # self.process_schedule_data(int(pk), schedule_data)
                content=ContentSchedule.objects.get(device_group__id=int(pk))
                content.schedule_data=schedule_data
                content.save()
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': ContentScheduleSerializer(content).data
                }
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot add users in this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        


        
        

    @action(detail=True, methods=['get'])
    def get_schedule_content(self, request, *args, **kwargs):
        try:
            pk=kwargs['pk']
            content=ContentSchedule.objects.filter(device_group__id=int(pk)).first()
            if content==None:
                data={
                    'status': True,
                    'message': 'No content found',
                    'token' : token_refresh(request),
                    'data': []
                }
                return Response(data)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': json.loads(content.schedule_data)
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot add users in this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

                



    # set default playlist when no schedule is set
    @action(detail=True, methods=['post'])
    def set_default_playlist(self, request, *args, **kwargs):
        try:
            group=self.get_object()
            playlist_id=request.data.get('playlist_id', None)
            playlist=ContentPlaylist.objects.filter(id=int(playlist_id)).first()
            if playlist==None:
                data={
                    'status': False,
                    'message': 'Playlist not found.',
                    'token' : token_refresh(request),
                    'line_number':sys.exc_info()[-1].tb_lineno,
                    'error': 'Playlist not found.'
                }
                return Response(data)
            group.default_playlist=playlist
            group.save()
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': ContentPlaylistSerializer(playlist).data
            }
            return Response(data)
        
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot add users in this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        

    @action(detail=True, methods=['get'])
    def get_default_playlist(self, request, *args, **kwargs):
        try:
            group=self.get_object()
            playlist=group.default_playlist
            if playlist:
                playlist_id=playlist.id
            else:
                playlist_id=None
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': {
                    'playlist_id': playlist_id,
                    'playlist_lists': ContentPlaylist.objects.all().order_by('-created_date').values('id', 'name')
                }
            }
            return Response(data)
        
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot add users in this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)


class VideoStreamViewSet(ViewSet):
    permission_classes = [IsAuthenticated]
    def list(self,request):
        try:
            video_id = request.GET.get('id')
            video = ScrollerMedia.objects.get(id=int(video_id))
            video_link = video.media_file.path
            # print(video_link)
            def file_iterator(video_path, chunk_size=8192):
                with open(video_path, 'rb') as f:
                    while True:
                        chunk = f.read(chunk_size)
                        if not chunk:
                            break
                        yield chunk
            response = StreamingHttpResponse(file_iterator(video_link))
            response['Content-Type'] = 'video/mp4'
            response['Accept-Ranges'] = 'bytes'
            response['Content-Disposition'] = 'inline; filename=' + os.path.basename(video_link)
            return response
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot add users in this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            raise Exception(data)
        



class VideoStreamPage(ViewSet):
    def list(self,request):
        try:
            
            html='''
<html>

<head>
    <link href=”//vjs.zencdn.net/7.0/video-js.min.css” rel=”stylesheet”>
    <script src=”//vjs.zencdn.net/7.0/video.min.js”></script>
</head>

<body>
    <video id="my-player" class="video-js" controls muted autoplay loop // poster="//vjs.zencdn.net/v/oceans.png"
        data-setup="{autoplay: true, controls: true, muted: true, loop: true}">
        <source src="http://192.168.3.178:8000/media/scroller_media/test_video_2.mp4" type="video/mp4">
        </source>
        <p class="vjs-no-js">
            To view this video please enable JavaScript, and consider upgrading to
            a web browser that
            <a href="http://videojs.com/html5-video-support/" target="_blank">
                supports HTML5 video
            </a>
        </p>
    </video>
</body>

</html>

'''
            return HttpResponse(html)

        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot add users in this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            raise Exception(data)


class PlaylistViewPage(ModelViewSet):
    queryset=ContentPlaylist.objects.all()
    serializer_class = ContentPlaylistSerializer
    permission_classes = [IsAuthenticated]


    def create(self,request):
        try:
            data={}
            for item in request.data:
                data[item]=request.data[item]
            # check if already exists with same name
            if ContentPlaylist.objects.filter(name=data['name']).exists():
                data={
                    'status': False,
                    'message': 'Playlist with same name already exists.',
                    'token' : token_refresh(request),
                    'error': 'Playlist with same name already exists.'
                }
                return Response(data)
            data['created_by']=request.user.id
            serializer=ContentPlaylistSerializer(data=data, partial=True)
            if serializer.is_valid():
                serializer.save()
                data={
                    'status': True,
                    'message': 'Playlist Created Successfully',
                    'token' : token_refresh(request),
                    'data': serializer.data
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': 'Some Error Occured',
                    'token' : token_refresh(request),
                    'error': serializer.errors
                }
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot create playlist.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        

    def list(self,request):
        try:
            search = request.GET.get('search', '')
            publisher=Publishers.objects.filter(user=request.user).first()
            role=publisher.policy.role
            queryset = ContentPlaylist.objects.all()
            if role!='administrator':
                queryset=queryset.filter(created_by=request.user)
            if search != '':
                queryset = queryset.filter(Q(name__icontains=search) | Q(name=search))
            count = queryset.count()
            queryset = self.paginate_queryset(queryset)
            serializers = ContentPlaylistSerializer(queryset, many=True)
            data = {
                'status': True,
                'message': 'Success',
                'count': count,
                'token': token_refresh(request),
                'data': serializers.data
            }
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Error Occurred Creating Publisher',
                'error': str(e),
                'token': token_refresh(request)
            }
            return Response(data)
        

    def retrieve(self, request, pk=None):
        try:
            queryset = ContentPlaylist.objects.get(id=int(pk))
            serializer = ContentPlaylistSerializer(queryset)
            data = serializer.data
            response_data = {
                'status': True,
                'message': 'Retrieved Successfully',
                'data': data,
                'token': token_refresh(request)
            }
            return Response(response_data)
        except Exception as e:
            data = {
                'status': False,
                'token': token_refresh(request),
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        

    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            playlist_id = instance.id

            # Check if the playlist ID is used in any ContentSchedule
            schedules = ContentSchedule.objects.filter(schedule_data__icontains=f'"{playlist_id}"')

            if schedules.exists():
                schedule_info = []
                for schedule in schedules:
                    device_group = schedule.device_group
                    if device_group:
                        screen = DigitialSignageUsers.objects.filter(group=device_group).first()
                        if screen:
                            schedule_info.append(f'Group: {device_group.name}, Screen: {screen.name}')
                        else:
                            schedule_info.append(f'Group: {device_group.name}, No screen associated')
                    else:
                        schedule_info.append('No group associated with this Playlist')

                # Return message with group and screen details
                return Response({
                    'status': False,
                    'message': f'This playlist is currently being used in the : {", ".join(schedule_info)}. Please delete the schedules first.'
                })

            grid=instance.grid
            # If no schedules are using this playlist, delete it
            instance.delete()
            if grid:
                grid.delete()
            return Response({
                'status': True,
                'message': 'Playlist deleted successfully.',
                'token': token_refresh(request)
            })
        except Exception as e:
            return Response({
                'status': False,
                'message': 'Cannot delete playlist.',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            })

    @action(detail=False, methods=['get'])
    def unapproved_playlists(self, request, pk=None):
        try:
            queryset = ContentPlaylist.objects.exclude(grid=None)
            queryset = queryset.exclude(
                grid__content_1=None,
                grid__content_2=None,
                grid__content_3=None,
                grid__content_4=None,
                grid__content_5=None,
                # grid__unapproved_content_1=None,
                # grid__unapproved_content_2=None,
                # grid__unapproved_content_3=None,
                # grid__unapproved_content_4=None,
                # grid__unapproved_content_5=None,
            )
            queryset = queryset.filter(grid__approved_status=False)
            serializers = ContentPlaylistSerializer(queryset, many=True)
            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'data': serializers.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Error while getting unapproved playlists.',
                'token': token_refresh(request),
                'error': str(e)
            }
            return Response(data)
        
    @action(detail=True, methods=['post'])
    def approve_playlist(self, request, pk=None):
        try:
            queryset = ContentPlaylist.objects.get(id=pk)
            grid = queryset.grid
            if grid:
                #make a copy of every unapproved content and save it in content
                # grid.content_1 = grid.unapproved_content_1
                # grid.content_2 = grid.unapproved_content_2
                # grid.content_3 = grid.unapproved_content_3
                # grid.content_4 = grid.unapproved_content_4

                content_1 = grid.content_1
                content_2 = grid.content_2
                content_3 = grid.content_3
                content_4 = grid.content_4
                content_5 = grid.content_5
                if content_1:
                    content_1.id=None
                    content_1.save()
                if content_2:
                    content_2.id=None
                    content_2.save()
                if content_3:
                    content_3.id=None
                    content_3.save()
                if content_4:
                    content_4.id=None
                    content_4.save()
                if content_5:
                    content_5.id=None
                    content_5.save()

                grid.content_1 = content_1
                grid.content_2 = content_2
                grid.content_3 = content_3
                grid.content_4 = content_4
                grid.content_5 = content_5
                grid.ticker_text=grid.ticker_text
                grid.ticker_text_color=grid.ticker_text_color
                grid.ticker_visibility=grid.ticker_visibility
                grid.ticker_position=grid.ticker_position
                grid.ticker_font_size=grid.ticker_font_size
                grid.ticker_background_color=grid.ticker_background_color
                grid.rss_feed_link=grid.rss_feed_link
                grid.marquee_content_type=grid.marquee_content_type

                grid.approved_status = True
                grid_type = grid.type
                grid.save()

                ContentApprovalHistory.objects.create(
                    playlist_name=queryset.name,
                    content_1=content_1,
                    content_2=content_2,
                    content_3=content_3,
                    content_4=content_4,
                    content_5=content_5,
                    ticker_text=grid.ticker_text,
                    ticker_text_color=grid.ticker_text_color,
                    ticker_visibility=grid.ticker_visibility,
                    ticker_position=grid.ticker_position,
                    ticker_font_size=grid.ticker_font_size,
                    ticker_background_color=grid.ticker_background_color,
                    rss_feed_link=grid.rss_feed_link,
                    marquee_content_type=grid.marquee_content_type,
                    approved_by=request.user,
                    orientation=queryset.orientation,
                    grid_type=grid_type,

                )
                data = {
                    'status': True,
                    'message': 'Playlist approved successfully.',
                    'token': token_refresh(request)
                }
                return Response(data)
            else:
                data = {
                    'status': False,
                    'message': 'No grid associated with this playlist.',
                    'token': token_refresh(request)
                }
                return Response(data)
        
        except Exception as e:
            # Handle any other exceptions
            data = {
                'status': False,
                'message': 'Error while approving the playlist.',
                'token': token_refresh(request),
                'error': str(e)
            }
            return Response(data)
        

    
    # @action(detail=False, methods=['post'])
    # def save_ticker_content(self, request, *args, **kwargs):
    #     try:
    #         # Prepare data
    #         data = {}
    #         for item in request.data:
    #             data[item] = request.data[item]

    #         # Validate grid_id
    #         grid_id = request.data.get('grid_id', None)
    #         if grid_id in [None, '', 'null', 'undefined']:
    #             grid_id = None

    #         if grid_id is None:
    #             response_data = {
    #                 'status': False,
    #                 'message': 'Please select a grid first.',
    #                 'token': token_refresh(request),
    #                 'error': 'Please select a grid first.'
    #             }
    #             log_warning(response_data)
    #             return Response(response_data)

    #         # Fetch grid
    #         grid = Grid.objects.get(id=int(grid_id))

    #         # Update fields
    #         # grid.unapproved_ticker_text = data.get('ticker_text')
    #         # grid.unapproved_ticker_text_color = data.get('ticker_text_color')
    #         # grid.unapproved_ticker_visibility = data.get('ticker_visibility')
    #         # grid.unapproved_ticker_position = data.get('ticker_position')
    #         # grid.unapproved_ticker_font_size = data.get('ticker_font_size')
    #         # grid.unapproved_ticker_background_color = data.get('ticker_background_color')
    #         # grid.unapproved_rss_feed_link = data.get('rss_feed_link')
    #         # grid.unapproved_marquee_content_type = data.get('marquee_content_type')


    #         grid.ticker_text = data.get('ticker_text')
    #         grid.ticker_text_color = data.get('ticker_text_color')
    #         grid.ticker_visibility = data.get('ticker_visibility')
    #         grid.ticker_position = data.get('ticker_position')
    #         grid.ticker_font_size = data.get('ticker_font_size')
    #         grid.ticker_font = data.get('ticker_font')
    #         grid.ticker_background_color = data.get('ticker_background_color')
    #         grid.rss_feed_link = data.get('rss_feed_link')
    #         grid.marquee_content_type = data.get('marquee_content_type')
    #         grid.widget=data.get('widget')
    #         weather_api_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid=54e936161b7776efef5c73399f516d01"
    #         response = requests.get(weather_api_url,timeout=5)
    #         weather_data = response.json()
    #         grid.city=data.get('city')
    #         grid.widget_position=data.get('widget_position')
    #         grid.approved_status=False
    #         grid.save()
            

    #         # Success response
    #         response_data = {
    #             'status': True,
    #             'message': 'Ticker content saved successfully.',
    #             'token': token_refresh(request),
    #         }
    #         logger.info(f"{get_ip_from_request(request)}: Ticker content saved for grid ID {grid_id} by {request.user.username}")
    #         return Response(response_data)

    #     except Grid.DoesNotExist:
    #         error_data = {
    #             'status': False,
    #             'message': 'Grid not found.',
    #             'token': token_refresh(request),
    #             'error': f'Grid with ID {grid_id} does not exist.'
    #         }
    #         log_warning(error_data)
    #         return Response(error_data)

    #     except Exception as e:
    #         # Error handling
    #         error_data = {
    #             'status': False,
    #             'message': 'An error occurred while saving ticker content.',
    #             'token': token_refresh(request),
    #             'line_number': sys.exc_info()[-1].tb_lineno,
    #             'error': str(e)
    #         }
    #         log_error(error_data, request)
    #         return Response(error_data)


    @action(detail=False, methods=['post'])
    def save_ticker_content(self, request, *args, **kwargs):
        try:
            # Prepare data
            data = {item: request.data[item] for item in request.data}

            # Validate grid_id
            grid_id = request.data.get('grid_id', None)
            if grid_id in [None, '', 'null', 'undefined']:
                grid_id = None

            if grid_id is None:
                response_data = {
                    'status': False,
                    'message': 'Please select a grid first.',
                    'token': token_refresh(request),
                    'error': 'Please select a grid first.'
                }
                log_warning(response_data)
                return Response(response_data)

            # Fetch grid
            grid = Grid.objects.get(id=int(grid_id))

            # Validate city
            city = data.get('city')
            if city:
                weather_api_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid=54e936161b7776efef5c73399f516d01"
                try:
                    response = requests.get(weather_api_url, timeout=5)
                    weather_data = response.json()

                    if weather_data.get("message") == "city not found":
                        error_data = {
                            'status': False,
                            'message': 'Invalid city name. Please enter a valid city.',
                            'token': token_refresh(request),
                            'error': f'City "{city}" not found.'
                        }
                        log_warning(error_data)
                        return Response(error_data)
                except requests.exceptions.RequestException as e:
                    error_data = {
                        'status': False,
                        'message': 'Weather API request failed.',
                        'token': token_refresh(request),
                        'error': str(e)
                    }
                    log_error(error_data, request)
                    return Response(error_data)

            # Update fields
            grid.ticker_text = data.get('ticker_text')
            grid.ticker_text_color = data.get('ticker_text_color')
            grid.ticker_visibility = data.get('ticker_visibility')
            grid.ticker_position = data.get('ticker_position')
            grid.ticker_font_size = data.get('ticker_font_size')
            grid.ticker_font = data.get('ticker_font')
            grid.ticker_background_color = data.get('ticker_background_color')
            grid.rss_feed_link = data.get('rss_feed_link')
            grid.marquee_content_type = data.get('marquee_content_type')
            grid.widget = data.get('widget')
            grid.city = city
            grid.widget_position = data.get('widget_position')
            grid.approved_status = False
            grid.save()

            # Success response
            response_data = {
                'status': True,
                'message': 'Ticker content saved successfully.',
                'token': token_refresh(request),
            }
            logger.info(f"{get_ip_from_request(request)}: Ticker content saved for grid ID {grid_id} by {request.user.username}")
            return Response(response_data)

        except Grid.DoesNotExist:
            error_data = {
                'status': False,
                'message': 'Grid not found.',
                'token': token_refresh(request),
                'error': f'Grid with ID {grid_id} does not exist.'
            }
            log_warning(error_data)
            return Response(error_data)

        except Exception as e:
            # Error handling
            error_data = {
                'status': False,
                'message': 'An error occurred while saving ticker content.',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(error_data, request)
            return Response(error_data)





    # @action(detail=True, methods=['post'])
    # def approve_playlist(self, request, pk=None):
    #     try:
    #         queryset = ContentPlaylist.objects.get(id=pk)
    #         grid = queryset.grid
    #         if grid:
    #             #make a copy of every unapproved content and save it in content
    #             # grid.content_1 = grid.unapproved_content_1
    #             # grid.content_2 = grid.unapproved_content_2
    #             # grid.content_3 = grid.unapproved_content_3
    #             # grid.content_4 = grid.unapproved_content_4
    #             # grid.content_5 = grid.unapproved_content_5

    #             unapproved_content_1 = grid.unapproved_content_1
    #             unapproved_content_2 = grid.unapproved_content_2
    #             unapproved_content_3 = grid.unapproved_content_3
    #             unapproved_content_4 = grid.unapproved_content_4
    #             unapproved_content_5 = grid.unapproved_content_5
    #             if unapproved_content_1:
    #                 unapproved_content_1.id=None
    #                 unapproved_content_1.save()
    #             if unapproved_content_2:
    #                 unapproved_content_2.id=None
    #                 unapproved_content_2.save()
    #             if unapproved_content_3:
    #                 unapproved_content_3.id=None
    #                 unapproved_content_3.save()
    #             if unapproved_content_4:
    #                 unapproved_content_4.id=None
    #                 unapproved_content_4.save()
    #             if unapproved_content_5:
    #                 unapproved_content_5.id=None
    #                 unapproved_content_5.save()

    #             grid.content_1 = unapproved_content_1
    #             grid.content_2 = unapproved_content_2
    #             grid.content_3 = unapproved_content_3
    #             grid.content_4 = unapproved_content_4
    #             grid.content_5 = unapproved_content_5
    #             grid.ticker_text=grid.unapproved_ticker_text
    #             grid.ticker_text_color=grid.unapproved_ticker_text_color
    #             grid.ticker_visibility=grid.unapproved_ticker_visibility
    #             grid.ticker_position=grid.unapproved_ticker_position
    #             grid.ticker_font_size=grid.unapproved_ticker_font_size
    #             grid.ticker_background_color=grid.unapproved_ticker_background_color
    #             grid.rss_feed_link=grid.unapproved_rss_feed_link
    #             grid.marquee_content_type=grid.unapproved_marquee_content_type

    #             grid.approved_status = True
    #             grid_type = grid.type
    #             grid.save()

    #             ContentApprovalHistory.objects.create(
    #                 playlist_name=queryset.name,
    #                 content_1=unapproved_content_1,
    #                 content_2=unapproved_content_2,
    #                 content_3=unapproved_content_3,
    #                 content_4=unapproved_content_4,
    #                 ticker_text=grid.unapproved_ticker_text,
    #                 ticker_text_color=grid.unapproved_ticker_text_color,
    #                 ticker_visibility=grid.unapproved_ticker_visibility,
    #                 ticker_position=grid.unapproved_ticker_position,
    #                 ticker_font_size=grid.unapproved_ticker_font_size,
    #                 ticker_background_color=grid.unapproved_ticker_background_color,
    #                 rss_feed_link=grid.unapproved_rss_feed_link,
    #                 marquee_content_type=grid.unapproved_marquee_content_type,
    #                 approved_by=request.user,
    #                 orientation=queryset.orientation,
    #                 grid_type=grid_type,

    #             )
    #             data = {
    #                 'status': True,
    #                 'message': 'Playlist approved successfully.',
    #                 'token': token_refresh(request)
    #             }
    #             return Response(data)
    #         else:
    #             data = {
    #                 'status': False,
    #                 'message': 'No grid associated with this playlist.',
    #                 'token': token_refresh(request)
    #             }
    #             return Response(data)
        
    #     except Exception as e:
    #         # Handle any other exceptions
    #         data = {
    #             'status': False,
    #             'message': 'Error while approving the playlist.',
    #             'token': token_refresh(request),
    #             'error': str(e)
    #         }
    #         return Response(data)


    @action(detail=False, methods=['get'])
    def content_history_approval_list(self, request, *args, **kwargs):
        try:
            # Extract the search parameter from the request
            search = request.GET.get('search', None)
            if search in ['', None, 'null', 'undefined']:
                search = None

            # Query the ContentApprovalHistory model
            queryset = ContentApprovalHistory.objects.all()
            if search:
                queryset = queryset.filter(playlist_name__icontains=search)

            # Count total results
            count = queryset.count()

            # Paginate the queryset
            page = self.paginate_queryset(queryset)
            if page is not None:
                serializer = ContentApprovalHistorySerializer(page, many=True)
            else:
                serializer = ContentApprovalHistorySerializer(queryset, many=True)

            # Prepare the response data
            data = {
                'status': True,
                'message': 'Success',
                'count': count,
                'token': token_refresh(request),
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            # Handle any exceptions and return error response
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
    


    @action(detail=True, methods=['get'])
    def content_history_approval_for_preview(self, request, *args, **kwargs):
        try:
            id=kwargs['pk']
            playlist=ContentApprovalHistory.objects.get(id=int(id))
            content_1=playlist.content_1
            content_2=playlist.content_2
            content_3=playlist.content_3
            content_4=playlist.content_4
            grid_type=playlist.grid_type
            group_name=playlist.playlist_name
            default_data={
                            "id": 0,
                            "media": [],
                            "ticker_text": "",
                            "ticker_text_color": "",
                            "ticker_visibility":"",
                            "ticker_position":"top",
                            "ticker_font_size":10,
                            "ticker_background_color": "",
                            "youtube_video_link": "",
                            "rss_feed_link": "",
                            "marquee_content_type": "ticker",
                            # "group_name": group_name
                        }

            
            if content_1==None:
                content_1=default_data
            else:
                content_1=GridContentSerializer(content_1, context={'request': request}).data
                media=content_1['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_1['media']=media
                # content_1['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            if content_2==None:
                content_2=default_data
            else:
                content_2=GridContentSerializer(content_2, context={'request': request}).data
                media=content_2['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_2['media']=media
                # content_2['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            if content_3==None:
                content_3=default_data
            else:
                content_3=GridContentSerializer(content_3, context={'request': request}).data
                media=content_3['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_3['media']=media
                # content_3['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            if content_4==None:
                content_4=default_data
            else:
                content_4=GridContentSerializer(content_4, context={'request': request}).data
                media=content_4['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_4['media']=media
                # content_4['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': {
                    'grid_type': grid_type,
                    'content_1': content_1,
                    'content_2': content_2,
                    'content_3': content_3,
                    'content_4': content_4,
                    'ticker_text':playlist.ticker_text,
                    'ticker_text_color':playlist.ticker_text_color,
                    'ticker_visibility':playlist.ticker_visibility,
                    'ticker_position':playlist.ticker_position,
                    'ticker_font_size':playlist.ticker_font_size,
                    'ticker_background_color':playlist.ticker_background_color,
                    'rss_feed_link':playlist.rss_feed_link,
                    'marquee_content_type':playlist.marquee_content_type,
                }
            }
            return Response(data)
        
        except Exception as e:
            data={
                'status': False,
                'message': 'Error in getting grid content.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }

            return Response(data)
        


    @action(detail=True, methods=['get'])
    def unapproved_content_for_preview(self, request, *args, **kwargs):
        try:
            id=kwargs['pk']
            playlist=ContentPlaylist.objects.get(id=int(id))
            grid=playlist.grid
            # content_1=grid.unapproved_content_1
            # content_2=grid.unapproved_content_2
            # content_3=grid.unapproved_content_3
            # content_4=grid.unapproved_content_4
            # content_5=grid.unapproved_content_5

            content_1=grid.content_1
            content_2=grid.content_2
            content_3=grid.content_3
            content_4=grid.content_4
            content_5=grid.content_5

            grid_type=grid.type
            group_name=playlist.name
            default_data={
                            "id": 0,
                            "media": [],
                            "ticker_text": "",
                            "ticker_text_color": "",
                            "ticker_visibility":"",
                            "ticker_position":"top",
                            "ticker_font_size":10,
                            "ticker_background_color": "",
                            "youtube_video_link": "",
                            "rss_feed_link": "",
                            "marquee_content_type": "ticker",
                            "group_name": group_name
                        }

            
            if content_1==None:
                content_1=default_data
            else:
                content_1=GridContentSerializer(content_1, context={'request': request}).data
                media=content_1['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_1['media']=media
                content_1['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            if content_2==None:
                content_2=default_data
            else:
                content_2=GridContentSerializer(content_2, context={'request': request}).data
                media=content_2['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_2['media']=media
                content_2['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            if content_3==None:
                content_3=default_data
            else:
                content_3=GridContentSerializer(content_3, context={'request': request}).data
                media=content_3['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_3['media']=media
                content_3['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            if content_4==None:
                content_4=default_data
            else:
                content_4=GridContentSerializer(content_4, context={'request': request}).data
                media=content_4['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_4['media']=media
                content_4['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            
            if content_5==None:
                content_5=default_data
            else:
                content_5=GridContentSerializer(content_5, context={'request': request}).data
                media=content_5['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_5['media']=media
                content_5['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': {
                    'grid_type': grid_type,
                    'content_1': content_1,
                    'content_2': content_2,
                    'content_3': content_3,
                    'content_4': content_4,
                    'content_5': content_5,
                    'ticker_text':grid.ticker_text,
                    'ticker_text_color':grid.ticker_text_color,
                    'ticker_visibility':grid.ticker_visibility,
                    'ticker_position':grid.ticker_position,
                    'ticker_font_size':grid.ticker_font_size,
                    'ticker_background_color':grid.ticker_background_color,
                    'rss_feed_link':grid.rss_feed_link,
                    'marquee_content_type':grid.marquee_content_type,
                }
            }
            return Response(data)
        
        except Exception as e:
            data={
                'status': False,
                'message': 'Error in getting grid content.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }

            return Response(data)





    #will delete this later
    @action(detail=False, methods=['get'])
    def get_template_list(self, request, *args, **kwargs):
        try:
            queryset = ContentPlaylist.objects.all()
            serializers = ContentPlaylistSerializer(queryset, many=True)
            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'data': serializers.data
            }
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Error Occurred Creating Publisher',
                'error': str(e),
                'token': token_refresh(request)
            }
            return Response(data)





    @action(detail=True, methods=['post'])
    def create_grid(self, request, *args, **kwargs):
        try:
            pk=kwargs['pk']
            layout_id=request.data['layout_id']
            instance=ContentPlaylist.objects.get(id=int(pk))
            
            grid=Grid.objects.create(layout=Layout.objects.get(id=int(layout_id)))
            grid.updated_by = request.user
            grid.save()
            instance.grid=grid
            instance.save()
            data={
                'status': True,
                'message': 'Success',
                'grid_id': grid.id,
                'token' : token_refresh(request),
            }
            logger.info(f"{get_ip_from_request(request)}: Grid with ID {grid.id} created  by {request.user.username}")
            return Response(data)
        
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot add users in this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)
        
    @action(detail=True, methods=['get'])
    def get_grid_all_content(self, request, *args, **kwargs):
        try:
            id=kwargs['pk']
            grid=Grid.objects.get(id=int(id))
            type=request.GET.get('type','approved')
            # if type=='approved':
            content_1=grid.content_1
            content_2=grid.content_2
            content_3=grid.content_3
            content_4=grid.content_4
            content_5=grid.content_5
            # else:
            #     content_1=grid.unapproved_content_1
            #     content_2=grid.unapproved_content_2
            #     content_3=grid.unapproved_content_3
            #     content_4=grid.unapproved_content_4
            #     content_5=grid.unapproved_content_5
            
            zones_data=grid.layout
            zones_data=LayoutSerializer(zones_data, context={'request': request}).data
            group_name=ContentPlaylist.objects.filter(grid=grid).first().name
            default_data={
                            "id": 0,
                            "media": [],
                            "ticker_text": "",
                            "ticker_text_color": "",
                            "ticker_visibility":"",
                            "ticker_position":"top",
                            "ticker_font_size":10,
                            "ticker_background_color": "",
                            "youtube_video_link": "",
                            "rss_feed_link": "",
                            "marquee_content_type": "ticker",
                            "group_name": group_name
                        }

            
            if content_1==None:
                content_1=default_data
            else:
                content_1=GridContentSerializer(content_1, context={'request': request}).data
                media=content_1['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_1['media']=media
                content_1['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            if content_2==None:
                content_2=default_data
            else:
                content_2=GridContentSerializer(content_2, context={'request': request}).data
                media=content_2['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_2['media']=media
                content_2['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            if content_3==None:
                content_3=default_data
            else:
                content_3=GridContentSerializer(content_3, context={'request': request}).data
                media=content_3['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_3['media']=media
                content_3['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            if content_4==None:
                content_4=default_data
            else:
                content_4=GridContentSerializer(content_4, context={'request': request}).data
                media=content_4['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_4['media']=media
                content_4['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name

            if content_5==None:
                content_5=default_data
            else:
                content_5=GridContentSerializer(content_5, context={'request': request}).data
                media=content_5['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content_5['media']=media
                content_5['group_name']=ContentPlaylist.objects.filter(grid=grid).first().name


            
            # if type=='approved':
            ticker_text=grid.ticker_text
            ticker_text_color=grid.ticker_text_color
            ticker_visibility=grid.ticker_visibility
            ticker_position=grid.ticker_position
            ticker_font_size=grid.ticker_font_size
            ticker_background_color=grid.ticker_background_color
            rss_feed_link=grid.rss_feed_link
            marquee_content_type=grid.marquee_content_type

            widget=grid.widget
            city=grid.city
            widget_position=grid.widget_position


            # else:

            #     ticker_text=grid.unapproved_ticker_text
            #     ticker_text_color=grid.unapproved_ticker_text_color
            #     ticker_visibility=grid.unapproved_ticker_visibility
            #     ticker_position=grid.unapproved_ticker_position
            #     ticker_font_size=grid.unapproved_ticker_font_size
            #     ticker_background_color=grid.unapproved_ticker_background_color
            #     rss_feed_link=grid.unapproved_rss_feed_link
            #     marquee_content_type=grid.unapproved_marquee_content_type


            if widget == 'weather_widget':
                type='weather_widget'
                weather_api_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid=54e936161b7776efef5c73399f516d01"
                response = requests.get(weather_api_url,timeout=5)
                weather_data = response.json()

                # Extracting specific fields from weather data
                temperature_celsius = int(round(weather_data.get('main', {}).get('temp', 0) - 273.15, 2))  
                wind_speed = weather_data.get('wind', {}).get('speed', 0)
                humidity = weather_data.get('main', {}).get('humidity', 0)
                city_name = weather_data.get('name', '')
                weather_icon = weather_data.get('weather', [{}])[0].get('icon', '')
                # print(weather_icon)

                # Constructing URL for weather icon
                weather_icon_url = f"http://openweathermap.org/img/wn/{weather_icon}.png"

                # Constructing widget data
                widget_data = {
                    'temperature': temperature_celsius,
                    'wind_speed': wind_speed,
                    'humidity': humidity,
                    'city_name': city_name,
                    'weather_icon_url': weather_icon_url,
                    'weather_data':weather_data
                }

            elif widget=='clock_widget':
                type='clock_widget'
                widget_data= {}
            else:
                type='no_widget'
                widget_data=''



            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': {
                    'zones_data': zones_data['zones_data'],
                    'content_1': content_1,
                    'content_2': content_2,
                    'content_3': content_3,
                    'content_4': content_4,
                    'content_5': content_5,
                    'ticker_text':ticker_text,
                    'ticker_text_color':ticker_text_color,
                    'ticker_visibility':ticker_visibility,
                    'ticker_position':ticker_position,
                    'ticker_font_size':ticker_font_size,
                    'ticker_background_color':ticker_background_color,
                    'ticker_font':grid.ticker_font,
                    'rss_feed_link':rss_feed_link,
                    'marquee_content_type':marquee_content_type,
                    'widget': widget,
                    'city': city,
                    'widget_position': grid.widget_position,
                    'widget_data':widget_data,
                    'type':type,

                }
            }
            return Response(data)
        
        except Exception as e:
            data={
                'status': False,
                'message': 'Error in getting grid content.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }

            return Response(data)


    
    @action(detail=True, methods=['get'])
    def get_grid_content(self, request, *args, **kwargs):
        try:
           
            id=kwargs['pk']
            qudarant_id=request.GET.get('qudarant_id', '1')
            qudarant_id=int(qudarant_id)
            grid=Grid.objects.get(id=int(id))
            grid_content=None
            default_data={
                            "id": 0,
                            "media": [],
                            "ticker_text": "",
                            "ticker_text_color": "",
                            "ticker_visibility":"",
                            "ticker_position":"top",
                            "ticker_font_size":10,
                            "ticker_background_color": "",
                            "youtube_video_link": "",
                            "rss_feed_link": "",
                            "marquee_content_type": "ticker",
                            "group_name": ContentPlaylist.objects.filter(grid=grid).first().name
                        }
            # if qudarant_id==1:
            #     grid_content=grid.unapproved_content_1
            # elif qudarant_id==2:
            #     grid_content=grid.unapproved_content_2
            # elif qudarant_id==3:
            #     grid_content=grid.unapproved_content_3
            # elif qudarant_id==4:
            #     grid_content=grid.unapproved_content_4
            # elif qudarant_id==5:
            #     grid_content=grid.unapproved_content_5

            if qudarant_id==1:
                grid_content=grid.content_1
            elif qudarant_id==2:
                grid_content=grid.content_2
            elif qudarant_id==3:
                grid_content=grid.content_3
            elif qudarant_id==4:
                grid_content=grid.content_4
            elif qudarant_id==5:
                grid_content=grid.content_5
            
            if grid_content==None:
                data={
                    'data':default_data,
                    'status': True,
                    'message': 'No content found',
                    'token' : token_refresh(request),
                }
                return Response(data)

            # print(grid_content)
            content=GridContentSerializer(grid_content, context={'request': request}).data
            media=content['media']
            media=json.loads(media)
            media=ScrollerMedia.objects.filter(id__in=media)
            media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data

            # youtube_video_link=content['youtube_video_link']
            # youtube_video_link=get_embedded_link(youtube_video_link)
            # content['youtube_video_link']=youtube_video_link


            content['media']=media
            playlist=ContentPlaylist.objects.filter(grid=grid).first()
            playlist_name=playlist.name
            playlist_id=playlist.id
            playlist_orientation=playlist.orientation
            content['group_name']=playlist_name
            content['playlist_id']=playlist_id
            content['playlist_orientation']=playlist_orientation



            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': content
            }
            return Response(data)
        
        except Exception as e:
            data={
                'status': False,
                'message': 'Error in getting grid content.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }

            return Response(data)


    @action(detail=False, methods=['post'])
    def widget(self, request, *args, **kwargs):
        try:
            widget = request.data.get('widget')
            city = request.data.get('city')
            widget_position=request.data.get('widget_position')
            id = request.data.get('id')

            # Check if the city is required based on the widget type
            if widget == 'weather_widget' and not city:
                data = {
                    "status": False,
                    "message": "City is required for weather widget. Please enter a valid city name."
                }
                return Response(data)

            # Check if the city exists using OpenWeather API (only if it's a weather widget)
            if widget == 'weather_widget':
                weather_api_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid=54e936161b7776efef5c73399f516d01"
                response = requests.get(weather_api_url, timeout=5)
                if response.status_code != 200:
                    data = {
                        "status": False,
                        "message": "City not found. Please enter a valid city name."
                    }
                    return Response(data)

            # City exists or not required, proceed to save to the database
            playlist = ContentPlaylist.objects.filter(grid=id).first()
            if not playlist:
                data = {
                    "status": False,
                    "message": 'Invalid Device Group ID'
                }
                return Response(data)

            playlist.widget = widget
            playlist.city = city
            playlist.widget_position = widget_position
            playlist.save()
            data = {
                "status": True,
                "message": 'Widget Added Successfully',
                'token' : token_refresh(request)
            }
            logger.info(f"{get_ip_from_request(request)} Widget added: {widget},Device Group ID: {id}. User: {request.user.username}")
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'token': token_refresh(request),
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    # @action(detail=False, methods=['post'])
    # def save_content(self, request, *args, **kwargs):
    #     try:
            
    #         data={}
    #         grid_id=request.data.get('grid_id', None)
    #         if grid_id=='' or grid_id==None or grid_id=='null' or grid_id=='undefined':
    #             grid_id=None

    #         if grid_id==None:
    #             data={
    #                 'status': False,
    #                 'message': 'Please select a grid first.',
    #                 'token' : token_refresh(request),
    #                 'error': 'Please select a grid first.'
    #             }
    #             return Response(data)
    #         qudarant_id=request.data.get('qudarant_id', '1')
    #         qudarant_id=int(qudarant_id)
    #         orientation=ContentPlaylist.objects.filter(grid__id=int(grid_id)).first().orientation
    #         for item in request.data:
    #             data[item]=request.data[item]

    #         if 'media' in data:
    #             data['media']=json.dumps(list(map(lambda x: x['id'], json.loads(data['media']))))


    #         serializer=GridContentSerializer(data=data, context={'request': request})
    #         if serializer.is_valid():
    #             serializer.save()
    #             id=serializer.data['id']

    #             grid=Grid.objects.get(id=int(grid_id))
    #             if qudarant_id==1:
    #                 grid.unapproved_content_1=GridContent.objects.get(id=int(id))
    #             elif qudarant_id==2:
    #                 grid.unapproved_content_2=GridContent.objects.get(id=int(id))
    #             elif qudarant_id==3:
    #                 grid.unapproved_content_3=GridContent.objects.get(id=int(id))
    #             elif qudarant_id==4:
    #                 grid.unapproved_content_4=GridContent.objects.get(id=int(id))
    #             elif qudarant_id==5:
    #                 grid.unapproved_content_5=GridContent.objects.get(id=int(id))

    #             grid.approved_status=False
    #             grid.updated_by = request.user
    #             grid.save()

            
                
    #             data={
    #                 'status': True,
    #                 'message': 'Success',
    #                 'token' : token_refresh(request),
    #                 'type':grid.type,
    #                 'orientation': orientation,
    #                 'data': serializer.data
    #             }
    #             logger.info(f"{get_ip_from_request(request)}: Content with ID {id} saved in quadrant {qudarant_id} of grid with ID {grid_id} by {request.user.username}")
    #             return Response(data)
    #         else:
    #             data={
    #                 'status': False,
    #                 'message': 'Some Error Occured',
    #                 'token' : token_refresh(request),
    #                 'error': serializer.errors
    #             }
    #             return Response(data)
            
    #     except Exception as e:
    #         data={
    #             'status': False,
    #             'message': 'Cannot add users in this group.',
    #             'token' : token_refresh(request),
    #             'line_number':sys.exc_info()[-1].tb_lineno,
    #             'error': str(e)
    #         }
    #         log_error(data,request)

    #         return Response(data)

    @action(detail=False, methods=['post'])
    def save_content(self, request, *args, **kwargs):
        try:
            
            data={}
            grid_id=request.data.get('grid_id', None)
            if grid_id=='' or grid_id==None or grid_id=='null' or grid_id=='undefined':
                grid_id=None

            if grid_id==None:
                data={
                    'status': False,
                    'message': 'Please select a grid first.',
                    'token' : token_refresh(request),
                    'error': 'Please select a grid first.'
                }
                return Response(data)
            qudarant_id=request.data.get('qudarant_id', '1')
            qudarant_id=int(qudarant_id)
            orientation=ContentPlaylist.objects.filter(grid__id=int(grid_id)).first().orientation
            for item in request.data:
                data[item]=request.data[item]

            if 'media' in data:
                data['media']=json.dumps(list(map(lambda x: x['id'], json.loads(data['media']))))


            serializer=GridContentSerializer(data=data, context={'request': request})
            if serializer.is_valid():
                serializer.save()
                id=serializer.data['id']

                grid=Grid.objects.get(id=int(grid_id))
                if qudarant_id==1:
                    grid.content_1=GridContent.objects.get(id=int(id))
                elif qudarant_id==2:
                    grid.content_2=GridContent.objects.get(id=int(id))
                elif qudarant_id==3:
                    grid.content_3=GridContent.objects.get(id=int(id))
                elif qudarant_id==4:
                    grid.content_4=GridContent.objects.get(id=int(id))
                elif qudarant_id==5:
                    grid.content_5=GridContent.objects.get(id=int(id))

                grid.approved_status=False
                grid.updated_by = request.user
                grid.save()

            
                
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'type':grid.type,
                    'orientation': orientation,
                    'data': serializer.data
                }
                logger.info(f"{get_ip_from_request(request)}: Content with ID {id} saved in quadrant {qudarant_id} of grid with ID {grid_id} by {request.user.username}")
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': 'Some Error Occured',
                    'token' : token_refresh(request),
                    'error': serializer.errors
                }
                return Response(data)
            
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot add users in this group.',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)

            return Response(data)
    
    






class WeatherWidgetViewSet(ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        try:
            city = request.query_params.get('city')
            if not city:
                return Response({'error': 'City Name is Missing.'})

            base_url = "http://api.openweathermap.org/data/2.5/weather?"
            complete_url = f"{base_url}q={city}&appid=54e936161b7776efef5c73399f516d01&units=metric"
            # print(complete_url)

            response = requests.get(complete_url,timeout=5)
            weather_data = response.json()
            # print(weather_data)

            if weather_data.get("cod") != 200 or 'name' not in weather_data:
                return Response({'error': 'City not found.'})


            weather_info = {
                'city': weather_data['name'],
                'temperature': weather_data['main']['temp'],
                'description': weather_data['weather'][0]['description'],
                'humidity': weather_data['main']['humidity'],
                'wind_speed': weather_data['wind']['speed'],
                'pressure': weather_data['main']['pressure'],
                'visibility': weather_data.get('visibility', 'N/A'),
                'cloudiness': weather_data.get('clouds', {}).get('all', 'N/A'),
                'sunrise': weather_data.get('sys', {}).get('sunrise', 'N/A'),
                'sunset': weather_data.get('sys', {}).get('sunset', 'N/A'),
                'coordinates': {
                    'latitude': weather_data['coord']['lat'],
                    'longitude': weather_data['coord']['lon']
                }
            }

            return Response(weather_info)

        except Exception as e:
            return Response({
                'status': False,
                'message': 'Cannot retrieve weather information.',
                'error': str(e),
            }, status=500)






class WidgetViewSet(ViewSet):
    permission_classes = [IsAuthenticated]
    def create(self, request):
        try:
            widget = request.data.get('widget')
            city = request.data.get('city')
            widget_position=request.data.get('widget_position')
            id = request.data.get('id')

            # Check if the city is required based on the widget type
            if widget == 'weather_widget' and not city:
                data = {
                    "status": False,
                    "message": "City is required for weather widget. Please enter a valid city name."
                }
                log_warning(data)
                return Response(data)

            # Check if the city exists using OpenWeather API (only if it's a weather widget)
            if widget == 'weather_widget':
                weather_api_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid=54e936161b7776efef5c73399f516d01"
                response = requests.get(weather_api_url,timeout=5)
                if response.status_code != 200:
                    data = {
                        "status": False,
                        "message": "City not found. Please enter a valid city name."
                    }
                    log_warning(data)
                    return Response(data)

            # City exists or not required, proceed to save to the database
            device_group = DeviceGroup.objects.filter(grid=id).first()
            if not device_group:
                data = {
                    "status": False,
                    "message": 'Invalid Device Group ID'
                }
                log_warning(data)
                return Response(data)

            device_group.widget = widget
            device_group.city = city
            device_group.widget_position = widget_position
            device_group.save()
            data = {
                "status": True,
                "message": 'Widget Added Successfully',
                'token' : token_refresh(request)
            }
            logger.info(f"{get_ip_from_request(request)} Widget added: {widget},Device Group ID: {id}. User: {request.user.username}")
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'token': token_refresh(request),
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)
        


class ScreenReporting(ViewSet):

    def get_screen_activity_and_inactivity(self,user, start_date, end_date):
        start_date = datetime.strptime(start_date, '%Y-%m-%d')
        end_date = datetime.strptime(end_date, '%Y-%m-%d')
        end_date=end_date+timedelta(days=1)

        # Fetch content play history within the date range
        content_history = ScreenContentHistory.objects.filter(
            Q(content_start_time__gte=start_date) & Q(content_end_time__lte=end_date),
            user=user
        ).values('screen_name', 'screen_code', 'content_name', 'content_start_time', 'content_end_time')

        # Fetch inactivity periods within the date range
        inactivity_period = ScreensInactivityPeriod.objects.filter(
            Q(inactivity_start__gte=start_date) & Q(inactivity_end__lte=end_date),
            user=user
        ).values('screen_name', 'screen_code', 'inactivity_start', 'inactivity_end')

        return content_history, inactivity_period
    
    def adjust_content_based_on_inactivity(self,content_history, inactivity_period):
        adjusted_content = []

        for content in content_history:
            content_start = content['content_start_time']
            content_end = content['content_end_time']
            adjusted_times = []

            # Initially, assume the content plays for the full time
            current_start = content_start

            # Check for inactivity periods that overlap with this content period
            for inactivity in inactivity_period:
                inactivity_start = inactivity['inactivity_start']
                inactivity_end = inactivity['inactivity_end']

                # Case 1: If inactivity occurs during content playtime
                if content_start <= inactivity_start <= content_end:
                    # Add the content period before the screen went off
                    if current_start < inactivity_start:
                        adjusted_times.append({
                            'screen_name': content['screen_name'],
                            'screen_code': content['screen_code'],
                            'start_time': current_start,
                            'end_time': inactivity_start,
                            'details': content['content_name']
                        })

                    # Set the new start time to after inactivity ends
                    current_start = inactivity_end

            # Case 2: If there was still remaining content after the last inactivity
            if current_start < content_end:
                adjusted_times.append({
                    'screen_name': content['screen_name'],
                    'screen_code': content['screen_code'],
                    'start_time': current_start,
                    'end_time': content_end,
                    'details': content['content_name']
                })

            adjusted_content.extend(adjusted_times)

        return adjusted_content

    


    def combine_and_sort_activities(self,adjusted_content, inactivity_period):
        combined_list = []

        date_format = '%Y-%m-%d %H:%M:%S'

        # Add adjusted content to the combined list
        for content in adjusted_content:
            combined_list.append({
                'event': 'Screen On',
                'screen_name': content['screen_name'],
                'screen_code': content['screen_code'],
                'start_time': content['start_time'].strftime(date_format),
                'end_time': content['end_time'].strftime(date_format),
                'details': content['details']
            })

        # Add inactivity period entries to the combined list
        for inactivity in inactivity_period:
            combined_list.append({
                'event': 'Screen Off',
                'screen_name': inactivity['screen_name'],
                'screen_code': inactivity['screen_code'],
                'start_time': inactivity['inactivity_start'].strftime(date_format),
                'end_time': inactivity['inactivity_end'].strftime(date_format),
                'details': 'Screen Off'
            })

        # Sort combined list by start_time
        combined_list.sort(key=lambda x: x['start_time'])
        
        return combined_list
    

    def get_combined_activity(self, user, start_date, end_date):
        # Get the content history and inactivity periods
        content_history, inactivity_period = self.get_screen_activity_and_inactivity(user, start_date, end_date)
        
        # Adjust content based on inactivity periods
        adjusted_content = self.adjust_content_based_on_inactivity(content_history, inactivity_period)
        
        # Combine and sort the adjusted content and inactivity periods
        combined_list = self.combine_and_sort_activities(adjusted_content, inactivity_period)
        
        return combined_list







    def list(self, request):
        try:
            # Get query parameters
            start_date_str = request.query_params.get("start_date", 'undefined')
            end_date_str = request.query_params.get("end_date", 'undefined')

            screen_id = request.query_params.get("screen_id", None)

            if start_date_str == 'undefined' or end_date_str == 'undefined':
                return Response(
                    {'message': 'start_date and end_date are required',
                     'status': False,
                     })
            

            content_list=self.get_combined_activity(screen_id, start_date_str, end_date_str)

            if content_list == []:
                return Response({'message': 'No activity found',
                                 'status': False,
                                 })
            try:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            except ValueError:
                return Response({'message': 'Invalid date format, should be YYYY-MM-DD',
                                 'status': False,
                                 })

            screen_data= {
                'main_start_time':start_date,
                'main_end_time':end_date,
                'content_list':content_list
            }

            # Generate PDF report
            path = os.path.join(settings.MEDIA_ROOT, 'screen_report_pdf')
            if not os.path.exists(path):
                os.makedirs(path)

            filename = f'screen_report_{screen_id}.pdf'
            full_path = os.path.join(path, filename)
            response=generate_screen_report(screen_data, full_path)

            base_url = request.build_absolute_uri('/')
            url = base_url + 'media/screen_report_pdf/' + filename

            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'url': url,
                'response':response
            }
            return Response(data)

        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)




    @action(detail=False, methods=['get'])
    def clear_history(self, request):
        try:
            ScreenContentHistory.objects.all().delete()
            ScreensInactivityPeriod.objects.all().delete()
            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
            }
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        

