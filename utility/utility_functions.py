from email.message import EmailMessage
import random
# import re
import pandas as pd
# from background_task.models import Task
import json
# from .survey_html import generate_survey_html
import base64
from alerts.settings import SECRET_KEY,BASE_DIR
import sys
import jwt
import cv2
import sys
from api.models import *
from rest_framework import serializers
from datetime import datetime,timedelta
import numpy as np
# import requests
from utility.background_tasks import *
from main.web.serializers import AlertSkinsSerializer,PoliciesSerializer,ImportLocalUsersSerializer, Local_Company_Branch_Serializer
import os
from django.conf import settings
# from django.utils.dateparse import parse_datetime
# from bs4 import BeautifulSoup


# from alerts.settings import EMAIL_PASSWORD,API_PASSWORD



# def add_audio_tag_in_body(html,path):
#     # use beuatiful soup to add audio tag in div with id body-text 
#     soup = BeautifulSoup(html, 'html.parser')
#     body_div = soup.find('div', {'id': 'body-text'})
#     if body_div:
#         audio_tag = soup.new_tag('audio', controls=True)
#         audio_tag['src'] = path
#         #autoplay 
#         #margin top 10 px
#         audio_tag['style'] = 'margin-top: 10px;'
#         audio_tag['autoplay'] = True
#         #loop 
#         audio_tag['loop'] = True
#         body_div.append(audio_tag)
    
#     return str(soup)
        
        
    
    

class Local_OU_tree_Serializer (serializers.ModelSerializer):
    text=serializers.CharField(source='name')
    value=serializers.CharField(source='name')
    checked=serializers.BooleanField(default=False)
    class Meta:
        model=Local_OU
        fields='__all__'
        extra_fields=['text','value','checked']
        
class Local_Company_Tree_Branch_Serializer (serializers.ModelSerializer):
    text=serializers.CharField(source='name')
    value=serializers.CharField(source='name')
    checked=serializers.BooleanField(default=False)
    class Meta:
        model=Local_Company_Branch
        fields='__all__'
        extra_fields=['text','value','checked']


def add_childrens_in_parent(parent,sample_data):
    childrens=list(filter(lambda x:x['branch']==parent['id'],sample_data))
    for child in childrens:
        child=add_childrens_in_parent(child,sample_data)
    parent['children']=childrens
    return parent

def get_ou_tree():
    data={
        "text": "Local",
        "value": "Local",
        "children": [
        ]
    }
    
    branches=Local_Company_Tree_Branch_Serializer(Local_Company_Branch.objects.all(),many=True).data
    
    sample_data= Local_OU_tree_Serializer(Local_OU.objects.all(),many=True).data
    
    for parent in branches:
        parent=add_childrens_in_parent(parent,sample_data)
        data['children'].append(parent)
        
    return data


def get_unnested_ou_tree():
    data={
        "text": "Local Organizational Units",
        "value": "Local Organizational Units",
        "children": [
        ]
    }
    
    sample_data= Local_OU_tree_Serializer(Local_OU.objects.all(),many=True).data
    
    sample_data=sorted(sample_data,key=lambda x:x['name'])
    
    data['children']=sample_data
        
    return data
    
    
    
def paginate_list(data, request,page_size=10):
    page=request.GET.get('page',1)
    return data[(int(page)-1)*page_size:int(page)*page_size]



def to_bin(data):
    if isinstance(data, str):
        return ''.join([ format(ord(i), "08b") for i in data ])
    elif isinstance(data, bytes):
        return ''.join([ format(i, "08b") for i in data ])
    elif isinstance(data, np.ndarray):
        return [ format(i, "08b") for i in data ]
    elif isinstance(data, int) or isinstance(data, np.uint8):
        return format(data, "08b")
    else:
        raise TypeError("Type not supported.")

def get_ip_from_request(request,add_suffix=True):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    if add_suffix:
        return 'IP Address: '+str(ip)+' '
    else:
        return str(ip)

def iimage(image_name, n_bits=1, in_bytes=False):
    try:
        image = cv2.imread(image_name)
        binary_data = ""
        for bit in range(1, n_bits+1):
            for row in image:
                for pixel in row:
                    r, g, b = to_bin(pixel)
                    binary_data += r[-bit]
                    binary_data += g[-bit]
                    binary_data += b[-bit]

        all_bytes = [ binary_data[i: i+8] for i in range(0, len(binary_data), 8) ]
        if in_bytes:
            slkdjfh = bytearray()
            for byte in all_bytes:
                slkdjfh.append(int(byte, 2))
                if slkdjfh[-5:] == b"=====":
                    break
        else:
            slkdjfh = ""
            for byte in all_bytes:
                slkdjfh += chr(int(byte, 2))
                if slkdjfh[-5:] == "=====":
                    break
        return slkdjfh[:-5]
    except Exception as e:
        data={
            "error": str(e),
            'line': sys.exc_info()[-1].tb_lineno

        }
        return data
        
    
def is_float(element):
    try:
        float(element)
        return True
    except ValueError:
        return False
    
    
