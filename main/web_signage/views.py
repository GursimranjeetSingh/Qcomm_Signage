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



logger = getLogger(__name__)


data = iimage(str(os.path.join(BASE_DIR, 'media', 'logos', 'logo.png')), 2)
logo_data = data
data = data.split(' ')
majors = int(data[0])
major = int(data[1])
date = data[2].split('-')
laksjd = datetime(int(date[2]), int(date[1]), int(date[0]))



def log_error(data):
    try:
        data.pop('token', None)
        json_data = json.dumps(data)
        logger.error(json_data)
        return {
            'status': True,
            'message': 'Error logged successfully'
        }
    except Exception as e:
        print(f'Error logging the message: {e}')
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
            log_error(data)
            return Response(data)

   
    

    def create(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                if request.data[item]=='null' or request.data[item]=='undefined' or request.data[item]=='None' or request.data[item]=='none' or request.data[item]=='NULL' or request.data[item]=='UNDEFINED':
                    data[item]=None
                else:
                    data[item]=request.data[item]

            print(data)
            count = DigitialSignageUsers.objects.all().count()
            if count >= majors:
                data = {
                    'status': False,
                    'message': 'More screens are not allowed. Please contact admin',
                    'token': token_refresh(request),
                }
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
            log_error(data)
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
            logger.info(get_ip_from_request(request)+"A digital signage user has been deleted with name "+name +"id"+instance.id+ " by "+request.user.username)
           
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
            log_error(data)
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
            user.last_active=timezone.now()
            reload=user.reload
            user.save()
            group=user.groups.order_by('-grid__last_updated').first()
            if group==None:
                data={
                    'status': False,
                    'message': 'No content available for this user',
                }
                return Response(data)
            grid=group.grid
            group_name=group.name
            orientation=group.orientation
            refresh_time=group.refresh_time
            refresh_time_choice=group.refresh_time_choice
            refresh_time_seconds=group.refresh_time_seconds
            widget=group.widget
            widget_position=group.widget_position
            if widget == 'weather_widget':
                type='weather_widget'
                city = group.city
                weather_api_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid=54e936161b7776efef5c73399f516d01"
                response = requests.get(weather_api_url)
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
                    'weather_icon_url': weather_icon_url
                }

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

            if content_1==None:
                content_1=default_data
            else:
                content_1=GridContentSerializer(content_1, context={'request': request}).data
                media=content_1['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaListSerializer(media, many=True,context={'request': request}).data
                content_1['media']=media
                content_1['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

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
                media=ScrollerMediaListSerializer(media, many=True,context={'request': request}).data
                content_2['media']=media
                content_2['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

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
                media=ScrollerMediaListSerializer(media, many=True,context={'request': request}).data
                content_3['media']=media
                content_3['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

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
                media=ScrollerMediaListSerializer(media, many=True,context={'request': request}).data
                content_4['media']=media
                content_4['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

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

            
            data={
                'status': True,
                'message': 'Success',
                'data': {
                    'grid_type':grid.type,
                    'orientation':orientation,
                    'refresh_time':refresh_time,
                    'refresh_time_choice':refresh_time_choice,
                    'refresh_time_seconds':refresh_time_seconds,
                    'content_1':content_1,
                    'content_2':content_2,
                    'content_3':content_3,
                    'content_4':content_4,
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
            
            serializer = ScrollerMediaSerializer(data=data, context={'request': request})
            if serializer.is_valid():
                serializer.save()
                scroller_media_id = serializer.data['id']
                
                if data['type'] == 'img':
                    media = ScrollerMedia.objects.get(id=scroller_media_id)
                    photo_path = media.media_file.path
                    
                    # Open the image
                    image = Image.open(photo_path)
                    
                    # Create thumbnail
                    image.thumbnail((400, 400))
                    
                    # Save thumbnail with the same format as original
                    thumbnail_path = photo_path[:-4] + '_thumbnail.' + image.format.lower()
                    image.save(thumbnail_path)
                    
                    # Update media object with thumbnail path
                    media_path = media.media_file.url
                    media.thumbnail = media_path[6:-4] + '_thumbnail.' + image.format.lower()
                    media.save()
                    
                    # Serialize updated media object
                    serializer = ScrollerMediaSerializer(media, context={'request': request})
                    data = serializer.data

                grid_id = request.data.get('grid_id', None)
                quadrant_id = int(request.data.get('qudarant_id', '1'))
                if grid_id and Grid.objects.filter(id=int(grid_id)).exists():
                    
                    grid = Grid.objects.get(id=int(grid_id))
                    
                    # Update GridContent in the specified quadrant with ScrollerMedia ID
                    if quadrant_id == 1:
                        grid_content = grid.content_1
                    elif quadrant_id == 2:
                        grid_content = grid.content_2
                    elif quadrant_id == 3:
                        grid_content = grid.content_3
                    elif quadrant_id == 4:
                        grid_content = grid.content_4
                    
                    if grid_content:
                        media_list = json.loads(grid_content.media)
                        media_list.append(scroller_media_id)
                        grid_content.media = json.dumps(media_list)
                        grid_content.save()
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
                        grid.save()
                    # grid_content=GridContentSerializer(grid_content, context={'request': request}).data
                
                # Return success response
            response_data = {
                'status': True,
                'message': 'ScrollerMedia created and GridContent updated successfully',
                'token': token_refresh(request),
                'data': serializer.data,  # Or any other data you want to return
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



    def destroy(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            instance.media_file.delete()
            instance.delete()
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
            log_error(data)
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
            log_error(data)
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
                return Response(data)
            exists=DigitialSignageUsers.objects.filter(groups__id=id).exists()
            if exists:
                data={
                    'status': False,
                    'message': 'Remove all screens from this group first.',
                    'token' : token_refresh(request),
                }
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
            log_error(data)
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
            instance=DeviceGroup.objects.get(id=int(pk))
            users=instance.users.all()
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
            pk=kwargs['pk']
            # DeviceGroup.users.through.objects.filter(devicegroup_id=int(pk)).delete()
            DigitialSignageUsers.groups.through.objects.filter(devicegroup_id=int(pk)).delete()
            instance=DeviceGroup.objects.get(id=int(pk))
            users=request.data['users']
            users=json.loads(users)
            for each in users:
                id=each['id']
                user=DigitialSignageUsers.objects.get(id=id)
                instance.users.add(user)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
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
        

    
    # @action(detail=True, methods=['post'])
    # def add_users_in_group(self, request, *args, **kwargs):
    #     try:
    #         pk = kwargs['pk']
    #         users = request.data.getlist('users[]')  # Assuming users are submitted as a list
    #         DigitialSignageUsers.groups.through.objects.filter(devicegroup_id=int(pk)).delete()
    #         instance = DeviceGroup.objects.get(id=int(pk))
    #         for user_id in users:
    #             user = DigitialSignageUsers.objects.get(id=user_id)
    #             instance.users.add(user)
    #         data = {
    #             'status': True,
    #             'message': 'Success',
    #             'token': token_refresh(request),
    #         }
    #         return Response(data)
    #     except Exception as e:
    #         data = {
    #             'status': False,
    #             'message': 'Cannot add users to this group.',
    #             'token': token_refresh(request),
    #             'line_number': sys.exc_info()[-1].tb_lineno,
    #             'error': str(e)
    #         }
    #         return Response(data)


            
                





    @action(detail=True, methods=['post'])
    def create_grid(self, request, *args, **kwargs):
        try:
            pk=kwargs['pk']
            type=request.data['type']
            instance=DeviceGroup.objects.get(id=int(pk))
            
            grid=Grid.objects.create(type=int(type))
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
            log_error(data)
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
                return Response(data)
            qudarant_id=request.data.get('qudarant_id', '1')
            qudarant_id=int(qudarant_id)
            orientation=DeviceGroup.objects.filter(grid__id=int(grid_id)).first().orientation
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
            log_error(data)

            return Response(data)
    

    # @action(detail=False, methods=['post'])
    # def add_grid_content(self, request, *args, **kwargs):
    #     try:
    #         id=request.data['grid_id']
    #         grid=Grid.objects.get(id=int(id))
            
    #         grid=GridSerializer(grid, data=request.data, partial=True)
    #         if grid.is_valid():
    #             grid.save()
    #             data={
    #                 'status': True,
    #                 'message': 'Success',
    #                 'token' : token_refresh(request),
    #             }
    #             return Response(data)
    #         else:
    #             data={
    #                 'status': False,
    #                 'message': 'Cannot add users in this group.',
    #                 'token' : token_refresh(request),
    #                 'error': grid.errors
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

    #         return Response(data)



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
                            "group_name": DeviceGroup.objects.filter(grid=grid).first().name
                        }
            if qudarant_id==1:
                grid_content=grid.content_1
            elif qudarant_id==2:
                grid_content=grid.content_2
            elif qudarant_id==3:
                grid_content=grid.content_3
            elif qudarant_id==4:
                grid_content=grid.content_4
            
            if grid_content==None:
                data={
                    'data':default_data,
                    'status': True,
                    'message': 'No content found',
                    'token' : token_refresh(request),
                }
                return Response(data)

            print(grid_content)
            content=GridContentSerializer(grid_content, context={'request': request}).data
            media=content['media']
            media=json.loads(media)
            media=ScrollerMedia.objects.filter(id__in=media)
            media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data

            # youtube_video_link=content['youtube_video_link']
            # youtube_video_link=get_embedded_link(youtube_video_link)
            # content['youtube_video_link']=youtube_video_link


            content['media']=media
            content['group_name']=DeviceGroup.objects.filter(grid=grid).first().name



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




    # @action(detail=True, methods=['get'])
    # def get_grid_content_from_template(self, request, *args, **kwargs):
    #     try:
    #         id=kwargs['pk']
    #         qudarant_id=request.GET.get('qudarant_id', '1')
    #         qudarant_id=int(qudarant_id)
    #         template_id=request.GET.get('template_id', '1')
    #         template_id=int(template_id)
    #         grid=Grid.objects.get(id=int(id))
    #         template=GridContent.objects.filter(id=template_id)
    #         grid_content=None
    #         if qudarant_id==1:
    #             grid_content=template
    #         elif qudarant_id==2:
    #             grid_content=template
    #         elif qudarant_id==3:
    #             grid_content=template
    #         elif qudarant_id==4:
    #             grid_content=template
    #         if grid_content==None:
    #             data={
    #                 'data':{
    #                         "id": 0,
    #                         "media": [],
    #                         "ticker_text": "",
    #                         "ticker_text_color": "",
    #                         "ticker_background_color": "",
    #                         "youtube_video_link": "",
    #                         "rss_feed_link": "",
    #                         'ticker_visibility': 'over',
    #                         "marquee_content_type": "ticker",
    #                         "group_name": DeviceGroup.objects.filter(grid=grid).first().name
    #                     },
    #                 'status': True,
    #                 'message': 'No content found',
    #                 'token' : token_refresh(request),
    #             }
    #             return Response(data)
    #         print(grid_content)
    #         all_contents=GridContentSerializer(grid_content, context={'request': request},many=True).data
    #         for content in all_contents:
    #             media=content['media']
    #             media=json.loads(media)
    #             media=ScrollerMedia.objects.filter(id__in=media)
    #             media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
    #             content['media']=media

    #         data={
    #             'status': True,
    #             'message': 'Success',
    #             'token' : token_refresh(request),
    #             'data': all_contents
    #         }
    #         return Response(data)
        
    #     except Exception as e:
    #         data={
    #             'status': False,
    #             'message': 'Error in getting grid content.',
    #             'token' : token_refresh(request),
    #             'line_number':sys.exc_info()[-1].tb_lineno,
    #             'error': str(e)
    #         }

    #         return Response(data)  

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
            log_error(data)
            return Response(data)       
    @action(detail=True, methods=['get'])
    def get_grid_all_content(self, request, *args, **kwargs):
        try:
            id=kwargs['pk']
            grid=Grid.objects.get(id=int(id))
            content_1=grid.content_1
            content_2=grid.content_2
            content_3=grid.content_3
            content_4=grid.content_4
            group_name=DeviceGroup.objects.filter(grid=grid).first().name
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
                media=ScrollerMediaListSerializer(media, many=True,context={'request': request}).data
                content_1['media']=media
                content_1['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

            if content_2==None:
                content_2=default_data
            else:
                content_2=GridContentSerializer(content_2, context={'request': request}).data
                media=content_2['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaListSerializer(media, many=True,context={'request': request}).data
                content_2['media']=media
                content_2['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

            if content_3==None:
                content_3=default_data
            else:
                content_3=GridContentSerializer(content_3, context={'request': request}).data
                media=content_3['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaListSerializer(media, many=True,context={'request': request}).data
                content_3['media']=media
                content_3['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

            if content_4==None:
                content_4=default_data
            else:
                content_4=GridContentSerializer(content_4, context={'request': request}).data
                media=content_4['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaListSerializer(media, many=True,context={'request': request}).data
                content_4['media']=media
                content_4['group_name']=DeviceGroup.objects.filter(grid=grid).first().name

            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': {
                    'content_1': content_1,
                    'content_2': content_2,
                    'content_3': content_3,
                    'content_4': content_4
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



class VideoStreamViewSet(ViewSet):
    permission_classes = [IsAuthenticated]
    def list(self,request):
        try:
            video_id = request.GET.get('id')
            video = ScrollerMedia.objects.get(id=int(video_id))
            video_link = video.media_file.path
            print(video_link)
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
    queryset=GridContent.objects.all()
    serializer_class = GridContentSerializer
    permission_classes = [IsAuthenticated]
    def create(self, request):
        try:
            data={}
            for item in request.data:
                if request.data[item]=='null' or request.data[item]=='undefined' or request.data[item]=='None' or request.data[item]=='none' or request.data[item]=='NULL' or request.data[item]=='UNDEFINED':
                    data[item]=None
                else:
                    data[item]=request.data[item]

            if 'media' in data:
                data['media']=json.dumps(list(map(lambda x: x['id'], json.loads(data['media']))))
            data['template'] = True   
            serializer=GridContentSerializer(data=data, context={'request': request})
            if serializer.is_valid():
                serializer.save()
                id=serializer.data['id']
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': serializer.data
                    }
                logger.info(f"{get_ip_from_request(request)}: Playlist created with ID {id} and name '{str(serializer.data.get('name', 'N/A'))}' by {request.user.username}")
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
                'message': 'Cannot create the  playlist',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data)
            return Response(data)
        

    def list(self,request):
        try:
            search = request.GET.get('search', '')
            queryset = GridContent.objects.filter(template=True)
            if search != '':
                queryset = queryset.filter(name__icontains=search)
            count = queryset.count()
            queryset = self.paginate_queryset(queryset)
            all_contents=GridContentSerializer(queryset, context={'request': request},many=True).data
            # print(all_contents)
            for content in all_contents:
                media=content['media']
                media=json.loads(media)
                # print(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content['media']=media
            # print(all_contents)
            # content['group_name']=DeviceGroup.objects.filter(grid=grid).first().name
            data = {
                'count':count,
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'data': all_contents
                }
            return Response (data)


        except Exception as e:
            data = {
                'status': False,
                'message': 'Playlist Not Found',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }

            return Response(data)

    @action(detail=False, methods=['get'])
    def get_template_list(self, request, *args, **kwargs):
        try:
            queryset = GridContent.objects.filter(template=True)
            all_contents=GridContentSerializer(queryset, context={'request': request},many=True).data
            for content in all_contents:
                media=content['media']
                media=json.loads(media)
                media=ScrollerMedia.objects.filter(id__in=media)
                media=ScrollerMediaSerializer(media, many=True,context={'request': request}).data
                content['media']=media
            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'data': all_contents
                }
            return Response (data)

        except Exception as e:
            data = {
                'status': False,
                'message': 'Playlist Not Found',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        

   




    def retrieve(self, request, *args, **kwargs):
        try:
            pk = int(kwargs['pk'])
            template = GridContent.objects.get(id=pk)
            
            # Serialize single object, no need for 'many=True'
            serialized_template = GridContentSerializer(template, context={'request': request}).data
            
            # Process media for the single object
            media = serialized_template['media']
            media = json.loads(media)
            media_objects = ScrollerMedia.objects.filter(id__in=media)
            serialized_media = ScrollerMediaSerializer(media_objects, many=True, context={'request': request}).data
            
            # Update media in the serialized template
            serialized_template['media'] = serialized_media

            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'data': serialized_template
            }
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Cannot retrieve the playlist',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

        
    def destroy(self, request, *args, **kwargs):
        try:
            id=kwargs['pk']
            grid_exists=Grid.objects.filter(content_1__id=id).exists() or Grid.objects.filter(content_2__id=id).exists() or Grid.objects.filter(content_3__id=id).exists() or Grid.objects.filter(content_4__id=id).exists()
            if grid_exists:
                data={
                    'status': False,
                    'message': 'This template is being used . You cannot delete it.',
                    'token' : token_refresh(request),
                }
                return Response(data)


            queryset=GridContent.objects.get(id=id)
            queryset.delete()
            logger.info(f"{get_ip_from_request(request)}: Playlist with ID {id} deleted by {request.user.username}")
            data = {
                'status': True,
                'message': 'Deleted Successfully',
                'token' : token_refresh(request)
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot Delete',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data)
            return Response(data)


    def partial_update(self, request, *args, **kwargs):
        try:
            id=kwargs['pk']
            queryset=GridContent.objects.get(id=id)
            data={}
            for item in request.data:
                if request.data[item]=='null' or request.data[item]=='undefined' or request.data[item]=='None' or request.data[item]=='none' or request.data[item]=='NULL' or request.data[item]=='UNDEFINED':
                    data[item]=None
                else:
                    data[item]=request.data[item]
            if 'media' in data:
                data['media']=json.dumps(list(map(lambda x: x['id'], json.loads(data['media']))))
            serializer=GridContentSerializer(queryset,data=data,partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            logger.info(f"{get_ip_from_request(request)}: GridContent with ID {id} updated by {request.user.username}.")
            data={
                'status':True,
                # 'data':serializer.data,
                'message':'Updated Successfully',
                'token' : token_refresh(request)
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Cannot create the  playlist',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data)
            return Response(data)
        




class WeatherWidgetViewSet(ViewSet):
    permission_classes = [IsAuthenticated]
    API_KEY = '54e936161b7776efef5c73399f516d01'

    def list(self, request):
        try:
            city = request.query_params.get('city')
            if not city:
                return Response({'error': 'City Name is Missing.'})

            base_url = "http://api.openweathermap.org/data/2.5/weather?"
            complete_url = f"{base_url}q={city}&appid={self.API_KEY}&units=metric"
            print(complete_url)

            response = requests.get(complete_url)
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




# class PublisherViewSet(ModelViewSet):
#     queryset = Publishers.objects.all()
#     serializer_class=PublisherSerializer
#     permission_classes = [IsAuthenticated]
#     def create(self,request):
#         try:
#             name = request.data.get('name')
#             password=request.data.get('password')
#             email=request.data.get('email')
#             policy_id=request.data.get('policy_id')
            
#             if Publishers.objects.filter(user__username=name).exists():
#                 data={
#                     'status':False,
#                     'message':'Publisher Already Exists'
#                 }
#                 return Response(data)
#             if User.objects.filter(username=name).exists():
#                 data={
#                     'status':False,
#                     'message':'Username not available'
#                 }
#                 return Response(data)
            
#             user=User.objects.create_user(username=name,password=password,email=email)
#             user_id=user.id
            
#             data={
#                 'user':user_id,
#                 'name':name,
#                 'email':email,
#                 'policy':policy_id
#             }
            
#             serializer=PublisherSerializer(data=data,partial=True)
#             serializer.is_valid(raise_exception=True)
#             serializer.save()
            
#             data={
#                 'status':True,
#                 'message':'Publisher Created Successfully',
#                 'token' : token_refresh(request)
                
#             }
#             return Response(data)
#         except Exception as e:
#             return Response({
#                 'status': False,
#                 'token' : token_refresh(request),
#                 'message': 'Error Occured Creating  Publisher',
#                 'error': str(e),
#             })
        


#     def list(self, request):
#         try:
#             search = request.GET.get('search', '')
#             queryset = Publishers.objects.all()
            
#             if search != '':
#                 queryset = queryset.filter(name__icontains=search)
                
#             count = queryset.count()
#             queryset = self.paginate_queryset(queryset)
#             serialized_data = []
#             for publisher in queryset:
#                 serialized_publisher = PublisherSerializer(publisher).data
#                 policy_name = publisher.policy.name if publisher.policy else None
#                 serialized_publisher['policy_name'] = policy_name
#                 serialized_publisher['email'] = publisher.user.email

#                 serialized_data.append(serialized_publisher)
                
#             data = {
#                 'status': True,
#                 'data': serialized_data,
#                 'count': count,
#                 'token': token_refresh(request)
#             }
#             return Response(data)
#         except Exception as e:
#             return Response({
#                 'status': False,
#                 'message': 'Error Occurred Creating Publisher',
#                 'error': str(e),
#                 'token': token_refresh(request)
#             })

        

#     def retrieve(self, request, pk=None): 
#         try:
#             queryset = Publishers.objects.get(id=int(pk))
#             email = queryset.user.email
#             serializer = PublisherSerializer(queryset)
#             data = serializer.data
#             data['email'] = email
#             response_data = {
#                 'status': True,
#                 'message': 'Retrieved Successfully',
#                 'data': data,
#                 'token': token_refresh(request)
#             }
#             return Response(response_data)
#         except Exception as e:
#             data = {
#                 'status': False,
#                 'token': token_refresh(request),
#                 'message': 'Some Error Occurred',
#                 'line_number': sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#             return Response(data)


#     def partial_update(self, request, pk=None):
#         try:
#             name=request.data.get('name')
#             password=request.data.get('password',None)
#             email=request.data.get('email')
#             policy=request.data.get('policy')
#             if int(pk) == 1:
#                 policy=Publishers.objects.get(id=int(pk)).policy.id
#                 name=Publishers.objects.get(id=int(pk)).user.username
#             publisher=Publishers.objects.get(id=int(pk))
#             user=publisher.user
#             user.username=name
#             user.email=email
#             if password and password!='':
#                 password_policy=check_password(password)
#                 if password_policy['status']==False:
#                     data={
#                         'status': False,
#                         'token' : token_refresh(request),
#                         'message': password_policy['message']
#                     }
#                     return Response(data)
#                 user.set_password(password)
#             user.save()
#             publisher.policy=Policies.objects.get(id=int(policy))
#             publisher.save()
#             publisher_data=PublisherSerializer(publisher).data
#             data={
#                 'status': True,
#                 'token' : token_refresh(request),
#                 'message': 'Success'
#             }
#             return Response(data)
#         except Exception as e:
#             data={
#                 'status': False,
#                 'token' : token_refresh(request),
#                 'message': 'Some Error Occured',
#                 'line_number':sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#             return Response(data)
        

    
#     @action(methods=['get'], detail=False)
#     def policies_name_list(self,request):
#         queryset = Policies.objects.all()
#         serializer = PoiliciesNamesSerilizers(queryset, many=True)
#         data={
#             'status': True,
#             'token' : token_refresh(request),
#             'message': 'Success',
#             'result': serializer.data
#             }
#         return Response(data)
    
#     @action(methods=['post'], detail=True)
#     def enable_disable_publisher(self, request, *args, **kwargs):
#         try:
#             id=kwargs['pk']
#             print(id)
#             if int(id) == 1:
#                 print("True")
#                 data = {
#                     'status': False,
#                     'message': 'Cannot enable disable default Publisher',
#                     'error': 'Publisher with ID 1 cannot be updated'
#                 }
#                 return Response(data)
#             publisher=Publishers.objects.get(id=id)
#             publisher.disabled= not publisher.disabled
#             publisher.save()
#             data={
#                 'status': True,
#                 'token' : token_refresh(request),
#                 'message': 'Success'
#             }
#             return Response(data)
#         except Exception as e:
#             data={
#                 'status': False,
#                 'message': 'Some Error Occured',
#                 'token' : token_refresh(request),
#                 'line_number':sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#             return Response(data)

# class PoliciesViewSet(ModelViewSet):
#     queryset = Policies.objects.all()
#     serializer_class=PolicySerializer
#     permission_classes = [IsAuthenticated]

#     def create(self, request, *args, **kwargs):
#         try:
#             data = request.data
#             print(data)
#             serializer = PolicySerializer(data=data)
#             if serializer.is_valid():
#                 serializer.save()
#                 data={
#                     'status': True,
#                     'token' : token_refresh(request),
#                     'message': 'Success'
#                 }
#                 return Response(data)
#             else:
#                 data={
#                     'status': False,
#                     'token' : token_refresh(request),
#                     'message': 'Some Error Occured',
#                     'error': serializer.errors
#                 }
#                 return Response(data)
#         except Exception as e:
#             data={
#                 'status': False,
#                 'token' : token_refresh(request),
#                 'message': 'Some Error Occured',
#                 'line_number':sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#             return Response(data)
        
#     def retrieve(self,request,pk=None): 
#         try:
#             queryset=Policies.objects.get(id=int(pk))
#             serializer=PolicySerializer(queryset)
#             data = {
#                         'status': True,
#                         'message': 'Retrieved Successfully',
#                         'data':serializer.data,
#                         'token' : token_refresh(request),
#                         }
#             return Response(data)
#         except Exception as e:
#             data={
#                 'status': False,
#                 'token' : token_refresh(request),
#                 'message': 'Some Error Occured',
#                 'line_number':sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#             return Response(data)
        
#     def partial_update(self, request, pk=None):
#         try:
#             if int(pk) == 1:
#                 data = {
#                     'status': False,
#                     'message': 'Cannot update the default Policy',
#                     'error': 'Policy with ID 1 cannot be updated'
#                 }
#                 return Response(data)
#             instance = Policies.objects.get(id=int(pk))
#             serializer = PolicySerializer(instance, data=request.data)
#             if serializer.is_valid():
#                 serializer.save()
#                 data = {
#                     'status': True,
#                     'token' : token_refresh(request),
#                     'message': 'Updated Successfully',
#                 }
#                 return Response(data)
#             else:
#                 return Response(serializer.errors)
#         except Policies.DoesNotExist:
#             data = {
#                 'status': False,
#                 'message': 'Policy not found',
#                 'error': 'Policy with id {} does not exist'.format(pk)
#             }
#             return Response(data)
#         except Exception as e:
#             data = {
#                 'status': False,
#                 'token': token_refresh(request),
#                 'message': 'Some Error Occurred',
#                 'line_number': sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#             return Response(data)
        

#     def destroy(self, request, *args, **kwargs):
#         try:
#             id = kwargs['pk']
#             policy = Policies.objects.get(id=id)
            
#             # Check if the policy is the default policy (ID 1)
#             if policy.id == 1:
#                 data = {
#                     'status': False,
#                     'message': 'Cannot delete default policy',
#                     'error': 'Default policy (ID 1) cannot be deleted'
#                 }
#                 return Response(data)
            
#             # Check if any publisher references this policy
#             if Publishers.objects.filter(policy=policy).exists():
#                 data = {
#                     'status': False,
#                     'message': 'Cannot delete policy because it is referenced by one or more publishers',
#                     'error': 'Policy is referenced by publisher(s)'
#                 }
#                 return Response(data)
            
#             # No referencing records found and not default policy, proceed with deletion
#             policy.delete()
#             data = {
#                 'status': True,
#                 'message': 'Deleted Successfully',
#                 'token': token_refresh(request)
#             }
#             return Response(data)
            
#         except Policies.DoesNotExist:
#             data = {
#                 'status': False,
#                 'message': 'Policy not found',
#                 'token': token_refresh(request)
#             }
#             return Response(data)
        
#         except Exception as e:
#             data = {
#                 'status': False,
#                 'message': 'Some Error Occurred',
#                 'token': token_refresh(request),
#                 'line_number': sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#             return Response(data)


#     @action(methods=['get'], detail=False)
#     def dashboard_list(self,request):
#         search=request.GET.get('search',None)
#         if search=='' or search==None:
#             search=None

#         queryset = self.get_queryset()
#         if search:
#             queryset=queryset.filter(name__icontains=search)
#         count=queryset.count()
#         queryset=self.paginate_queryset(queryset)
#         serializer = PoiliciesSerilizersForDashboard(queryset, many=True)
#         data={
#             'status': True,
#             'count': count,
#             'token' : token_refresh(request),
#             'message': 'Success',
#             'result': serializer.data
#         }
#         return Response(data)
    
#     @action(detail=False, methods=['get'])
#     def empty_access_control_list(self, request):
#         return Response(negative_data)
    

#     @action(detail=False, methods=['get'])
#     def top_groups_list(self,request):
#         try:
#             search=request.GET.get('search','')
#             queryset = DeviceGroup.objects.all()
#             if search!='':
#                 queryset=queryset.filter(name__icontains=search)
#             count=queryset.count()
#             queryset=self.paginate_queryset(queryset)
#             serializer =DeviceGroupsSerializer(queryset,many=True)
#             data={
#                     'status':True,
#                     'data':serializer.data,
#                     'count':count,
#                     'token' : token_refresh(request)
#                     }
#             return Response(data)
#         except Exception as e:
#             data={
#                 'status': False,
#                 'token' : token_refresh(request),
#                 'message': 'Some Error Occured',
#                 'line_number':sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#             return Response(data)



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
                return Response(data)

            # Check if the city exists using OpenWeather API (only if it's a weather widget)
            if widget == 'weather_widget':
                weather_api_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid=54e936161b7776efef5c73399f516d01"
                response = requests.get(weather_api_url)
                if response.status_code != 200:
                    data = {
                        "status": False,
                        "message": "City not found. Please enter a valid city name."
                    }
                    return Response(data)

            # City exists or not required, proceed to save to the database
            device_group = DeviceGroup.objects.filter(grid=id).first()
            if not device_group:
                data = {
                    "status": False,
                    "message": 'Invalid Device Group ID'
                }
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
            log_error(data)
            return Response(data)
        