def validate_token(token):
    try:
        token_data = jwt.decode(token, SECRET_KEY , algorithms=['HS256'])
        return True
    except Exception as e:
        return False
    
    
    
def base64ToString(b):
    return base64.b64decode(b).decode('utf-8')




def find_nth(haystack, needle, n):
    start = haystack.find(needle)
    while start >= 0 and n > 1:
        start = haystack.find(needle, start+len(needle))
        n -= 1
    return start

# def resolve_html_image_click_issue(html,href_count=3):
#     replace_marquee=False
#     html_splt=html.split('href=')
#     new_html=''
#     for count,item in enumerate(html_splt):
#         if count<href_count:
#             if count==0:
#                 new_html=item
#             else:
#                 new_html=new_html+'href='+item
#             continue
#         double_qoute_index=find_nth(item, '"' , 2)
#         url=item[1:double_qoute_index]
#         # print(url)
#         item=item[double_qoute_index:]
#         if href_count==2 or href_count==1: 
#             # new_html=new_html+'style="cursor:pointer; text-decoration: underline;" onclick="url_connect(\\\''+url+'\\\')'+item
#             new_html=new_html+'style="cursor:pointer;" onclick=\\'+chr(39)+'url_connect("'+url+'")\\'+chr(39)+item
#             replace_marquee=True
#         else:
#             new_html=new_html+'style="cursor:pointer;" onclick="url_connect('+chr(39)+url+chr(39)+')'+item

#     new_html=new_html.replace('<marquee','<marquee onmouseover="this.stop();" onmouseout="this.start();" ')
    
    
#     new_html=re.sub(" width: \d*vw; height: \d*vh"," width: 100vw; height: 100vh",new_html)

#     return new_html 



# def get_checked_tree(tree):
#     checked = []
#     for item in tree:
#         if item.get('internalChecked', False):
#             checked.append(item['value'])
#         if 'internalChildren' in item:
#             checked.extend(get_checked_tree(item['internalChildren']))
#     return checked



def convert_time(from_date, to_date):
    try:
        from_date = list(map(int, from_date.split('-')))
        to_date = list(map(int, to_date.split('-')))
        from_date = {
            'year': from_date[0],
            'month': from_date[1],
            'day': from_date[2]
        }
        to_date = {
            'year': to_date[0],
            'month': to_date[1],
            'day': to_date[2]
        }
        start = datetime(from_date.get('year'), from_date.get('month'), from_date.get('day'))
        end = datetime(to_date.get('year'), to_date.get('month'), to_date.get('day'))+timedelta(days=1)

        return start, end

#hello
    except Exception as e:
        # print(e)
        date = datetime.now()
        next_date = date + timedelta(days=1)
        start_date = date
        start = datetime(start_date.year, start_date.month, start_date.day)
        end = datetime(next_date.year, next_date.month, next_date.day)
        return start, end
    
    
    
    


# def add_alertid_to_alerts_for_users_boolean_list(alert_id, eligible_users,broadcast):
#     # alerts_for_users=AlertsForUser.objects.all()
#     usernames_to_update=[]
#     user_objects_to_update=[]
#     if broadcast:
#         usernames_with_alert_id_list=AlertsForUser.objects.all().values_list('username','alert_id_list')
#         users=AlertsForUser.objects.all()
        
#         for index,user in enumerate(users):
#             alert_id_list=usernames_with_alert_id_list[index][1]
#             alert_id_list=json.loads(alert_id_list)
#             if alert_id not in alert_id_list:
#                 alert_id_list.append(alert_id)
#                 user.alert_id_list=json.dumps(alert_id_list)
#                 usernames_to_update.append(usernames_with_alert_id_list[index][0])
#                 user_objects_to_update.append(user)
        
#         AlertsForUser.objects.bulk_update(user_objects_to_update,['alert_id_list'])
#         ClientsList.objects.filter(logon_name__in=usernames_to_update).update(has_alert=True,has_alert_mobile=True)
            
#     else:
#         stripped_usernames=[]
#         for user in eligible_users:
#             user=user.strip('-')
#             stripped_usernames.append(user)

#         filter_users=AlertsForUser.objects.filter(username__in=stripped_usernames).values_list('username','alert_id_list')
#         user_objects=AlertsForUser.objects.filter(username__in=stripped_usernames)

#         usernames_to_update=[]
#         user_objects_to_update=[]


#         for index,user in enumerate(user_objects):
#             alert_id_list=filter_users[index][1]
#             alert_id_list=json.loads(alert_id_list)
#             if alert_id not in alert_id_list:
#                 alert_id_list.append(alert_id)
#                 user.alert_id_list=json.dumps(alert_id_list)
#                 usernames_to_update.append(filter_users[index][0])
#                 user_objects_to_update.append(user)

#         AlertsForUser.objects.bulk_update(user_objects_to_update,['alert_id_list'])
#         ClientsList.objects.filter(logon_name__in=usernames_to_update).update(has_alert=True,has_alert_mobile=True)







# def check_password(password):
#     settings=Settings.objects.get(id=1)
#     if settings.password_policy_enabled:
#         if len(password)<settings.password_policy_min_length:
#             return {'status': False, 'message': 'Password must be at least '+str(settings.password_policy_min_length)+' characters long'}
        

#         if len(password)>settings.password_policy_max_length:
#             return {'status': False, 'message': 'Password must be less than '+str(settings.password_policy_max_length)+' characters long'}

#         digits_count=0
#         lower_count=0
#         upper_count=0
#         symbol_count=0
#         for char in password:
#             if char.isdigit():
#                 digits_count+=1
#             elif char.islower():
#                 lower_count+=1
#             elif char.isupper():
#                 upper_count+=1
#             else:
#                 symbol_count+=1
            

#         if digits_count<settings.password_policy_min_digit:
#             return {'status': False, 'message': 'Password must contain at least '+str(settings.password_policy_min_digit)+' digits'}
        
#         if upper_count<settings.password_policy_min_upper_case:
#             return {'status': False, 'message': 'Password must contain at least '+str(settings.password_policy_min_upper_case)+' uppercase letters'}
        
#         if lower_count<settings.password_policy_min_lower_case:
#             return {'status': False, 'message': 'Password must contain at least '+str(settings.password_policy_min_lower_case)+' lowercase letters'}
        
#         if symbol_count<settings.password_policy_min_symbol:
#             return {'status': False, 'message': 'Password must contain at least '+str(settings.password_policy_min_symbol)+' symbols'}
        
#         return {'status': True, 'message': 'Password is valid'}

#     else:
#         return {'status':True,'message':'Password policy is not enabled'}




# def background_tasks_check():
#     tasks=Task.objects.all()
#     background_tasks=[]

#     if not tasks.filter(Q(verbose_name="schedule_alert_initiater") | Q(task_name__icontains="schedule_alert_initiater")).exists():
#         schedule_alert_initiater(repeat=600, priority=5, repeat_until=None, verbose_name="schedule_alert_initiater")
#         background_tasks.append("schedule_alert_initiater")
    

#     if not tasks.filter(Q(verbose_name="expire_alerts")|Q(task_name__icontains="expire_alerts")).exists():
#         expire_alerts(repeat=600, priority=5 ,repeat_until=None, verbose_name="expire_alerts")
#         background_tasks.append("expire_alerts")
    
#     if not tasks.filter(Q(verbose_name="update_alerts_for_user_table")| Q(task_name__icontains="update_alerts_for_user_table")).exists():
#         update_alerts_for_user_table(repeat=1800, priority=5 ,repeat_until=None, verbose_name="update_alerts_for_user_table")
#         background_tasks.append("update_alerts_for_user_table")

    
#     if not tasks.filter(Q(verbose_name="set_available_alerts_in_alerts_for_users_boolean_list")|Q(task_name__icontains="set_available_alerts_in_alerts_for_users_boolean_list")).exists():
#         set_available_alerts_in_alerts_for_users_boolean_list(repeat=240, priority=5 ,repeat_until=None, verbose_name="set_available_alerts_in_alerts_for_users_boolean_list")
#         background_tasks.append("set_available_alerts_in_alerts_for_users_boolean_list")

    
#     if not tasks.filter(Q(verbose_name="postponed_alerts_notification_sender")|Q(task_name__icontains="postponed_alerts_notification_sender")).exists():
#         postponed_alerts_notification_sender(repeat=120, priority=5 ,repeat_until=None, verbose_name="postponed_alerts_notification_sender")
#         background_tasks.append("postponed_alerts_notification_sender")

#     # reset_license_count run daily 
#     if not tasks.filter(Q(verbose_name="reset_license_count")|Q(task_name__icontains="reset_license_count")).exists():
#         reset_license_count(repeat=86400, priority=5 ,repeat_until=None, verbose_name="reset_license_count")
#         background_tasks.append("reset_license_count")
    
#     return background_tasks



# def check_for_empty_skins(data_list):
#     queryset = AlertSkins.objects.all()
#     if queryset.count() < 1:
#         for data in data_list:        
#             alert_skin = AlertSkins(
#                 name=data.get('name'),
#                 header_bar_height=data.get('header_bar_height'),
#                 footer_text=data.get('footer_text'),
#                 show_alert_title=data.get('show_alert_title'),
#                 created_at=parse_datetime(data.get('created_at')),
#                 footer_text_color=data.get('footer_text_color'),
#                 header_background_color=data.get('header_background_color'),
#                 show_header_logo=data.get('show_header_logo'),
#                 created_by=data.get('created_by'),
#                 header_custom_message=data.get('header_custom_message'),
#                 new_footer_image=data.get('new_footer_image').replace("https://devsignagebe.qcomm.co/media/", "") if data.get('new_footer_image') else None,
#                 alert_background_image=data.get('alert_background_image').replace("https://devsignagebe.qcomm.co/media/", "") if data.get('alert_background_image') else None,
#                 footer_background_color=data.get('footer_background_color'),
#                 header_text_color=data.get('header_text_color'),
#                 header_logo_height=data.get('header_logo_height'),
#                 alternate_footer_image=data.get('alternate_footer_image').replace("https://devsignagebe.qcomm.co/media/", "") if data.get('alternate_footer_image') else None,
#                 footer_logo_height=data.get('footer_logo_height'),
#                 team_image_boolean=data.get('team_image_boolean'),
#                 header_custom_message_font_color=data.get('header_custom_message_font_color'),
#                 border_thickness=data.get('border_thickness'),
#                 info_logo=data.get('info_logo').replace("https://devsignagebe.qcomm.co/media/", "") if data.get('info_logo') else None,
#                 footer_bar_height=data.get('footer_bar_height'),
#                 alert_background_color=data.get('alert_background_color'),
#                 show_footer_logo=data.get('show_footer_logo'),
#                 team_image_align=data.get('team_image_align'),
#                 new_logo=data.get('new_logo').replace("https://devsignagebe.qcomm.co/media/", "") if data.get('new_logo') else None,
#                 border_color=data.get('border_color'),
#                 footer_background_image=data.get('footer_background_image').replace("https://devsignagebe.qcomm.co/media/", "") if data.get('footer_background_image') else None,
#                 updated_at=parse_datetime(data.get('updated_at')),
#                 header_logo_width=data.get('header_logo_width'),
#                 footer_logo_width=data.get('footer_logo_width'),
#                 footer_font_size=data.get('footer_font_size'),
#                 footer_align=data.get('footer_align'),
#                 team_image=data.get('team_image').replace("https://devsignagebe.qcomm.co/media/", "") if data.get('team_image') else None,
#                 show_alert_footer=data.get('show_alert_footer'),
#                 enable_custom_header_width=data.get('enable_custom_header_width'),
#                 enable_custom_header_height=data.get('enable_custom_header_height'),
#                 enable_custom_footer_width=data.get('enable_custom_footer_width'),
#                 enable_custom_footer_height=data.get('enable_custom_footer_height'),
#                 enable_ticker_custom_header_width=data.get('enable_ticker_custom_header_width'),
#                 enable_ticker_custom_header_height=data.get('enable_ticker_custom_header_height'),
#                 enable_ticker_custom_width=data.get('enable_ticker_custom_width'),
#                 enable_ticker_custom_height=data.get('enable_ticker_custom_height'),
#                 body_text_color=data.get('body_text_color'),
#                 ticker_border_thickness=data.get('ticker_border_thickness'),
#                 ticker_border_color=data.get('ticker_border_color'),
#                 ticker_header_logo=data.get('ticker_header_logo').replace("https://devsignagebe.qcomm.co/media/", "") if data.get('ticker_header_logo') else None,
#                 ticker_background_color=data.get('ticker_background_color'),
#                 ticker_body_text_color=data.get('ticker_body_text_color'),
#                 skin_type=data.get('skin_type'))
#             alert_skin.save()




# def check_for_empty_skins():
#         queryset=AlertSkins.objects.all()
#         skin_serialized=AlertSkinsSerializer(queryset,many=True)
#         skin_serialized_data=skin_serialized.data
#         if len(skin_serialized_data) < 1:
#             data={
#                 "name": "Urgent Message",
#                 "header_bar_height": 12,
#                 "footer_text": "Effective Communications, Simplified",
#                 "show_alert_title": True,
#                 "created_at": "2024-04-01T14:34:07.531713+04:00",
#                 "footer_text_color": "#000000",
#                 "header_background_color": "#fbb74b",
#                 "show_header_logo": True,
#                 "created_by": None,
#                 "header_custom_message": "LEADERSHIP COMMUNICATION",
#                 "footer_background_color": "#ffffff",
#                 "header_text_color": "#ffffff",
#                 "header_logo_height": 0,
#                 "footer_logo_height": 0,
#                 "team_image_boolean": True,
#                 "header_custom_message_font_color": "14",
#                 "border_thickness": 0,
#                 "footer_bar_height": 10,
#                 "alert_background_color": "#ffffff",
#                 "show_footer_logo": True,
#                 "team_image_align": "header-top-left",
#                 "border_color": "#fbb74b",
#                 "updated_at": "2024-07-11T15:34:15.975175+04:00",
#                 "header_logo_width": 10,
#                 "footer_logo_width": 10,
#                 "footer_font_size": 12,
#                 "footer_align": "left",
#                 "show_alert_footer": False,
#                 "enable_custom_header_width": True,
#                 "enable_custom_header_height": False,
#                 "enable_custom_footer_width": True,
#                 "enable_custom_footer_height": False,
#                 "enable_ticker_custom_header_width": True,
#                 "enable_ticker_custom_header_height": True,
#                 "enable_ticker_custom_width": "45",
#                 "enable_ticker_custom_height": "55",
#                 "body_text_color": None,
#                 "selected": False

#             }
#             serializer=AlertSkinsSerializer(data=data)
#             serializer.is_valid(raise_exception=True)
#             serializer.save()
#             id=serializer.data['id']

#             queryset=AlertSkins.objects.get(id=id)
#             queryset.team_image="alerts/userss.png"
#             queryset.alert_background_image="alerts/dubai-water_XozLqwN.png"
#             queryset.footer_background_image="alerts/qcomm-logo_jV2ICgY.jpg"
#             queryset.new_logo="alerts/Dewa_round_logo.jpg"
#             queryset.info_logo="alerts/emergency.png"
#             queryset.new_footer_image="alerts/footer_frame.png"
#             queryset.alternate_footer_image="alerts/Product-Regular_AZdIm7Y.png"
#             queryset.save()

#             data={
#                 "manual_footer": False,
#                 "name": "Message",
#                 "header_bar_height": 12,
#                 "footer_text": "Effective Communications, Simplified",
#                 "show_alert_title": True,
#                 "created_at": "2024-04-01T14:34:07.617048+04:00",
#                 "footer_text_color": "#000000",
#                 "header_background_color": "#44ceb2",
#                 "show_header_logo": True,
#                 "created_by": None,
#                 "header_custom_message": "INFORMATIONAL ALERT",
#                 "footer_background_color": "#ffffff",
#                 "header_text_color": "#ffffff",
#                 "header_logo_height": 0,
#                 "footer_logo_height": 0,
#                 "team_image_boolean": True,
#                 "header_custom_message_font_color": "12",
#                 "border_thickness": 0,
#                 "footer_bar_height": 10,
#                 "alert_background_color": "#ffffff",
#                 "show_footer_logo": True,
#                 "team_image_align": "header-top-left",
#                 "border_color": "#44ceb2",
#                 "updated_at": "2024-07-11T14:47:49.866531+04:00",
#                 "header_logo_width": 10,
#                 "footer_logo_width": 10,
#                 "footer_font_size": 12,
#                 "footer_align": "left",
#                 "show_alert_footer": False,
#                 "enable_custom_header_width": True,
#                 "enable_custom_header_height": False,
#                 "enable_custom_footer_width": True,
#                 "enable_custom_footer_height": False,
#                 "enable_ticker_custom_header_width": True,
#                 "enable_ticker_custom_header_height": True,
#                 "enable_ticker_custom_width": "45",
#                 "enable_ticker_custom_height": "55",
#                 "body_text_color": None,
#                 "selected": False
#                 }
#             queryset=AlertSkins.objects.all()
#             serializer=AlertSkinsSerializer(data=data)
#             serializer.is_valid(raise_exception=True)
#             serializer.save()
#             id=serializer.data['id']

#             queryset=AlertSkins.objects.get(id=id)
#             queryset.team_image="alerts/lockscreenss-alert.png"
#             queryset.alert_background_image="alerts/dubai-bg-remv_mEaVKxm.png"
#             queryset.footer_background_image="alerts/qcomm-logo_xjUHY1g.jpg"
#             queryset.new_logo="alerts/Dewa_round_logo.jpg"
#             queryset.info_logo="alerts/send.png"
#             queryset.new_footer_image="alerts/footer_frame.png"
#             queryset.alternate_footer_image="alerts/Product-Regular_jKNU6dk.png"
#             queryset.save()




#             data={
#                 "manual_footer": True,
#                 "name": "Default",
#                 "header_bar_height": 12,
#                 "footer_text": "Effective Communications, Simplified",
#                 "show_alert_title": False,
#                 "created_at": "2024-04-01T14:34:07.645427+04:00",
#                 "footer_text_color": "#000000",
#                 "header_background_color": "#48cef0",
#                 "show_header_logo": True,
#                 "created_by": None,
#                 "header_custom_message": "EMPLOYEE MILESTONES",
#                 "footer_background_color": "#ffffff00",
#                 "header_text_color": "#ffffff",
#                 "header_logo_height": 0,
#                 "footer_logo_height": 0,
#                 "team_image_boolean": False,
#                 "header_custom_message_font_color": "12",
#                 "border_thickness": 0,
#                 "footer_bar_height": 10,
#                 "alert_background_color": "#ffffff",
#                 "show_footer_logo": True,
#                 "team_image_align": "header-top-left",
#                 "border_color": "#48cef0",
#                 "updated_at": "2024-07-11T15:17:59.564235+04:00",
#                 "header_logo_width": 10,
#                 "footer_logo_width": 10,
#                 "footer_font_size": 14,
#                 "footer_align": "right",
#                 "show_alert_footer": True,
#                 "enable_custom_header_width": True,
#                 "enable_custom_header_height": False,
#                 "enable_custom_footer_width": True,
#                 "enable_custom_footer_height": False,
#                 "enable_ticker_custom_header_width": True,
#                 "enable_ticker_custom_header_height": True,
#                 "enable_ticker_custom_width": "45",
#                 "enable_ticker_custom_height": "55",
#                 "body_text_color": None,
#                 "selected": False
#             }
#             serializer=AlertSkinsSerializer(data=data)
#             serializer.is_valid(raise_exception=True)
#             serializer.save()
#             id=serializer.data['id']

#             queryset=AlertSkins.objects.get(id=id)
#             queryset.team_image="alerts/user1-alert.png"
#             queryset.alternate_footer_image="alerts/dewa_white_lines.png"
#             queryset.new_logo="alerts/new_logo.png"
#             queryset.info_logo="alerts/send.png"
#             queryset.new_footer_image="alerts/footer_frame.png"
#             queryset.alert_background_image="alerts/2_be_innovations_logo-removebg-preview_1euZwFG.png"
#             queryset.footer_background_image="alerts/qcomm-logo_Mvvuzx5.jpg"
#             queryset.save()


#             data={
#                 "manual_footer": True,
#                 "name": "Blue",
#                 "header_bar_height": 12,
#                 "footer_text": "Effective Communications, Simplified",
#                 "show_alert_title": False,
#                 "created_at": "2024-04-01T14:34:07.673257+04:00",
#                 "footer_text_color": "#000000",
#                 "header_background_color": "#4886f0",
#                 "show_header_logo": True,
#                 "created_by": None,
#                 "header_custom_message": "IMPORTANT ALERT",
#                 "footer_background_color": "#ffffff00",
#                 "header_text_color": "#ffffff",
#                 "header_logo_height": 0,
#                 "footer_logo_height": 0,
#                 "team_image_boolean": False,
#                 "header_custom_message_font_color": "12",
#                 "border_thickness": 0,
#                 "footer_bar_height": 0,
#                 "alert_background_color": "#ffffff",
#                 "show_footer_logo": True,
#                 "team_image_align": "header-top-left",
#                 "border_color": "#4886f0",
#                 "updated_at": "2024-07-11T15:18:05.964801+04:00",
#                 "header_logo_width": 10,
#                 "footer_logo_width": 10,
#                 "footer_font_size": 14,
#                 "footer_align": "right",
#                 "show_alert_footer": True,
#                 "enable_custom_header_width": True,
#                 "enable_custom_header_height": False,
#                 "enable_custom_footer_width": True,
#                 "enable_custom_footer_height": False,
#                 "enable_ticker_custom_header_width": True,
#                 "enable_ticker_custom_header_height": True,
#                 "enable_ticker_custom_width": "45",
#                 "enable_ticker_custom_height": "55",
#                 "body_text_color": None,
#                 "selected": False
#             }
#             serializer=AlertSkinsSerializer(data=data)
#             serializer.is_valid(raise_exception=True)
#             serializer.save()
#             id=serializer.data['id']

#             queryset=AlertSkins.objects.get(id=id)
#             queryset.team_image="alerts/bulb-alert.png"
#             queryset.alternate_footer_image="alerts/dewa_white_lines.png"
#             queryset.new_logo="alerts/new_logo.png"
#             queryset.info_logo="alerts/warning.png"
#             queryset.new_footer_image="alerts/footer_frame.png"
#             queryset.footer_background_image="alerts/qcomm-logo_Zv0CssR.jpg"
#             queryset.alert_background_image="alerts/2blogo_gy6Dsg5.png"
#             queryset.save()
        

#             data={
#                 "manual_footer": True,
#                 "name": "White",
#                 "header_bar_height": 12,
#                 "footer_text": "Effective Communications, Simplified",
#                 "show_alert_title": False,
#                 "created_at": "2024-04-01T14:34:07.701226+04:00",
#                 "footer_text_color": "#000000",
#                 "header_background_color": "#fb4b4b",
#                 "show_header_logo": True,
#                 "created_by": None,
#                 "header_custom_message": "CRITICAL ALERT",
#                 "footer_background_color": "#ffffff00",
#                 "header_text_color": "#ffffff",
#                 "header_logo_height": 0,
#                 "footer_logo_height": 0,
#                 "team_image_boolean": False,
#                 "header_custom_message_font_color": "#ffffff00",
#                 "border_thickness": 0,
#                 "footer_bar_height": 10,
#                 "alert_background_color": "#ffffff",
#                 "show_footer_logo": True,
#                 "team_image_align": "header-top-left",
#                 "border_color": "#00838f",
#                 "updated_at": "2024-07-11T15:04:16.543697+04:00",
#                 "header_logo_width": 10,
#                 "footer_logo_width": 10,
#                 "footer_font_size": 14,
#                 "footer_align": "right",
#                 "show_alert_footer": True,
#                 "enable_custom_header_width": True,
#                 "enable_custom_header_height": False,
#                 "enable_custom_footer_width": True,
#                 "enable_custom_footer_height": False,
#                 "enable_ticker_custom_header_width": True,
#                 "enable_ticker_custom_header_height": True,
#                 "enable_ticker_custom_width": "45",
#                 "enable_ticker_custom_height": "55",
#                 "body_text_color": "#000000",
#                 "selected": False
#             }
#             serializer=AlertSkinsSerializer(data=data)
#             serializer.is_valid(raise_exception=True)
#             serializer.save()
#             id=serializer.data['id']


#             queryset=AlertSkins.objects.get(id=id)
#             queryset.team_image="alerts/exclamation_Alert.png"
#             queryset.alternate_footer_image="alerts/transparent-DW_9idkOoI.png"
#             queryset.new_logo="alerts/new_logo.png"
#             queryset.info_logo="alerts/checked.png"
#             queryset.new_footer_image="alerts/footer_frame.png"
#             queryset.footer_background_image="alerts/qcomm-logo.jpg"
#             queryset.alert_background_image="alerts/dubai-bg-remv_66lpMjz.png"
#             queryset.save()



#             data={
#                     "manual_footer": False,
#                     "name": "HR Message",
#                     "header_bar_height": 10,
#                     "footer_text": "Regards, HR Director",
#                     "show_alert_title": False,
#                     "created_at": "2024-07-09T16:07:42.873690+04:00",
#                     "footer_text_color": "#0c0c0c",
#                     "header_background_color": "#5b5b5b",
#                     "show_header_logo": True,
#                     "created_by": None,
#                     "header_custom_message": "Message from HR",
#                     "new_footer_image": None,
#                     "alert_background_image": None,
#                     "footer_background_color": "#ffffff",
#                     "header_text_color": "#ffffff",
#                     "header_logo_height": 0,
#                     "alternate_footer_image": None,
#                     "footer_logo_height": 10,
#                     "team_image_boolean": False,
#                     "header_custom_message_font_color": "16",
#                     "border_thickness": 0,
#                     "info_logo": None,
#                     "footer_bar_height": 0,
#                     "alert_background_color": "#fff",
#                     "show_footer_logo": True,
#                     "team_image_align": "header-top-left",
#                     "new_logo": None,
#                     "border_color": "#5b5b5b",
#                     "updated_at": "2024-07-11T15:04:12.971246+04:00",
#                     "header_logo_width": 10,
#                     "footer_logo_width": 10,
#                     "footer_font_size": 12,
#                     "footer_align": "left",
#                     "show_alert_footer": False,
#                     "enable_custom_header_width": True,
#                     "enable_custom_header_height": False,
#                     "enable_custom_footer_width": True,
#                     "enable_custom_footer_height": False,
#                     "enable_ticker_custom_header_width": True,
#                     "enable_ticker_custom_header_height": True,
#                     "enable_ticker_custom_width": "45",
#                     "enable_ticker_custom_height": "55",
#                     "body_text_color": "#000000",
#                     "selected": False
#                 }
#             serializer=AlertSkinsSerializer(data=data)
#             serializer.is_valid(raise_exception=True)
#             serializer.save()
#             id=serializer.data['id']


#             queryset=AlertSkins.objects.get(id=id)
#             queryset.team_image="alerts/lock-alert.png"
#             queryset.footer_background_image="alerts/qcomm-logo_sitJjOa.jpg"
#             queryset.save()



def check_for_empty_database():
    policy=Policies.objects.filter(role='administrator')
    if policy.exists():
        pass
    else:
        data={
            'name':'Default',
            'role':'administrator',
            'access_control_grant_full_access_boolean':True,
            'recipients_list_choice':'all',
            'alert_skin_choice':'all',
            'publisher_view_rights_choice':'all',
            'alert_setting_choice':'all',
            'alert_setting_list':'[{"name":"Acknowledgement","value":"Alert Acknowledgement","checked":true},{"name":"Full screen","value":"Full screen","checked":true},{"name":"Auto-close","value":"Auto-close","checked":true},{"name":"High-priority","value":"Critical Alert","checked":true},{"name":"Print button","value":"Print button","checked":true},{"name":"Self-destructing","value":"Delete From Clients History","checked":true},{"name":"Unobtrusive","value":"Unobtrusive","checked":true}]',
        }
        serializer=PoliciesSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
    
    admin_profile=AdminProfile.objects.filter(id=1)
    if admin_profile.exists():
        pass
    else:
        AdminProfile.objects.create(id=1)


    settings=Settings.objects.filter(id=1)
    if settings.exists():
        pass
    else:
        Settings.objects.create(id=1)


    default_settings=DefaultSettings.objects.filter(id=1)
    if default_settings.exists():
        pass
    else:
        DefaultSettings.objects.create(id=1)

    if not Publishers.objects.exists():
        user = User.objects.filter(id=1).first()
        if user:
            publisher = Publishers()
            publisher.user = user
            publisher.policy = Policies.objects.first()
            publisher.save()



def generate_otp():
    #generate random 6 digits otp
    otp=random.randint(100000,999999)

    return str(otp)


# def send_otp_email(email,otp):
#     #ilait
#     #send otp to email

#     FROM = 'gursimranjeets@2be.ae'
#     user='gursimranjeets@2be.ae'
#     pwd=os.getenv('ILAIT_EMAIL_PASSWORD','')
#     server='smtp.ilait.se'
#     port=587
#     smtp_use_ssl=False
#     smtp_use_authentication=True
#     smtp_use_tls=True

#     FROM = user
#     TO = [email]
#     SUBJECT = 'Otp for Qcomm Login'
#     TEXT = 'Hi, Your otp for Qcomm login is '+str(otp)+' . This otp is valid for 10 minutes only.'

#     if smtp_use_ssl:
#         server = smtplib.SMTP_SSL(server, port)
#     else:
#         server = smtplib.SMTP(server, port)
#     if smtp_use_tls:
#         server.starttls()
#     server.ehlo()
#     if smtp_use_authentication:
#         server.login(user, pwd)

#     for mailId in TO:
#         email = EmailMessage()
#         email['Subject'] = SUBJECT
#         email['From'] = FROM
#         email['To'] = mailId
#         email.set_content(TEXT)

#         server.send_message(email)
#     server.quit()   





def send_otp_email(email, otp):
    FROM = 'support@2binnovations.com'
    user = 'support@2binnovations.com'
    pwd='nrytjhrmwznjghlp'
    server_address = 'smtp.office365.com'
    port = 587
    smtp_use_ssl = False
    smtp_use_authentication = True
    smtp_use_tls = True

    # Recipient and OTP
    FROM = user

    TO = [email]
    SUBJECT = 'Otp for Qcomm Login'

    # HTML content with placeholders for icons (hosted URLs recommended)
    html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <meta charset="UTF-8">
        <title>OTP Email</title>
        </head>
        <body style="margin: 0; padding: 0; background-color: #f0f4f8; font-family: Arial, sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f0f4f8; height: 100vh;">
            <tr>
            <td align="center" valign="middle">
                <table cellpadding="0" cellspacing="0" width="100%" style="max-width: 420px; background-color: #ffffff; padding: 40px; border-radius: 10px; box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);">
                <tr>
                    <td align="center">
                    <img src="https://qcomm.co/otp-email-assets/lock-logo.png" alt="OTP Icon" width="80" style="margin-bottom: 20px;">
                    <h2 style="font-size: 20px; font-weight: 600; color: #333; margin: 0;">One-Time Password (OTP)</h2>
                    <p style="font-size: 14px; color: #666; margin: 10px 0 20px;">Use the following OTP to securely log in to your account:</p>
                    <div style="font-size: 28px; font-weight: bold; letter-spacing: 10px; background-color: #1fc7b4; color: white; padding: 15px 0; border-radius: 40px; margin: 20px 0;">
                        {otp}
                    </div>
                    <p style="font-size: 14px; color: #444; margin: 10px 0;">
                        This OTP is valid for <strong>10 minutes</strong>.<br>Please do not share it with anyone.
                    </p>
                    <p style="font-size: 12px; color: #888; margin-top: 30px;">
                        If you did not request this, you can safely ignore this email or contact our support team.
                    </p>
                    <img src="https://qcomm.co/otp-email-assets/qlogo.png" alt="QComm Logo" width="100" style="margin-top: 15px;">
                    </td>
                </tr>
                </table>
            </td>
            </tr>
        </table>
        </body>
        </html>
        """

    try:
        if smtp_use_ssl:
            smtp_server = smtplib.SMTP_SSL(server_address, port)
        else:
            smtp_server = smtplib.SMTP(server_address, port)

        if smtp_use_tls:
            smtp_server.starttls()

        if smtp_use_authentication:
            smtp_server.login(user, pwd)

        for mailId in TO:
            email_msg = EmailMessage()
            email_msg['Subject'] = SUBJECT
            email_msg['From'] = FROM
            email_msg['To'] = mailId

            # Add plain text and HTML
            email_msg.set_content(f'Hi,\n\nYour OTP for Qcomm login is {otp}. This OTP is valid for 10 minutes.')
            email_msg.add_alternative(html_content, subtype='html')

            smtp_server.send_message(email_msg)

        smtp_server.quit()
        return("✅ OTP email sent successfully")

    except Exception as e:
        return("❌ Failed to send OTP email:", str(e))







    
def excel_generation(request, data_to_send, heading):
    df = pd.DataFrame(data_to_send)

    # If custom headers are provided, update the DataFrame columns
    if heading:
        df.columns = heading

    # Export to Excel using pandas
    filename = 'users_list.xlsx'
    file_path = os.path.join(settings.MEDIA_ROOT, 'active_directory_users_excel_sheet', filename)
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    df.to_excel(file_path, index=False, engine='openpyxl')

    # Build the file URL
    base_url = request.build_absolute_uri('/')[:-1]
    file_url = base_url + '/media/active_directory_users_excel_sheet/' + filename
    return file_url





list_details = [
        {
            "app_name": "RSS",
            "app_type": "RSS",
            "app_description": "Display news from any RSS URL",
            "app_category": "News",
            "logo": "assets/img/rss.png"

        },
        {
            "app_name": "PPT",
            "app_type": "PPT",
            "app_description": "Display PowerPoint slides in a loop",
            "app_category": "Presentation",
            "logo": "assets/img/ppt_logo.png"
        }
        ]

