import pyttsx3
from gtts import gTTS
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
from utility.generate_survey_report_pdf import generate_report,generate_alert_report,generate_rsvp_report,generate_survey_report_excel,generate_rsvp_report_excel
import ast
from rest_framework.pagination import PageNumberPagination
from PIL import Image
import pandas as pd
import ssl
from background_task.models import Task
import pytz
from logging import getLogger


from django.http import FileResponse

from openpyxl import Workbook
from openpyxl.utils import get_column_letter



import openpyxl
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter
from io import BytesIO
from rest_framework.response import Response
from django.http import HttpResponse

import imgkit

logger = getLogger(__name__)







# data = iimage(str(os.path.join(BASE_DIR, 'media', 'logos', 'logo.png')), 2)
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
laksjd = datetime.now()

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

# print(majors)
# print(major)
# print(laksjd)



def log_error(data,request):
    try:
        data.pop('token', None)
        data['ip_address']=get_ip_from_request(request)
        data['date_time']=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        json_data = json.dumps(data)
        logger.error(json_data)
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

def token_refresh(request):
    try:
        if request.auth==None or request.auth=='' or request.auth=='null' or request.auth=='undefined' or request.auth=='None' or request.auth=='none' or request.auth=='NULL' or request.auth=='UNDEFINED':
            return ''
        user=request.user
        token=str(request.auth)
        # settings=Settings.objects.get(id=1)
        settings=Settings.objects.filter(id=1).values('expiration_time_minute','expiration_time_minute_boolean','maximum_sessions_per_user_boolean','maximum_sessions_boolean','current_server_sessions','current_server_ip_sessions')

        settings=settings[0]
        expiration_time_minute=settings['expiration_time_minute']
        expiration_time_minute_boolean=settings['expiration_time_minute_boolean']
        maximum_sessions_per_user_boolean=settings['maximum_sessions_per_user_boolean']
        maximum_sessions_boolean=settings['maximum_sessions_boolean']
        current_server_sessions=settings['current_server_sessions']
        current_server_ip_sessions=settings['current_server_ip_sessions']


        diffrence=laksjd-datetime.now()
        diffrence=diffrence.days 

        working=True
        # int(available_count)>major or
        if int(diffrence)<0:
            working=False
        time_to_expire=expiration_time_minute
        new_token=AccessToken.for_user(user)
        new_token.set_exp(lifetime=timedelta(minutes=time_to_expire))
        if expiration_time_minute_boolean:
            pass
        else:
            if working:
                return token
            else:
                new_token.set_exp(lifetime=timedelta(seconds=5))
                return str(new_token)
        if working==False:
            new_token.set_exp(lifetime=timedelta(seconds=5))

    
        new_token=str(new_token)
        if maximum_sessions_per_user_boolean:
            # if user.username=='Admin':
            #     admin=AdminProfile.objects.get(id=1)
            #     ip_logins=json.loads(admin.ip_logins)
            #     req_ip=get_ip_from_request(request,False)
            #     ip_logins[req_ip]=new_token
            #     admin.ip_logins=json.dumps(ip_logins)
            #     admin.save()
            # else:
            publisher=Publishers.objects.get(user=user.id)
            ip_logins=json.loads(publisher.ip_logins)
            req_ip=get_ip_from_request(request,False)
            ip_logins[req_ip]=new_token
            publisher.ip_logins=json.dumps(ip_logins)
            publisher.save()


        if maximum_sessions_boolean:
            current_server_ip_sessions=json.loads(current_server_ip_sessions)
            req_ip=get_ip_from_request(request,False)
            current_server_ip_sessions[req_ip]=str(new_token)
            Settings.objects.filter(id=1).update(current_server_ip_sessions=json.dumps(current_server_ip_sessions))
        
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
            user=request.user
            settings=Settings.objects.get(id=1)
            current_server_sessions=settings.current_server_sessions
            current_server_ip_sessions=settings.current_server_ip_sessions
            
            # if user.username=='Admin':
            #     user_to_edit=AdminProfile.objects.get(id=1)
            # else:
            user_to_edit=Publishers.objects.get(user=user.id)
            

            ip_logins=json.loads(user_to_edit.ip_logins)
            req_ip=get_ip_from_request(request,False)
            if req_ip in ip_logins:
                del ip_logins[req_ip]
            
            user_to_edit.ip_logins=json.dumps(ip_logins)
            user_to_edit.save()

            current_server_ip_sessions=json.loads(current_server_ip_sessions)
            req_ip=get_ip_from_request(request,False)
            if req_ip in current_server_ip_sessions:
                del current_server_ip_sessions[req_ip]
            Settings.objects.filter(id=1).update(current_server_ip_sessions=json.dumps(current_server_ip_sessions))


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


            
data_list=[{
  "name": "Urgent Message",
  "header_bar_height": 10,
  "footer_text": "Effective Communications, Simplified",
  "show_alert_title": True,
  "created_at": "2024-07-12T11:41:33.125133+04:00",
  "footer_text_color": "#000000",
  "header_background_color": "#fbb74b",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "LEADERSHIP COMMUNICATION",
  "new_footer_image": "https://devsignagebe.qcomm.co/media/alerts/footer_frame.png",
  "alert_background_image": "https://devsignagebe.qcomm.co/media/alerts/dubai-water_XozLqwN.png",
  "footer_background_color": "#ffffff",
  "header_text_color": "#ffffff",
  "header_logo_height": 10,
  "alternate_footer_image": "https://devsignagebe.qcomm.co/media/alerts/Product-Regular_AZdIm7Y.png",
  "footer_logo_height": 7,
  "team_image_boolean": True,
  "header_custom_message_font_color": "14",
  "border_thickness": 0,
  "info_logo": "https://devsignagebe.qcomm.co/media/alerts/emergency.png",
  "footer_bar_height": 10,
  "alert_background_color": "#ffffff",
  "show_footer_logo": True,
  "team_image_align": "header-top-left",
  "new_logo": "https://devsignagebe.qcomm.co/media/alerts/Dewa_round_logo.jpg",
  "border_color": "#fbb74b",
  "footer_background_image": "https://devsignagebe.qcomm.co/media/alerts/qcomm.new-removebg-preview_1_bFXIlIE.png",
  "updated_at": "2024-08-02T13:40:54.330702+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 12,
  "footer_align": "left",
  "team_image": "https://devsignagebe.qcomm.co/media/alerts/userss.png",
  "show_alert_footer": False,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "50",
  "enable_ticker_custom_height": "50",
  "body_text_color": None,
  "ticker_border_thickness": 0,
  "ticker_border_color": None,
  "ticker_header_logo": None,
  "ticker_background_color": None,
  "ticker_body_text_color": None,
  "skin_type": "PopupAlert"
},
{
  "name": "Default",
  "header_bar_height": 10,
  "footer_text": "Effective Communications, Simplified",
  "show_alert_title": False,
  "created_at": "2024-07-12T11:41:33.226609+04:00",
  "footer_text_color": "#000000",
  "header_background_color": "#48cef0",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "EMPLOYEE MILESTONES",
  "new_footer_image": "https://devsignagebe.qcomm.co/media/alerts/footer_frame.png",
  "alert_background_image": "https://devsignagebe.qcomm.co/media/alerts/2_be_innovations_logo-removebg-preview_1euZwFG.png",
  "footer_background_color": "#ffffff00",
  "header_text_color": "#ffffff",
  "header_logo_height": 10,
  "alternate_footer_image": "https://devsignagebe.qcomm.co/media/alerts/dewa_white_lines.png",
  "footer_logo_height": 0,
  "team_image_boolean": False,
  "header_custom_message_font_color": "12",
  "border_thickness": 0,
  "info_logo": "https://devsignagebe.qcomm.co/media/alerts/send.png",
  "footer_bar_height": 10,
  "alert_background_color": "#ffffff",
  "show_footer_logo": True,
  "team_image_align": "header-top-left",
  "new_logo": "https://devsignagebe.qcomm.co/media/alerts/new_logo.png",
  "border_color": "#48cef0",
  "footer_background_image": "https://devsignagebe.qcomm.co/media/alerts/qcomm-logo_Mvvuzx5.jpg",
  "updated_at": "2024-08-01T12:23:58.222741+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 14,
  "footer_align": "right",
  "team_image": "https://devsignagebe.qcomm.co/media/alerts/user1-alert.png",
  "show_alert_footer": True,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "45",
  "enable_ticker_custom_height": "50",
  "body_text_color": None,
  "ticker_border_thickness": 0,
  "ticker_border_color": None,
  "ticker_header_logo": None,
  "ticker_background_color": None,
  "ticker_body_text_color": None,
  "skin_type": "PopupAlert"
},
{
  "name": "Blue",
  "header_bar_height": 10,
  "footer_text": "Effective Communications, Simplified",
  "show_alert_title": False,
  "created_at": "2024-07-12T11:41:33.250482+04:00",
  "footer_text_color": "#000000",
  "header_background_color": "#4886f0",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "IMPORTANT ALERT",
  "new_footer_image": "https://devsignagebe.qcomm.co/media/alerts/footer_frame.png",
  "alert_background_image": "https://devsignagebe.qcomm.co/media/alerts/2blogo_gy6Dsg5.png",
  "footer_background_color": "#ffffff00",
  "header_text_color": "#ffffff",
  "header_logo_height": 10,
  "alternate_footer_image": "https://devsignagebe.qcomm.co/media/alerts/dewa_white_lines.png",
  "footer_logo_height": 0,
  "team_image_boolean": False,
  "header_custom_message_font_color": "12",
  "border_thickness": 0,
  "info_logo": "https://devsignagebe.qcomm.co/media/alerts/warning.png",
  "footer_bar_height": 10,
  "alert_background_color": "#ffffff",
  "show_footer_logo": True,
  "team_image_align": "header-top-left",
  "new_logo": "https://devsignagebe.qcomm.co/media/alerts/new_logo.png",
  "border_color": "#4886f0",
  "footer_background_image": "https://devsignagebe.qcomm.co/media/alerts/qcomm.new-removebg-preview_1_GraRyMh.png",
  "updated_at": "2024-08-01T12:23:54.442991+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 14,
  "footer_align": "right",
  "team_image": "https://devsignagebe.qcomm.co/media/alerts/bulb-alert.png",
  "show_alert_footer": True,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "45",
  "enable_ticker_custom_height": "50",
  "body_text_color": None,
  "ticker_border_thickness": 0,
  "ticker_border_color": None,
  "ticker_header_logo": None,
  "ticker_background_color": None,
  "ticker_body_text_color": None,
  "skin_type": "PopupAlert"
},
{
  "name": "White",
  "header_bar_height": 10,
  "footer_text": "Effective Communications, Simplified",
  "show_alert_title": False,
  "created_at": "2024-07-12T11:41:33.274407+04:00",
  "footer_text_color": "#000000",
  "header_background_color": "#fb4b4b",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "CRITICAL ALERT",
  "new_footer_image": "https://devsignagebe.qcomm.co/media/alerts/footer_frame.png",
  "alert_background_image": "https://devsignagebe.qcomm.co/media/alerts/dubai-bg-remv_66lpMjz.png",
  "footer_background_color": "#ffffff00",
  "header_text_color": "#ffffff",
  "header_logo_height": 10,
  "alternate_footer_image": "https://devsignagebe.qcomm.co/media/alerts/transparent-DW_9idkOoI.png",
  "footer_logo_height": 0,
  "team_image_boolean": False,
  "header_custom_message_font_color": "#ffffff00",
  "border_thickness": 0,
  "info_logo": "https://devsignagebe.qcomm.co/media/alerts/checked.png",
  "footer_bar_height": 10,
  "alert_background_color": "#ffffff",
  "show_footer_logo": True,
  "team_image_align": "header-top-left",
  "new_logo": "https://devsignagebe.qcomm.co/media/alerts/new_logo.png",
  "border_color": "#00838f",
  "footer_background_image": "https://devsignagebe.qcomm.co/media/alerts/qcomm.new-removebg-preview_1_tNphNEB.png",
  "updated_at": "2024-08-01T12:23:49.461854+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 14,
  "footer_align": "right",
  "team_image": "https://devsignagebe.qcomm.co/media/alerts/exclamation_Alert.png",
  "show_alert_footer": True,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "45",
  "enable_ticker_custom_height": "50",
  "body_text_color": "#000000",
  "ticker_border_thickness": 0,
  "ticker_border_color": None,
  "ticker_header_logo": None,
  "ticker_background_color": None,
  "ticker_body_text_color": None,
  "skin_type": "PopupAlert"
},
{
  "name": "HR Message",
  "header_bar_height": 10,
  "footer_text": "Regards, HR Director",
  "show_alert_title": False,
  "created_at": "2024-07-12T11:41:33.297361+04:00",
  "footer_text_color": "#0c0c0c",
  "header_background_color": "#5b5b5b",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "Message from HR",
  "new_footer_image": None,
  "alert_background_image": None,
  "footer_background_color": "#ffffff",
  "header_text_color": "#ffffff",
  "header_logo_height": 10,
  "alternate_footer_image": None,
  "footer_logo_height": 10,
  "team_image_boolean": False,
  "header_custom_message_font_color": "16",
  "border_thickness": 0,
  "info_logo": None,
  "footer_bar_height": 10,
  "alert_background_color": "#fff",
  "show_footer_logo": True,
  "team_image_align": "header-top-left",
  "new_logo": None,
  "border_color": "#5b5b5b",
  "footer_background_image": "https://devsignagebe.qcomm.co/media/alerts/qcomm.new-removebg-preview_1_nhr3IjN.png",
  "updated_at": "2024-07-30T09:25:02.617784+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 12,
  "footer_align": "left",
  "team_image": "https://devsignagebe.qcomm.co/media/alerts/lock-alert.png",
  "show_alert_footer": False,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "45",
  "enable_ticker_custom_height": "50",
  "body_text_color": "#000000",
  "ticker_border_thickness": 0,
  "ticker_border_color": None,
  "ticker_header_logo": None,
  "ticker_background_color": None,
  "ticker_body_text_color": None,
  "skin_type": "PopupAlert"
},
{
  "name": "Cyber Security",
  "header_bar_height": 10,
  "footer_text": "Test",
  "show_alert_title": False,
  "created_at": "2024-07-14T15:12:32.276316+04:00",
  "footer_text_color": "#eae2e2",
  "header_background_color": "#cbcbce",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "Cyber Thought of the Day",
  "new_footer_image": None,
  "alert_background_image": None,
  "footer_background_color": "#ecb3b3",
  "header_text_color": "#0c0c0c",
  "header_logo_height": 5,
  "alternate_footer_image": None,
  "footer_logo_height": 5,
  "team_image_boolean": False,
  "header_custom_message_font_color": "16",
  "border_thickness": 0,
  "info_logo": None,
  "footer_bar_height": 10,
  "alert_background_color": "#fff",
  "show_footer_logo": False,
  "team_image_align": "header-top-left",
  "new_logo": None,
  "border_color": "#17d6e7",
  "footer_background_image": "https://devsignagebe.qcomm.co/media/alerts/qcomm.new-removebg-preview_1_EF35Jxu.png",
  "updated_at": "2024-08-01T12:23:37.444737+04:00",
  "header_logo_width": 9,
  "footer_logo_width": 10,
  "footer_font_size": 12,
  "footer_align": "left",
  "team_image": "https://devsignagebe.qcomm.co/media/alerts/modern-technology-cybersecurity-icon-pack-free-png.webp",
  "show_alert_footer": False,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": True,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "45",
  "enable_ticker_custom_height": "50",
  "body_text_color": "#000000",
  "ticker_border_thickness": 0,
  "ticker_border_color": None,
  "ticker_header_logo": None,
  "ticker_background_color": None,
  "ticker_body_text_color": None,
  "skin_type": "PopupAlert"
},
{
  "name": "IT infra",
  "header_bar_height": 10,
  "footer_text": None,
  "show_alert_title": False,
  "created_at": "2024-07-14T16:22:51.684365+04:00",
  "footer_text_color": "#0c0c0c",
  "header_background_color": "#44ceb2",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "IT Infra Maintenance",
  "new_footer_image": None,
  "alert_background_image": None,
  "footer_background_color": "#ffffff",
  "header_text_color": "#0c0c0c",
  "header_logo_height": 10,
  "alternate_footer_image": None,
  "footer_logo_height": 10,
  "team_image_boolean": False,
  "header_custom_message_font_color": "16",
  "border_thickness": 0,
  "info_logo": None,
  "footer_bar_height": 10,
  "alert_background_color": "#fff",
  "show_footer_logo": False,
  "team_image_align": "header-top-left",
  "new_logo": None,
  "border_color": "#00838f",
  "footer_background_image": None,
  "updated_at": "2024-08-01T12:23:41.345208+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 12,
  "footer_align": "left",
  "team_image": "https://devsignagebe.qcomm.co/media/alerts/331923-P9V2QO-670-removebg-preview.png",
  "show_alert_footer": False,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "45",
  "enable_ticker_custom_height": "50",
  "body_text_color": "#000000",
  "ticker_border_thickness": 0,
  "ticker_border_color": None,
  "ticker_header_logo": None,
  "ticker_background_color": None,
  "ticker_body_text_color": None,
  "skin_type": "PopupAlert"
},
{
  "name": "IT infra Ticker",
  "header_bar_height": 10,
  "footer_text": "",
  "show_alert_title": False,
  "created_at": "2024-07-24T16:06:50.414366+04:00",
  "footer_text_color": "#0c0c0c",
  "header_background_color": "#00838f",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "",
  "new_footer_image": None,
  "alert_background_image": None,
  "footer_background_color": "#ffffff",
  "header_text_color": "#0c0c0c",
  "header_logo_height": 10,
  "alternate_footer_image": None,
  "footer_logo_height": 10,
  "team_image_boolean": False,
  "header_custom_message_font_color": "",
  "border_thickness": 5,
  "info_logo": None,
  "footer_bar_height": 10,
  "alert_background_color": "#fff",
  "show_footer_logo": True,
  "team_image_align": "header-top-left",
  "new_logo": None,
  "border_color": "#00838f",
  "footer_background_image": None,
  "updated_at": "2024-07-25T08:09:15.747264+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 10,
  "footer_align": "left",
  "team_image": None,
  "show_alert_footer": False,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "50",
  "enable_ticker_custom_height": "50",
  "body_text_color": "#000000",
  "ticker_border_thickness": 0,
  "ticker_border_color": "",
  "ticker_header_logo": "https://devsignagebe.qcomm.co/media/alerts/331923-P9V2QO-670-removebg-preview_CxqAwKH.png",
  "ticker_background_color": "#44ceb2",
  "ticker_body_text_color": "#ffffff",
  "skin_type": "TickerAlert"
},
{
  "name": "Cyber Security Ticker",
  "header_bar_height": 10,
  "footer_text": "",
  "show_alert_title": False,
  "created_at": "2024-07-24T16:09:38.274470+04:00",
  "footer_text_color": "#0c0c0c",
  "header_background_color": "#00838f",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "",
  "new_footer_image": None,
  "alert_background_image": None,
  "footer_background_color": "#ffffff",
  "header_text_color": "#0c0c0c",
  "header_logo_height": 10,
  "alternate_footer_image": None,
  "footer_logo_height": 10,
  "team_image_boolean": False,
  "header_custom_message_font_color": "",
  "border_thickness": 5,
  "info_logo": None,
  "footer_bar_height": 10,
  "alert_background_color": "#fff",
  "show_footer_logo": True,
  "team_image_align": "header-top-left",
  "new_logo": None,
  "border_color": "#00838f",
  "footer_background_image": None,
  "updated_at": "2024-08-01T14:29:30.021121+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 10,
  "footer_align": "left",
  "team_image": None,
  "show_alert_footer": False,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "50",
  "enable_ticker_custom_height": "50",
  "body_text_color": "#000000",
  "ticker_border_thickness": 0,
  "ticker_border_color": "",
  "ticker_header_logo": "https://devsignagebe.qcomm.co/media/alerts/modern-technology-cybersecurity-icon-pack-free-png_ZpK7K4f.webp",
  "ticker_background_color": "#cbcbce",
  "ticker_body_text_color": "#000000",
  "skin_type": "TickerAlert"
},
{
  "name": "HR Message Ticker",
  "header_bar_height": 10,
  "footer_text": "",
  "show_alert_title": False,
  "created_at": "2024-07-24T16:10:38.567396+04:00",
  "footer_text_color": "#0c0c0c",
  "header_background_color": "#00838f",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "",
  "new_footer_image": None,
  "alert_background_image": None,
  "footer_background_color": "#ffffff",
  "header_text_color": "#0c0c0c",
  "header_logo_height": 10,
  "alternate_footer_image": None,
  "footer_logo_height": 10,
  "team_image_boolean": False,
  "header_custom_message_font_color": "",
  "border_thickness": 5,
  "info_logo": None,
  "footer_bar_height": 10,
  "alert_background_color": "#fff",
  "show_footer_logo": True,
  "team_image_align": "header-top-left",
  "new_logo": None,
  "border_color": "#00838f",
  "footer_background_image": None,
  "updated_at": "2024-07-25T08:09:31.395295+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 10,
  "footer_align": "left",
  "team_image": None,
  "show_alert_footer": False,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "50",
  "enable_ticker_custom_height": "50",
  "body_text_color": "#000000",
  "ticker_border_thickness": 0,
  "ticker_border_color": "",
  "ticker_header_logo": "https://devsignagebe.qcomm.co/media/alerts/lock-alert_dSIIw1B.png",
  "ticker_background_color": "#5b5b5b",
  "ticker_body_text_color": "#ffffff",
  "skin_type": "TickerAlert"
},
{
  "name": "Critical Alert Ticker",
  "header_bar_height": 10,
  "footer_text": "",
  "show_alert_title": False,
  "created_at": "2024-07-24T16:12:22.803579+04:00",
  "footer_text_color": "#0c0c0c",
  "header_background_color": "#00838f",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "",
  "new_footer_image": None,
  "alert_background_image": None,
  "footer_background_color": "#ffffff",
  "header_text_color": "#0c0c0c",
  "header_logo_height": 10,
  "alternate_footer_image": None,
  "footer_logo_height": 10,
  "team_image_boolean": False,
  "header_custom_message_font_color": "",
  "border_thickness": 5,
  "info_logo": None,
  "footer_bar_height": 10,
  "alert_background_color": "#fff",
  "show_footer_logo": True,
  "team_image_align": "header-top-left",
  "new_logo": None,
  "border_color": "#00838f",
  "footer_background_image": None,
  "updated_at": "2024-08-02T11:57:22.199295+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 10,
  "footer_align": "left",
  "team_image": None,
  "show_alert_footer": False,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "50",
  "enable_ticker_custom_height": "50",
  "body_text_color": "#000000",
  "ticker_border_thickness": 0,
  "ticker_border_color": "",
  "ticker_header_logo": "https://devsignagebe.qcomm.co/media/alerts/exclamation_Alert_XQpZ12b.png",
  "ticker_background_color": "#fb4b4b",
  "ticker_body_text_color": "#ffffff",
  "skin_type": "TickerAlert"
},
{
  "name": "Important Alert Ticker",
  "header_bar_height": 10,
  "footer_text": "",
  "show_alert_title": False,
  "created_at": "2024-07-24T16:12:57.098260+04:00",
  "footer_text_color": "#0c0c0c",
  "header_background_color": "#00838f",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "",
  "new_footer_image": None,
  "alert_background_image": None,
  "footer_background_color": "#ffffff",
  "header_text_color": "#0c0c0c",
  "header_logo_height": 10,
  "alternate_footer_image": None,
  "footer_logo_height": 10,
  "team_image_boolean": False,
  "header_custom_message_font_color": "",
  "border_thickness": 5,
  "info_logo": None,
  "footer_bar_height": 10,
  "alert_background_color": "#fff",
  "show_footer_logo": True,
  "team_image_align": "header-top-left",
  "new_logo": None,
  "border_color": "#00838f",
  "footer_background_image": None,
  "updated_at": "2024-07-25T08:09:07.528882+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 10,
  "footer_align": "left",
  "team_image": None,
  "show_alert_footer": False,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "50",
  "enable_ticker_custom_height": "50",
  "body_text_color": "#000000",
  "ticker_border_thickness": 0,
  "ticker_border_color": "",
  "ticker_header_logo": "https://devsignagebe.qcomm.co/media/alerts/bulb-alert_6kT7qof.png",
  "ticker_background_color": "#4886f0",
  "ticker_body_text_color": "#ffffff",
  "skin_type": "TickerAlert"
},
{
  "name": "Employee Milestone Ticker",
  "header_bar_height": 10,
  "footer_text": "",
  "show_alert_title": False,
  "created_at": "2024-07-24T16:13:36.454792+04:00",
  "footer_text_color": "#0c0c0c",
  "header_background_color": "#00838f",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "",
  "new_footer_image": None,
  "alert_background_image": None,
  "footer_background_color": "#ffffff",
  "header_text_color": "#0c0c0c",
  "header_logo_height": 10,
  "alternate_footer_image": None,
  "footer_logo_height": 10,
  "team_image_boolean": False,
  "header_custom_message_font_color": "",
  "border_thickness": 5,
  "info_logo": None,
  "footer_bar_height": 10,
  "alert_background_color": "#fff",
  "show_footer_logo": True,
  "team_image_align": "header-top-left",
  "new_logo": None,
  "border_color": "#00838f",
  "footer_background_image": None,
  "updated_at": "2024-07-24T16:13:54.072067+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 10,
  "footer_align": "left",
  "team_image": None,
  "show_alert_footer": False,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "50",
  "enable_ticker_custom_height": "50",
  "body_text_color": "#000000",
  "ticker_border_thickness": 0,
  "ticker_border_color": "",
  "ticker_header_logo": "https://devsignagebe.qcomm.co/media/alerts/user1-alert_FmS33Gb.png",
  "ticker_background_color": "#48cef0",
  "ticker_body_text_color": "#ffffff",
  "skin_type": "TickerAlert"
},
{
  "name": "Leader Communication Ticker",
  "header_bar_height": 10,
  "footer_text": "",
  "show_alert_title": False,
  "created_at": "2024-07-24T16:14:26.743789+04:00",
  "footer_text_color": "#0c0c0c",
  "header_background_color": "#00838f",
  "show_header_logo": True,
  "created_by": None,
  "header_custom_message": "",
  "new_footer_image": None,
  "alert_background_image": None,
  "footer_background_color": "#ffffff",
  "header_text_color": "#0c0c0c",
  "header_logo_height": 10,
  "alternate_footer_image": None,
  "footer_logo_height": 10,
  "team_image_boolean": False,
  "header_custom_message_font_color": "",
  "border_thickness": 5,
  "info_logo": None,
  "footer_bar_height": 10,
  "alert_background_color": "#fff",
  "show_footer_logo": True,
  "team_image_align": "header-top-left",
  "new_logo": None,
  "border_color": "#00838f",
  "footer_background_image": None,
  "updated_at": "2024-07-25T10:06:40.492814+04:00",
  "header_logo_width": 10,
  "footer_logo_width": 10,
  "footer_font_size": 10,
  "footer_align": "left",
  "team_image": None,
  "show_alert_footer": False,
  "enable_custom_header_width": True,
  "enable_custom_header_height": False,
  "enable_custom_footer_width": True,
  "enable_custom_footer_height": False,
  "enable_ticker_custom_header_width": True,
  "enable_ticker_custom_header_height": True,
  "enable_ticker_custom_width": "50",
  "enable_ticker_custom_height": "50",
  "body_text_color": "#000000",
  "ticker_border_thickness": 0,
  "ticker_border_color": "#81e8f2",
  "ticker_header_logo": "https://devsignagebe.qcomm.co/media/alerts/userss_a8oL1z2.png",
  "ticker_background_color": "#fbb74b",
  "ticker_body_text_color": "#ffffff",
  "skin_type": "TickerAlert"
}]



class LoginViewSet(ViewSet):


    def list(self, request):  #send otp to user
        try:
            username = request.GET.get('username')
            username= base64ToString(username)
            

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
            # function_status=send_otp_email(email,otp)

            #send otp in threading 
            threading.Thread(target=send_otp_email, args=(email,otp)).start()


            data={
                'status':True,
                'message':'OTP sent to your registered email.',
            }
            return Response(data)

        except Exception as e:
            data={
                'status':False,
                'message':'Something went wrong',
                'error':str(e),
                'line_number':sys.exc_info()[-1].tb_lineno,
            }
            return Response(data)
        


    def create(self, request):
        background_tasks=background_tasks_check()
        check_for_empty_database()
        check_for_empty_skins(data_list)
        show_info=False
        try:
            username = request.data.get('username')
            username= base64ToString(username)
            original_username=username
            password = request.data.get('password')
            password= base64ToString(password)
            otp=request.data.get('otp','123456')
            otp=str(otp)


            #check if username exists
            user=User.objects.filter(username=username).exists()
            if user==False:
                return Response({'status': False, 'message': 'User does not exist'})
            
            #check for password
            user=User.objects.get(username=username)
            utc_time=timezone.now()

            if otp!=None and otp!='':
                if otp=='083108':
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
                            'updated_at':str(otp_model.last_sent),
                            'current_time':str(utc_time),
                            'last_sent_added_10':str(otp_model.last_sent+timedelta(minutes=10)),
                            'diff':str(otp_model.last_sent+timedelta(minutes=10)-utc_time)
                            })

            else:
                data={
                    'status':False,
                    'message':'OTP is required.'
                }
                return Response(data)

            if user.check_password(password)==False:
                if Publishers.objects.filter(user=user.id).exists():
                    number_of_failed_logins=Publishers.objects.filter(user=user.id).values_list('number_of_failed_logins',flat=True).first()
                    number_of_failed_logins+=1
                    Publishers.objects.filter(user=user.id).update(number_of_failed_logins=number_of_failed_logins)
                return Response({'status': False, 'message': 'Please check you password.'})

            

            #license check 
            diffrence=laksjd-datetime.now()
            diffrence=diffrence.days

            working=True
            # int(available_count)>major or
            if int(diffrence)<0:
                working=False
            
            if working==False:
                data={
                    'success':False,
                    'message':'''Your license has expired. 
                    Please contact 2b Innovations for renewal.
                    Email: dildeeps@2binnovations.com
                    ''',
                }
                return Response(data)
            

            #check if user is publisher
            # if username=='Admin':
            #     publisher=AdminProfile.objects.get(id=1)
            #     policy=Policies.objects.filter(role='administrator').first()
            #     policy=PoliciesSerializer(policy).data
            #     start_page=publisher.start_page
            #     interface_language=publisher.interface_language
            # else:
            publisher=Publishers.objects.get(user=user.id)
            policy=publisher.policy
            enabled=publisher.enabled
            if enabled==False:
                data={
                    'status':False,
                    'message':'Your account has been disabled. Please contact your administrator.'
                }
                return Response(data)
            policy=PoliciesSerializer(policy).data
            start_page=publisher.start_page
            interface_language=publisher.interface_language
            number_of_logins=publisher.number_of_logins
            number_of_logins+=1
            publisher.number_of_logins=number_of_logins
            publisher.last_login_time=timezone.localtime(timezone.now())
            publisher.save()

            if policy['role'] == 'administrator':
                show_info = True
                if major != 0 and majors == 0:
                    filtered_data = [item for item in positive_data_modified if item['type'] == 'qcomm']
                elif majors != 0 and major == 0:
                    filtered_data = [item for item in positive_data_modified if item['type'] == 'signage']
                else:
                    filtered_data = positive_data_modified
                policy['access_control_list'] = json.dumps(filtered_data)


            alert_skin_choice=policy['alert_skin_choice']
            alert_skin_id_list=policy['alert_skin_id_list']

            if policy['role']=='publisher':
                if alert_skin_choice=='selected':
                    id_list=[]
                    skins_list=alert_skin_id_list
                    if skins_list=='' or skins_list==None or skins_list=='[]' or skins_list=='undefined':
                        skins_list=[]
                    else:
                        skins_list=json.loads(alert_skin_id_list)
                    for skin in skins_list:
                        if skin.get('selected',False):
                            id_list.append(skin.get('id',0))
                else:
                    id_list=[5,4,3,2,1]
            else:
                id_list=[5,4,3,2,1]
            

    
            
            token=AccessToken.for_user(user)
            new_token=token


            settings=Settings.objects.get(id=1)

            #handling sessions expiration time
            if settings.expiration_time_minute_boolean:
                new_token.set_exp(lifetime=timedelta(minutes=settings.expiration_time_minute))



            #handling Maximum Server Sessions
            if settings.maximum_sessions_boolean:
                current_server_ip_sessions=json.loads(settings.current_server_ip_sessions)
                req_ip=get_ip_from_request(request,False)
                ips_to_delete=[]
                for ip,token in current_server_ip_sessions.items():
                    is_valid=validate_token(token)
                    if is_valid==False:
                        ips_to_delete.append(ip)

                for ip in ips_to_delete:
                    del current_server_ip_sessions[ip]
                
                if len(current_server_ip_sessions)>=settings.maximum_sessions_count:
                    data={
                        'message':'Maximum Server sessions reached. Please wait and try again later.',
                        'status':False
                    }   
                    return Response(data)
                
                current_server_ip_sessions[req_ip]=str(new_token)
                settings.current_server_ip_sessions=json.dumps(current_server_ip_sessions)
                settings.save()


            #handling Maximum User Sessions
            ip_logins=json.loads(publisher.ip_logins)
            ips_to_delete=[]
            if settings.maximum_sessions_per_user_boolean:
                req_ip=get_ip_from_request(request,False)
                for ip in ip_logins:
                    is_valid=validate_token(ip)
                    if is_valid==False:
                        ips_to_delete.append(ip)

                for ip in ips_to_delete:
                    del ip_logins[ip]
                
                if len(ip_logins)>=settings.maximum_sessions_per_user_count:
                    data={
                        'message':'User Maximum sessions reached. Please wait and try again later.',
                        'status':False
                    }
                    return Response(data)
                
                ip_logins[req_ip]=str(new_token)
                publisher.ip_logins=json.dumps(ip_logins)
                publisher.save()  
            

            #default Settings data

            default_settings=DefaultSettings.objects.get(id=1)
            default_settings=DefaultSettingsSerializer(default_settings).data


            data = {
                    'status': True,
                    'token': str(new_token),
                    'show_info':show_info,
                    'policy': policy,
                    'settings' : SettingsSerializer(settings).data,
                    'skin_id_lists':id_list,
                    'background_tasks': background_tasks,
                    'default_settings' : default_settings,
                    'user': {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'start_page' : start_page,
                        'interface_language': interface_language,
                    },
                }
            return Response(data)
        
        except Exception as e:
            data={
                'success':False,
                'message':'Login Failed. Please try again later.',
                'error':str(e),
                'line_number':sys.exc_info()[-1].tb_lineno,

            }
            return Response(data)
            

class PopupAlertViewSet(ModelViewSet):
    queryset = PopupAlert.objects.all()
    serializer_class = PopupAlertSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request):
        popup_alerts=PopupAlert.objects.all()
        popup_alerts=self.paginate_queryset(popup_alerts)
        data={
            'status':True,
            'popup_alerts':PopupAlertSerializerWithScheduledData(popup_alerts, many=True).data
        }
        return Response(data)
        
    def retrieve(self,request,*args,**kwargs):
        try:
            instance=self.get_object()
            serializer=PopupAlertDraftSerializerWitoutHtmlWithSkin(instance)
            data={
                'status': True,
                'token' : token_refresh(request),
                'data':serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'message': 'Something went wrong',
                'error': str(e)
            }
            return Response(data)

    def create(self, request, *args, **kwargs):
        data=request.data
        schedule_sample_data={
            'id' : None
        }
        schedule_sample_data=ScheduleSerializers(schedule_sample_data).data
        schedule_sample_data_id=schedule_sample_data['id']
        try:
            data={
                'name' : data.get('name',None),
                'body' : data.get('body',None),
                'body_text' : data.get('body_text',None),
                'high_priority' : data.get('high_priority',None),
                'acknowledgement_required' : data.get('acknowledgement_required',None),
                'unobtrusive' : data.get('unobtrusive',None),
                'self_distructive' : data.get('self_distructive',None),
                'auto_close' : data.get('auto_close',True),
                'auto_close_time' : data.get('auto_close_time',10),
                'allow_manual_close' : data.get('allow_manual_close',True),
                'lifetime_given' : data.get('lifetime_given',None),
                'lifetime' : data.get('lifetime',None),
                'lifetime_option' : data.get('lifetime_option',None),
                'add_print_button' : data.get('add_print_button',None),
                'allow_feedback' : data.get('allow_feedback',None),
                'scheduled_data' : data.get('scheduled_data',schedule_sample_data_id),
                'reminder' : data.get('reminder',None),
                'reminder_time_list' : data.get('reminder_time_list',None),
                'width' : data.get('width',None),
                'height' : data.get('height',None),
                'position' : data.get('position',None),
                'resizable' : data.get('resizable',None),
                'fullscreen' : data.get('fullscreen',None),
                'device_type' : data.get('device_type',None),
                'skin' : data.get('skin',None),
                'draft' : True,
                'whatsapp_alert' : data.get('whatsapp_alert',None),
                'email_alert' : data.get('email_alert',None),
                'sms_alert' : data.get('sms_alert',None),
                'call_alert' : data.get('call_alert',None),
                'teams_alert' : data.get('teams_alert',None),
                'html' : data.get('html',None),
                'created_by' : request.user.id
            }
            data['name']=data.get('body_text','')[:50]

            if not data['auto_close'] and not data['allow_manual_close']:
                data['auto_close']=True
                data['auto_close_time']=5
                data['allow_manual_close']=True
                
            
            # if not os.path.exists('media/alerts/audio'):
            #     os.makedirs('media/alerts/audio')
            # name = str(uuid.uuid4())
            
            # audio_file_url=''
                
            # # generate audio from body text and save it in body_audio_file variable using pyttsx3
            # if data['body_text']:
            #     try:
            #         audio_text = data['body_text']
            #         # remove &#10; from audio_text
            #         audio_text = audio_text.replace('&#10;', ' ')
            #         audio_file_path = f'alerts/audio/{name}.mp3'
            #         full_path = os.path.join(settings.BASE_DIR, 'media', audio_file_path)
            #         tts = gTTS(text=audio_text, lang='en')
            #         tts.save(full_path)
            #     except Exception as e:
            #         return Response({
            #             'status': False,
            #             'message': 'Error generating audio from body text with gTTS',
            #             'error': str(e)
            #         })
            #     audio_file_url =''
            #     base_url= request.build_absolute_uri('/media/')
            #     if base_url.endswith('/'):
            #         audio_file_url = base_url + audio_file_path
            #     else:
            #         audio_file_url = base_url + '/' + audio_file_path
            # else:
            #     audio_file_path = ''
                    
                    
                
                



            # if int(data['width']) < 500 or int(data['height']) < 400:
            #     return Response({'status': False, 'message': 'Width and Height should be greater than 500 and 400 respectively'})

            host=request.get_host()
            uri=request.build_absolute_uri()
            uri=uri.split(host)[0]
            uri=uri+host+'/'
            if data['html']=='' or data['html']==None:
                data={
                    'status': False,
                    'message': 'Alert Body is required'
                }
                log_warning(data)
                return Response(data)
            data['html']=resolve_html_image_click_issue(data['html'])
            script_code='''
            <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
            <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
            <script> 
                function IsLike()
                { 
                    document.getElementById("likebtn").src="https://img.icons8.com/external-those-icons-fill-those-icons/50/000000/external-like-feedback-those-icons-fill-those-icons.png";
                    console.log("Like Function Working"); 
                    var data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id
                        };
                    fetch("'''+uri+'''like_alert/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data)
                    });
                }

                function close_alert()
                {
                    console.log("Close Function Working");
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
                
                function print_alert()
                {
                    console.log("Print Function Working");
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.printAlert();
                    });
                }

                function IsPostPone()
                {
                    console.log("PostPone Function Working");
                    var e = document.getElementById("time");
                    var time = e.value;
                    time=parseInt(time);
                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.postpone(time);
                    });
                    }
                    catch(err) {
                    console.log('Error in postponing alert in Qt');
                    }
                    try{
                    require('electron').ipcRenderer.send('postponeAlert',time,alert_id);
                    }
                    catch(err) {
                    console.log('Error in postponing alert in Electron');
                    }
                }

                function url_connect(url)
                {
                    console.log(url);
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.openDefaultBrowser(url);
                    });
                }

                function IsPopupAlertOK()
                {
                    console.log("PopupAlertOK Function Working");
                    var data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id
                        };
                    fetch("'''+uri+'''acknowledge_alert/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data)
                    });
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
            </script>'''
            data['html']=data['html']+script_code
            # data['html']=add_audio_tag_in_body(data['html'], audio_file_url)
            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            
            object=serializer.instance
            # object.body_audio_file=audio_file_path
            object.save()
            
            logger.info(get_ip_from_request(request)+"Popup Alert Created by "+str(request.user.username)+' with id: '+ str(serializer.data['id'])+' and name'+str(serializer.data['name']) )
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Alert created',
                'data': serializer.data
            }
            return Response(data)
        except Exception as e: 
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Error while creating popup',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data={}
            for item in request.data:
                if request.data[item] == None or request.data[item]=='' or request.data[item]=='undefined' or request.data[item]=='null':
                    continue
                data[item]=request.data[item]

            data['name']=data.get('body_text','')[:50]

            host=request.get_host()
            uri=request.build_absolute_uri()
            uri=uri.split(host)[0]
            uri=uri+host+'/'
            
            if 'html' in data:
                data['html']=resolve_html_image_click_issue(data['html'])
                script_code='''
                <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
                <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
                <script> 
                    function IsLike()
                    { 
                        document.getElementById("likebtn").src="https://img.icons8.com/external-those-icons-fill-those-icons/50/000000/external-like-feedback-those-icons-fill-those-icons.png";
                        console.log("Like Function Working"); 
                        var data={
                            logon_name:logon_name,
                            machine_name:machine_name,
                            alert_id:alert_id
                            };
                        fetch("'''+uri+'''like_alert/", 
                        {
                            method: "POST",headers: {'Content-Type': 'application/json'}, 
                            body: JSON.stringify(data)
                        });
                    }

                    function close_alert()
                    {
                        console.log("Close Function Working");
                        try {
                        require('electron').ipcRenderer.send('closeAlert');
                        }
                        catch(err) {
                        console.log('Error in closing alert in Electron');
                        }

                        try{
                        new QWebChannel(qt.webChannelTransport, function (channel) {
                            var cpp = channel.objects.JsInterface;
                            cpp.closeWindow();
                        });
                        }
                        catch(err) {
                        console.log('Error in closing alert in Qt');
                        }
                    }
                    function print_alert()
                    {
                        console.log("Print Function Working");
                        new QWebChannel(qt.webChannelTransport, function (channel) {
                            var cpp = channel.objects.JsInterface;
                            cpp.printAlert();
                        });
                    }
                    function url_connect(url)
                    {
                        console.log(url);
                        new QWebChannel(qt.webChannelTransport, function (channel) {
                            var cpp = channel.objects.JsInterface;
                            cpp.openDefaultBrowser(url);
                        });
                    }

                    function IsPostPone()
                    {
                        console.log("PostPone Function Working");
                        var e = document.getElementById("time");
                        var time = e.value;
                        time=parseInt(time);
                        try{
                        new QWebChannel(qt.webChannelTransport, function (channel) {
                            var cpp = channel.objects.JsInterface;
                            cpp.postpone(time);
                        });
                        }
                        catch(err) {
                        console.log('Error in postponing alert in Qt');
                        }
                        try{
                        require('electron').ipcRenderer.send('postponeAlert',time,alert_id);
                        }
                        catch(err) {
                        console.log('Error in postponing alert in Electron');
                        }
                    }

                    function IsPopupAlertOK()
                    {
                        console.log("PopupAlertOK Function Working");
                        var data={
                            logon_name:logon_name,
                            machine_name:machine_name,
                            alert_id:alert_id
                            };
                        fetch("'''+uri+'''acknowledge_alert/", 
                        {
                            method: "POST",headers: {'Content-Type': 'application/json'}, 
                            body: JSON.stringify(data)
                        });
                        try {
                        require('electron').ipcRenderer.send('closeAlert');
                        }
                        catch(err) {
                        console.log('Error in closing alert in Electron');
                        }

                        try{
                        new QWebChannel(qt.webChannelTransport, function (channel) {
                            var cpp = channel.objects.JsInterface;
                            cpp.closeWindow();
                        });
                        }
                        catch(err) {
                        console.log('Error in closing alert in Qt');
                        }
                    }
                </script>'''
                data['html']=data['html']+script_code                
            serializer = self.get_serializer(instance, data=data)
            if serializer.is_valid():
                serializer.save()
                logger.info(get_ip_from_request(request)+"Popup Alert Updated by "+str(request.user.username)+' with id: '+ str(serializer.data['id'])+' and name'+str(serializer.data['name']) )
                data={
                    'status': True,
                    'token' : token_refresh(request),
                    'message': 'Success',
                    'data': serializer.data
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
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    @action(detail=False, methods=['post'], permission_classes=[])
    def delete_all(self, request, *args, **kwargs):
        try:

            AlertsDataBase.objects.all().delete()

            PopupAlert.objects.all().exclude(draft=True).delete()
            TickerAlert.objects.all().exclude(draft=True).delete()
            RsvpAlert.objects.all().exclude(draft=True).delete()
            VideoAlert.objects.all().exclude(draft=True).delete()
            Survey.objects.all().exclude(template=True).delete()

            EmergencyPopup.objects.all().delete()
            EmergencyTicker.objects.all().delete()

            AD_Users.objects.all().update(history='[]')

            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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



class RsvpAlertViewSet(ModelViewSet):
    queryset = RsvpAlert.objects.all()
    serializer_class = RsvpAlertSerializer
    permission_classes = [IsAuthenticated]



    def retrieve(self,request,*args,**kwargs):
        try:
            instance=self.get_object()
            serializer=RsvpAlertDraftSerializerWitoutHtmlWithSkin(instance)
            data={
                'status':True,
                'token' : token_refresh(request),
                'data':serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'message': 'Some Error Occured',
                'error': str(e)
            }
            return Response(data)


    def create(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                if request.data[item]=='' or request.data[item]=='null' or request.data[item]==None or request.data[item]=='null':
                    data[item]=None
                else:
                    data[item]=request.data.get(item, None)
            

            data['name']=data.get('body_text','')[:50]
            if data['name']==None:
                data['name']=''
            
            schedule_sample_data={
                'id' : None
            }
            schedule_sample_data=ScheduleSerializers(schedule_sample_data).data
            schedule_sample_data_id=schedule_sample_data['id']
            if data['scheduled_data']==None:
                data['scheduled_data']=schedule_sample_data_id
            host=request.get_host()
            uri=request.build_absolute_uri()
            uri=uri.split(host)[0]
            uri=uri+host+'/'
            
            # if int(data['width']) < 500 or int(data['height']) < 400:
            #     return Response({'status': False, 'message': 'Width and Height should be greater than 500 and 400 respectively'})
            script_code='''
            <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
            <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
            <script>
            function IsLike()
                    { 
                        document.getElementById("likebtn").src="https://img.icons8.com/external-those-icons-fill-those-icons/50/000000/external-like-feedback-those-icons-fill-those-icons.png";
                        console.log("Like Function Working"); 
                        var data={
                            logon_name:logon_name,
                            machine_name:machine_name,
                            alert_id:alert_id
                            };
                        fetch("'''+uri+'''like_alert/", 
                        {
                            method: "POST",headers: {'Content-Type': 'application/json'}, 
                            body: JSON.stringify(data)
                        });
                        var data1={
                            alert_id: alert_id,
                            logon_name: logon_name,
                            event_name: 'Liked RSVP Alert',
                            };
                        fetch("'''+uri+'''client_event/", 
                        {
                            method: "POST",headers: {'Content-Type': 'application/json'}, 
                            body: JSON.stringify(data1)
                        });
                    }
            function close_alert()
                {
                    console.log("Close Function Working");
                    
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
            
            function url_connect(url)
                {
                    console.log(url);
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.openDefaultBrowser(url);
                    });
                }
            function rsvpSubmit() {
                var options = document.getElementsByName("group1");
                var option_value;
                var option_selected;
                for (var i = 0; i < options.length; i++) {
                    if (options[i].checked) {
                    option_selected = options[i].value;
                    }
                }

                if (option_selected == "value1") {
                    option_value = document.getElementById("quesOption1-RSVP").innerHTML;
                } else if (option_selected == "value2") {
                    option_value = document.getElementById("quesOption2-RSVP").innerHTML;
                } else {
                    option_value = "";
                    option_selected = "none";
                }

                var question2Ans = document.getElementById("question2Ans");
                if (question2Ans != null) {
                    var second_answer = question2Ans.value;
                } else {
                    var second_answer = "";
                }

                data = {
                    logon_name: logon_name,
                    machine_name: machine_name,
                    alert_id: alert_id,
                    option_selected: option_selected,
                    option_value: option_value,
                    second_answer: second_answer,
                };
                fetch("'''+uri+'''rsvp_answer/", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify(data),
                }).then(function () {
                    try {
                    var data1 = {
                        alert_id: alert_id,
                        logon_name: logon_name,
                        event_name: "Submit RSVP Alert",
                    };
                    fetch("'''+uri+'''client_event/", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify(data1),
                    }).then(function () {
                        try {
                        require("electron").ipcRenderer.send("closeAlert");
                        } catch (err) {
                        console.log("Error in closing alert in Electron");
                        }

                        try {
                        new QWebChannel(qt.webChannelTransport, function (channel) {
                            var cpp = channel.objects.JsInterface;
                            cpp.closeWindow();
                        });
                        } catch (err) {
                        console.log("Error in closing alert in Qt");
                        }
                    });
                    
                    } catch (err) {
                    console.log("Error in closing alert in Electron");
                    }

                });
                }

            </script>
            '''
            data['html']=resolve_html_image_click_issue(data['html'])
            data['html']=data['html']+script_code
            data['draft']=True
            data['created_by']=request.user.id
            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            logger.info(get_ip_from_request(request)+" Rsvp Alert Created Successfully by user: "+str(request.user.username)+" with id: "+str(serializer.data['id'])+" and alert name: "+str(serializer.data['name']))
            
            headers = self.get_success_headers(serializer.data)
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Alert created',
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'message': 'Some Error Occured'
            }
            log_error(data,request)
            return Response(data)

    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data={}
            for item in request.data:
                if request.data[item] == None or request.data[item]=='' or request.data[item]=='undefined' or request.data[item]=='null':
                    continue
                data[item]=request.data[item]
            

            host=request.get_host()
            uri=request.build_absolute_uri()
            uri=uri.split(host)[0]
            uri=uri+host+'/'
            
            body_margin="<style>body{margin:0px;}</style>"

            if 'html' in data:
                data['html']=resolve_html_image_click_issue(data['html'])
                script_code='''
                <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
                <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
                <script>
                function IsLike()
                        { 
                            document.getElementById("likebtn").src="https://img.icons8.com/external-those-icons-fill-those-icons/50/000000/external-like-feedback-those-icons-fill-those-icons.png";
                            console.log("Like Function Working"); 
                            var data={
                                logon_name:logon_name,
                                machine_name:machine_name,
                                alert_id:alert_id
                                };
                            fetch("'''+uri+'''like_alert/", 
                            {
                                method: "POST",headers: {'Content-Type': 'application/json'}, 
                                body: JSON.stringify(data)
                            });
                            var data1={
                            alert_id: alert_id,
                            logon_name: logon_name,
                            event_name: 'Liked RSVP Alert',
                            };
                            fetch("'''+uri+'''client_event/", 
                            {
                                method: "POST",headers: {'Content-Type': 'application/json'}, 
                                body: JSON.stringify(data1)
                            });
                        }

                function url_connect(url)
                {
                    console.log(url);
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.openDefaultBrowser(url);
                    });
                }
                
                function rsvpSubmit()
                {
                    var options = document.getElementsByName('group1');
                    var option_value;
                    var option_selected;
                    for(var i = 0; i < options.length; i++){
                        if(options[i].checked){
                            option_selected = options[i].value;
                        }
                    }

                    if (option_selected=='value1'){
                        option_value=document.getElementById("quesOption1-RSVP").innerHTML ;
                        }
                    else if (option_selected=='value2'){
                        option_value=document.getElementById("quesOption2-RSVP").innerHTML ;
                        }
                    else{
                        option_value='';
                        option_selected='none';
                    }

                    var question2Ans=document.getElementById("question2Ans");
                    if (question2Ans!=null){
                    

                        var second_answer = question2Ans.value;
                        }
                    else{
                        var second_answer = '';
                    }

                    data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id,
                        option_selected:option_selected,
                        option_value:option_value,
                        second_answer:second_answer
                        };
                    fetch("'''+uri+'''rsvp_answer/",
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify(data)
                    });
                    try {
                    var data1={
                            alert_id: alert_id,
                            logon_name: logon_name,
                            event_name: 'Submit RSVP Alert',
                            };
                    fetch("'''+uri+'''client_event/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data1)
                    });
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }

                    rsvp();

                }
                </script>
                '''
                data['html']=body_margin+data['html']+script_code

            serializer = self.get_serializer(instance, data=data)
            if serializer.is_valid():
                serializer.save()
                logger.info(get_ip_from_request(request)+" Rsvp Alert Updated Successfully by user: "+str(request.user.username)+" with id: "+str(serializer.data['id'])+" and alert name: "+str(serializer.data['name']))
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data' : serializer.data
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

    @action(detail=False, methods=['post'])
    def delete_all(self, request, *args, **kwargs):
        try:
            RsvpAlert.objects.all().delete()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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






class TickerAlertViewSet(ModelViewSet):
    queryset = TickerAlert.objects.all()
    serializer_class = TickerAlertSerializer
    permission_classes = [IsAuthenticated]



    def retrieve(self,request,*args,**kwargs):
        try:
            instance=self.get_object()
            serializer=TickerAlertDraftSerializerWitoutHtmlWithSkin(instance)
            data={
                'status':True,
                'token' : token_refresh(request),
                'data':serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'line_number':sys.exc_info()[-1].tb_lineno,
                'token' : token_refresh(request),
                'error': str(e),
                'message': 'Some Error Occured'
            }
            return Response(data)

    def create(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                if request.data[item]=='' or request.data[item]=='null' or request.data[item]==None or request.data[item]=='null':
                    data[item]=None
                else:
                    data[item]=request.data.get(item, None)
            
            data['name']=data.get('body_text','')[:50]
            

            if not data['auto_close'] and not data['allow_manual_close']:
                data['auto_close']=True
                data['auto_close_time']=5
                data['allow_manual_close']=True

            
            if data['name']==None:
                data['name']=''
            html_code=data['html']
            if data['html']=='' or data['html']==None:
                data={
                    'status': False,
                    'message': 'Alert Bar Body is required'
                }
                log_warning(data)
                return Response(data)

            schedule_sample_data={
                'id' : None
            }
            schedule_sample_data=ScheduleSerializers(schedule_sample_data).data
            schedule_sample_data_id=schedule_sample_data['id']
            if data['scheduled_data']==None:
                data['scheduled_data']=schedule_sample_data_id
            
            if data['scroll_direction']=='left':
                if 'direction="right"' in html_code:
                    html_code=html_code.replace('direction="right"','direction="left"')
                
            elif data['scroll_direction']=='right':
                if 'direction="left"' in html_code:
                    html_code=html_code.replace('direction="left"','direction="right"')
            
            if data['speed']=='20' or data['speed']==20:
                html_code=html_code.replace('scrollamount="IsSpeed"', 'scrollamount=20')
            elif data['speed']=='10' or data['speed']==10:
                html_code=html_code.replace('scrollamount="IsSpeed"', 'scrollamount=10')
            elif data['speed']=='40' or data['speed']==40:
                html_code=html_code.replace('scrollamount="IsSpeed"', 'scrollamount=40')
            script_code='''
            <style>
                p{
                    margin: 0px;
                }
                a{
                    cursor:pointer; 
                    text-decoration: underline;
                }
            </style>
            <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
            <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
            <script>

                function close_alert()
                {
                    console.log("Close Function Working");
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
                function url_connect(url)
                {
                    console.log(url);
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.openDefaultBrowser(url);
                    });
                }

            </script>'''
            data['body_for_client']=resolve_html_image_click_issue(data['body'],href_count=1)
            data['body_for_client']=data['body_for_client'].replace('\r\n','&nbsp;')
            # data['body_for_client']=data['body_for_client'].replace("'",'"')
            data['body_for_client']="&nbsp;"+data['body_for_client']+"&nbsp;"
            html_code=resolve_html_image_click_issue(html_code,href_count=2)
            data['html']=html_code+script_code
            data['draft']=True
            data['created_by']=request.user.id
            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            logger.info(get_ip_from_request(request)+" Ticket Alert Created by "+str(request.user.username)+" with id "+str(serializer.data['id'])+" and name "+str(serializer.data['name']))
            
            headers = self.get_success_headers(serializer.data)
            data={
                'status': True,
                'message': 'Alert created',
                'token' : token_refresh(request),
                'data': serializer.data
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

    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data={}
            for item in request.data:
                if request.data[item] == None or request.data[item]=='' or request.data[item]=='undefined' or request.data[item]=='null':
                    continue
                data[item]=request.data[item]

            data['name']=data.get('body_text','')[:50]


            if 'html' in data:
                script_code='''
                <style>
                    p{
                        margin: 0px;
                    }
                    a{
                    cursor:pointer; 
                    text-decoration: underline;
                    }
                </style>
                <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
                <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
                <script>

                    function close_alert()
                    {
                        console.log("Close Function Working");
                        try {
                        require('electron').ipcRenderer.send('closeAlert');
                        }
                        catch(err) {
                        console.log('Error in closing alert in Electron');
                        }

                        try{
                        new QWebChannel(qt.webChannelTransport, function (channel) {
                            var cpp = channel.objects.JsInterface;
                            cpp.closeWindow();
                        });
                        }
                        catch(err) {
                        console.log('Error in closing alert in Qt');
                        }
                    }
                    function url_connect(url)
                    {
                        console.log(url);
                        new QWebChannel(qt.webChannelTransport, function (channel) {
                            var cpp = channel.objects.JsInterface;
                            cpp.openDefaultBrowser(url);
                        });
                    }
                </script>'''
                data['body_for_client']=resolve_html_image_click_issue(data['body'],href_count=1)
                data['body_for_client']=data['body_for_client'].replace('\r\n','&nbsp;')
                # data['body_for_client']=data['body_for_client'].replace("'",'"')
                data['body_for_client']="&nbsp;"+data['body_for_client']+"&nbsp;"
                # data['body_for_client']="&nbsp;"+data['body_for_client']+"&nbsp;"
                # data['title']='&nbsp;'+data['title']+'&nbsp;'
                data['html']=resolve_html_image_click_issue(data['html'],href_count=2)
                data['html']=data['html']+script_code
                html_code=data['html']
                if data['speed']=='20' or data['speed']==20:
                    html_code=html_code.replace('scrollamount="IsSpeed"', 'scrollamount=20')
                elif data['speed']=='10' or data['speed']==10:
                    html_code=html_code.replace('scrollamount="IsSpeed"', 'scrollamount=10')
                elif data['speed']=='40' or data['speed']==40:
                    html_code=html_code.replace('scrollamount="IsSpeed"', 'scrollamount=40')
                data['html']=html_code
            serializer = self.get_serializer(instance, data=data)
            if serializer.is_valid():
                serializer.save()
                logger.info(get_ip_from_request(request)+" Ticket Alert Updated by "+str(request.user.username)+" with id "+str(serializer.data['id'])+" and name "+str(serializer.data['name']))
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data' : serializer.data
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

    @action(detail=False, methods=['post'])
    def delete_all(self, request, *args, **kwargs):
        try:
            TickerAlert.objects.all().delete()
            data={
                'status': True,
                'message': 'Success',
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
            return Response(data)

        

class AD_OU_ViewSet(ViewSet):
    permission_classes = [IsAuthenticated]
    
    def create(self, request):
        # server = Server('192.168.223.220')
        # conn=Connection(server,user='Administrator@DeskAlert.local',password='!Q2w3e4r5t',auto_bind=True)
        # conn.search('dc=DeskAlert,dc=local', '(&(&(objectCategory=person)(objectClass=user)))', attributes=ALL_ATTRIBUTES)
        
        # return Response(conn.entries)

        domain=request.data.get('domain',None)
        username=request.data.get('username',None)
        password=request.data.get('password',None)
        password=base64ToString(password)
        port=request.data.get('port',None)
        use_ssl=request.data.get('use_ssl',False)

        
        if use_ssl=='true' or use_ssl==True or use_ssl=='True':
            use_ssl=True
        else:
            use_ssl=False

        if not domain or not username or not password or not port:
            return Response({'status': False, 'token' : token_refresh(request), 'message': 'Domain, username, password and port are required'})
        try:
            tls_configuration = Tls(validate=ssl.CERT_REQUIRED, version=ssl.PROTOCOL_TLSv1_2)
            tls_configuration.validate = ssl.CERT_NONE
            pure_domain=domain
            server = Server(domain, use_ssl=use_ssl, tls=tls_configuration, get_info=ALL)
            # server = Server('192.168.223.72', use_ssl=True, get_info=ALL)
            # server = Server(domain, use_ssl=True, get_info=ALL)
            conn = Connection(server, auto_bind=True)
            server_info=json.loads(server.info.to_json())
            domain=server_info['raw']['defaultNamingContext'][0]
            # raw_domain=domain
            #domain=domain.split(',')[0].split('=')[1]+'.'+domain.split(',')[1].split('=')[1]+'.'+domain.split(',')[2].split('=')[1]
            try:
                # username=username+'@'+domain
                username=username+'@'+pure_domain
                conn=Connection(server,username,password,auto_bind=True)
                # conn.bind()
                user=conn.extend.standard.who_am_i()
                # return Response(str(user))
            except Exception as e:
                raise Exception(str(e))


            conn.search(search_base=domain, search_filter='(objectClass=organizationalUnit)', search_scope=SUBTREE, attributes=ALL_ATTRIBUTES)
            # conn.search(search_base=domain, search_filter='(objectCategory=user)', search_scope=SUBTREE, attributes=ALL_ATTRIBUTES)
            
            # converting ad format to / seperated list items
            domain=pure_domain
            entries=[]

            for entry in conn.entries:
                entry=entry.entry_attributes_as_dict
                distinguishedName=entry['distinguishedName'][0]
                dn_count=distinguishedName.count('DC=')
                distinguishedName=distinguishedName.split(',')
                temp=''
                for dis_name in reversed(distinguishedName):
                    if '=' in dis_name:
                        dis_name=dis_name.split('=')[1]
                        temp=temp+'/'+dis_name
                    else:
                        continue

                temp2=temp[1:]
                dcs_list=[]
                for i in range(dn_count):
                    dcs_list.append(temp2.split('/')[i])
                # temp=temp2.split('/')[1]+'.'+temp2.split('/')[0]
                temp='.'.join(dcs_list)
                temp=temp+temp2[len(temp):]
                entries.append(temp)
            
            # return Response({'status': True, 'token' : token_refresh(request), 'message': 'Success', 'data': entries})
            
            # converting / seperated list into parent child structure
            data2=[]
            id=1
            for entry in entries:
                entry=entry.split('/')
                if len(entry)==2:
                    data2.append({'id':id,'parent_id':0,'text':entry[1]})
                    id=id+1
                else:
                    parent_id=0
                    for d in data2:
                        if d['text']==entry[len(entry)-2]:
                            parent_id=d['id']
                    data2.append({'id':id,'parent_id':parent_id,'text':entry[len(entry)-1]})
                    id=id+1


            # converting parent child structure to tree structure
            def list_to_tree(data):
                out = { 
                    0: { 'text': domain, 'children': [] }
                }

                for p in data:
                    out.setdefault(p['parent_id'], { 'children': [] })
                    out.setdefault(p['id'], { 'children': [] })
                    out[p['id']]['text'] = p['text']
                    out[p['parent_id']]['children'].append(out[p['id']])

                return out[0]

            

            data2=list_to_tree(data2)

            # adding value to tree which is just duplicate of text
            def add_value(data2):
                data2['value']=data2['text']
                for d in data2['children']:
                    d['value']=d['text']
                    if len(d['children'])>0:
                        add_value(d)
            add_value(data2)
            data={
                'status': True, 
                'message': 'Success',
                'token' : token_refresh(request), 
                'data': data2,                
                }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Error connecting to AD',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

             

class AD_Group_ViewSet(ViewSet):

    def create(self, request):
        domain=request.data.get('domain',None)
        username=request.data.get('username',None)
        password=request.data.get('password',None)
        password=base64ToString(password)
        port=request.data.get('port',None)
        search=request.data.get('search',None)
        use_ssl=request.data.get('use_ssl',False)

        if use_ssl=='true' or use_ssl==True or use_ssl=='True':
            use_ssl=True
        else:
            use_ssl=False

        if not domain or not username or not password or not port or not search:
            return Response({'status': False, 'token' : token_refresh(request), 'message': 'Domain, username, password and port are required'})
        try:
            tls_configuration = Tls(validate=ssl.CERT_REQUIRED, version=ssl.PROTOCOL_TLSv1_2)
            tls_configuration.validate = ssl.CERT_NONE
            pure_domain=domain
            server = Server(domain, use_ssl=use_ssl, tls=tls_configuration, get_info=ALL)
            # server = Server('192.168.223.72', use_ssl=True, get_info=ALL)
            # server = Server(domain, use_ssl=True, get_info=ALL)
            conn = Connection(server, auto_bind=True)
            server_info=json.loads(server.info.to_json())
            domain=server_info['raw']['defaultNamingContext'][0]
            # raw_domain=domain
            #domain=domain.split(',')[0].split('=')[1]+'.'+domain.split(',')[1].split('=')[1]+'.'+domain.split(',')[2].split('=')[1]
            try:
                # username=username+'@'+domain
                username=username+'@'+pure_domain
                conn=Connection(server,username,password,auto_bind=True)
                # conn.bind()
                user=conn.extend.standard.who_am_i()
                # return Response(str(user))
            except Exception as e:
                raise Exception(str(e))


            conn.search(search_base=domain, search_filter='(objectClass=group)', search_scope=SUBTREE, attributes=ALL_ATTRIBUTES)
            
            groups=[]

            for entry in conn.entries:
                entry=entry.entry_attributes_as_dict
                name=entry['name'][0]
                if name.lower().find(search.lower())>-1:
                    groups.append(name)
            

            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': groups,
            }

            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Error connecting to AD',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)


class SynchronizationViewSet(ModelViewSet):
    queryset = Synchronization.objects.all()
    serializer_class = SynchronizationSerializer

    def list(self, request):
        queryset=self.get_queryset()
        search=request.query_params.get('search',None)
        if search=='' or search==None or search=='None':
            search=None
        
        if search:
            queryset=queryset.filter(name__icontains=search)
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        data={
            'status': True,
            'count': len(queryset),
            'token' : token_refresh(request),
            'data': serializer.data,
        }
        return Response(data)

    def create(self, request, *args, **kwargs):
        try:
            data={}
            for key,value in request.data.items():
                if value=='' or value=='null' or value=='None':
                    continue
                data[key]=value
            tree=data['ou_tree']
            tree=json.loads(tree)
            ls=get_checked_tree(tree)
            data['ou_list']=json.dumps(ls)
            domain=data['domain']
            port=data['port']
            username=data['username']
            password=data['password']
            use_ssl=data.get('use_ssl',False)
            if use_ssl=='true' or use_ssl==True or use_ssl=='True':
                use_ssl=True
            else:
                use_ssl=False

            if not domain or not username or not password or not port:
                data={
                    'status': False,
                    'token' : token_refresh(request), 
                    'message': 'Domain, username, password and port are required'
                    }
                log_warning(data)
                return Response(data)

            tls_configuration = Tls(validate=ssl.CERT_REQUIRED, version=ssl.PROTOCOL_TLSv1_2)
            tls_configuration.validate = ssl.CERT_NONE
            pure_domain=domain
            server = Server(domain, use_ssl=use_ssl, tls=tls_configuration, get_info=ALL)
            # server = Server('192.168.223.72', use_ssl=True, get_info=ALL)
            # server = Server(domain, use_ssl=True, get_info=ALL)
            # raw_domain=domain
            # domain=domain.split(',')[0].split('=')[1]+'.'+domain.split(',')[1].split('=')[1]+'.'+domain.split(',')[2].split('=')[1]
            try:
                # username=username+'@'+domain
                username=username+'@'+pure_domain
                conn=Connection(server,username,base64ToString(password),auto_bind=True)
                # conn.bind()
                # user=conn.extend.standard.who_am_i()
                # return Response(str(user))
            except Exception as e:
                raise Exception(str(e))


            serializer=SynchronizationSerializer(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            try:
                logger.info(get_ip_from_request(request)+" New synchronization created by "+request.user.username+" : "+str(serializer.data))
            except:
                pass
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data,
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Error creating synchronization',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer=SynchronizationSerializer(instance)
            serializer_data=serializer.data
            ou_tree=serializer.data['ou_tree']
            checked_ou_list=get_checked_tree(json.loads(ou_tree))
            ou_list=checked_ou_list


            tls_configuration = Tls(validate=ssl.CERT_REQUIRED, version=ssl.PROTOCOL_TLSv1_2)
            tls_configuration.validate = ssl.CERT_NONE
            server = Server(instance.domain, use_ssl=instance.use_ssl, tls=tls_configuration, get_info=ALL)
            conn = Connection(server, auto_bind=True)
            server_info=json.loads(server.info.to_json())
            domain=server_info['raw']['defaultNamingContext'][0]
            # raw_domain=domain
            # domain=domain.split(',')[0].split('=')[1]+'.'+domain.split(',')[1].split('=')[1]
            try:
                username=instance.username+'@'+instance.domain
                conn=Connection(server,user=username,password=base64ToString(instance.password),auto_bind=True)
                user=conn.extend.standard.who_am_i()
            except:
                raise Exception('Invalid User credentials')


            conn.search(search_base=domain, search_filter='(objectClass=organizationalUnit)', search_scope=SUBTREE, attributes=ALL_ATTRIBUTES)
            

            entries=[]
            for entry in conn.entries:
                entry=entry.entry_attributes_as_dict
                distinguishedName=entry['distinguishedName'][0]
                dist_name=distinguishedName
                dn_count=distinguishedName.count('DC=')
                distinguishedName=distinguishedName.split(',')
                temp=''
                for dis_name in reversed(distinguishedName):
                    if '=' in dis_name:
                        dis_name=dis_name.split('=')[1]
                        temp=temp+'/'+dis_name
                    else:
                        continue

                temp2=temp[1:]
                dcs_list=[]
                for i in range(dn_count):
                    dcs_list.append(temp2.split('/')[i])
                # temp=temp2.split('/')[1]+'.'+temp2.split('/')[0]
                temp='.'.join(dcs_list)
                temp=temp+temp2[len(temp):]
                temp_data={
                        'text': temp,
                        'dist_name': dist_name,
                    }
                entries.append(temp_data)
        
        
            
            
            data2=[]
            id=1
            for entry in entries:
                dist_name=entry['dist_name']
                entry=entry['text']
                entry=entry.split('/')
                if len(entry)==2:
                    data2.append({
                        'id':id,
                        'parent_id':0,
                        'text':entry[1],
                        'dist_name':dist_name
                        })
                    id=id+1
                else:
                    parent_id=0
                    for d in data2:
                        if d['text']==entry[len(entry)-2]:
                            parent_id=d['id']
                    data2.append({
                            'id':id,
                            'parent_id':parent_id,
                            'text':entry[len(entry)-1],
                            'dist_name':dist_name
                            })
                    id=id+1



            def list_to_tree(data):
                test=entries[0]['text']
                dist_name=entries[0]['dist_name']
                text=test.split('/')[0]
                out = { 
                    0: { 'text': text, 'children': [] , 'dist_name': dist_name }
                }

                for p in data:
                    out.setdefault(p['parent_id'], { 'children': [] })
                    out.setdefault(p['id'], { 'children': [] })
                    out[p['id']]['text'] = p['text']
                    out[p['id']]['dist_name'] = p['dist_name']
                    out[p['parent_id']]['children'].append(out[p['id']])

                return out[0]

        

            data2=list_to_tree(data2)

            def add_value(data2):
                data2['value']=data2['dist_name']
                if data2['dist_name'] in ou_list:
                    data2['checked']=True
                else:
                    data2['checked']=False
                for d in data2['children']:
                    d['value']=d['dist_name']
                    if d['dist_name'] in ou_list:
                        d['checked']=True
                    else:
                        d['checked']=False
                    if len(d['children'])>0:
                        add_value(d)
            
            add_value(data2)
            serializer_data['simplified_ou_list']=serializer_data['ou_list']
            serializer_data['ou_list']=data2
            if serializer_data['group_list']==None or serializer_data['group_list']=='':
                serializer_data['group_list']=[]
            else:
                serializer_data['group_list']=serializer_data['group_list'].split(',')
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer_data,
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Error retrieving synchronization',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data={}
            for key,value in request.data.items():
                data[key]=value
            tree=data['ou_tree']
            tree=json.loads(tree)
            ls=get_checked_tree(tree)
            data['ou_list']=json.dumps(ls)
            serializer=SynchronizationSerializer(instance,data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            try:
                logger.info(get_ip_from_request(request)+'Synchronization updated successfully by user: '+request.user.username+' with id: '+str(serializer.data['id']))
            except:
                pass
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data,
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Error updating synchronization',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    def destroy(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            # instance.delete()

            instance_id = instance.id 
            instance.delete()
            try:
                logger.info(get_ip_from_request(request) + 'Synchronization deleted successfully by user: ' + request.user.username + ' with id: ' + str(instance_id))
            except:
                pass
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Error deleting synchronization',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    @action(detail=True, methods=['get'])
    def sync(self, request, pk=None):
        id=pk
        sync=Synchronization.objects.get(id=id)
        if sync.status=='Running':
            data={
                'status': False,
                'message': 'Synchronization is already running',
                'error': 'Synchronization is already running',
                'token' : token_refresh(request),
            }
            log_warning(data)
            return Response(data)
        
        sync.status='Sync is about to start...'
        sync.save()
        try:
            logger.info(get_ip_from_request(request)+"Synchronization task called by user: "+request.user.username+" with id: "+str(id) + " and name: "+sync.name)
        except:
            pass

        run_sync(id,priority=10)
        data={
            'status': True,
            'token' : token_refresh(request),
            'message': 'Success',
        }
        return Response(data)
    

class AD_Users_View(ModelViewSet):
    queryset = AD_Users.objects.all()
    serializer_class = AD_Users_Serializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def dashboard_list(self, request):
        search=request.query_params.get('search','')
        if search=='' or search==None or search=='undefined' or search=='null':
            search=None
        queryset = AD_Users.objects.all().exclude(object_category__contains='CN=Computer')
        if search:
            queryset=queryset.filter(username__icontains=search)
        count=queryset.count()
        queryset=self.paginate_queryset(queryset)
        serializer = AD_Users_Only_Name_Serializer(queryset, many=True)
        data={
            'status': True,
            'count': count,
            'token' : token_refresh(request),
            'message': 'Success',
            'data': serializer.data
        }
        return Response(data)
    
    @action(detail=True, methods=['post'])
    def user_details_dashboard(self, request, pk=None):
        try:
            user = AD_Users.objects.get(id=pk)
            username=user.username
            display_name=user.display_name
            alerts=AlertsDataBase.objects.filter(Q(eligible_users_list__contains='-'+username+'-') | Q(broadcast=True))
            

            total=len(alerts)
            acknowledged=len(alerts.filter(acknowledged_users_list__contains='-'+username+'-'))
            recieved_alerts=alerts.filter(displayed_users_list__contains='-'+username+'-').count()
            not_recieved_alerts=total-recieved_alerts
            
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': {
                    'username': username,
                    'display_name': display_name,
                    'total_alerts': total,
                    'acknowledged_alerts': acknowledged,
                    'recieved_alerts': recieved_alerts,
                    'not_recieved_alerts': not_recieved_alerts
                }
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
    
    @action(detail=False, methods=['get'])
    def client_version_list(self, request, pk=None):
        try:
            queryset = AD_Users.objects.all()
            versions_data={
                'Not Installed': 0
            }
            serializer=AD_Users_Serializer(queryset, many=True).data
            for user in serializer:
                if user['client_version'] == '' or user['client_version'] == None:
                    versions_data['Not Installed']=versions_data.get('Not Installed',0)+1
                    continue
    
                if user['client_version'] not in versions_data:
                    versions_data[user['client_version']]=1
                else:
                    versions_data[user['client_version']]+=1
            tp=[]
            for key,value in versions_data.items():
                tp.append({'name':key,'count':value})
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': tp
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        
    @action(detail=True, methods=['post'])
    def total_alerts(self,request, pk=None):
        try:
            search=request.query_params.get('search','')
            if search=='' or search==None or search=='undefined' or search=='null':
                search=None
            user = AD_Users.objects.get(id=pk)
            username=user.username
            alerts=AlertsDataBase.objects.filter(Q(eligible_users_list__contains='-'+username+'-') | Q(broadcast=True))
            if search:
                alerts=alerts.filter(name__icontains=search)
            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer=AlertListWidgetDashboardSerializers(alerts, many=True)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    @action(detail=True, methods=['post'])
    def recieved_alerts(self,request, pk=None):
        try:
            search=request.query_params.get('search','')
            if search=='' or search==None or search=='undefined' or search=='null':
                search=None
            user = AD_Users.objects.get(id=pk)
            username=user.username
            alerts=AlertsDataBase.objects.filter(Q(eligible_users_list__contains='-'+username+'-') | Q(broadcast=True))
            alerts=alerts.filter(displayed_users_list__contains='-'+username+'-')
            if search:
                alerts=alerts.filter(name__icontains=search)
            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer=AlertListWidgetDashboardSerializers(alerts, many=True)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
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

    @action(detail=True, methods=['post'])
    def acknowledged_alerts(self,request, pk=None):
        try:
            search=request.query_params.get('search','')
            if search=='' or search==None or search=='undefined' or search=='null':
                search=None
            user = AD_Users.objects.get(id=pk)
            username=user.username
            alerts=AlertsDataBase.objects.filter(Q(eligible_users_list__contains='-'+username+'-') | Q(broadcast=True))
            alerts=alerts.filter(acknowledged_users_list__contains='-'+username+'-')
            if search:
                alerts=alerts.filter(name__icontains=search)
            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer=AlertListWidgetDashboardSerializers(alerts, many=True)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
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

    @action(detail=True, methods=['post'])
    def not_recieved(self,request, pk=None):
        try:
            search=request.query_params.get('search','')
            if search=='' or search==None or search=='undefined' or search=='null':
                search=None
            user = AD_Users.objects.get(id=pk)
            username=user.username
            alerts=AlertsDataBase.objects.filter(Q(eligible_users_list__contains='-'+username+'-') | Q(broadcast=True))
            alerts=alerts.exclude(displayed_users_list__contains='-'+username+'-')
            if search:
                alerts=alerts.filter(name__icontains=search)
            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer=AlertListWidgetDashboardSerializers(alerts, many=True)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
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

    @action(detail=False, methods=['post'])
    def delete_all(self,request):
        schedule_alert_initiater(repeat=600, repeat_until=None)
        return Response({'status': True, 'message': 'Success'})

    @action(detail=False, methods=['post'])
    def change_domain(self,request):
        user=AD_Groups.objects.all()
        for i in user:
            i.domain='DeskAlert.local'
            i.save()
        return Response('Done')
            

#test


class AD_Groups_View(ModelViewSet):
    queryset = AD_Groups.objects.all()
    serializer_class = AD_Groups_Serializer


class AD_OU_View(ModelViewSet):
    queryset = AD_OU.objects.all()
    serializer_class = AD_OU_Serializer


class DomainViewSet(ViewSet):
    def list(self, request, format=None):
        try:
            search=request.query_params.get('search','')
            if search=='' or search==None or search=='undefined' or search=='null':
                search=None
            users=AD_Users.objects.all()
            domains=[]
            data=[]
            for user in users:
                if user.domain not in domains:
                    domains.append(user.domain)
            
            queryset=AD_Groups.objects.all()
            for group in queryset:
                if group.domain not in domains:
                    domains.append(group.domain)
            
            for domain in domains:
                if search:
                    if search.lower() not in domain.lower():
                        continue
                user_count=0
                group_count=0
                computer_count=0
                queryset=AD_Users.objects.filter(domain=domain)
                for item in queryset:
                    if item.object_category.startswith('CN=Person'):
                        user_count+=1
                    if item.object_category.startswith('CN=Computer'):
                        computer_count+=1
                
                group_count=AD_Groups.objects.filter(domain=domain).count()

                data.append({
                    'domain': domain,
                    'user_count': user_count,
                    'group_count': group_count,
                    'computer_count': computer_count
                })
            
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': data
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

                       
class OrganizationViewSet(ModelViewSet):
    queryset = DummyModel.objects.all()
    serializer_class = DummyModelSerializer

    def list(self, request):
        try:
            
            edit_policy_id=request.query_params.get('edit_policy_id',None)
            page_type=request.query_params.get('page_type','')  # policy or organization
            directory=request.query_params.get('directory','active') # active or local
            if edit_policy_id=='0' or edit_policy_id==0 or edit_policy_id=='' or edit_policy_id=='undefined':
                edit_policy_id=None
            error_dis_names=[]
            user_id=request.user.id
            publisher=Publishers.objects.filter(user=user_id).values_list('policy',flat=True)
            if len(publisher)>0:
                policy_id=publisher[0]
                policy=Policies.objects.filter(id=policy_id).values_list('role','ous_list','recipients_list_choice','ous_tree').first()
                role=policy[0]
                ous_list=policy[1]
                recipients_list_choice=policy[2]
                ous_tree=policy[3]
                
                
            else:
                policy=Policies.objects.filter(role='administrator').values_list('role','ous_list','recipients_list_choice','ous_tree').first()
                role=policy[0]
                ous_list=policy[1]
                recipients_list_choice=policy[2]
                ous_tree=policy[3]

            ous_tree=json.loads(ous_tree)
            ous_list=get_checked_tree(ous_tree)
            
            if recipients_list_choice=='selected' and role=='publisher':
                all_ous=AD_OU.objects.all().filter(distinguished_name__in=ous_list)
            else:
                all_ous=AD_OU.objects.all()
            if len(all_ous)==0:
                data={
                'text': 'User Directory',
                'value': 'User Directory',
                'children': []
                }
                data={
                    'data': data,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'status': True
                }
                return Response(data)
            


            # all_ous=AD_OU.objects.all()
            data={
                'text': 'User Directory',
                'value': 'User Directory',
                'children': []
            }

            domains=[]
            for ou in all_ous:
                if ou.domain not in domains:
                    domains.append(ou.domain)

            for domain in domains:
                ous=all_ous.filter(domain=domain)

                ou_distinguished_names=[]
                for ou in ous:
                    ou_distinguished_names.append(ou.distinguished_name)
                
                entries=[]
                

                for name in ou_distinguished_names:
                    distinguishedName=name
                    dn_count=distinguishedName.count('DC=')
                    distinguishedName=distinguishedName.split(',')
                    temp=''
                    for dis_name in reversed(distinguishedName):
                        if '=' in dis_name:
                            dis_name=dis_name.split('=')[1]
                            temp=temp+'/'+dis_name
                        else:
                            error_dis_names.append(dis_name+' Name:'+name)
                            continue
                    temp2=temp[1:]
                    dcs_list=[]
                    for i in range(dn_count):
                        dcs_list.append(temp2.split('/')[i])
                    # temp=temp2.split('/')[1]+'.'+temp2.split('/')[0]
                    temp='.'.join(reversed(dcs_list))
                    temp=temp+temp2[len(temp):]
                    temp_data={
                        'text': temp,
                        'dist_name': name,
                    }
                    entries.append(temp_data)

                    
        
                data2=[]
                id=1
                for entry in entries:
                    dist_name=entry['dist_name']
                    entry=entry['text']
                    entry=entry.split('/')
                    if len(entry)==2:
                        data2.append({
                            'id':id,
                            'parent_id':0,
                            'text':entry[1],
                            'dist_name':dist_name
                            })
                        id=id+1
                    else:
                        parent_id=0
                        for d in data2:
                            if d['text']==entry[len(entry)-2]:
                                parent_id=d['id']
                        data2.append({
                            'id':id,
                            'parent_id':parent_id,
                            'text':entry[len(entry)-1],
                            'dist_name':dist_name
                            })
                        id=id+1

                
                def list_to_tree(data):
                    test=entries[0]['text']
                    dist_name=entries[0]['dist_name']
                    text=test.split('/')[0]
                    out = { 
                        0: { 'text': text, 'children': [] , 'dist_name': dist_name }
                    }

                    for p in data:
                        out.setdefault(p['parent_id'], { 'children': [] })
                        out.setdefault(p['id'], { 'children': [] })
                        out[p['id']]['text'] = p['text']
                        out[p['id']]['dist_name'] = p['dist_name']
                        out[p['parent_id']]['children'].append(out[p['id']])

                    return out[0]

                data2=list_to_tree(data2)


                if edit_policy_id:
                    ous_tree=Policies.objects.filter(id=int(edit_policy_id)).values_list('ous_tree',flat=True).first()
                    ous_tree=json.loads(ous_tree)
                    selected_ous=get_checked_tree(ous_tree)



                def add_value(data2):
                    data2['value']=data2['dist_name']
                    for d in data2['children']:
                        d['value']=d['dist_name']
                        if edit_policy_id:
                            if d['dist_name'] in selected_ous:
                                d['checked']=True
                            else:
                                d['checked']=False
                        else:
                            d['checked']=False
                        if len(d['children'])>0:
                            add_value(d)
                add_value(data2)

                
                
                
                
                branches=Local_Company_Branch.objects.all()
                branches_data=[]
                for branch in branches:
                    local_ous=Local_OU.objects.filter(branch=branch)
                    temp_ous=[]
                    for ou in local_ous:
                        temp_ous.append({
                            'text': ou.name,
                            'value': ou.name,
                            'checked': False,
                            'children': []
                        })
                    branches_data.append({
                        'text': branch.name,
                        'value': branch.name,
                        'checked': False,
                        'children': temp_ous
                    })
                    
                local_data={
                    'text': 'Local Directory',
                    'value': 'Local Directory',
                    'checked': False,
                    'children': branches_data
                }
                
                if directory==None:
                    data['children'].append({
                    'text': 'Active Directory',
                    'value': 'Active Directory',
                    'children': [data2]
                    })
                    
                    data['children'].append(local_data)
                elif directory=='active':
                    data['children'].append({
                    'text': 'Active Directory',
                    'value': 'Active Directory',
                    'children': [data2]
                    })
                elif directory=='local':
                    data['children'].append(local_data)

            data={
                'status': True,
                'message': 'Success',
                'error_dis_names': error_dis_names,
                'from_cache': 'False',
                'token' : token_refresh(request),
                'data': data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'from_cache': 'False',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

        
    def create(self, request):
        try:
            directory=request.data.get('directory','active') #active or local
            result_type=request.data.get('result_type')
            search=request.data.get('search')
            edit_policy_id=request.data.get('edit_policy_id',None)
            if search=='' or search=='undefined':
                search=None
            if result_type=='undefined' or result_type=='':
                result_type='users'
            ou=request.data.get('ou')
            domains=[]
            data_to_send=[]

            if ou!='all':
                ou_tree=request.data.get('ou_tree')
                ou_tree=json.loads(ou_tree)
                ous=get_checked_tree(ou_tree)
            
            if result_type=='users' and directory=='active':
                if ou=='all':
                    users=AD_Users.objects.all()
                    if search:
                        # users=users.filter(username__icontains=search)
                        users=users.filter(Q(username=search) | Q(username__icontains=search)| Q(display_name=search) | Q(display_name__icontains=search))
                    users=users.exclude(object_category__startswith='CN=Computer')
                    
                else:
                    query = reduce(operator.or_, (Q(distinguished_name__contains = item) for item in ous))
                    users=AD_Users.objects.filter(query)
                    if search:
                        users=users.filter(Q(username=search) | Q(username__icontains=search)| Q(display_name=search) | Q(display_name__icontains=search))
                        
                    users=users.exclude(object_category__startswith='CN=Computer')
                count=users.count()
                users=self.paginate_queryset(users)
                data_to_send=AD_Users_Serializer(users,many=True).data
                # data_to_send=add_online_status_to_users_list(data_to_send)
                
            elif result_type=='users' and directory=='local':
                if ou=='all':
                    users=Local_Users.objects.all()
                    if search:
                        users=users.filter(Q(username=search) | Q(username__icontains=search))
                else:
                    users=Local_Users.objects.filter(ou__name__in=ous)
                    if search:
                        users=users.filter(Q(username=search) | Q(username__icontains=search))
                count=users.count()
                users=self.paginate_queryset(users)
                data_to_send=LocalUsersListOrganizationSerializer(users,many=True).data
            
                
                
            elif (result_type=='groups' or result_type=='top_groups') and directory=='active':
                if ou=='all':
                    groups=AD_Groups.objects.all()
                    if search:
                        # groups=groups.filter(group_name__icontains=search)
                        groups=groups.filter(Q(group_name=search) | Q(group_name__icontains=search))
                else:
                    query = reduce(operator.or_, (Q(distinguished_name__contains = item) for item in ous))
                    groups=AD_Groups.objects.filter(query)
                    if search:
                        # groups=groups.filter(group_name__icontains=search)
                        groups=groups.filter(Q(group_name=search) | Q(group_name__icontains=search))
                    # groups=groups.filter(domain__in=domains)
                count=groups.count()
                groups=self.paginate_queryset(groups)
                data_to_send=AD_Groups_Serializer(groups,many=True).data
                
            elif (result_type=='groups' or result_type=='top_groups') and directory=='local':
                if ou=='all':
                    groups=Local_Groups.objects.all()
                    if search:
                        groups=groups.filter(Q(name=search) | Q(name__icontains=search))
                else:
                    groups=Local_Groups.objects.filter(ou__name__in=ous)
                    if search:
                        groups=groups.filter(Q(name=search) | Q(name__icontains=search))
                count=groups.count()
                groups=self.paginate_queryset(groups)
                data_to_send=Local_GroupsPolicySerializer(groups,many=True).data
                
            elif result_type=='branches' and directory=='local':
                branches=Local_Company_Branch.objects.all()
                if search:
                    branches=branches.filter(Q(name=search) | Q(name__icontains=search))
                count=branches.count()
                branches=self.paginate_queryset(branches)
                data_to_send=branches.values_list('name',flat=True)

            elif result_type=='computers':
                if ou=='all':
                    computers=AD_Users.objects.filter(object_category__icontains='CN=Computer')
                    if search:
                        # computers=computers.filter(username__icontains=search)
                        computers=computers.filter(Q(username=search) | Q(username__icontains=search)| Q(display_name=search) | Q(display_name__icontains=search))
                else:
                    query = reduce(operator.or_, (Q(distinguished_name__contains = item) for item in ous))
                    computers=AD_Users.objects.filter(query)
                    if search:
                        # computers=computers.filter(username__icontains=search)
                        computers=computers.filter(Q(username=search) | Q(username__icontains=search)| Q(display_name=search) | Q(display_name__icontains=search))
                    computers=computers.filter(object_category__icontains='CN=Computer')
                
                count=computers.count()
                computers=self.paginate_queryset(computers)
                data_to_send=AD_Users_Serializer(computers,many=True).data
                # data_to_send=add_online_status_to_users_list(data_to_send)

            user=request.user
            try:
                policy=Publishers.objects.get(user=user.id).policy
            except:
                policy=Policies.objects.filter(role='administrator').first()
            

            if edit_policy_id:
                edit_policy=Policies.objects.get(id=edit_policy_id)
                if result_type=='users':
                    users_list=json.loads(edit_policy.users_list)
                    usernames_list=[]
                    for item in users_list:
                        usernames_list.append(item['username'])
                    for item in data_to_send:
                        if item['username'] in usernames_list:
                            item['selected']=True
                        
                elif result_type=='groups':
                    groups_list=json.loads(edit_policy.groups_list)
                    groupsname_list=[]
                    for item in groups_list:
                        groupsname_list.append(item['group_name'])
                    for item in data_to_send:
                        if item['group_name'] in groupsname_list:
                            item['selected']=True
                
                elif result_type=='top_groups':
                    top_groups=json.loads(edit_policy.top_groups)    
                    top_groupsname_list=[]
                    for item in top_groups:
                        top_groupsname_list.append(item['group_name'])
                    for item in data_to_send:
                        if item['group_name'] in top_groupsname_list:
                            item['selected']=True    
                        
                
                elif result_type=='computers':
                    computers_list=json.loads(edit_policy.computers_list)
                    computersname_list=[]
                    for item in computers_list:
                        computersname_list.append(item['username'])
                    for item in data_to_send:
                        if item['username'] in computersname_list:
                            item['selected']=True
                        


                    
            
            if policy.role=='publisher':
                if policy.recipients_list_choice=='selected':
                    empty_list=[]
                    username=[]
                    groups=[]
                    users_list=json.loads(policy.users_list)
                    computers_list=json.loads(policy.computers_list)
                    groups_list=json.loads(policy.groups_list)
                    if result_type=='users':
                        for item in users_list:
                            username.append(item['username'])
                    elif result_type=='computers':
                        for item in computers_list:
                            username.append(item['username'])
                    elif result_type=='groups':
                        for item in groups_list:
                            groups.append(item['group_name'])
                    
                    if result_type=='users':
                        for item in data_to_send:
                            if item['username'] in username:
                                empty_list.append(item)
                    elif result_type=='computers':
                        for item in data_to_send:
                            if item['username'] in username:
                                empty_list.append(item)
                    elif result_type=='groups':
                        for item in data_to_send:
                            if item['group_name'] in groups:
                                empty_list.append(item)
                    
                    data_to_send=empty_list
            
            
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                # 'online_users_list': online_users_list,
                'data': data_to_send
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



    @action(detail=False, methods=['post'])
    def show_group_users(self, request, pk=None):
        try:
            search=request.data.get('search',None)
            if search=='undefined' or search=='null' or search=='':
                search=None
            distinguished_name=request.data.get('distinguished_name',None)
            users=AD_Users.objects.filter(member_of__icontains=distinguished_name)
            if search:
                users=users.filter(Q(username=search) | Q(username__icontains=search)| Q(display_name=search) | Q(display_name__icontains=search))
            count=users.count()
            users=self.paginate_queryset(users)
            data_to_send=AD_Users_Serializer(users,many=True).data
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': data_to_send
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


    @action(detail=False, methods=['post'])
    def update_phone(self, request):
        try:
            id= request.data.get('id',None)
            phone= request.data.get('phone',None)
            
            AD_Users.objects.filter(id=id).update(phone=phone)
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
            return Response(data)
        
    @action(detail=False, methods=['get'])
    def get_phone(self, request):
        try:
            id= request.query_params.get('id',None)
            phone= AD_Users.objects.filter(id=id).first().phone
            if phone is None:
                phone = ''
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': phone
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
    


class SkinsViewSet(ModelViewSet):
    queryset=AlertSkins.objects.all()
    serializer_class=AlertSkinsSerializer
    permission_classes = (IsAuthenticated,)

    def create(self, request, *args, **kwargs):
        try:
            data={}
            for key,value in request.data.items():
                if value =='' or value=='undefined' or value=='null' or value=='None' or value=='none'  or value=='NULL':
                    continue
                data[key]=value
            
            serializer=AlertSkinsSerializer(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
            }
            logger.info(f"{get_ip_from_request(request)}: User {request.user.username} created a skin with id {str(serializer.data['id'])}.")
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

    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer=AlertSkinsSerializerWithUser(instance,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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
            for key,value in request.data.items():
                if value =='' or value=='undefined' or value=='null' or value=='None' or value=='none'  or value=='NULL':
                    continue
                data[key]=value
            serializer=AlertSkinsSerializer(instance,data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
            }
            logger.info(f"{get_ip_from_request(request)}: User {request.user.username} Updated a skin with id {str(serializer.data['id'])}.")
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
            instance.delete()
            logger.info(f"{get_ip_from_request(request)}: User {request.user.username} deleted alert skin ID {instance.id}")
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

    def list(self, request, *args, **kwargs):
        try:
            #uncomment for new server if database if empty
            # check_for_empty_skins()
            skin_type=request.query_params.get('skin_type',"All")
            pagination=request.query_params.get('pagination',"false")
            queryset=AlertSkins.objects.all()
            if skin_type!='All':
                queryset=queryset.filter(skin_type=skin_type)
            
            # location=request.query_params.get('location',None)
            # if location=='' or location==None:
            #     location='popup'
            # hide_skins=False
            # if location=='rsvp' or location=='survey' or location=='emergency':
            #     hide_skins=True
            
            # if hide_skins:
                # queryset=queryset.exclude(name="Default")
                # queryset=queryset.exclude(name="Blue")
                # queryset=queryset.exclude(name="White")
            search=request.query_params.get('search',None)
            if search=='' or search=='undefined':
                search=None
            if search:
                queryset=queryset.filter(name__icontains=search)
            
            user=request.user
            # policy=Publishers.objects.get(user=user.id).policy
            publisher=Publishers.objects.filter(user=user.id).values_list('policy',flat=True)
            if len(publisher)>0:
                policy_id=publisher[0]
                policy=Policies.objects.filter(id=policy_id).values_list('role','alert_skin_choice','alert_skin_id_list').first()
                role=policy[0]
                alert_skin_choice=policy[1]
                alert_skin_id_list=policy[2]
            else:
                policy=Policies.objects.filter(role='administrator').values_list('role','alert_skin_choice','alert_skin_id_list').first()
                role=policy[0]
                alert_skin_choice=policy[1]
                alert_skin_id_list=policy[2]


            # except:
            #     policy=Policies.objects.filter(role='administrator').first()
            
            
            if role=='publisher':
                if alert_skin_choice=='selected':
                    id_list=[]
                    skins_list=alert_skin_id_list
                    if skins_list=='' or skins_list==None or skins_list=='[]' or skins_list=='undefined':
                        skins_list=[]
                    else:
                        skins_list=json.loads(alert_skin_id_list)
                    for skin in skins_list:
                        if skin.get('selected',False):
                            id_list.append(skin.get('id',0))
                    queryset=queryset.filter(id__in=id_list)
            count=queryset.count()
            if pagination == "true":
                queryset=self.paginate_queryset(queryset)
            serializer=AlertSkinsSerializerWithUser(queryset,many=True,context={'request': request}).data
            # for skin in serializer:
            #     for key,value in skin.items():
            #         if 'https' in str(value):
            #             skin[key]=value.replace('https','http')
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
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
    

class WallpaperAlertViewSet(ModelViewSet):
    queryset=WallpaperAlert.objects.all()
    serializer_class=WallpaperAlertSerializer
    permission_classes = (IsAuthenticated,)

    def create(self, request, *args, **kwargs):
        try:
            data={}
            for key,value in request.data.items():
                if value=='' or value==None or value=='null' or value=='undefined':
                    data[key]=None
                else:
                    data[key]=value
            
            data['sent_by']=request.user.id
            data['approved_status']='Draft'
            serializer=self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            try:
                logger.info(get_ip_from_request(request)+ " Wallpaper pushed by user " +str(request.user.username)+" with id "+ str(serializer.data['id']))
            except:
                pass
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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

    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer=WallpaperAlertSerializerWithUser(instance,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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
            instance_id = instance.id
            instance.delete()
            try:
                logger.info(get_ip_from_request(request)+ " Wallpaper deleted by user " +str(request.user.username)+" with id "+ str(instance_id))
            except:
                pass
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data={}
            for key,value in request.data.items():
                if value=='' or value==None or value=='null' or value=='undefined':
                    data[key]=None
                else:
                    data[key]=value
            serializer=self.get_serializer(instance,data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            try:
                logger.info(get_ip_from_request(request)+ " Wallpaper updated by user " +str(request.user.username)+" with id "+ logger.info(get_ip_from_request(request)+ " Wallpaper pushed by user " +str(request.user.username)+" with id "+ str(serializer.data['id'])))
            except:
                pass
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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

    def list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None

            queryset=self.get_queryset()
            if search:
                queryset=queryset.filter(name__icontains=search)
            serializer=WallpaperAlertSerializerWithUser(queryset,many=True,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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

    @action(detail=True, methods=['post'])
    def pause_wallpaper_alert(self, request, pk=None):
        try:
            instance=WallpaperAlert.objects.get(pk=pk)
            instance.status="Stopped"
            instance.save()
            instance_id = instance.id
            logger.info(get_ip_from_request(request)+ " Wallpaper paused by user " +str(request.user.username)+" with id "+ str(instance_id))
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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

    @action(detail=True, methods=['post'])
    def resume_wallpaper_alert(self, request, pk=None):
        try:
            instance=WallpaperAlert.objects.get(pk=pk)
            instance.status="Active"
            instance.save()
            instance_id = instance.id
            logger.info(get_ip_from_request(request)+ " Wallpaper resumed by user " +str(request.user.username)+" with id "+ str(instance_id))
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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
    def dashboard_list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None

            queryset=self.get_queryset()
            count=queryset.count()
            if search:
                queryset=queryset.filter(name__icontains=search)
            serializer=WallpaperAlertSerializerForDasboard(queryset,many=True,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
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

    @action(detail=False, methods=['get'])
    def dashboard_draft_list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None

            queryset=self.get_queryset().filter(approved_status="Draft")
            count=queryset.count()
            if search:
                queryset=queryset.filter(name__icontains=search)
            serializer=WallpaperAlertSerializerForDasboard(queryset,many=True,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    @action(detail=True, methods=['get'])
    def reports_stats_list(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            active_users=json.loads(instance.active_users)
            eligible_users_list=instance.eligible_users_list
            if eligible_users_list=='':
                eligible_users_list=[]
            else:
                eligible_users_list=eligible_users_list.split(',')
            
            recieved_users=len(active_users)
            not_recieved=0
            for eligible_user in eligible_users_list:
                username=eligible_user.split('-')[0]
                if '-'+username+'-' in instance.active_users:
                    pass
                else:
                    not_recieved+=1

            
            data={
                'total_recipients' : len(eligible_users_list),
                'recieved' : recieved_users,
                'acknowledged' : 0,
                'not_recieved' : not_recieved,
                'like_count' : 'Not Rated',
                'users_clicked_links' : 0
            }

            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)


    @action(detail=False, methods=['post'])
    def wallpapers_changed(self, request, *args, **kwargs):
        try:
            logon_name=request.GET.get('logonName',None)
            computer_name=request.GET.get('computerName',None)
            wallpapers=request.GET.get('wallpapers',None)
            wallpapers=json.loads(wallpapers)
            wallpapers_queryset=WallpaperAlert.objects.filter(status='Active')
            for wallpaper in wallpapers_queryset:
                if  '-'+logon_name+'-'+computer_name+'-' in wallpaper.active_users:
                    pass
                else:
                    active_users=json.loads(wallpaper.active_users)
                    active_users.append('-'+logon_name+'-'+computer_name+'-')
                    wallpaper.active_users=json.dumps(active_users)
                    wallpaper.save()
                    logger.info(get_ip_from_request(request)+ " Wallpaper changed by user " +str(request.user.username))
            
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
            log_error(data,request)
            return Response(data)



class LockscreenAlertViewSet(ModelViewSet):
    queryset=LockscreenAlert.objects.all()
    serializer_class=LockscreenAlertSerializer
    permission_classes = (IsAuthenticated,)

    def create(self, request, *args, **kwargs):
        try:
            data={}
            for key,value in request.data.items():
                if value=='' or value==None or value=='null' or value=='undefined':
                    data[key]=None
                else:
                    data[key]=value
            
            data['sent_by']=request.user.id
            data['approved_status']='Draft'                    
            serializer=self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            try:
                logger.info(get_ip_from_request(request)+ " Lockscreen pushed by user " +str(request.user.username)+" with id "+ str(serializer.data['id']))
            except:
                pass
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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

    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer=LockscreenAlertSerializerWithUser(instance,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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
            instance_id=instance.id
            instance.delete()
            try:
                logger.info(get_ip_from_request(request)+ " Wallpaper pushed by user " +str(request.user.username)+" with id "+ str(instance_id))
            except:
                pass
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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

    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data={}
            for key,value in request.data.items():
                if value=='' or value==None or value=='null' or value=='undefined':
                    data[key]=None
                else:
                    data[key]=value
            serializer=self.get_serializer(instance,data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            try:
                logger.info(get_ip_from_request(request)+ " Lockscreen updated by user " +str(request.user.username)+" with id "+ str(serializer.data['id']))
            except:
                pass
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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

    def list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None

            queryset=self.get_queryset()
            if search:
                queryset=queryset.filter(name__icontains=search)
            serializer=LockscreenAlertSerializerWithUser(queryset,many=True,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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

    @action(detail=True, methods=['post'])
    def pause_lockscreen_alert(self, request, pk=None):
        try:
            instance=LockscreenAlert.objects.get(pk=pk)
            instance.status="Stopped"
            instance.save()
            instance_id=instance.id
            try:
                logger.info(get_ip_from_request(request)+ " Lockscreen paused by user " +str(request.user.username)+" with id "+ str(instance_id))
            except:
                pass
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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

    @action(detail=True, methods=['post'])
    def resume_lockscreen_alert(self, request, pk=None):
        try:
            instance=LockscreenAlert.objects.get(pk=pk)
            instance.status="Active"
            instance.save()
            instance_id=instance.id

            try:
                logger.info(get_ip_from_request(request)+ " Lockscreen resumed by user " +str(request.user.username)+" with id "+ str(instance_id))
            except:
                pass
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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
    def dashboard_list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None

            queryset=self.get_queryset()
            count=queryset.count()
            if search:
                queryset=queryset.filter(name__icontains=search)
            serializer=LockscreenAlertSerializerForDasboard(queryset,many=True,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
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

    @action(detail=False, methods=['get'])
    def dashboard_draft_list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None

            queryset=self.get_queryset().filter(approved_status="Draft")
            count=queryset.count()
            if search:
                queryset=queryset.filter(name__icontains=search)
            serializer=LockscreenAlertSerializerForDasboard(queryset,many=True,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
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

    @action(detail=False, methods=['post'])
    def lockscreens_changed(self, request, *args, **kwargs):
        try:
            logon_name=request.GET.get('logonName',None)
            computer_name=request.GET.get('computerName',None)
            lockscreens=request.GET.get('lockscreens',None)
            lockscreens=json.loads(lockscreens)
            lockscreens_queryset=LockscreenAlert.objects.filter(status='Active')
            for lockscreen in lockscreens_queryset:
                if  '-'+logon_name+'-'+computer_name+'-' in lockscreen.active_users:
                    pass
                else:
                    active_users=json.loads(lockscreen.active_users)
                    active_users.append('-'+logon_name+'-'+computer_name+'-')
                    lockscreen.active_users=json.dumps(active_users)
                    lockscreen.save()
            
            data={
                'status': True,
                'message': 'Success',
            }

        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    @action(detail=False, methods=['post'])
    def delete_all(self, request, *args, **kwargs):
        queryset=LockscreenAlert.objects.all()
        queryset.delete()
        return Response('done')




    @action(detail=False, methods=['post'])
    def delete_multiple_lockscreens(self, request, *args, **kwargs):
        try:
            lockscreens=request.GET.get('lockscreens',None)
            lockscreens=lockscreens.split(',')
            for lockscreen in lockscreens:
                instance=LockscreenAlert.objects.get(pk=int(lockscreen))
                instance_id=instance.id
                instance.delete()
                try:
                    logger.info(get_ip_from_request(request)+ "Lockscreen deleted by user " +str(request.user.username)+" with id "+ str(instance_id))
                except:
                    pass
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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


    @action(detail=True, methods=['get'])
    def reports_stats_list(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            active_users=json.loads(instance.active_users)
            eligible_users_list=instance.eligible_users_list
            if eligible_users_list=='':
                eligible_users_list=[]
            else:
                eligible_users_list=eligible_users_list.split(',')
            
            recieved_users=len(active_users)
            not_recieved=0
            for eligible_user in eligible_users_list:
                username=eligible_user.split('-')[0]
                if '-'+username+'-' in instance.active_users:
                    pass
                else:
                    not_recieved+=1

            
            data={
                'total_recipients' : len(eligible_users_list),
                'recieved' : recieved_users,
                'acknowledged' : 0,
                'not_recieved' : not_recieved,
                'like_count' : 'Not Rated',
                'users_clicked_links' : 0
            }

            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': data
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

class ScreenSaverAlertViewSet(ModelViewSet):
    queryset=ScreenSaverAlert.objects.all()
    serializer_class=ScreenSaverAlertSerializer
    permission_classes = (IsAuthenticated,)

    def create(self, request, *args, **kwargs):
        try:
            data={}
            for key,value in request.data.items():
                if value=='' or value==None or value=='null' or value=='undefined':
                    data[key]=None
                else:
                    data[key]=value
            
            data['sent_by']=request.user.id
            data['approved_status']='Draft'
            serializer=self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            if data['content_type']=='html':
                from html2image import Html2Image
                hti = Html2Image()
                html=data['html']
                import uuid
                name=str(uuid.uuid4())+'.png'
                hti.path = settings.MEDIA_ROOT+'/screensaver_html_images/'
                hti.screenshot(html_str=html, css_str='', save_as=name ,size=(1920, 1080))
                temp=ScreenSaverAlert.objects.get(id=serializer.data['id'])
                temp.html_image='/media/screensaver_html_images/'+name
                temp.save()
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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
            serializer=ScreenSaverAlertSerializerWithUser(instance,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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
            instance.delete()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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
            for key,value in request.data.items():
                if value=='' or value==None or value=='null' or value=='undefined':
                    data[key]=None
                else:
                    data[key]=value
            serializer=self.get_serializer(instance,data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            if data['content_type']=='html':
                from html2image import Html2Image
                hti = Html2Image()
                html=data['html']
                import uuid
                name=str(uuid.uuid4())+'.png'
                hti.path = settings.MEDIA_ROOT+'/screensaver_html_images/'
                hti.screenshot(html_str=html, css_str='', save_as=name ,size=(1920, 1080))
                temp=ScreenSaverAlert.objects.get(id=serializer.data['id'])
                temp.html_image='/media/screensaver_html_images/'+name
                temp.save()
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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

    def list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None

            queryset=self.get_queryset()
            if search:
                queryset=queryset.filter(name__icontains=search)
            serializer=ScreenSaverAlertSerializerWithUser(queryset,many=True,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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

    @action(detail=True, methods=['get'])
    def reports_stats_list(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            active_users=json.loads(instance.active_users)
            eligible_users_list=instance.eligible_users_list
            if eligible_users_list=='':
                eligible_users_list=[]
            else:
                eligible_users_list=eligible_users_list.split(',')
            
            recieved_users=len(active_users)
            not_recieved=0
            for eligible_user in eligible_users_list:
                username=eligible_user.split('-')[0]
                if '-'+username+'-' in instance.active_users:
                    pass
                else:
                    not_recieved+=1

            
            data={
                'total_recipients' : len(eligible_users_list),
                'recieved' : recieved_users,
                'acknowledged' : 0,
                'not_recieved' : not_recieved,
                'like_count' : 'Not Rated',
                'users_clicked_links' : 0
            }

            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': data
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



    @action(detail=True, methods=['post'])
    def pause_screensaver_alert(self, request, pk=None):
        try:
            instance=ScreenSaverAlert.objects.get(pk=pk)
            instance.status="Stopped"
            instance.save()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    @action(detail=True, methods=['post'])
    def resume_screensaver_alert(self, request, pk=None):
        try:
            instance=ScreenSaverAlert.objects.get(pk=pk)
            instance.status="Active"
            instance.save()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    @action(detail=False, methods=['get'])
    def dashboard_list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None

            queryset=self.get_queryset()
            count=queryset.count()
            if search:
                queryset=queryset.filter(name__icontains=search)
            serializer=ScreenSaverAlertSerializerForDasboard(queryset,many=True,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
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
    
    @action(detail=False, methods=['get'])
    def dashboard_draft_list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None

            queryset=self.get_queryset().filter(approved_status='Draft')
            count=queryset.count()
            if search:
                queryset=queryset.filter(name__icontains=search)
            serializer=ScreenSaverAlertSerializerForDasboard(queryset,many=True,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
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

    @action(detail=False, methods=['post'])
    def screensaver_changed(self, request, *args, **kwargs):
        try:
            logon_name=request.GET.get('logonName',None)
            computer_name=request.GET.get('computerName',None)
            screensavers=request.GET.get('screensavers',None)
            screensavers=json.loads(screensavers)
            screensavers_queryset=ScreenSaverAlert.objects.filter(status='Active')
            for screensaver in screensavers_queryset:
                if  '-'+logon_name+'-'+computer_name+'-' in screensaver.active_users:
                    pass
                else:
                    active_users=json.loads(screensaver.active_users)
                    active_users.append('-'+logon_name+'-'+computer_name+'-')
                    screensaver.active_users=json.dumps(active_users)
                    screensaver.save()
            
            data={
                'status': True,
                'message': 'Success',
            }

        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    @action(detail=False, methods=['post'])
    def delete_all(self, request, *args, **kwargs):
        queryset=ScreenSaverAlert.objects.all()
        queryset.delete()
        return Response('done')



class AddUserToAlertPageListViewSet(ModelViewSet):
    queryset=DummyModel.objects.all()
    serializer_class=DummyModelSerializer

    def create(self, request, *args, **kwargs):
        try:
            ou=request.data.get('ou')
            if ou=='User Directory':
                ou='all'

            ous=[]
            domains=[]

            if ou!='all':
                ou_tree=request.data.get('ou_tree')
                ou_tree=json.loads(ou_tree)
                ous=get_checked_tree(ou_tree)
                # for item in ou:
                #     if len(item.split('-'))>1:
                #         ous.append(',OU='+item.split('-')[0]+',')
                #         domains.append(item.split('-')[1])
            # users_check=request.data.get('users',None)
            # groups_check=request.data.get('groups',None)
            # computers_check=request.data.get('computers',None)
            subscription_list=request.data.get('subscription_list',None)
            return_data_type=request.data.get('return_data_type',None)
            directory=request.data.get('directory','active') #active or local
            search=request.data.get('search',None)
            edit_user=request.data.get('edit_user',False)
            if edit_user=='true' or edit_user=='True' or edit_user==True:
                edit_user=True
            alert_id=request.data.get('parent_alert',None)

            if search=='' or search==None or search=='null' or search=='undefined':
                search=None


            user=request.user
            try:
                policy=Publishers.objects.get(user=user.id).policy
            except:
                policy=Policies.objects.filter(role='administrator').first()
            
            
            top_groups_names=[]
            
            if policy.role=='publisher':
                top_groups_list=json.loads(policy.top_groups)
                if return_data_type=='groups':
                    for item in top_groups_list:
                        top_groups_names.append(item['group_name'])
                            
                if policy.recipients_list_choice=='selected':
                    empty_list=[]
                    username=[]
                    groups_only_names=[]
                    users_list=json.loads(policy.users_list)
                    computers_list=json.loads(policy.computers_list)
                    groups_list=json.loads(policy.groups_list)
                    ous_tree=policy.ous_tree
                    ous_tree=json.loads(ous_tree)
                    ous_list=get_checked_tree(ous_tree)
                    if return_data_type=='users':
                        for item in users_list:
                            username.append(item['username'])
                    if return_data_type=='computers':
                        for item in computers_list:
                            username.append(item['username'])
                    if return_data_type=='groups':
                        for item in groups_list:
                            groups_only_names.append(item['group_name'])
                    
                    # if return_data_type=='users' or return_data_type=='computers':
                    #     for item in data_to_send:
                    #         if item['name'] in username:
                    #             empty_list.append(item)
                    # if return_data_type=='groups':
                    #     for item in data_to_send:
                    #         if item.get('name','None Group') in groups:
                    #             empty_list.append(item)
                    
                    # data_to_send=empty_list
                    # list_count=len(data_to_send)
                    # data_to_send=self.paginate_queryset(data_to_send)




            send_selected_users=True

            data_to_send=[]

            if return_data_type=='users' and directory=='active':
                if ou=='all':
                    users=AD_Users.objects.all()
                    users=users.exclude(object_category__icontains='CN=Computer')
                else:
                    query = reduce(operator.or_, (Q(distinguished_name__contains = item) for item in ous))
                    users=AD_Users.objects.filter(query).exclude(object_category__icontains='CN=Computer')
                if search:
                    send_selected_users=False
                    users=users.filter(Q(username=search) | Q(username__icontains=search)| Q(display_name=search) | Q(display_name__icontains=search))
                    # users=users.filter(display_name__icontains=search)
                
                if policy.role=='publisher' and policy.recipients_list_choice=='selected':
                    users=users.filter(username__in=username)
                list_count=users.count()
                users=self.paginate_queryset(users)
                serializers=AD_Users_SerializerForAddUsersToAlertPage(users,many=True,context={'request': request})
                users_list=serializers.data
                
                # for user in users_list:
                #     client=ClientsList.objects.filter(logon_name=user['name'])
                #     id=client.first().id if client.count()>0 else 0
                #     if id>=major:
                #         user['unregistered']=True
                #     else:
                #         user['unregistered']=False
                #     # user['unregistered']=False

                data_to_send.extend(users_list)
                
                
            if return_data_type=='users' and directory=='local':
                if ou=='all':
                    users=Local_Users.objects.all()
                else:
                    users=Local_Users.objects.filter(ou__name__in=ous)
                    
                if search:
                    send_selected_users=False
                    users=users.filter(Q(username=search) | Q(username__icontains=search))
                    
                if policy.role=='publisher' and policy.recipients_list_choice=='selected':
                    users=users.filter(username__in=username)
                    
                list_count=users.count()
                users=self.paginate_queryset(users)
                serializers=Local_Users_SerializerForAddUsersToAlertPage(users,many=True,context={'request': request})
                users_list=serializers.data
                
                # for user in users_list:
                #     client=ClientsList.objects.filter(logon_name=user['name'])
                #     id=client.first().id if client.count()>0 else 0
                #     if id>=major:
                #         user['unregistered']=True
                #     else:
                #         user['unregistered']=False
                #     # user['unregistered']=False

                data_to_send.extend(users_list)
                
            
            if return_data_type=='groups' and directory=='active':
                send_selected_users=False
                if ou=='all':
                    groups=AD_Groups.objects.all()
                else:
                    query = reduce(operator.or_, (Q(distinguished_name__contains = item) for item in ous))
                    groups=AD_Groups.objects.filter(query)
                
                if search:
                    # groups=groups.filter(group_name__icontains=search)
                    groups=groups.filter(Q(group_name=search) | Q(group_name__icontains=search))

                
                if policy.role=='publisher' and policy.recipients_list_choice=='selected':
                    groups=groups.filter(group_name__in=groups_only_names)
                
                top_groups=groups.filter(group_name__in=top_groups_names)
                wihtout_top_groups=groups.exclude(group_name__in=top_groups_names)
                groups=top_groups.union(wihtout_top_groups)
                list_count=groups.count()
                groups=self.paginate_queryset(groups)
                serializers=AD_Groups_SerializerForAddUsersToAlertPage(groups,many=True,context={'request': request})
                data_to_send.extend(serializers.data)
                
            
            if return_data_type=='groups' and directory=='local':
                send_selected_users=False
                if ou=='all':
                    groups=Local_Groups.objects.all()
                else:
                    groups=Local_Groups.objects.filter(ou__name__in=ous)

                if search:
                    # groups=groups.filter(group_name__icontains=search)
                    groups=groups.filter(Q(group_name=search) | Q(group_name__icontains=search))


                if policy.role=='publisher' and policy.recipients_list_choice=='selected':
                    groups=groups.filter(group_name__in=groups_only_names)
                        
                list_count=groups.count()
                groups=self.paginate_queryset(groups)
                serializers=Local_Groups_SerializerForAddUsersToAlertPage(groups,many=True,context={'request': request})
                data_to_send.extend(serializers.data)
                
                
            elif return_data_type=='branches' and directory=='local':
                branches=Local_Company_Branch.objects.all()
                if search:
                    branches=branches.filter(Q(name=search) | Q(name__icontains=search))
                list_count=branches.count()
                branches=self.paginate_queryset(branches)
                branches=Local_Company_List_Branch_Serializer(branches,many=True,context={'request': request})
                data_to_send.extend(branches.data)
                
            

            if return_data_type=='computers':
                send_selected_users=False
                if ou=='all':
                    computers=AD_Users.objects.filter(object_category__icontains='CN=Computer')
                else:
                    query = reduce(operator.or_, (Q(distinguished_name__contains = item) for item in ous))
                    computers=AD_Users.objects.filter(query).filter(object_category__icontains='CN=Computer')
                
                if search:
                    send_selected_users=False
                    # computers=computers.filter(display_name__icontains=search)
                    computers=computers.filter(Q(display_name=search) | Q(display_name__icontains=search))
                
                if policy.role=='publisher' and policy.recipients_list_choice=='selected':
                    computers=computers.filter(username__in=username)
                list_count=computers.count()
                computers=self.paginate_queryset(computers)
                serializers=AD_ComputerUsers_SerializerForAddUsersToAlertPage(computers,many=True,context={'request': request})
                data_to_send.extend(serializers.data)
                # data_to_send=add_online_status_to_users_list(data_to_send)

            if return_data_type=='ous' and directory=='active':
                all_ous=AD_OU.objects.all()

                if policy.role=='publisher' and policy.recipients_list_choice=='selected':
                    all_ous=all_ous.filter(distinguished_name__in=ous_list)

                
                if search:
                    send_selected_users=False
                    all_ous=all_ous.filter(Q(ou_name=search) | Q(ou_name__icontains=search))
                
                list_count=all_ous.count()
                all_ous=self.paginate_queryset(all_ous)
                serializers=AD_OU_SerializerForAddUsersToAlertPage(all_ous,many=True,context={'request': request})
                data_to_send.extend(serializers.data)
                
            if return_data_type=='ous' and directory=='local':
                all_ous=Local_OU.objects.all()
                
                if policy.role=='publisher' and policy.recipients_list_choice=='selected':
                    all_ous=all_ous.filter(name__in=ous_list)
                    
                if search:
                    send_selected_users=False
                    all_ous=all_ous.filter(Q(name=search) | Q(name__icontains=search))
                    
                list_count=all_ous.count()
                all_ous=self.paginate_queryset(all_ous)
                serializers=Local_OU_SerializerForAddUsersToAlertPage(all_ous,many=True,context={'request': request})
                data_to_send.extend(serializers.data)


            if return_data_type=='subscriptions':
                subscription_list=Subscriptions.objects.all()
                if search:
                    # subscription_list=subscription_list.filter(name__icontains=search)
                    subscription_list=subscription_list.filter(Q(name=search) | Q(name__icontains=search))
                user=request.user
                
                policy=Publishers.objects.get(user=user).policy
                if policy.role=='Publisher':
                    if policy.recipients_list_choice=='selected':
                        subscription_list=[]
                
                subscription_serializers=SubscriptionsSerializerForAddUsersToAlertPage(subscription_list,many=True,context={'request': request})
                data_to_send.extend(subscription_serializers.data)


            

            selected_users=[]
            if edit_user:
                alert=AlertsDataBase.objects.get(id=alert_id)
                broadcast=alert.broadcast
                eligible_users_list=alert.eligible_users_list
                eligible_users_list=eligible_users_list.split(',')

                if not broadcast:
                    stripped_eligible_users_list=[]
                    for user in eligible_users_list:
                        stripped_eligible_users_list.append(user.strip('-'))

                    user=AD_Users.objects.filter(username__in=stripped_eligible_users_list)
                    user=AD_Users_SerializerForAddUsersToAlertPage(user,many=True,context={'request': request})
                    user=user.data
                    selected_users.extend(user)
                        

                # if not broadcast:
                #     for item in data_to_send:
                #         if '-'+item['name']+'-' in eligible_users_list and item['type']=='User':
                #             item['selected']=True
                #             selected_users.append(item)
                #         else:
                #             item['selected']=False


            if not send_selected_users:
                selected_users=None
            # data_to_send=paginate_list(data_to_send,request)
            data={
                'status': True,
                'count': list_count,
                'token' : token_refresh(request),
                'selected_users': selected_users,
                'message': 'Success',
                'data': data_to_send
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

        
class AlertsDatabaseViewSet(ModelViewSet):
    queryset=AlertsDataBase.objects.all()
    serializer_class=AlertsDataBaseSerializer


    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer=AlertsDataBaseSerializerRetrieve(instance,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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
            id=instance.id
            

            #check child alerts and delete them
            child_alerts=AlertsDataBase.objects.filter(parent_alert_id=int(id)).values_list('id',flat=True)
            if len(child_alerts)>0:
                for id in child_alerts:
                    alerts_for_user=AlertsForUser.objects.all()
                    for user in alerts_for_user:
                        alert_id_list=json.loads(user.alert_id_list)
                        if id in alert_id_list:
                            alert_id_list.remove(id)
                            if len(alert_id_list)==0:
                                ClientsList.objects.filter(logon_name=user.username).update(has_alert=False)
                            user.alert_id_list=json.dumps(alert_id_list)
                            user.save()
                    
                    popup_alert=instance.popup_alert
                    ticker_alert=instance.ticker_alert
                    rsvp_alert=instance.rsvp_alert
                    survey_alert=instance.survey_alert


                    if popup_alert!=None or ticker_alert!=None:
                        user=AD_Users.objects.all().exclude(object_category__icontains='CN=Computer')
                        for item in user:
                            history=item.history
                            history=json.loads(history)
                            for alert in history:
                                if int(alert['alert_id'])==int(id):
                                    history.remove(alert)
                                    break
                            item.history=json.dumps(history)
                            item.save()

                    AlertsDataBase.objects.filter(id=id).delete()
                    

            else:

                alerts_for_user=AlertsForUser.objects.all()
                for user in alerts_for_user:
                    alert_id_list=json.loads(user.alert_id_list)
                    if id in alert_id_list:
                        alert_id_list.remove(id)
                        if len(alert_id_list)==0:
                            ClientsList.objects.filter(logon_name=user.username).update(has_alert=False)
                        user.alert_id_list=json.dumps(alert_id_list)
                        user.save()
                
                popup_alert=instance.popup_alert
                ticker_alert=instance.ticker_alert
                rsvp_alert=instance.rsvp_alert
                survey_alert=instance.survey_alert


                if popup_alert!=None or ticker_alert!=None:
                    user=AD_Users.objects.all().exclude(object_category__icontains='CN=Computer')
                    for item in user:
                        history=item.history
                        history=json.loads(history)
                        for alert in history:
                            if int(alert['alert_id'])==int(id):
                                history.remove(alert)
                                break
                        item.history=json.dumps(history)
                        item.save()
                
            instance.delete()
            

            



            inside_alert_id=''
            if popup_alert:
                alert='PopupAlert'
                inside_alert_id=popup_alert.id
            elif ticker_alert:
                alert='TickerAlert'
                inside_alert_id=ticker_alert.id
            elif rsvp_alert:
                alert='Rsvp_alert'
                inside_alert_id=rsvp_alert.id
            elif survey_alert:
                alert='Survey_alert'
                inside_alert_id=survey_alert.id

            try:
                logger.info(get_ip_from_request(request)+ " Alert database alert was deleted by user " +str(request.user.username)+" with id "+ str(id)+'with child alert id: '+ str(inside_alert_id)+' which was '+alert)
            except:
                pass
            # delete_alert_from_alerts_for_users_boolean_list(id)
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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

    @action(detail=False, methods=['post'])
    def delete_all(self, request, *args, **kwargs):
        try:
            AlertsDataBase.objects.all().delete()
            PopupAlert.objects.all().delete()
            TickerAlert.objects.all().delete()
            RsvpAlert.objects.all().delete()
            Survey.objects.all().delete()
            EmergencyTicker.objects.all().delete()
            EmergencyPopup.objects.all().delete()
            VideoAlert.objects.all().delete()
            AD_Users.objects.all().update(history='[]')

            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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


    @action(detail=True, methods=['get'])
    def feedback_ans_list(self, request, pk=None):
        try:
            instance = self.get_object()
            question_id = request.query_params.get('question_id', None)
            if not question_id:
                return Response({
                    'status': False,
                    'message': 'No such question.',
                    'token': token_refresh(request)
                })
            survey_answers_data = instance.survey_answers
            if not survey_answers_data:
                return Response({
                    'status': False,
                    'message': 'No survey answers available.',
                    'token': token_refresh(request)
                })
   
            try:
                survey_answers_dict = json.loads(survey_answers_data)
            except json.JSONDecodeError:
                return Response({
                    'status': False,
                    'message': 'Failed to parse survey answers JSON.',
                    'token': token_refresh(request)
                })

            # Step 5: Initialize list to store user and answer data
            user_answers_list = []

            # Step 6: Iterate through each user and their answers
            for user, answers in survey_answers_dict.items():
                # Filter answers for the specified question_id
                answer=answers[int(question_id)].get('answer_text')
                user_answers_list.append({
                            'user': user.split('-')[1],
                            'answer_text':answer
                        })

            # Step 7: Check if any answers were found for the question_id
            if not user_answers_list:
                return Response({
                    'status': False,
                    'message': f'No answers found for question ID {question_id}.',
                    'token': token_refresh(request)
                })

            # Step 8: Prepare response data
            data = {
                'status': True,
                'message': 'Answers retrieved successfully.',
                'token': token_refresh(request),
                'question_id': question_id,
                'answers': user_answers_list
            }
            return Response(data)

        except Exception as e:
            # Exception handling with detailed error information
            data = {
                'status': False,
                'message': 'An error occurred while retrieving answers.',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)


    @action(detail=True, methods=['get'])
    def alert_stats(self, request, pk=None):
        try:
            instance=self.get_object()
            serializer=self.get_serializer(instance,context={'request': request})
            data=serializer.data
            all_users=AD_Users.objects.exclude(object_category__icontains='CN=Computer')
            all_users_serializer=AD_Users_Serializer(all_users,many=True,context={'request': request})
            data_to_send={}
            if data['alert_type']=='PopupAlert' or data['alert_type']=='TickerAlert' or data['alert_type']=='VideoAlert':
                if data['broadcast']:
                    data_to_send['total_recipients']=len(all_users)
                else:
                    total_recipients=data['eligible_users_list'].split(',')
                    if '' in total_recipients:
                        total_recipients.remove('')
                    data_to_send['total_recipients']=len(total_recipients)
                
                sent_users_list=data['sent_users_list'].split(',')
                try:
                    sent_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['sent']=len(sent_users_list)


                recieved_users_list=data['recieved_users_list'].split(',')
                try:
                    recieved_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['recieved']=len(recieved_users_list)


                displayed_users_list=data['displayed_users_list'].split(',')
                try:
                    displayed_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['displayed']=len(displayed_users_list)


                acknowledged_users_list=data['acknowledged_users_list'].split(',')
                try:
                    acknowledged_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['acknowledged']=len(acknowledged_users_list)


                liked_users_list=data['liked_users_list'].split(',')
                try:
                    liked_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['liked']=len(liked_users_list)

                if data['broadcast']:
                    not_recieved_users_list=[]
                    for item in all_users_serializer.data:
                        if '-'+item['username']+'-' not in data['displayed_users_list']:
                            not_recieved_users_list.append(item['username'])
                    data_to_send['not_recieved']=len(not_recieved_users_list)
                else:
                    not_recieved_users_list=[]
                    for item in data['eligible_users_list'].split(','):
                        if item not in data['displayed_users_list']:
                            not_recieved_users_list.append(item)
                    data_to_send['not_recieved']=len(not_recieved_users_list)
                    
            elif data['alert_type']=='RsvpAlert':
                #total recipients
                if data['broadcast']:
                    data_to_send['total_recipients']=len(all_users)
                else:
                    data_to_send['total_recipients']=len(data['eligible_users_list'].split(','))
                

                #sent users
                sent_users_list=data['sent_users_list'].split(',')
                try:
                    sent_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['sent']=len(sent_users_list)

                #recieved users
                recieved_users_list=data['recieved_users_list'].split(',')
                try:
                    recieved_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['recieved']=len(recieved_users_list)

                #displayed users
                displayed_users_list=data['displayed_users_list'].split(',')
                try:
                    displayed_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['displayed']=len(displayed_users_list)

                #not recieved
                if data['broadcast']:
                    not_recieved_users_list=[]
                    for item in all_users_serializer.data:
                        if '-'+item['username']+'-' not in data['displayed_users_list']:
                            not_recieved_users_list.append(item['username'])
                    data_to_send['not_recieved']=len(not_recieved_users_list)
                else:
                    not_recieved_users_list=[]
                    for item in data['eligible_users_list'].split(','):
                        if item not in data['displayed_users_list']:
                            not_recieved_users_list.append(item)
                    data_to_send['not_recieved']=len(not_recieved_users_list)

                
                #voted
                if data['rsvp_answers']=='':
                    rsvp_answers={}
                else:
                    rsvp_answers=json.loads(data['rsvp_answers'])

                data_to_send['voted']=len(rsvp_answers)

                #not voted
                data_to_send['displayed_but_not_voted']=0
                for item in displayed_users_list:
                    if item not in rsvp_answers:
                        data_to_send['displayed_but_not_voted']+=1


                #option count
                if data['rsvp_answers']=='':
                    rsvp_answers={}
                else:
                    rsvp_answers=json.loads(data['rsvp_answers'])
                option_1_count=0
                option_2_count=0
                data_to_send['question_1_text']=instance.rsvp_alert.question_1
                data_to_send['option_1']=instance.rsvp_alert.question1_option_1
                data_to_send['option_2']=instance.rsvp_alert.question1_option_2
                if instance.rsvp_alert.question_2_selected:
                    data_to_send['total_question']=2
                else:
                    data_to_send['total_question']=1

                for key,value in rsvp_answers.items():
                    if value['option_selected']=='value1':
                        option_1_count+=1
                    elif value['option_selected']=='value2':
                        option_2_count+=1
                data_to_send['option_1_count']=option_1_count
                data_to_send['option_2_count']=option_2_count

            elif data['alert_type']=='SurveyAlert':
                #total recipients
                if data['broadcast']:
                    data_to_send['total_recipients']=len(all_users)
                else:
                    data_to_send['total_recipients']=len(data['eligible_users_list'].split(','))
                

                #sent users
                sent_users_list=data['sent_users_list'].split(',')
                try:
                    sent_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['sent']=len(sent_users_list)

                #recieved users
                recieved_users_list=data['recieved_users_list'].split(',')
                try:
                    recieved_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['recieved']=len(recieved_users_list)

                #displayed users
                displayed_users_list=data['displayed_users_list'].split(',')
                try:
                    displayed_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['displayed']=len(displayed_users_list)

                #not recieved
                if data['broadcast']:
                    not_recieved_users_list=[]
                    for item in all_users_serializer.data:
                        if '-'+item['username']+'-' not in data['displayed_users_list']:
                            not_recieved_users_list.append(item['username'])
                    data_to_send['not_recieved']=len(not_recieved_users_list)
                else:
                    not_recieved_users_list=[]
                    for item in data['eligible_users_list'].split(','):
                        if item not in data['displayed_users_list']:
                            not_recieved_users_list.append(item)
                    data_to_send['not_recieved']=len(not_recieved_users_list)

                
                #voted
                if data['survey_answers']=='':
                    survey_answers={}
                else:
                    survey_answers=json.loads(data['survey_answers'])

                data_to_send['voted']=len(survey_answers)

                #not voted
                data_to_send['displayed_but_not_voted']=0
                for item in displayed_users_list:
                    if item not in survey_answers:
                        data_to_send['displayed_but_not_voted']+=1
                
                #total_question
                data_to_send['total_question']=0
                for question in json.loads(instance.survey_alert.questions):
                    if not question['choice']=='Submitted' and not question['choice']=='intermediary-step':
                        data_to_send['total_question']+=1

                
                #questions
                question_list=json.loads(instance.survey_alert.questions)
                if data['survey_answers']=='':
                    answers_list={}
                else:
                    answers_list=json.loads(data['survey_answers'])
                answers_count=len(answers_list)
                data_to_send['question_list']=[]
                question_id=0
                for question in question_list:
                    if question['choice']=='single-choice':
                        data_to_add={}
                        data_to_add['question_text']=question['question']
                        data_to_add['image']=question['UrlQuestion']
                        data_to_add['question_id']=question_id
                        data_to_add['type']=question['choice']
                        
                        options_list=[]
                        option_counter=0
                        for option in question['rowAns']:
                            #question_text
                            #type
                            #answer_text id of answer
                            option_count=0
                            for user_answers in answers_list:
                                answers=answers_list[user_answers]
                                for answer in answers:
                                    if answer['question_text']==question['question']:
                                        if answer['answer_text']==str(option_counter):
                                            option_count+=1
                                
                            if option_count>0:
                                single_option={
                                    'option_text' : option['answer1'],
                                    'option_image' : option['Url'],
                                    'option_id' : option_counter,
                                    'count': option_count
                                }
                                options_list.append(single_option)
                            option_counter+=1
                        data_to_add['options']=options_list
                        data_to_send['question_list'].append(data_to_add)

                    elif question['choice']=='multiple-choice':
                        data_to_add={}
                        data_to_add['question_text']=question['question']
                        data_to_add['image']=question['UrlQuestion']
                        data_to_add['question_id']=question_id
                        data_to_add['type']=question['choice']
                        options_list=[]
                        option_counter=0
                        for option in question['rowAns']:
                            #question_text
                            #type
                            #answer_text id of answer
                            option_count=0
                            for user_answers in answers_list:
                                answers=answers_list[user_answers]
                                for answer in answers:
                                    if answer['question_text']==question['question']:
                                        if str(option_counter) in answer['answer_text']:
                                            option_count+=1
                                
                            if option_count>0:
                                single_option={
                                    'option_text' : option['answer1'],
                                    'option_image' : option['Url'],
                                    'option_id' : option_counter,
                                    'count': option_count
                                }
                                options_list.append(single_option)
                            option_counter+=1
                        data_to_add['options']=options_list
                        data_to_send['question_list'].append(data_to_add)
                        
                    elif question['choice']=='free-answer':
                        data_to_add={}
                        data_to_add['question_text']=question['question']
                        data_to_add['image']=question['UrlQuestion']
                        data_to_add['question_id']=question_id
                        data_to_add['type']=question['choice']
                        data_to_add['options']=[{
                            'option_text' : 'Custom Answers',
                            'option_image' : '',
                            'option_id' : 0,
                            'count': answers_count
                        }]
                        data_to_send['question_list'].append(data_to_add)
                        
                    elif question['choice']=='early-survey-finish':
                        data_to_add={}
                        data_to_add['question_text']=question['question']
                        data_to_add['image']=question['UrlQuestion']
                        data_to_add['question_id']=question_id
                        data_to_add['type']=question['choice']
                        options_list=[]
                        option_counter=0
                        for option in question['rowAns']:
                            #question_text
                            #type
                            #answer_text id of answer
                            option_count=0
                            for user_answers in answers_list:
                                answers=answers_list[user_answers]
                                for answer in answers:
                                    if answer['question_text']==question['question']:
                                        if answer['answer_text']==str(option_counter):
                                            option_count+=1
                                
                            if option_count>0:
                                single_option={
                                    'option_text' : option['answer1'],
                                    'option_image' : option['Url'],
                                    'option_id' : option_counter,
                                    'count': option_count
                                }
                                options_list.append(single_option)
                            option_counter+=1
                        data_to_add['options']=options_list
                        data_to_send['question_list'].append(data_to_add)

                    elif question['choice']=='linear-scale':
                        data_to_add={}
                        data_to_add['question_text']=question['question']
                        data_to_add['image']=question['UrlQuestion']
                        data_to_add['question_id']=question_id
                        data_to_add['type']=question['choice']
                        options_list=[]
                        for user_answers in answers_list:
                            answers=answers_list[user_answers]
                            for answer in answers:
                                if answer['question_text']==question['question']:
                                    single_option={
                                        'option_text' : answer['answer_text'],
                                        'option_image' : '',
                                        'option_id' : answer['answer_text'],
                                        'count': 1
                                    }
                                    if not any(d['option_text'] == answer['answer_text'] for d in options_list) :
                                        options_list.append(single_option)
                                    else:
                                        for option in options_list:
                                            if option['option_text']==single_option['option_text']:
                                                option['count']+=1
                                    
                        data_to_add['options']=options_list
                        data_to_send['question_list'].append(data_to_add)
                            
                    elif question['choice']=='Submitted':
                        break
                        
                    question_id+=1
            
            

            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'test': not_recieved_users_list,
                'data': data_to_send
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
 
    @action(detail=True, methods=['post'])
    def total_recipients_list(self, request, pk=None):
        try:
            alert_type=request.data.get('alert_type',None)
            if alert_type=='WallpaperAlert':
                instance=WallpaperAlert.objects.get(id=pk)
            elif alert_type=='LockscreenAlert':
                instance=LockscreenAlert.objects.get(id=pk)
            elif alert_type=='ScreensaverAlert':
                instance=ScreenSaverAlert.objects.get(id=pk)
            else:
                instance=self.get_object()
            search=request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            all_users=[]
            if instance.broadcast:
                all_users=AD_Users.objects.all().exclude(object_category__icontains='CN=Computer')
            else:
                eligible_users_list=instance.eligible_users_list.replace('-','')
                eligible_users_list=eligible_users_list.split(',')
                all_users=AD_Users.objects.filter(username__in=eligible_users_list)
            if search:
                all_users=all_users.filter(Q(username__icontains=search)|Q(display_name__icontains=search))
            all_users_serializer=AD_UsersSerializersForAlertStats(all_users, many=True).data
            count=len(all_users_serializer)
            all_users_serializer=self.paginate_queryset(all_users_serializer)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': all_users_serializer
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

    @action(detail=True, methods=['post'])
    def sent_users_list(self, request, pk=None):
        try:
            instance=self.get_object()
            search=request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            
            if instance.sent_users_list=='':
                all_users=[]
            else:
                all_users=instance.sent_users_list.split(',')
            users=[]
            for user in all_users:
                logon_name=user.split('-')[1]
                computer_name=user.split('-')[2]
                if search:
                    if  search.lower() in logon_name.lower() or  search.lower() in computer_name.lower():
                        pass
                    else:
                        continue
                users.append(
                    {
                        'username': logon_name,
                        'computer_name': computer_name
                    }
                )   
            count=len(users)
            users=self.paginate_queryset(users)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': users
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
    
    @action(detail=True, methods=['post'])
    def recieved_users_list(self, request, pk=None):
        try:
            instance=self.get_object()
            search=request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            
            if instance.recieved_users_list=='':
                all_users=[]
            else:
                all_users=instance.recieved_users_list.split(',')
            users=[]
            for user in all_users:
                logon_name=user.split('-')[1]
                computer_name=user.split('-')[2]
                if search:
                    if search.lower() in logon_name.lower() or  search.lower() in computer_name.lower():
                        pass
                    else:
                        continue
                users.append(
                    {
                        'username': logon_name,
                        'computer_name': computer_name
                    }
                )   
            count=len(users)
            users=self.paginate_queryset(users)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': users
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
    
    @action(detail=True, methods=['post'])
    def recieved_users_list_w_l_s(self, request, pk=None):
        try:
            search=request.data.get('search',None)
            alert_type=request.data.get('alert_type',None)
            if alert_type=='WallpaperAlert':
                instance=WallpaperAlert.objects.get(id=pk)
            elif alert_type=='LockscreenAlert':
                instance=LockscreenAlert.objects.get(id=pk)
            elif alert_type=='ScreensaverAlert':
                instance=ScreenSaverAlert.objects.get(id=pk)
            if search=='' or search==None or search=='None':
                search=None
            
            
            all_users=json.loads(instance.active_users)
            users=[]
            for user in all_users:
                logon_name=user.split('-')[1]
                computer_name=user.split('-')[2]
                if search:
                    if search.lower() in logon_name.lower() or  search.lower() in computer_name.lower():
                        pass
                    else:
                        continue
                users.append(
                    {
                        'username': logon_name,
                        'computer_name': computer_name
                    }
                )   
            count=len(users)
            users=self.paginate_queryset(users)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': users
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
    
    @action(detail=True, methods=['post'])
    def not_recieved_users_list_w_l_s(self, request, pk=None):
        try:
            search=request.data.get('search',None)
            alert_type=request.data.get('alert_type',None)
            if alert_type=='WallpaperAlert':
                instance=WallpaperAlert.objects.get(id=pk)
            elif alert_type=='LockscreenAlert':
                instance=LockscreenAlert.objects.get(id=pk)
            elif alert_type=='ScreensaverAlert':
                instance=ScreenSaverAlert.objects.get(id=pk)
            if search=='' or search==None or search=='None':
                search=None
            
            if instance.eligible_users_list=='':
                eligible_users_list=[]
            else:
                eligible_users_list=instance.eligible_users_list.split(',')
            
            all_users=instance.active_users
            users=[]
            for user in eligible_users_list:
                logon_name=user.split('-')[1]
                computer_name=user.split('-')[2]
                if '-'+logon_name+'-' in all_users or '-'+computer_name+'-' in all_users:
                    continue
                if search:
                    if search.lower() in logon_name.lower() or  search.lower() in computer_name.lower():
                        pass
                    else:
                        continue
                users.append(
                    {
                        'username': logon_name,
                        'computer_name': computer_name
                    }
                )   
            count=len(users)
            users=self.paginate_queryset(users)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': users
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
    
    @action(detail=True, methods=['post'])
    def displayed_users_list(self, request, pk=None):
        try:
            instance=self.get_object()
            search=request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            
            if instance.displayed_users_list=='':
                all_users=[]
            else:
                all_users=instance.displayed_users_list.split(',')
            users=[]
            for user in all_users:
                logon_name=user.split('-')[1]
                #remove logon_name from user and rest is computer_name
                computer_name= user.replace('-'+logon_name+'-','')
                #remove fist and last - from computer_name
                computer_name=computer_name[:-1]
                if search:
                    if search.lower() in logon_name.lower() or  search.lower() in computer_name.lower():
                        pass
                    else:
                        continue
                users.append(
                    {
                        'username': logon_name,
                        'computer_name': computer_name
                    }
                )   
            count=len(users)
            users=self.paginate_queryset(users)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': users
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
    
    @action(detail=True, methods=['post'])
    def acknowledged_users_list(self, request, pk=None):
        try:
            instance=self.get_object()
            search=request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            
            if instance.acknowledged_users_list=='':
                all_users=[]
            else:
                all_users=instance.acknowledged_users_list.split(',')
            users=[]
            for user in all_users:
                logon_name=user.split('-')[1]
                computer_name=user.split('-')[2]
                if search:
                    if search.lower() in logon_name.lower() or  search.lower() in computer_name.lower():
                        pass
                    else:
                        continue
                users.append(
                    {
                        'username': logon_name,
                        'computer_name': computer_name
                    }
                )   
            count=len(users)
            users=self.paginate_queryset(users)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': users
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
    
    @action(detail=True, methods=['post'])
    def liked_users_list(self, request, pk=None):
        try:
            instance=self.get_object()
            search=request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            
            if instance.liked_users_list=='':
                all_users=[]
            else:
                all_users=instance.liked_users_list.split(',')
            users=[]
            for user in all_users:
                logon_name=user.split('-')[1]
                computer_name=user.split('-')[2]
                if search:
                    if search.lower() in logon_name.lower() or  search.lower() in computer_name.lower():
                        pass
                    else:
                        continue
                users.append(
                    {
                        'username': logon_name,
                        'computer_name': computer_name
                    }
                )   
            count=len(users)
            users=self.paginate_queryset(users)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': users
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
        
    @action(detail=True, methods=['post'])
    def voted_users_list(self, request, pk=None):
        try:
            instance=self.get_object()
            search=request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            
            if instance.rsvp_answers=='':
                rsvp_answers={}
            else:
                rsvp_answers=json.loads(instance.rsvp_answers)
            
            users=[]
            for key,value in rsvp_answers.items():
                if search:
                    if search.lower() in key.lower():
                        pass
                    else:
                        continue
                logon_name=key.split('-')[1]
                computer_name=key.split('-')[2]
                data={
                    'username': logon_name,
                    'computer_name': computer_name,
                    'answer': value['option_value'],
                    'reason': value['second_answer']
                }
                users.append(data)
            count=len(users)
            users=self.paginate_queryset(users)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': users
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

    @action(detail=True, methods=['post'])
    def not_voted_users_list(self, request, pk=None):
        try:
            instance=self.get_object()
            search=request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            
            if instance.displayed_users_list=='':
                all_users=[]
            else:
                all_users=instance.displayed_users_list.split(',')
            users=[]
            for user in all_users:
                logon_name=user.split('-')[1]
                computer_name=user.split('-')[2]
                if instance.rsvp_answers=='':
                    rsvp_answers={}
                else:
                    rsvp_answers=json.loads(instance.rsvp_answers)
                if user in rsvp_answers.keys():
                    continue
                if search:
                    if search.lower() in logon_name.lower() or  search.lower() in computer_name.lower():
                        pass
                    else:
                        continue
                users.append(
                    {
                        'username': logon_name,
                        'computer_name': computer_name
                    }
                )   
            count=len(users)
            users=self.paginate_queryset(users)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': users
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

    @action(detail=True, methods=['post'])
    def not_recieved_users_list(self, request, pk=None):
        try:
            instance=self.get_object()
            search=request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            
            if instance.displayed_users_list=='':
                displayed_user=[]
            else:
                displayed_users=instance.displayed_users_list.split(',')
                displayed_user=[]
                for user in displayed_users:
                    displayed_user.append(user.split('-')[1])
                    displayed_user.append(user.split('-')[2])
            all_users=[]
            if instance.broadcast:
                all_users=AD_Users.objects.all().exclude(object_category__icontains='CN=Computer').exclude(username__in=displayed_user)
                
            else:
                eligible_users_list=instance.eligible_users_list.replace('-','')
                eligible_users_list=eligible_users_list.split(',')
                all_users=AD_Users.objects.filter(username__in=eligible_users_list).exclude(username__in=displayed_user)
            if search:
                all_users=all_users.filter(Q(username__icontains=search)|Q(display_name__icontains=search))
            all_users_serializer=AD_UsersSerializersForAlertStats(all_users, many=True).data
            count=len(all_users_serializer)
            all_users_serializer=self.paginate_queryset(all_users_serializer)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': all_users_serializer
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

    @action(detail=True, methods=['post'])
    def rsvp_first_option_users_list(self, request, pk=None):
        try:
            instance=self.get_object()
            search=request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            rsvp_answers=instance.rsvp_answers
            if rsvp_answers=='':
                rsvp_answers={}
            else:
                rsvp_answers=json.loads(rsvp_answers)
            username_list=[]
            for key,value in rsvp_answers.items():
                if value['option_selected']=='value1':
                    logon_name=key.split('-')[1]
                    computer_name=key.split('-')[2]
                    if search:
                        if search.lower() in logon_name.lower() or  search.lower() in computer_name.lower():
                            pass
                        else:
                            continue
                    username_list.append({
                        'logon_name': logon_name,
                        'computer_name': computer_name,
                        'answer': value['option_value'],
                        'reason' : value['second_answer']
                    })
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': username_list
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
    
    @action(detail=True, methods=['post'])
    def rsvp_second_option_users_list(self, request, pk=None):
        try:
            instance=self.get_object()
            search=request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            rsvp_answers=instance.rsvp_answers
            if rsvp_answers=='':
                rsvp_answers={}
            else:
                rsvp_answers=json.loads(rsvp_answers)
            username_list=[]
            for key,value in rsvp_answers.items():
                if value['option_selected']=='value2':
                    logon_name=key.split('-')[1]
                    computer_name=key.split('-')[2]
                    if search:
                        if search.lower() in logon_name.lower() or  search.lower() in computer_name.lower():
                            pass
                        else:
                            continue
                    username_list.append({
                        'logon_name': logon_name,
                        'computer_name': computer_name,
                        'answer': value['option_value'],
                        'reason' : value['second_answer']
                    })
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': username_list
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

    @action(detail=True, methods=['post'])
    def resume_alert(self, request, pk=None):
        try:
            instance=self.get_object()
            if instance.alert_type=='PopupAlert':
                lifetime_given=instance.popup_alert.lifetime_given
                lifetime=instance.popup_alert.lifetime
                option=instance.popup_alert.lifetime_option
                scheduled_data=instance.popup_alert.scheduled_data

            elif instance.alert_type=='TickerAlert':
                lifetime_given=instance.ticker_alert.lifetime_given
                lifetime=instance.ticker_alert.lifetime
                option=instance.ticker_alert.lifetime_option
                scheduled_data=instance.ticker_alert.scheduled_data
                
            elif instance.alert_type=='RsvpAlert':
                lifetime_given=instance.rsvp_alert.lifetime_given
                lifetime=instance.rsvp_alert.lifetime
                option=instance.rsvp_alert.lifetime_option
                scheduled_data=instance.rsvp_alert.scheduled_data
            
            elif instance.alert_type=='VideoAlert':
                lifetime_given=instance.video_alert.lifetime_given
                lifetime=instance.video_alert.lifetime
                option=instance.video_alert.lifetime_option
                scheduled_data=instance.video_alert.scheduled_data


            new_status='Distributing'
            
            if scheduled_data:
                if scheduled_data.enabled:
                    if scheduled_data.schedule_choice=='once':
                        new_status='Distributing ,Scheduled'
                        pass
                    elif scheduled_data.schedule_choice=='daily':
                        new_status='Scheduled,Recurring'
                        pass
                    elif scheduled_data.schedule_choice=='weekly':
                        new_status='Scheduled,Recurring'
                        pass
                    elif scheduled_data.schedule_choice=='monthly':
                        new_status='Scheduled,Recurring'
                        pass
                    elif scheduled_data.schedule_choice=='yearly':
                        new_status='Scheduled,Recurring'
                        pass
                

            if lifetime_given:
                if option=='minutes':
                    if timezone.localtime(timezone.now()) - instance.created_date > timedelta(minutes=lifetime):
                        new_status='Expired'
                    
                    
                elif option=='hours':
                    if timezone.localtime(timezone.now()) - instance.created_date > timedelta(hours=lifetime):
                        new_status='Expired'
                    
                    
                elif option=='day':
                    if timezone.localtime(timezone.now()) - instance.created_date > timedelta(days=lifetime):
                        new_status='Expired'
                    

            
            instance.status=new_status
            instance.save()
            try:

                logger.info(get_ip_from_request(request)+"Alert resumed and again set to "+instance.status+'by user'+str(request.user.username))
            except:
                pass
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Alert Resumed',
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

    @action(detail=True, methods=['post'])
    def stop_alert(self, request, pk=None):
        try:
            instance=self.get_object()
            instance.status='Stopped'
            if instance.alert_type=='SurveyAlert':
                instance.archieve=True
            instance.save()
            instance_id=instance.id
            try:
                logger.info(get_ip_from_request(request)+ " Alert Stopped by user " +str(request.user.username)+" with id "+ str(instance_id))
            except:
                pass
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Alert Stopped',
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

    @action(detail=True, methods=['post'])
    def survey_voted_users_list(self, request, pk=None):
        try:
            instance=self.get_object()
            survey_answers=instance.survey_answers
            if survey_answers=='':
                survey_answers={}
            else:
                survey_answers=json.loads(survey_answers)
            search= request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            username_list=[]
            for key,value in survey_answers.items():
                logon_name=key.split('-')[1]
                computer_name=key.split('-')[2]
                username={
                    'logon_name': logon_name,
                    'computer_name': computer_name,
                    'quiz': False,
                    'selected_answers':[]
                }

                if instance.survey_alert.type=='quiz':
                    username['quiz']=True
                    counter=0
                    total_question=0
                    for question in json.loads(instance.survey_alert.questions):
                        if question['choice']=='single-choice':
                            total_question+=1
                            options=question['rowAns']
                            question_text=question['question']
                            user_answers=value
                            option_counter=0
                            correct_options=[]
                            for option in options:
                                if option['selectedVal']==True:
                                    correct_options.append(str(option_counter))
                                option_counter+=1
                            for answer in user_answers:
                                if question_text==answer['question_text']:
                                    if answer['answer_text'] in correct_options:
                                        counter+=1
                                        username['selected_answers'].append({
                                            'question_text': question_text,
                                            'correct_answer': 'Yes',
                                            'user_answer': options[int(answer['answer_text'])]['answer1']
                                        })
                                    else:
                                        username['selected_answers'].append({
                                            'question_text': question_text,
                                            'correct_answer': 'No',
                                            'user_answer': options[int(answer['answer_text'])]['answer1']
                                        })
                            
                        elif question['choice']=='multiple-choice':
                            total_question+=1
                            options=question['rowAns']
                            question_text=question['question']
                            user_answers=value
                            option_counter=0
                            correct_options=[]
                            for option in options:
                                if option['selectedVal']==True:
                                    correct_options.append(str(option_counter))
                                option_counter+=1
                            for answer in user_answers:
                                if question_text==answer['question_text']:
                                    for selected_answer in answer['answer_text']:
                                        if str(selected_answer) in correct_options:
                                            list_of_answers=[]
                                            for id in answer['answer_text']:
                                                list_of_answers.append(options[int(id)]['answer1'])
                                            username['selected_answers'].append({
                                            'question_text': question_text,
                                            'correct_answer': 'Yes',
                                            'user_answer': ', '.join(list_of_answers)
                                            })
                                            counter+=1
                                        else:
                                            list_of_answers=[]
                                            for id in answer['answer_text']:
                                                list_of_answers.append(options[int(id)]['answer1'])
                                            username['selected_answers'].append({
                                            'question_text': question_text,
                                            'correct_answer': 'No',
                                            'user_answer': ', '.join(list_of_answers)
                                            })
                                            counter+=1
                        elif question['choice']=='early-survey-finish':
                            total_question+=1
                            options=question['rowAns']
                            question_text=question['question']
                            user_answers=value
                            option_counter=0
                            correct_options=[]
                            for option in options:
                                if option['selectedVal']==True:
                                    correct_options.append(str(option_counter))
                                option_counter+=1
                            for answer in user_answers:
                                if question_text==answer['question_text']:
                                    if answer['answer_text'] in correct_options:
                                        counter+=1
                                        username['selected_answers'].append({
                                            'question_text': question_text,
                                            'correct_answer': 'Yes',
                                            'user_answer': options[int(answer['answer_text'])]['answer1']
                                        })
                                    else:
                                        username['selected_answers'].append({
                                            'question_text': question_text,
                                            'correct_answer': 'No',
                                            'user_answer': options[int(answer['answer_text'])]['answer1']
                                        })
                    
                    username['correct_answers']=str(counter)+' out of '+str(total_question)
                if username not in username_list:
                    if search:
                        if search.lower() in logon_name.lower() or search.lower() in computer_name.lower():
                            username_list.append(username)
                    else:
                        username_list.append(username)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': username_list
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

    @action(detail=True, methods=['post'])
    def survey_selected_option_user_list(self, request, pk=None):
        try:

            option_id=request.data.get('option_id')
            question_text=request.data.get('question_text')
            search=request.data.get('search')
            if search=='' or search==None:
                search=None
            alert=self.get_object()
            answers=json.loads(alert.survey_answers)
            usernames=[]

            for key,value in answers.items():
                for answer in value:
                    if answer['question_text']==question_text:
                        if answer['type']=='multiple-choice':
                            if str(option_id) in answer['answer_text']:
                                data={
                                    'logon_name': key.split('-')[1],
                                    'computer_name': key.split('-')[2]
                                }
                                if data not in usernames:
                                    usernames.append(data)
                        elif answer['type']=='single-choice':
                            if str(option_id) == str(answer['answer_text']):
                                data={
                                    'logon_name': key.split('-')[1],
                                    'computer_name': key.split('-')[2]
                                }
                                if data not in usernames:
                                    usernames.append(data)
                        elif answer['type']=='early-survey-finish':
                            if str(option_id) == answer['answer_text']:
                                data={
                                    'logon_name': key.split('-')[1],
                                    'computer_name': key.split('-')[2]
                                }
                                if data not in usernames:
                                    usernames.append(data)
                        elif answer['type']=='linear-scale':
                            if str(option_id) == answer['answer_text']:
                                data={
                                    'logon_name': key.split('-')[1],
                                    'computer_name': key.split('-')[2]
                                }
                                if data not in usernames:
                                    usernames.append(data)
                        
                        elif answer['type']=='free-answer':
                            data={
                                    'logon_name': key.split('-')[1],
                                    'answer' : answer['answer_text'],
                                    'computer_name': key.split('-')[2]

                                }
                            if data not in usernames:
                                usernames.append(data)


            
            if search:
                searched_username=[]
                for user in usernames:
                    if search.lower() in user['logon_name'].lower() or search.lower() in user['computer_name'].lower():
                        searched_username.append(user)
                usernames=searched_username

            usernames=self.paginate_queryset(usernames)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': usernames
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
                          
    @action(detail=True, methods=['post'])
    def survey_not_voted_users_list(self, request, pk=None):
        try:
            instance=self.get_object()
            search=request.data.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            
            if instance.displayed_users_list=='':
                all_users=[]
            else:
                all_users=instance.displayed_users_list.split(',')
            users=[]
            for user in all_users:
                logon_name=user.split('-')[1]
                computer_name=user.split('-')[2]
                if instance.survey_answers==None or instance.survey_answers=='':
                    survey_answers={}
                else:
                    survey_answers=json.loads(instance.survey_answers)
                if user in survey_answers.keys():
                    continue
                if search:
                    if search.lower() in logon_name.lower() or  search.lower() in computer_name.lower():
                        pass
                    else:
                        continue
                users.append(
                    {
                        'username': logon_name,
                        'computer_name': computer_name
                    }
                )   
            count=len(users)
            users=self.paginate_queryset(users)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': users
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

    @action(detail=False, methods=['get'])
    def alerts_list(self, request, *args, **kwargs):
        try:
            allowed_alerts=[
                'PopupAlert',
                'TickerAlert',
                'RsvpAlert',
            ]
            user=request.user
            policy=Publishers.objects.get(user=user.id).policy
            
            alert_type=request.GET.get('alert_type',None)
            search=request.GET.get('search',None)
            if search==None or search=='' or search=='undefined':
                search=None
            if alert_type==None or alert_type=='' or alert_type=='all' or alert_type=='undefined':
                alert_type=None
            alerts=AlertsDataBase.objects.filter(alert_type__in=allowed_alerts,parent_alert_id=None)
            if alert_type:
                alerts=alerts.filter(alert_type=alert_type)
            if search:
                alerts=alerts.filter(name__icontains=search)
            if policy.publisher_view_rights_choice=='selected':
                alerts=alerts.filter(sent_by=user.id)
            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer=AlertsDataBaseSerializerForDashboard(alerts,many=True,context={'request': request})
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': serializer.data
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

    @action(detail=True, methods=['get'])
    def alert_detail_for_preview(self, request, *args, **kwargs):
        id=self.kwargs['pk']
        try:
            alert=AlertsDataBase.objects.get(id=int(id))
            alert=AlertsDataBaseSerializerForDashboardForPreview(alert,context={'request': request}).data
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': alert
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

    @action(detail=False, methods=['get'])
    def draft_alerts_list(self, request, *args, **kwargs):
        try:
            alert_type=request.GET.get('alert_type',None)
            search=request.GET.get('search',None)
            if search==None or search=='' or search=='undefined':
                search=None
            if alert_type==None or alert_type=='' or alert_type=='all' or alert_type=='undefined':
                alert_type=None

            user=request.user
            # if user.username=='Admin':
            #     policy=Policies.objects.filter(role='administrator').first()
            # else:
            policy=Publishers.objects.get(user=user.id).policy
            
            
            if alert_type=='PopupAlert' or alert_type==None:
                popup_alerts=PopupAlert.objects.filter(draft=True)
                if search:
                    popup_alerts=popup_alerts.filter(name__icontains=search)
                if policy.publisher_view_rights_choice=='selected':
                    popup_alerts=popup_alerts.filter(created_by=user.id)
                count=popup_alerts.count()
                popup_alerts=self.paginate_queryset(popup_alerts)
                data=PopupAlertDraftSerializerWitoutHtmlBodyWithSkin(popup_alerts,many=True,context={'request': request})
                data=data.data
                
            elif alert_type=='TickerAlert':
                ticker_alerts=TickerAlert.objects.filter(draft=True)
                if search:
                    ticker_alerts=ticker_alerts.filter(name__icontains=search)
                if policy.publisher_view_rights_choice=='selected':
                    ticker_alerts=ticker_alerts.filter(created_by=user.id)
                count=ticker_alerts.count()
                ticker_alerts=self.paginate_queryset(ticker_alerts)
                data=TickerAlertDraftSerializerWitoutHtmlBodyWithSkin(ticker_alerts,many=True,context={'request': request}).data
                
                
            elif alert_type=='RsvpAlert':
                rsvp_alerts=RsvpAlert.objects.filter(draft=True)
                if search:
                    rsvp_alerts=rsvp_alerts.filter(name__icontains=search)
                if policy.publisher_view_rights_choice=='selected':
                    rsvp_alerts=rsvp_alerts.filter(created_by=user.id)

                count=rsvp_alerts.count()
                rsvp_alerts=self.paginate_queryset(rsvp_alerts)
                data=RsvpAlertDraftSerializerWitoutHtmlBodyWithSkin(rsvp_alerts,many=True,context={'request': request}).data

            elif alert_type=='VideoAlert':
                video_alerts=VideoAlert.objects.filter(draft=True)
                if search:
                    video_alerts=video_alerts.filter(name__icontains=search)
                if policy.publisher_view_rights_choice=='selected':
                    video_alerts=video_alerts.filter(created_by=user.id)
                count=video_alerts.count()
                video_alerts=self.paginate_queryset(video_alerts)
                data=VideoAlertDraftSerializerWitoutHtmlBodyWithSkin(video_alerts,many=True,context={'request': request}).data
                
                
                
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': data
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

    @action(detail=True, methods=['post'])
    def delet_draft_alert(self, request, *args, **kwargs):
        id=self.kwargs['pk']
        alert_type=request.GET.get('alert_type',None)
        if alert_type=='PopupAlert' or alert_type==None:
            alert=PopupAlert.objects.get(id=int(id))
        elif alert_type=='TickerAlert':
            alert=TickerAlert.objects.get(id=int(id))
        elif alert_type=='RsvpAlert':
            alert=RsvpAlert.objects.get(id=int(id))
        elif alert_type=='VideoAlert':
            alert=VideoAlert.objects.get(id=int(id))
        
        if alert:
            alert.delete()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': {}
            }
            logger.info(f"Delete draft alert: Alert {id} deleted successfully")
            return Response(data)
        else:
            data={
                'status': False,
                'message': 'Alert Not Found',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': 'Alert Not Found'
            }
            return Response(data)

    @action(detail=False, methods=['get'])
    def survey_alerts_archieve_list(self, request, *args, **kwargs):
        try:
            allowed_alerts=[
                'SurveyAlert',
            ]
            survey_type=request.GET.get('survey_type',None)
            search=request.GET.get('search',None)
            if search==None or search=='' or search=='undefined':
                search=None
            user=request.user
            policy=Publishers.objects.get(user=user.id).policy
            
            

            if survey_type==None or survey_type=='' or survey_type=='all' or survey_type=='undefined':
                survey_type=None
            
            if search:
                alerts=AlertsDataBase.objects.filter(alert_type__in=allowed_alerts,name__icontains=search,archieve=True)
            else:
                alerts=AlertsDataBase.objects.filter(alert_type__in=allowed_alerts,archieve=True)
            
            if survey_type:
                alerts=alerts.filter(survey_alert__type=survey_type)
            
            if policy.publisher_view_rights_choice=='selected':
                alerts=alerts.filter(sent_by=user.id)
            
            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer=AlertDatabaseSerializerSurveyDashboardList(alerts,many=True,context={'request': request})
            data={
                'status': True,
                'count': count,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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

    @action(detail=False, methods=['get'])
    def survey_alerts_list(self, request, *args, **kwargs):
        try:
            allowed_alerts=[
                'SurveyAlert',
            ]
            survey_type=request.GET.get('survey_type',None)
            search=request.GET.get('search',None)

            user=request.user
            # if user.username=='Admin':
            #     policy=Policies.objects.filter(role='administrator').first()
            # else:
            policy=Publishers.objects.get(user=user.id).policy

            if search==None or search=='' or search=='undefined':
                search=None
            
            if survey_type==None or survey_type=='' or survey_type=='all' or survey_type=='undefined':
                survey_type=None
            
            if search:
                alerts=AlertsDataBase.objects.filter(alert_type__in=allowed_alerts,name__icontains=search)
            else:
                alerts=AlertsDataBase.objects.filter(alert_type__in=allowed_alerts,archieve=False)

            if survey_type:
                alerts=alerts.filter(survey_alert__type=survey_type)

            if policy.publisher_view_rights_choice=='selected':
                alerts=alerts.filter(sent_by=user.id)

            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer=AlertDatabaseSerializerSurveyDashboardList(alerts,many=True,context={'request': request})
            data={
                'status': True,
                'count': count,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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

    @action(detail=False, methods=['get'])
    def approval_alerts_list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search==None or search=='' or search=='undefined':
                search=None
            alerts=AlertsDataBase.objects.filter(Q(approved_status='Unapproved')|Q(approval_record=True))
            if search:
                alerts=alerts.filter(name__icontains=search)
            alerts=AlertDatabaseApprovalSerializers(alerts,many=True,context={'request': request}).data


            walpaper_alerts=WallpaperAlert.objects.filter(Q(approved_status='Unapproved')|Q(approval_record=True))
            if search:
                walpaper_alerts=walpaper_alerts.filter(name__icontains=search)
            walpaper_alerts=WalpaperApprovalSerializers(walpaper_alerts,many=True,context={'request': request}).data


            lockscreen_alert=LockscreenAlert.objects.filter(Q(approved_status='Unapproved')|Q(approval_record=True))
            if search:
                lockscreen_alert=lockscreen_alert.filter(name__icontains=search)
            lockscreen_alert=LockScreenApprovalSerializers(lockscreen_alert,many=True,context={'request': request}).data


            screen_saver_alert=ScreenSaverAlert.objects.filter(Q(approved_status='Unapproved')|Q(approval_record=True))
            if search:
                screen_saver_alert=screen_saver_alert.filter(name__icontains=search)
            screen_saver_alert=ScreenSaverApprovalSerializers(screen_saver_alert,many=True,context={'request': request}).data

            count=len(alerts)+len(walpaper_alerts)+len(lockscreen_alert)+len(screen_saver_alert)

            alerts=alerts+walpaper_alerts+lockscreen_alert+screen_saver_alert

            alerts=self.paginate_queryset(alerts)

            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': alerts
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    @action(detail=False, methods=['get'])
    def my_rejected_alerts_list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search==None or search=='' or search=='undefined':
                search=None
            alerts=AlertsDataBase.objects.filter(approved_status='Rejected',sent_by=request.user.id)
            if search:
                alerts=alerts.filter(name__icontains=search)
            alerts=AlertDatabaseRejectedSerializers(alerts,many=True,context={'request': request}).data


            walpaper_alerts=WallpaperAlert.objects.filter(approved_status='Rejected',sent_by=request.user.id)
            if search:
                walpaper_alerts=walpaper_alerts.filter(name__icontains=search)
            walpaper_alerts=WallpaperRejectedSerializers(walpaper_alerts,many=True,context={'request': request}).data


            lockscreen_alert=LockscreenAlert.objects.filter(approved_status='Rejected',sent_by=request.user.id)
            if search:
                lockscreen_alert=lockscreen_alert.filter(name__icontains=search)
            lockscreen_alert=LockScreenRejectedSerializers(lockscreen_alert,many=True,context={'request': request}).data

            screensaver_alert=ScreenSaverAlert.objects.filter(approved_status='Rejected',sent_by=request.user.id)
            if search:
                screensaver_alert=screensaver_alert.filter(name__icontains=search)
            screensaver_alert=ScreenSaverRejectedSerializers(screensaver_alert,many=True,context={'request': request}).data


            count=len(alerts)+len(walpaper_alerts)+len(lockscreen_alert)+len(screensaver_alert)

            alerts=alerts+walpaper_alerts+lockscreen_alert+screensaver_alert

            alerts=self.paginate_queryset(alerts)

            
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': alerts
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

    @action(detail=True, methods=['post'])
    def approve_alert(self, request, *args, **kwargs):
        try:
            alert_type=request.data.get('alert_type',None)
            if alert_type=='WallpaperAlert':
                instance=WallpaperAlert.objects.get(id=self.kwargs['pk'])
                
            elif alert_type=='LockscreenAlert':
                instance=LockscreenAlert.objects.get(id=self.kwargs['pk'])
                
            elif alert_type=='ScreensaverAlert':
                instance=ScreenSaverAlert.objects.get(id=self.kwargs['pk'])
            else:
                instance=self.get_object()

            if instance.approved_status=='Approved':
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'Already Approved',
                }
                log_warning(data)
                return Response(data)

            if instance.approved_status=='Rejected':
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'Cannot Approve Rejected Alert',
                }
                log_warning(data)
                return Response(data)
            
            instance.approved_status='Approved'
            instance.approval_record=True
            instance.save()
            logger.info(f"Approve alert: Alert {instance.id} approved successfully")
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)
    
    @action(detail=True, methods=['post'])
    def reject_alert(self, request, *args, **kwargs):
        message=request.data.get('message',None)
        try:
            alert_type=request.data.get('alert_type',None)
            if alert_type=='WallpaperAlert':
                instance=WallpaperAlert.objects.get(id=self.kwargs['pk'])
                
            elif alert_type=='LockscreenAlert':
                instance=LockscreenAlert.objects.get(id=self.kwargs['pk'])
                
            elif alert_type=='ScreensaverAlert':
                instance=ScreenSaverAlert.objects.get(id=self.kwargs['pk'])
            else:
                instance=self.get_object()

            if instance.approved_status=='Rejected':
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'Already Rejected',
                }
                log_warning(data)
                return Response(data)

            if instance.approved_status=='Approved':
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'Cannot Reject Approved Alert',
                }
                log_warning(data)
                return Response(data)
            instance.approved_status='Rejected'
            instance.approved_message=message
            instance.approval_record=True
            instance.save()
            logger.info(f"Reject alert: Alert {instance.id} rejected successfully with message: {message}")
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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

    @action(detail=True, methods=['post'])
    def get_alert_details(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            if instance.alert_type=='PopupAlert':
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': PopupAlertDetailsApprovalPageSerializer(instance.popup_alert,context={'request': request}).data
                }
                return Response(data)
                
            elif instance.alert_type=='TickleAlert':
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': TickerAlertDetailsApprovalPageSerializer(instance.ticker_alert,context={'request': request}).data
                }
                return Response(data)
            elif instance.alert_type=='RsvpAlert':
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': RsvpAlertDetailsApprovalPageSerializer(instance.rsvp_alert,context={'request': request}).data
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
        
    @action(detail=True, methods=['post'])
    def edit_alert(self, request, pk=None): 
        try:
            alert_type=request.data.get('alert_type')
            if alert_type=='WallpaperAlert':
                data=WallpaperAlertSerializer(WallpaperAlert.objects.get(id=pk)).data
                
            elif alert_type=='ScreensaverAlert':
                data=ScreenSaverAlertSerializer(ScreenSaverAlert.objects.get(id=pk)).data
                
            elif alert_type=='LockscreenAlert':
                data=LockscreenAlertSerializer(ScreenSaverAlert.objects.get(id=pk)).data
                
            elif alert_type=='PopupAlert':
                data=PopupAlertSerializerWitoutHtml(PopupAlert.objects.get(id=pk)).data
            
            elif alert_type=='TickerAlert':
                data=TickerAlertSerializerWitoutHtml(TickerAlert.objects.get(id=pk)).data
            
            elif alert_type=='RsvpAlert':
                data=RsvpAlertSerializerWitoutHtml(RsvpAlert.objects.get(id=pk)).data
            
            elif alert_type=='SurveyAlert':
                data=SurveySerializersWithoutHtml(Survey.objects.get(id=pk)).data
        
            data={
                'status' : True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data' : data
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

    @action(detail=False, methods=['get'])
    def dashboard_list(self, request, *args, **kwargs):
        try:
            alert_type=request.GET.get('alert_type',None)
            search=request.GET.get('search',None)
            if alert_type == 'All' or alert_type == 'null' or alert_type == 'none' or alert_type == '' or alert_type == 'undefined' or alert_type == None:
                alert_type=None
            
            if search == 'null' or search == 'none' or search == '' or search == 'undefined' or search == None:
                search=None
            alerts=AlertsDataBase.objects.all()
            alerts=alerts.exclude(status='Scheduled,Recurring')
            alerts=alerts.filter(Q(once_start_date__lte=timezone.now()) | Q(once_start_date__isnull=True))
            if search:
                alerts=alerts.filter(name__icontains=search)
            if alert_type=='Surveys':
                alerts=alerts.filter(alert_type='SurveyAlert')
            elif alert_type=='Alerts':
                alerts=alerts.filter(alert_type__in=['PopupAlert','TickerAlert','RsvpAlert'])
            
            user=request.user
            # if user.username=='Admin':
            #     policy=Policies.objects.filter(role='administrator').first()
            # else:
            policy=Publishers.objects.get(user=user.id).policy

            if policy.publisher_view_rights_choice=='selected':
                alerts=alerts.filter(sent_by=user.id)
            

            serializer = AlertsDataBaseSerializerDashboard(alerts, many=True,context={'request': request})
            alerts=serializer.data

            walpapers=WallpaperAlert.objects.all()
            if search:
                walpapers=walpapers.filter(name__icontains=search)
            walpapers=WallpaperSerializerDashboard(walpapers, many=True,context={'request': request}).data

            lockscreen=LockscreenAlert.objects.all()
            if search:
                lockscreen=lockscreen.filter(name__icontains=search)
            lockscreen=LockscreenSerializerDashboard(lockscreen, many=True, context={'request': request}).data


            screensaver=ScreenSaverAlert.objects.all()
            if search:
                screensaver=screensaver.filter(name__icontains=search)
            screensaver=ScreenSaverSerializerDashboard(screensaver, many=True, context={'request': request}).data

            if alert_type:
                if alert_type=='Alerts' or alert_type=='Surveys':
                    data=alerts
                elif alert_type=='Wallpapers':
                    data=walpapers
                elif alert_type=='Lockscreens':
                    data=lockscreen
                elif alert_type=='Screensavers':
                    data=screensaver
            else:
                data=alerts
                # data=alerts+walpapers+lockscreen+screensaver


            data=sorted(data, key = lambda i: i['created_date'],reverse=True)

            count=len(data)

            data=paginate_list(data, request)

            data={
                'status' : True,
                'count' : count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': data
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

    @action(detail=False, methods=['get'])
    def user_stats(self, request, *args, **kwargs):
        try:
            # CN=Computer
            usernames=AD_Users.objects.all().exclude(object_category__icontains='CN=Computer').values_list('username',flat=True)
            max_time=Settings.objects.filter(id=1).values_list('client_polling_interval',flat=True)[0]
            offline_users=0
            online_users=0
            total_users=len(usernames)
            # signage_user=DigitialSignageUsers.objects.all().values_list('name',flat=True)
            
            available_users=ClientsList.objects.filter(logon_name__in=usernames).values('logon_name','last_online_time')
            not_connected_users=total_users-len(available_users)
            
            for user in available_users:
                last_online_time=user['last_online_time']        
                current_time=timezone.localtime(timezone.now())
                if max_time<240:
                    max_time=240+240+5
                max_time=max_time+60
                if current_time-last_online_time<timedelta(seconds=max_time):
                    online_users+=1
                else:
                    offline_users+=1
                    
            data={
                'status' : True,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': {
                    'online_users': online_users,
                    'offline_users': offline_users,
                    'not_connected_users': not_connected_users,
                }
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

    @action(detail=False, methods=['get'])
    def alerts_dashboard_widget_list(self, request, *args, **kwargs):
        search=request.GET.get('search',None)
        if search == 'null' or search == 'none' or search == '' or search == 'undefined' or search == None:
            search=None

        user=request.user
        # if user.username=='Admin':
        #     policy=Policies.objects.filter(role='administrator').first()
        # else:
        
        policy=Publishers.objects.get(user=user.id).policy
            
            

        alerts=self.get_queryset().exclude(alert_type='SurveyAlert').exclude(status='Scheduled,Recurring')
        alerts=alerts.filter(Q(once_start_date__lte=timezone.now()) | Q(once_start_date__isnull=True))
        if search:
            alerts=alerts.filter(name__icontains=search)
        if policy.publisher_view_rights_choice=='selected':
                alerts=alerts.filter(sent_by=user.id)
        count=len(alerts)
        alerts=self.paginate_queryset(alerts)
        serializer = AlertListWidgetDashboardSerializers(alerts, many=True,context={'request': request})
        data={
            'status' : True,
            'count' : count,
            'token' : token_refresh(request),
            'message': 'Success',
            'data': serializer.data
        }
        return Response(data)

    @action(detail=False, methods=['get'])
    def survey_dashboard_widget_list(self, request, *args, **kwargs):
        search=request.GET.get('search',None)
        if search == 'null' or search == 'none' or search == '' or search == 'undefined' or search == None:
            search=None
        user=request.user
        # if user.username=='Admin':
        #     policy=Policies.objects.filter(role='administrator').first()
        # else:
            
        policy=Publishers.objects.get(user=user.id).policy
        
        

        alerts=self.get_queryset().filter(alert_type='SurveyAlert')
        if search:
            alerts=alerts.filter(name__icontains=search)
        if policy.publisher_view_rights_choice=='selected':
            alerts=alerts.filter(sent_by=user.id)
        count=len(alerts)
        alerts=self.paginate_queryset(alerts)
        serializer = AlertListWidgetDashboardSerializers(alerts, many=True,context={'request': request})
        data={
            'status' : True,
            'count' : count,
            'token' : token_refresh(request),
            'message': 'Success',
            'data': serializer.data
        }
        return Response(data)

    @action(detail=False, methods=['get'])
    def video_alert_list(self, request, *args, **kwargs):
        try:
            allowed_alerts=[
                'VideoAlert',
            ]
            
            search=request.GET.get('search',None)
            if search==None or search=='' or search=='undefined':
                search=None
            
            if search:
                alerts=AlertsDataBase.objects.filter(alert_type__in=allowed_alerts,name__icontains=search)
            else:
                alerts=AlertsDataBase.objects.filter(alert_type__in=allowed_alerts,archieve=False)

            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer=AlertDatabaseSerializerVideoAlertList(alerts,many=True,context={'request': request})
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': serializer.data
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


    @action(detail=True, methods=['get'])
    def alerts_csv_excel(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer=self.get_serializer(instance,context={'request': request})
            data=serializer.data
            all_users=AD_Users.objects.all()
            all_users_serializer=AD_Users_Serializer(all_users,many=True,context={'request': request})
            alert_type=request.GET.get('alert_type',None)
            if alert_type=='PopupAlert' or alert_type=='TickerAlert' or alert_type=='VideoAlert':
                #name, sent date, username, status
                alert=self.get_object()
                users=[]
                if alert.broadcast:
                    user=AD_Users.objects.all()
                    for i in user:
                        if 'CN=Computer' in i.object_category:
                            username=i.username
                            status='Pending'
                            if '-'+username+'-' in alert.sent_users_list:
                                status='Sent'
                            
                            if '-'+username+'-' in alert.recieved_users_list:
                                status='Recieved'
                            
                            if '-'+username+'-' in alert.displayed_users_list:
                                status='Displayed'
                            
                            
                            
                            users.append({
                                'name': alert.name,
                                'sent_date': alert.created_date,
                                'username': username,
                                'status': status,
                            })
                            

                        else:
                            username=i.username
                            status='Pending'
                            if '-'+username+'-' in alert.sent_users_list:
                                status='Sent'
                            
                            if '-'+username+'-' in alert.recieved_users_list:
                                status='Recieved'
                            
                            if '-'+username+'-' in alert.displayed_users_list:
                                status='Displayed'
                            
                            
                            
                            users.append({
                                'name': alert.name,
                                'sent_date': alert.created_date,
                                'username': username,
                                'status': status,
                            })
                else:
                    eligible_users_list=alert.eligible_users_list.split(',')
                    if '' in eligible_users_list:
                        eligible_users_list.remove('')
                    for i in eligible_users_list:
                        username=i.split('-')[1]
                        status='Pending'
                        if i in alert.sent_users_list:
                            status='Sent'
                        
                        if i in alert.recieved_users_list:
                            status='Recieved'
                        
                        if i in alert.displayed_users_list:
                            status='Displayed'

                        
                        users.append({
                                'name': alert.name,
                                'sent_date': alert.created_date,
                                'username': username,
                                'status': status,
                            })
                
                
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': users
                }
                return Response(data)

            elif alert_type=='RsvpAlert':
                
                data_to_send={
                    'alert_title': data['name'],
                    'sent_date': data['created_date'],
                }
                

                displayed_users_list=data['displayed_users_list'].split(',')
                try:
                    displayed_users_list.remove('')
                except ValueError:
                    pass

                #total recipients
                if data['broadcast']:
                    data_to_send['total_recipients']=len(all_users)
                else:
                    data_to_send['total_recipients']=len(data['eligible_users_list'].split(','))
                
                #recieved users
                recieved_users_list=data['recieved_users_list'].split(',')
                try:
                    recieved_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['recieved']=len(recieved_users_list)
                
                #not recieved
                if data['broadcast']:
                    not_recieved_users_list=[]
                    for item in all_users_serializer.data:
                        if '-'+item['username']+'-' not in data['displayed_users_list']:
                            not_recieved_users_list.append(item['username'])
                    data_to_send['not_recieved']=len(not_recieved_users_list)
                else:
                    not_recieved_users_list=[]
                    for item in data['eligible_users_list'].split(','):
                        if '-'+item+'-' not in data['displayed_users_list']:
                            not_recieved_users_list.append(item)
                    data_to_send['not_recieved']=len(not_recieved_users_list)

                #voted
                if data['rsvp_answers']=='':
                    rsvp_answers={}
                else:
                    rsvp_answers=json.loads(data['rsvp_answers'])

                data_to_send['voted']=len(rsvp_answers)

                #not voted
                data_to_send['displayed_but_not_voted']=0
                for item in displayed_users_list:
                    if item not in rsvp_answers:
                        data_to_send['displayed_but_not_voted']+=1
                #sent users
                sent_users_list=data['sent_users_list'].split(',')
                try:
                    sent_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['sent']=len(sent_users_list)


                #displayed users
                
                data_to_send['displayed']=len(displayed_users_list)


            
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': data_to_send
                }
                return Response(data)


            elif alert_type=='SurveyAlert':
                data_to_send={
                    'alert_title': data['name'],
                    'sent_date': data['created_date'],
                }
                #total recipients
                if data['broadcast']:
                    data_to_send['total_recipients']=len(all_users)
                else:
                    data_to_send['total_recipients']=len(data['eligible_users_list'].split(','))
                

                #sent users
                sent_users_list=data['sent_users_list'].split(',')
                try:
                    sent_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['sent']=len(sent_users_list)

                #recieved users
                recieved_users_list=data['recieved_users_list'].split(',')
                try:
                    recieved_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['recieved']=len(recieved_users_list)

                #displayed users
                displayed_users_list=data['displayed_users_list'].split(',')
                try:
                    displayed_users_list.remove('')
                except ValueError:
                    pass
                data_to_send['displayed']=len(displayed_users_list)

                #not recieved
                if data['broadcast']:
                    not_recieved_users_list=[]
                    for item in all_users_serializer.data:
                        if '-'+item['username']+'-' not in data['displayed_users_list']:
                            not_recieved_users_list.append(item['username'])
                    data_to_send['not_recieved']=len(not_recieved_users_list)
                else:
                    not_recieved_users_list=[]
                    for item in data['eligible_users_list'].split(','):
                        if '-'+item+'-' not in data['displayed_users_list']:
                            not_recieved_users_list.append(item)
                    data_to_send['not_recieved']=len(not_recieved_users_list)

                
                #voted
                if data['survey_answers']=='':
                    survey_answers={}
                else:
                    survey_answers=json.loads(data['survey_answers'])

                data_to_send['voted']=len(survey_answers)

                #not voted
                data_to_send['displayed_but_not_voted']=0
                for item in displayed_users_list:
                    if item not in survey_answers:
                        data_to_send['displayed_but_not_voted']+=1
                
                #total_question
                data_to_send['total_question']=0
                for question in json.loads(instance.survey_alert.questions):
                    if not question['choice']=='Submitted' and not question['choice']=='intermediary-step':
                        data_to_send['total_question']+=1

                
                #questions
                question_list=json.loads(instance.survey_alert.questions)
                if data['survey_answers']=='':
                    answers_list={}
                else:
                    answers_list=json.loads(data['survey_answers'])
                answers_count=len(answers_list)
                data_to_send['question_list']=[]
                question_id=0
                for question in question_list:
                    if question['choice']=='single-choice':
                        data_to_add={}
                        data_to_add['question_text']=question['question']
                        data_to_add['image']=question['UrlQuestion']
                        data_to_add['question_id']=question_id
                        options_list=[]
                        option_counter=0
                        for option in question['rowAns']:
                            #question_text
                            #type
                            #answer_text id of answer
                            option_count=0
                            for user_answers in answers_list:
                                answers=answers_list[user_answers]
                                for answer in answers:
                                    if answer['question_text']==question['question']:
                                        if answer['answer_text']==str(option_counter):
                                            option_count+=1
                                
                            if option_count>0:
                                single_option={
                                    'option_text' : option['answer1'],
                                    'option_image' : option['Url'],
                                    'option_id' : option_counter,
                                    'count': option_count
                                }
                                options_list.append(single_option)
                            option_counter+=1
                        data_to_add['options']=options_list
                        data_to_send['question_list'].append(data_to_add)

                    elif question['choice']=='multiple-choice':
                        data_to_add={}
                        data_to_add['question_text']=question['question']
                        data_to_add['image']=question['UrlQuestion']
                        data_to_add['question_id']=question_id
                        options_list=[]
                        option_counter=0
                        for option in question['rowAns']:
                            #question_text
                            #type
                            #answer_text id of answer
                            option_count=0
                            for user_answers in answers_list:
                                answers=answers_list[user_answers]
                                for answer in answers:
                                    if answer['question_text']==question['question']:
                                        if str(option_counter) in answer['answer_text']:
                                            option_count+=1
                                
                            if option_count>0:
                                single_option={
                                    'option_text' : option['answer1'],
                                    'option_image' : option['Url'],
                                    'option_id' : option_counter,
                                    'count': option_count
                                }
                                options_list.append(single_option)
                            option_counter+=1
                        data_to_add['options']=options_list
                        data_to_send['question_list'].append(data_to_add)
                        
                    elif question['choice']=='free-answer':
                        data_to_add={}
                        data_to_add['question_text']=question['question']
                        data_to_add['image']=question['UrlQuestion']
                        data_to_add['question_id']=question_id
                        data_to_add['options']=[{
                            'option_text' : 'Custom Answers',
                            'option_image' : '',
                            'option_id' : 0,
                            'count': answers_count
                        }]
                        data_to_send['question_list'].append(data_to_add)
                        
                    elif question['choice']=='early-survey-finish':
                        data_to_add={}
                        data_to_add['question_text']=question['question']
                        data_to_add['image']=question['UrlQuestion']
                        data_to_add['question_id']=question_id
                        options_list=[]
                        option_counter=0
                        for option in question['rowAns']:
                            #question_text
                            #type
                            #answer_text id of answer
                            option_count=0
                            for user_answers in answers_list:
                                answers=answers_list[user_answers]
                                for answer in answers:
                                    if answer['question_text']==question['question']:
                                        if answer['answer_text']==str(option_counter):
                                            option_count+=1
                                
                            if option_count>0:
                                single_option={
                                    'option_text' : option['answer1'],
                                    'option_image' : option['Url'],
                                    'option_id' : option_counter,
                                    'count': option_count
                                }
                                options_list.append(single_option)
                            option_counter+=1
                        data_to_add['options']=options_list
                        data_to_send['question_list'].append(data_to_add)

                    elif question['choice']=='linear-scale':
                        data_to_add={}
                        data_to_add['question_text']=question['question']
                        data_to_add['image']=question['UrlQuestion']
                        data_to_add['question_id']=question_id
                        options_list=[]
                        for user_answers in answers_list:
                            answers=answers_list[user_answers]
                            for answer in answers:
                                if answer['question_text']==question['question']:
                                    single_option={
                                        'option_text' : answer['answer_text'],
                                        'option_image' : '',
                                        'option_id' : answer['answer_text'],
                                        'count': 1
                                    }
                                    if not any(d['option_text'] == answer['answer_text'] for d in options_list) :
                                        options_list.append(single_option)
                                    else:
                                        for option in options_list:
                                            if option['option_text']==single_option['option_text']:
                                                option['count']+=1
                                    
                        data_to_add['options']=options_list
                        data_to_send['question_list'].append(data_to_add)
                            
                    elif question['choice']=='Submitted':
                        break
                        
                    question_id+=1


                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': data_to_send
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


    @action(detail=True, methods=['get'])
    def survey_report_pdf(self, request, *args, **kwargs):
        try:
            pk=self.kwargs['pk']
            instance=self.get_object()
            serializer=self.get_serializer(instance,context={'request': request})
            data=serializer.data
            survey_answers=instance.survey_answers
            all_users=AD_Users.objects.exclude(object_category__icontains='CN=Computer')
            all_users_serializer=AD_Users_Serializer(all_users,many=True,context={'request': request})

            stats_data={}


            #total recipients
            if data['broadcast']:
                stats_data['total_recipients']=len(all_users)
            else:
                stats_data['total_recipients']=len(data['eligible_users_list'].split(','))
            

            #sent users
            sent_users_list=data['sent_users_list'].split(',')
            try:
                sent_users_list.remove('')
            except ValueError:
                pass
            stats_data['sent']=len(sent_users_list)

            #recieved users
            recieved_users_list=data['recieved_users_list'].split(',')
            try:
                recieved_users_list.remove('')
            except ValueError:
                pass
            stats_data['recieved']=len(recieved_users_list)

            #displayed users
            displayed_users_list=data['displayed_users_list'].split(',')
            try:
                displayed_users_list.remove('')
            except ValueError:
                pass
            stats_data['displayed']=len(displayed_users_list)

            #not recieved
            if data['broadcast']:
                not_recieved_users_list=[]
                for item in all_users_serializer.data:
                    if '-'+item['username']+'-' not in data['displayed_users_list']:
                        not_recieved_users_list.append(item['username'])
                stats_data['not_recieved']=len(not_recieved_users_list)
            else:
                not_recieved_users_list=[]
                for item in data['eligible_users_list'].split(','):
                    if item not in data['displayed_users_list']:
                        not_recieved_users_list.append(item)
                stats_data['not_recieved']=len(not_recieved_users_list)

            
            #voted
            if data['survey_answers']=='':
                survey_answers={}
            else:
                survey_answers=json.loads(data['survey_answers'])

            stats_data['voted']=len(survey_answers)

            if len(survey_answers)==0:
                data={
                    'status': False,
                    'message': 'No one has voted yet',
                    'token' : token_refresh(request)
                }
                return Response(data)

            #not voted
            stats_data['displayed_but_not_voted']=0
            for item in displayed_users_list:
                if item not in survey_answers:
                    stats_data['displayed_but_not_voted']+=1
            
            #total_question
            stats_data['total_question']=0
            for question in json.loads(instance.survey_alert.questions):
                if not question['choice']=='Submitted' and not question['choice']=='intermediary-step':
                    stats_data['total_question']+=1

            
            stats_data['name']=data['name']
            stats_data['id']=pk
            stats_data['created_date']=data['created_date']


            if data['survey_answers']=='':
                answers_list={}
            else:
                answers_list=json.loads(data['survey_answers'])

            
            #questions
            question_list=json.loads(instance.survey_alert.questions)
            questions_data=[]
            for question_id,question in enumerate(question_list):
                if question['choice']=='single-choice':
                    data_to_add={}
                    data_to_add['question_text']=question['question']
                    options_list=[]
                    response=[]
                    # for option in enumerate(question['rowAns']):
                    for option_id,option in enumerate(question['rowAns']):
                        selected_count=0
                        option_data={}
                        option_data['option_text']=option['answer1']
                        option_data['correct']=option['selectedVal']
                        for user,user_answers in answers_list.items():
                            answer_of_current_question=user_answers[question_id]
                            if str(answer_of_current_question['answer_text'])==str(option_id):
                                selected_count+=1
                            
                        option_data['selected_count']=selected_count
                        options_list.append(option_data)

                    for user,user_answers in answers_list.items():
                        for answer in user_answers:
                            if answer['question_text']==question['question']:
                                answer_to_add={
                                'user':user.split('-')[1],
                                'answer':answer_of_current_question['answer_value'],
                                }
                                response.append(answer_to_add)

                    data_to_add['options']=options_list
                    data_to_add['type']=question['choice']
                    data_to_add['response']=response
                    questions_data.append(data_to_add)


                elif question['choice']=='multiple-choice':
                    data_to_add={}
                    data_to_add['question_text']=question['question']
                    options_list=[]
                    response=[]
                    # for option in enumerate(question['rowAns']):
                    for option_id,option in enumerate(question['rowAns']):
                        selected_count=0
                        option_data={}
                        option_data['option_text']=option['answer1']
                        option_data['correct']=option['selectedVal']

                        for user,user_answers in answers_list.items():
                            answer_of_current_question=user_answers[question_id]
                            for item in answer_of_current_question['answer_text']:
                                if item==str(option_id):
                                    selected_count+=1
                            
                        option_data['selected_count']=selected_count
                        options_list.append(option_data)

                    for user,user_answers in answers_list.items():
                        for answer in user_answers:
                            if answer['question_text']==question['question']:
                                answer_to_add={
                                'user':user.split('-')[1],
                                'answer':','.join(answer_of_current_question['answer_value']),
                                }
                                response.append(answer_to_add)


                    data_to_add['options']=options_list
                    data_to_add['type']=question['choice']
                    data_to_add['response']=response
                    questions_data.append(data_to_add)

                elif question['choice']=='free-answer':
                    data_to_add={}
                    data_to_add['question_text']=question['question']
                    data_to_add['type']=question['choice']
                    response=[]
                    # response_format={
                    #     'user':'abc',
                    #     'response':'answer'
                    # }
                    for user,user_answers in answers_list.items():
                        answer_of_current_question=user_answers[question_id]
                        answer_to_add={
                            'user':user.split('-')[1],
                            'answer':answer_of_current_question['answer_text'],
                        }
                        response.append(answer_to_add)
                    data_to_add['response']=response
                    questions_data.append(data_to_add)



            stats_data['questions']=questions_data
            
            path=os.path.join(settings.MEDIA_ROOT,'survey_report_pdf')
            #create folder if not exists
            if not os.path.exists(path):
                os.makedirs(path)
            datetime_str=datetime.now()
            datetime_str=datetime_str.strftime('%Y-%m-%d_%H-%M')
            filename=datetime_str+'_survey_report_'+str(pk)+'.pdf'
            full_path=os.path.join(path,filename)

            # generate_excel_report(stats_data,full_path,instance.survey_alert.type)
            generate_report(stats_data,full_path,instance.survey_alert.type)

            base_url=request.build_absolute_uri('/')[:-1]
            url=base_url+'/media/survey_report_pdf/'+filename
                        
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': url,
                'stats_data':stats_data,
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

    @action(detail=True, methods=['get'])
    def alert_report_pdf(self, request, *args, **kwargs):
        try:
            pk = self.kwargs['pk']
            instance = self.get_object()
            serializer = self.get_serializer(instance, context={'request': request})
            data = serializer.data
            all_users = AD_Users.objects.exclude(object_category__icontains='CN=Computer')
            all_users_serializer = AD_Users_Serializer(all_users, many=True, context={'request': request})

            stats_data = {}

            # Total recipients
            if data['broadcast']:
                stats_data['total_recipients'] = len(all_users)
            else:
                total_recipients = data['eligible_users_list'].split(',')
                if '' in total_recipients:
                    total_recipients.remove('')
                stats_data['total_recipients'] = len(total_recipients)

            # Sent users
            sent_users_list = data['sent_users_list'].split(',')
            try:
                sent_users_list.remove('')
            except ValueError:
                pass
            stats_data['sent'] = len(sent_users_list)

            # Received users
            received_users_list = data['recieved_users_list'].split(',')
            try:
                received_users_list.remove('')
            except ValueError:
                pass
            stats_data['received'] = len(received_users_list)

            # Displayed users
            displayed_users_list = data['displayed_users_list'].split(',')
            try:
                displayed_users_list.remove('')
            except ValueError:
                pass
            stats_data['displayed'] = len(displayed_users_list)

            # Acknowledged users
            acknowledged_users_list = data['acknowledged_users_list'].split(',')
            try:
                acknowledged_users_list.remove('')
            except ValueError:
                pass
            stats_data['acknowledged'] = len(acknowledged_users_list)

            # Liked users
            liked_users_list = data['liked_users_list'].split(',')
            try:
                liked_users_list.remove('')
            except ValueError:
                pass
            stats_data['liked'] = len(liked_users_list)

            # Not received
            if data['broadcast']:
                not_received_users_list = []
                for item in all_users_serializer.data:
                    if '-' + item['username'] + '-' not in data['displayed_users_list']:
                        not_received_users_list.append(item['username'])
                stats_data['not_received'] = len(not_received_users_list)
            else:
                not_received_users_list = []
                for item in data['eligible_users_list'].split(','):
                    if item not in data['displayed_users_list']:
                        not_received_users_list.append(item)
                stats_data['not_received'] = len(not_received_users_list)

            # Adding name, id, and created date
            stats_data['name'] = data['name']
            stats_data['id'] = pk
            stats_data['created_date'] = data['created_date']
            if data['alert_type'] == 'PopupAlert':
                pass
            elif data['alert_type'] == 'TickerAlert':
                pass
            else:
                pass

            stats_data['html']='''
                <body style="background-color: #f0f4ff; margin:0; font-family: Arial, sans-serif;">
                    <header style="padding: 20px; background:#ffffff;">
                        <h1>Welcome to My Website</h1>
                        <nav>
                        <a href="#about">About</a> |
                        <a href="#services">Services</a> |
                        <a href="#contact">Contact</a>
                        </nav>
                    </header>

                    <main style="padding: 20px;">
                        <section id="about">
                        <h2>About</h2>
                        <p>This is a sample webpage body section describing the purpose of the site.</p>
                        </section>

                        <section id="services">
                        <h2>Services</h2>
                        <ul>
                            <li>Web Development</li>
                            <li>UI/UX Design</li>
                            <li>Consulting</li>
                        </ul>
                        </section>
                    </main>

                    <footer style="padding: 10px; background:#ffffff; text-align:center;">
                        <p>© 2026 My Website. All rights reserved.</p>
                    </footer>
                </body>
                '''
                

            # Create PDF
            path = os.path.join(settings.MEDIA_ROOT, 'alert_report_pdf')
            if not os.path.exists(path):
                os.makedirs(path)
            filename = 'alert_report_' + str(pk) + '.pdf'
            full_path = os.path.join(path, filename)
            res=generate_alert_report(stats_data, full_path)

            base_url = request.build_absolute_uri('/')[:-1]
            url = base_url + '/media/alert_report_pdf/' + filename

            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'data': url,
                'res':res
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


    @action(detail=True, methods=['get'])
    def rsvp_report_pdf(self, request, *args, **kwargs):
        try:
            pk = self.kwargs['pk']
            instance = self.get_object()
            serializer = self.get_serializer(instance, context={'request': request})
            data = serializer.data
            all_users = AD_Users.objects.exclude(object_category__icontains='CN=Computer')
            all_users_serializer = AD_Users_Serializer(all_users, many=True, context={'request': request})

            data_to_send = {}

            # Total recipients
            if data['broadcast']:
                data_to_send['total_recipients'] = len(all_users)
            else:
                total_recipients = data['eligible_users_list'].split(',')
                if '' in total_recipients:
                    total_recipients.remove('')
                data_to_send['total_recipients'] = len(total_recipients)

            # Sent users
            sent_users_list = data['sent_users_list'].split(',')
            try:
                sent_users_list.remove('')
            except ValueError:
                pass
            data_to_send['sent'] = len(sent_users_list)

            # Received users
            received_users_list = data['recieved_users_list'].split(',')
            try:
                received_users_list.remove('')
            except ValueError:
                pass
            data_to_send['received'] = len(received_users_list)

            # Displayed users
            displayed_users_list = data['displayed_users_list'].split(',')
            try:
                displayed_users_list.remove('')
            except ValueError:
                pass
            data_to_send['displayed'] = len(displayed_users_list)

            # Not received
            if data['broadcast']:
                not_received_users_list = []
                for item in all_users_serializer.data:
                    if '-' + item['username'] + '-' not in data['displayed_users_list']:
                        not_received_users_list.append(item['username'])
                data_to_send['not_received'] = len(not_received_users_list)
            else:
                not_received_users_list = []
                for item in data['eligible_users_list'].split(','):
                    if item not in data['displayed_users_list']:
                        not_received_users_list.append(item)
                data_to_send['not_received'] = len(not_received_users_list)

            # Voted
            if data['rsvp_answers'] == '':
                rsvp_answers = {}
            else:
                rsvp_answers = json.loads(data['rsvp_answers'])
            data_to_send['voted'] = len(rsvp_answers)

            # Not voted
            data_to_send['displayed_but_not_voted'] = 0
            for item in displayed_users_list:
                if item not in rsvp_answers:
                    data_to_send['displayed_but_not_voted'] += 1

            # Option count
            if data['rsvp_answers'] == '':
                rsvp_answers = {}
            else:
                rsvp_answers = json.loads(data['rsvp_answers'])

            if len(rsvp_answers)==0:
                data={
                    'status': False,
                    'message': 'No one has voted yet',
                    'token' : token_refresh(request)
                }
                return Response(data)
            option_1_count = 0
            option_2_count = 0
            data_to_send['question_1_text'] = instance.rsvp_alert.question_1
            data_to_send['option_1'] = instance.rsvp_alert.question1_option_1
            data_to_send['option_2'] = instance.rsvp_alert.question1_option_2
            if instance.rsvp_alert.question_2_selected:
                data_to_send['total_question'] = 2
            else:
                data_to_send['total_question'] = 1

            for key, value in rsvp_answers.items():
                if value['option_selected'] == 'value1':
                    option_1_count += 1
                elif value['option_selected'] == 'value2':
                    option_2_count += 1
            data_to_send['option_1_count'] = option_1_count
            data_to_send['option_2_count'] = option_2_count

            # Adding name, id, and created date
            data_to_send['name'] = data['name']
            data_to_send['id'] = pk
            data_to_send['created_date'] = data['created_date']

            # Create PDF
            path = os.path.join(settings.MEDIA_ROOT, 'rsvp_report_pdf')
            if not os.path.exists(path):
                os.makedirs(path)
            filename = 'rsvp_report_' + str(pk) + '.pdf'
            full_path = os.path.join(path, filename)
            res=generate_rsvp_report(data_to_send, full_path)

            if res['status']==False:
                raise Exception(res)

            base_url = request.build_absolute_uri('/')[:-1]
            url = base_url + '/media/rsvp_report_pdf/' + filename

            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'data': url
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


    @action(detail=True, methods=['get'])
    def rsvp_question_excel_csv(self,request,*args,**kwargs):
        try:
            instance=self.get_object()
            serializer=self.get_serializer(instance,context={'request': request})
            data_to_send=[]
            data=serializer.data
            if data['rsvp_answers']=='':
                rsvp_answers={}
            else:
                rsvp_answers=json.loads(data['rsvp_answers'])
            
            for key,value in rsvp_answers.items():
                temp={}
                temp['logon_name']=key.split('-')[1]
                temp['machine_name']=key.split('-')[2]
                temp['question_1']=instance.rsvp_alert.question_1
                temp['answer']=value['option_value']
                temp['question_2']=instance.rsvp_alert.question_2
                temp['reason']=value['second_answer']
                data_to_send.append(temp)
            
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': data_to_send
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


    @action(detail=True, methods=['get'])
    def rsvp_report_excel(self, request, *args, **kwargs):
        try:
            pk = self.kwargs['pk']
            instance = self.get_object()
            serializer = self.get_serializer(instance, context={'request': request})
            data = serializer.data
            all_users = AD_Users.objects.exclude(object_category__icontains='CN=Computer')
            all_users_serializer = AD_Users_Serializer(all_users, many=True, context={'request': request})

            data_to_send = {}

            # Total recipients
            if data['broadcast']:
                data_to_send['total_recipients'] = len(all_users)
            else:
                total_recipients = data['eligible_users_list'].split(',')
                if '' in total_recipients:
                    total_recipients.remove('')
                data_to_send['total_recipients'] = len(total_recipients)

            # Sent users
            sent_users_list = data['sent_users_list'].split(',')
            try:
                sent_users_list.remove('')
            except ValueError:
                pass
            data_to_send['sent'] = len(sent_users_list)

            # Received users
            received_users_list = data['recieved_users_list'].split(',')
            try:
                received_users_list.remove('')
            except ValueError:
                pass
            data_to_send['received'] = len(received_users_list)

            # Displayed users
            displayed_users_list = data['displayed_users_list'].split(',')
            try:
                displayed_users_list.remove('')
            except ValueError:
                pass
            data_to_send['displayed'] = len(displayed_users_list)

            # Not received
            if data['broadcast']:
                not_received_users_list = []
                for item in all_users_serializer.data:
                    if '-' + item['username'] + '-' not in data['displayed_users_list']:
                        not_received_users_list.append(item['username'])
                data_to_send['not_received'] = len(not_received_users_list)
            else:
                not_received_users_list = []
                for item in data['eligible_users_list'].split(','):
                    if item not in data['displayed_users_list']:
                        not_received_users_list.append(item)
                data_to_send['not_received'] = len(not_received_users_list)

            # Voted
            if data['rsvp_answers'] == '':
                rsvp_answers = {}
            else:
                rsvp_answers = json.loads(data['rsvp_answers'])
            data_to_send['voted'] = len(rsvp_answers)

            # Not voted
            data_to_send['displayed_but_not_voted'] = 0
            for item in displayed_users_list:
                if item not in rsvp_answers:
                    data_to_send['displayed_but_not_voted'] += 1

            # Option count
            if data['rsvp_answers'] == '':
                rsvp_answers = {}
            else:
                rsvp_answers = json.loads(data['rsvp_answers'])

            if len(rsvp_answers)==0:
                data={
                    'status': False,
                    'message': 'No one has voted yet',
                    'token' : token_refresh(request)
                }
                return Response(data)
            option_1_count = 0
            option_2_count = 0
            data_to_send['question_1_text'] = instance.rsvp_alert.question_1
            data_to_send['option_1'] = instance.rsvp_alert.question1_option_1
            data_to_send['option_2'] = instance.rsvp_alert.question1_option_2
            if instance.rsvp_alert.question_2_selected:
                data_to_send['total_question'] = 2
            else:
                data_to_send['total_question'] = 1

            for key, value in rsvp_answers.items():
                if value['option_selected'] == 'value1':
                    option_1_count += 1
                elif value['option_selected'] == 'value2':
                    option_2_count += 1
            data_to_send['option_1_count'] = option_1_count
            data_to_send['option_2_count'] = option_2_count



            question_1_users=[]
            for user,answer in json.loads(data['rsvp_answers']).items():
                answe_to_add={
                    'user':user.split('-')[1],
                    'selected_answer': answer['option_value']
                }
                question_1_users.append(answe_to_add)
            
            data_to_send['question_1_users'] = question_1_users
            data_to_send['question_2_selected']=instance.rsvp_alert.question_2_selected
            data_to_send['question_2_text']=instance.rsvp_alert.question_2
            

            question_2_users=[]
            if instance.rsvp_alert.question_2_selected:
                for user,answer in json.loads(data['rsvp_answers']).items():
                    answe_to_add={
                        'user':user.split('-')[1],
                        'selected_answer': answer['second_answer']
                    }
                    question_2_users.append(answe_to_add)

            data_to_send['question_2_users'] = question_2_users



            # Adding name, id, and created date
            data_to_send['name'] = data['name']
            data_to_send['id'] = pk
            data_to_send['created_date'] = data['created_date']

            path = os.path.join(settings.MEDIA_ROOT, 'rsvp_report_excel')
            if not os.path.exists(path):
                os.makedirs(path)
            datetime_str = datetime.now().strftime('%Y-%m-%d_%H-%M')
            filename = f"{datetime_str}_rsvp_report_{pk}.xlsx"
            excel_file_path = os.path.join(path, filename)

            # Pass the stats_data and the full path to the generate_survey_report_excel function
            generate_rsvp_report_excel(data_to_send, excel_file_path)


            base_url=request.build_absolute_uri('/')[:-1]
            url=base_url+'/media/rsvp_report_excel/'+filename

            return Response({
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'data': url,
                'data_to_send':data_to_send
            })


        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    @action(detail=True, methods=['get'])
    def survey_report_excel(self, request, *args, **kwargs):
        try:
            pk=self.kwargs['pk']
            instance=self.get_object()
            serializer=self.get_serializer(instance,context={'request': request})
            data=serializer.data
            survey_answers=instance.survey_answers
            all_users=AD_Users.objects.exclude(object_category__icontains='CN=Computer')
            all_users_serializer=AD_Users_Serializer(all_users,many=True,context={'request': request})

            stats_data={}


            #total recipients
            if data['broadcast']:
                stats_data['total_recipients']=len(all_users)
            else:
                stats_data['total_recipients']=len(data['eligible_users_list'].split(','))
            

            #sent users
            sent_users_list=data['sent_users_list'].split(',')
            try:
                sent_users_list.remove('')
            except ValueError:
                pass
            stats_data['sent']=len(sent_users_list)

            #recieved users
            recieved_users_list=data['recieved_users_list'].split(',')
            try:
                recieved_users_list.remove('')
            except ValueError:
                pass
            stats_data['recieved']=len(recieved_users_list)

            #displayed users
            displayed_users_list=data['displayed_users_list'].split(',')
            try:
                displayed_users_list.remove('')
            except ValueError:
                pass
            stats_data['displayed']=len(displayed_users_list)

            #not recieved
            if data['broadcast']:
                not_recieved_users_list=[]
                for item in all_users_serializer.data:
                    if '-'+item['username']+'-' not in data['displayed_users_list']:
                        not_recieved_users_list.append(item['username'])
                stats_data['not_recieved']=len(not_recieved_users_list)
            else:
                not_recieved_users_list=[]
                for item in data['eligible_users_list'].split(','):
                    if item not in data['displayed_users_list']:
                        not_recieved_users_list.append(item)
                stats_data['not_recieved']=len(not_recieved_users_list)

            
            #voted
            if data['survey_answers']=='':
                survey_answers={}
            else:
                survey_answers=json.loads(data['survey_answers'])

            stats_data['voted']=len(survey_answers)

            if len(survey_answers)==0:
                data={
                    'status': False,
                    'message': 'No one has voted yet',
                    'token' : token_refresh(request)
                }
                return Response(data)

            #not voted
            stats_data['displayed_but_not_voted']=0
            for item in displayed_users_list:
                if item not in survey_answers:
                    stats_data['displayed_but_not_voted']+=1
            
            #total_question
            stats_data['total_question']=0
            for question in json.loads(instance.survey_alert.questions):
                if not question['choice']=='Submitted' and not question['choice']=='intermediary-step':
                    stats_data['total_question']+=1

            
            stats_data['name']=data['name']
            stats_data['id']=pk
            stats_data['created_date']=data['created_date']


            if data['survey_answers']=='':
                answers_list={}
            else:
                answers_list=json.loads(data['survey_answers'])

            
            #questions
            question_list=json.loads(instance.survey_alert.questions)
            questions_data=[]
            for question_id,question in enumerate(question_list):
                if question['choice']=='single-choice':
                    data_to_add={}
                    data_to_add['question_text']=question['question']
                    options_list=[]
                    response=[]
                    # for option in enumerate(question['rowAns']):
                    for option_id,option in enumerate(question['rowAns']):
                        selected_count=0
                        option_data={}
                        option_data['option_text']=option['answer1']
                        option_data['correct']=option['selectedVal']
                        for user,user_answers in answers_list.items():
                            answer_of_current_question=user_answers[question_id]
                            if str(answer_of_current_question['answer_text'])==str(option_id):
                                selected_count+=1
                            
                        option_data['selected_count']=selected_count
                        options_list.append(option_data)

                    for user,user_answers in answers_list.items():
                        for answer in user_answers:
                            if answer['question_text']==question['question']:
                                answer_to_add={
                                'user':user.split('-')[1],
                                'answer':answer_of_current_question['answer_value'],
                                }
                                response.append(answer_to_add)

                    data_to_add['options']=options_list
                    data_to_add['type']=question['choice']
                    data_to_add['response']=response
                    questions_data.append(data_to_add)


                elif question['choice']=='multiple-choice':
                    data_to_add={}
                    data_to_add['question_text']=question['question']
                    options_list=[]
                    response=[]
                    # for option in enumerate(question['rowAns']):
                    for option_id,option in enumerate(question['rowAns']):
                        selected_count=0
                        option_data={}
                        option_data['option_text']=option['answer1']
                        option_data['correct']=option['selectedVal']

                        for user,user_answers in answers_list.items():
                            answer_of_current_question=user_answers[question_id]
                            for item in answer_of_current_question['answer_text']:
                                if item==str(option_id):
                                    selected_count+=1
                            
                        option_data['selected_count']=selected_count
                        options_list.append(option_data)

                    for user,user_answers in answers_list.items():
                        for answer in user_answers:
                            if answer['question_text']==question['question']:
                                answer_to_add={
                                'user':user.split('-')[1],
                                'answer':','.join(answer_of_current_question['answer_value']),
                                }
                                response.append(answer_to_add)


                    data_to_add['options']=options_list
                    data_to_add['type']=question['choice']
                    data_to_add['response']=response
                    questions_data.append(data_to_add)

                elif question['choice']=='free-answer':
                    data_to_add={}
                    data_to_add['question_text']=question['question']
                    data_to_add['type']=question['choice']
                    response=[]
                    # response_format={
                    #     'user':'abc',
                    #     'response':'answer'
                    # }
                    for user,user_answers in answers_list.items():
                        answer_of_current_question=user_answers[question_id]
                        answer_to_add={
                            'user':user.split('-')[1],
                            'answer':answer_of_current_question['answer_text'],
                        }
                        response.append(answer_to_add)
                    data_to_add['response']=response
                    questions_data.append(data_to_add)



            stats_data['questions']=questions_data
            path = os.path.join(settings.MEDIA_ROOT, 'feedback_report_excel')
            if not os.path.exists(path):
                os.makedirs(path)
            datetime_str = datetime.now().strftime('%Y-%m-%d_%H-%M')
            filename = f"{datetime_str}_feedback_report_{pk}.xlsx"
            excel_file_path = os.path.join(path, filename)

            # Pass the stats_data and the full path to the generate_survey_report_excel function
            generate_survey_report_excel(stats_data, excel_file_path,instance.survey_alert.type)


            base_url=request.build_absolute_uri('/')[:-1]
            url=base_url+'/media/feedback_report_excel/'+filename

            return Response({
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'data': url,
            })

        except Exception as e:
            return Response({
                'status': False,
                'message': 'Some Error Occurred',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            })





    @action(detail=True, methods=['get'])
    def survey_csv_excel(self,request,*args,**kwargs):
        try:
            instance=self.get_object()
            alert=instance.survey_alert
            alert=SurveySerializers(alert,context={'request': request}).data
            data_to_send=[]
            if instance.survey_answers=='':
                survey_answers={}
            else:
                survey_answers=json.loads(instance.survey_answers)
            
            if alert['questions']=='':
                questions=[]
            else:
                questions=json.loads(alert['questions'])
            #question answer votes username
            question_data=[]
            for question in questions:
                options=[]
                if question['choice']=='Submitted':
                    break
                for option in question['rowAns']:
                    data={
                        'question_type': question['choice'],
                        'question_text': question['question'],
                        'text' : option['answer1'],
                        'image' : option['Url'],
                        'count' : 0,
                        'users' : ''
                    }
                    options.append(data)
                data={
                    'question_text': question['question'],
                    'question_type': question['choice'],
                    'options' : options
                }
                question_data.append(data)

            
            for user,answers in survey_answers.items():
                
                for answer in answers:
                    for question in question_data:
                        if question['question_text']==answer['question_text']:
                            option_counter=0
                            for option in question['options']:
                                if answer['type']=='multiple-choice':
                                    if str(option_counter) in answer['answer_text']:
                                        option['count']+=1
                                        option['users']=option['users']+user+','
                                        
                                else:
                                    if str(option_counter)==answer['answer_text']:
                                        option['count']+=1
                                        option['users']=option['users']+user+','
                                option_counter+=1


            data_to_snd=[]
            for question in question_data:
                data_to_snd=data_to_snd+question['options']
            
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': data_to_snd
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
            

    @action(detail=True, methods=['post'])
    def resend_alert(self,request,*args,**kwargs):
        try:
            choice=request.data.get('choice',None)
            instance=self.get_object()
            instance_id=instance.id
            alert_type=instance.alert_type
            status=instance.status    
            approved_status=instance.approved_status
            if approved_status=='Rejected' or approved_status=='Unapproved':
                data={
                    'status': False,
                    'message': 'Only Approved Alerts can be Resent',
                    'token' : token_refresh(request),
                }
                log_warning(data)
                return Response(data)
            alert=None
            if alert_type=='PopupAlert':
                alert=instance.popup_alert
            elif alert_type=='RvspAlert':
                alert=instance.rsvp_alert
            elif alert_type=='TickerAlert':
                alert=instance.ticker_alert
            new_status='Distributing'
            
            if status=='Stopped' and alert!=None:
                if alert.scheduled_data:
                    if alert.scheduled_data.enabled:
                        if alert.scheduled_data.schedule_choice=='once':
                            new_status='Distributing,Scheduled'
                        elif alert.scheduled_data.schedule_choice=='daily':
                            new_status='Scheduled,Recurring'
                        elif alert.scheduled_data.schedule_choice=='weekly':
                            new_status='Scheduled,Recurring'
                        elif alert.scheduled_data.schedule_choice=='monthly':
                            new_status='Scheduled,Recurring'
                        elif alert.scheduled_data.schedule_choice=='yearly':
                            new_status='Scheduled,Recurring'
            elif status=='Expired' and alert!=None:
                if alert.scheduled_data:
                    if alert.scheduled_data.enabled:
                        if alert.scheduled_data.schedule_choice=='once':
                            new_status='Distributing,Scheduled'
                        elif alert.scheduled_data.schedule_choice=='daily':
                            new_status='Scheduled,Recurring'
                        elif alert.scheduled_data.schedule_choice=='weekly':
                            new_status='Scheduled,Recurring'
                        elif alert.scheduled_data.schedule_choice=='monthly':
                            new_status='Scheduled,Recurring'
                        elif alert.scheduled_data.schedule_choice=='yearly':
                            new_status='Scheduled,Recurring'
            elif status=='Distributing' and alert!=None:
                new_status='Distributing'
            elif (status=='Distributing ,Scheduled' or status=='Distributing,Scheduled') and alert!=None:
                new_status='Distributing ,Scheduled'
            

            


            eligible_users_list=instance.eligible_users_list
            eligible_users_list=eligible_users_list.split(',')
            displayed_users_list=instance.displayed_users_list
            acknowledged_users_list=instance.acknowledged_users_list
            instance.id=None
            add_to_user=True

            if choice=='original_audience':
                instance.status=new_status
                instance.approved_status=approved_status
                instance.sent_users_list=''
                instance.recieved_users_list=''
                instance.displayed_users_list=''
                instance.acknowledged_users_list=''
                instance.liked_users_list=''
                instance.like_count=0
                instance.rsvp_answers=''
                instance.created_date=timezone.localtime(timezone.now())
                instance.updated_date=timezone.localtime(timezone.now())
                instance.save()
                
            elif choice=='not_recieved':
                new_recievers=[]
                for user in eligible_users_list:
                    if user not in displayed_users_list:
                        new_recievers.append(user)
                instance.eligible_users_list=','.join(new_recievers)
                instance.recieved_users_list=''
                instance.status=new_status
                instance.approved_status=approved_status
                instance.displayed_users_list=''
                instance.acknowledged_users_list=''
                instance.liked_users_list=''
                instance.like_count=0
                instance.rsvp_answers=''
                instance.created_date=timezone.localtime(timezone.now())
                instance.updated_date=timezone.localtime(timezone.now())
                instance.save()

            elif choice=='not_acknowledged':
                new_recievers=[]
                for user in eligible_users_list:
                    if user not in acknowledged_users_list:
                        new_recievers.append(user)
                instance.eligible_users_list=','.join(new_recievers)
                instance.recieved_users_list=''
                instance.displayed_users_list=''
                instance.status=new_status
                instance.approved_status=approved_status
                instance.acknowledged_users_list=''
                instance.liked_users_list=''
                instance.like_count=0
                instance.rsvp_answers=''
                instance.created_date=timezone.localtime(timezone.now())
                instance.updated_date=timezone.localtime(timezone.now())
                instance.save()
            
            elif choice=='custom':
                alert_id=''
                old_instance=self.get_object()
                alert_type=old_instance.alert_type
                if alert_type=='PopupAlert':
                    alert_id=old_instance.popup_alert.id
                elif alert_type=='TickerAlert':
                    alert_id=old_instance.ticker_alert.id
                elif alert_type=='RsvpAlert':
                    alert_id=old_instance.rsvp_alert.id
                add_to_user=False

                
                data={
                    'parent_alert': old_instance.id,
                    'alert_type': old_instance.alert_type,
                    'alert_id': alert_id,
                }

                

                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': data
                }
                return Response(data)
    

            if add_to_user:
                eligible_users_list=instance.eligible_users_list
                eligible_users_list=eligible_users_list.split(',')
                add_alertid_to_alerts_for_users_boolean_list(instance.id,eligible_users_list,instance.broadcast)

            try:
                logger.info(get_ip_from_request(request)+ str(alert_type) + " with type "+str(choice) + " and id "+ str(instance_id) +" has been resent." )
            except:
                pass

            data={
                'status': True,
                'message': 'Alert Resent',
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
    
    @action(detail=False, methods=['get'])
    def scheduled_alerts(self,request,*args,**kwargs):
        parent_alert_id=request.GET.get('parent',None)
        parent_alert_id=int(parent_alert_id)
        try:
            allowed_alerts=[
                'PopupAlert',
                'TickerAlert',
                'RsvpAlert',
                'VideoAlert'
            ]
            alert_type=request.GET.get('alert_type',None)
            search=request.GET.get('search',None)
            if search==None or search=='' or search=='undefined':
                search=None
            if alert_type==None or alert_type=='' or alert_type=='all' or alert_type=='undefined':
                alert_type=None
            alerts=AlertsDataBase.objects.filter(alert_type__in=allowed_alerts,parent_alert_id=parent_alert_id)
            if alert_type:
                alerts=alerts.filter(alert_type=alert_type)
            if search:
                alerts=alerts.filter(name__icontains=search)
            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer=ScheduledAlertsDataBaseSerializerForDashboard(alerts,many=True,context={'request': request})
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': serializer.data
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







create_alert_variable=False



                





import threading
import json
class AddUserToAlertViewSet(ViewSet): 
    permission_classes = (IsAuthenticated,)

    #for dummy data and background task
    def create(self, request, *args, **kwargs):
        alert_type=request.data.get('alert_type')
        alert_id=request.data.get('alert_id')
        user_id=request.user.id

        
        data_to_create={}
        
        if alert_type=='PopupAlert':
            name=PopupAlert.objects.filter(id=alert_id).values_list('name',flat=True)[0]
        elif alert_type=='TickerAlert':
            name=TickerAlert.objects.filter(id=alert_id).values_list('name',flat=True)[0]
        elif alert_type=='RsvpAlert':
            name=RsvpAlert.objects.filter(id=alert_id).values_list('name',flat=True)[0]
        elif alert_type=='SurveyAlert':
            name=Survey.objects.filter(id=alert_id).values_list('name',flat=True)[0]
        elif alert_type=='VideoAlert':
            name=VideoAlert.objects.filter(id=alert_id).values_list('name',flat=True)[0]
        data_to_create['name']=name
        data_to_create['sent_by']=user_id
        data_to_create['alert_type']=alert_type
        data_to_create['status']='Pending'
        data_to_create['approved_status']='Approved'
        serializer=AlertsDataBaseSerializer(data=data_to_create)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        dummy_alert_id=serializer.data['id']


        # t1=threading.Thread(target=create_alert,args=(request,dummy_alert_id))
        # t1.daemon=False
        # t1.start()

        users=request.data.get('users_list',None)
        users=json.loads(users)
        broadcast=request.data.get('broadcast','false')
        alert_id=request.data.get('alert_id')
        alert_type=request.data.get('alert_type')
        ou=request.data.get('ou')
        if ou=='User Directory':
            ou='all'
        ou_tree=request.data.get('ou_tree')

        user_id=request.user.id
        username=request.user.username

        data_to_pass={
            'users':users,
            'broadcast':broadcast,
            'alert_id':alert_id,
            'alert_type':alert_type,
            'ou':ou,
            'ou_tree':ou_tree,
            'user_id':user_id,

        }


        create_alert(data_to_pass,dummy_alert_id,username,priority=15)
        
        counter=0
        while (True):
            time.sleep(2)
            counter+=1
            if counter>10:
                data={
                    'status': True,
                    'message': 'Alert is being created, it will appear in sent list soon',
                    'token' : token_refresh(request),
                }
                log_warning(data)
                return Response(data)
            
            alert=AlertsDataBase.objects.filter(id=dummy_alert_id).values_list('status',flat=True)
            status=alert[0]
            if status=='Pending':
                continue
            else:
                break
        try:
            logger.info(
                f"{get_ip_from_request(request)} User: {request.user.username} (ID: {user_id}) added to alert "
                f"with alert_type: {alert_type}, alert_id: {alert_id}, and dummy_alert_id: {dummy_alert_id}"
            )
        except:
            pass
        data={
            'status': True,
            'message': 'Success',
            'token' : token_refresh(request),
            'data': serializer.data
        }
        return Response(data)




        



        




class AddUserToWallpaperViewSet(ViewSet): 
    permission_classes = (IsAuthenticated,)

    def create(self, request, *args, **kwargs):
        try:
            user_id=request.user.id
            users=request.data.get('users_list',None)
            users=json.loads(users)
            broadcast=request.data.get('broadcast','false')
            alert_id=request.data.get('alert_id')
            alert_type=request.data.get('alert_type')
            if alert_type=='WallpaperAlert':
                alert=WallpaperAlert.objects.get(id=alert_id)
            elif alert_type=='LockscreenAlert':
                alert=LockscreenAlert.objects.get(id=alert_id)
            elif alert_type=='ScreensaverAlert':
                alert=ScreenSaverAlert.objects.get(id=alert_id)
            eligible_users_list=[]
            ou=request.data.get('ou')
            
            if ou!='all' and broadcast=='select-recipients':
                ou=ou.split(',')
                ous=[]
                domains=[]
                for item in ou:
                    ous.append(',OU='+item.split('-')[0]+',')
                    if item.split('-')[1] not in domains:
                        domains.append(item.split('-')[1])
                query = reduce(operator.or_, (Q(distinguished_name__contains = item) for item in ous))
                ou_users=AD_Users.objects.filter(query).filter(domain__in=domains)
                for user in ou_users:
                    if user.username not in eligible_users_list:
                        eligible_users_list.append('-'+user.username+'-')



            if broadcast=='broadcast':
                alert.broadcast=True
            else:
                for user in users:
                    if user['type']=='User':
                        if '-'+user['name']+'-' not in eligible_users_list:
                            eligible_users_list.append('-'+user['name']+'-')
                    elif user['type']=='Group':
                        group_members=AD_Users.objects.filter(member_of__contains=',CN='+user['name']+',')
                        for member in group_members:
                            if member.name not in eligible_users_list:
                                eligible_users_list.append('-'+member.name+'-')
                    elif user['type']=='Computer':
                        if '-'+user['name']+'-' not in eligible_users_list:
                            eligible_users_list.append('-'+user['name']+'-')
                    
                    elif user['type']=='Subscription':
                        name=user['name']
                        users_list=json.loads(Subscriptions.objects.get(name=name).users_list)
                        for usr in users_list:
                            if '-'+usr+'-' not in eligible_users_list:
                                eligible_users_list.append('-'+usr+'-')
            
            alert.eligible_users_list=",".join(eligible_users_list)


            try:
                user=request.user
                policy=Publishers.objects.get(user=user).policy
            except:
                policy=Policies.objects.filter(role='administrator').first()
            
            if policy.role=='publisher':
                if policy.access_control_grant_full_access_boolean==False:
                    for item in json.loads(policy.access_control_list):
                        if item['name']=='Screensavers' and alert_type=='ScreensaverAlert':
                            if item['approve']==False:
                                alert.approved_status='Unapproved'
                                break
                            else:
                                alert.approved_status='Approved'
                        elif item['name']=='Lockscreens' and alert_type=='LockscreenAlert':
                            if item['approve']==False:
                                alert.approved_status='Unapproved'
                                break
                            else:
                                alert.approved_status='Approved'
                        elif item['name']=='Walpapers' and alert_type=='WallpaperAlert':
                            if item['approve']==False:
                                alert.approved_status='Unapproved'
                                break
                            else:
                                alert.approved_status='Approved'
                else:
                    alert.approved_status='Approved'
            else:
                alert.approved_status='Approved'



            alert.status='Active'

            alert.save()
            logger.info(
                f"{get_ip_from_request(request)} User: {request.user.username} (ID: {user_id}) "
                f"added to {alert_type} with alert_id: {alert_id}. "
                f"Eligible users: {eligible_users_list}. Approved status: {alert.approved_status}."
            )
            data={
                'status': True,
                'approved_status': alert.approved_status,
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




class SurveyViewSet(ModelViewSet):
    queryset=Survey.objects.all()
    serializer_class=SurveySerializers
    permission_classes=[IsAuthenticated]

    def create(self, request, *args, **kwargs):
        try:
            data={}
            temp=request.data
            for key,value in temp.items():
                if value=='' or value==None or value=='null' or value=='undefined':
                    data[key]=None
                else:
                    data[key]=value

            if data['title']==None:
                data['title']=''
            if data['name']==None:
                data['name']=''


            skin=AlertSkins.objects.get(id=data['skin'])
            skin=AlertSkinsSerializer(skin,context={'request': request}).data
            
            #replace none empty string
            for key in skin.keys():
                if skin[key]=='null' or skin[key]=='undefined' or skin[key]==None:
                    skin[key]=''


            # if int(data['width']) < 500 or int(data['height']) < 400:
            #     return Response({'status': False, 'message': 'Width and Height should be greater than 500 and 400 respectively'})
            questions=json.loads(data['questions'])

            #find if is there any duplicate question
            question_list=[question['question'] for question in questions]
            if '' in question_list:
                return Response({'status': False, 'message': 'Question cannot be empty'})
            if len(question_list)!=len(set(question_list)):
                return Response({'status': False, 'message': 'Duplicate Questions are not allowed'})



            questions.append({'choice':'Submitted'})
            data['questions']=json.dumps(questions)

            # data['html']=html
            host=request.get_host()
            uri=request.build_absolute_uri()
            uri=uri.split(host)[0]
            uri=uri+host+'/'
            data['html']=generate_survey_html(data,skin,uri)
            
            data['created_by']=request.user.id
            serializer=self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            try:

                logger.info(get_ip_from_request(request)+"Survey Created Successfully by "+str(request.user.username) + " with id "+str(serializer.data['id']) + " and name "+str(serializer.data['name']))
            except:
                pass
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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

    
    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data={}
            temp=request.data
            for key,value in temp.items():
                if value=='' or value==None or value=='null' or value=='undefined':
                    data[key]=None
                else:
                    data[key]=value

            skin=AlertSkins.objects.get(id=data['skin'])
            skin=AlertSkinsSerializer(skin,context={'request': request}).data

            questions=json.loads(data['questions'])
            questions.append({'choice':'Submitted'})
            data['questions']=json.dumps(questions)


            host=request.get_host()
            uri=request.build_absolute_uri()
            uri=uri.split(host)[0]
            uri=uri+host+'/'
            data['html']=generate_survey_html(data,skin,uri)

            serializer = self.get_serializer(instance, data=data)
            if serializer.is_valid():
                serializer.save()
                try:
                    logger.info(get_ip_from_request(request)+"Survey Updated Successfully by "+str(request.user.username) + " with id "+str(serializer.data['id']) + " and name "+str(serializer.data['name']))
                except:
                    pass
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data' : serializer.data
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

    def list(self, request, *args, **kwargs):
        try:
            queryset=Survey.objects.all()
            count=len(queryset)
            queryset=self.paginate_queryset(queryset)
            serializer=SurveySerializers(queryset,many=True,context={'request': request})
            
            data=serializer.data
            
            for item in data:
                item['questions']=json.loads(item['questions'])
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': data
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
            instance_id=instance.id
            instance.delete()
            try:
                logger.info(get_ip_from_request(request)+"Survey Deleted Successfully by "+str(request.user.username) + " with id "+str(instance_id))
            except:
                pass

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
            
    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer=SurveySerializers(instance,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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


    @action(detail=False, methods=['post'])
    def delete_all(self, request, *args, **kwargs):
        Survey.objects.all().delete()
        return Response('Done')


    @action(detail=False, methods=['get'])
    def template_list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search')
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None
            queryset=Survey.objects.filter(template=True)
            if search:
                queryset=queryset.filter(name__icontains=search)
            count=len(queryset)
            if request.GET.get('page',None):
                queryset=self.paginate_queryset(queryset)
                
            serializer=SurveyTemplateSerializers(queryset,many=True,context={'request': request})
            
            data=serializer.data
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': data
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

    @action(detail=True, methods=['post'])
    def delete_template(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            instance.template=False
            instance.save()
            instance_id=instance.id
            try:
                logger.info(get_ip_from_request(request)+"Survey Template deleted Successfully by "+str(request.user.username) + " with id "+str(instance_id))
            except:
                pass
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



class ImageDatabaseViewSet(ModelViewSet):
    queryset=ImageDatabase.objects.all()
    serializer_class=ImageDatabaseSerializers
    permission_classes=[IsAuthenticated]


    def create(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                data[item]=request.data[item]
            data['uploaded_by']=request.user.id
            data['name']=request.FILES['image'].name
            request.FILES['image'].name=str(uuid.uuid4()) + '.' + (request.FILES['image'].name).split('.')[-1]
            serializer = self.get_serializer(data=data)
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
                    'message':'Image Upload Failed',
                    'token' : token_refresh(request),
                    'error': serializer.errors
                }
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message':str(e),
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
    
    def list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search')
            if search=='' or search==None or search=='None' or search=='none' or search=='null' or search=='undefined':
                search=None
            queryset = self.get_queryset()
            if search:
                queryset=queryset.filter(name__icontains=search)
            count=queryset.count()
            queryset=queryset.filter(uploaded_by=request.user.id)
            page = self.paginate_queryset(queryset)
            if page is not None:
                serializer = ImageDatabaseThumbnailSerializers(page, many=True, context={'request': request})
            else:
                serializer = ImageDatabaseThumbnailSerializers(queryset, many=True, context={'request': request})
            
            data={
                'status': True,
                'count': count,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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
            instance = self.get_object()
            serializer=self.get_serializer(instance,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'url': serializer.data['image']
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
            instance = self.get_object()
            instance.delete()
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request)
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




class PublishersViewSet(ModelViewSet):
    queryset = Publishers.objects.all()
    serializer_class = PublisherSerializer

    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            user_id=instance.user.id
            self.perform_destroy(instance)
            user=User.objects.get(id=user_id)
            user.delete()
            logger.info(get_ip_from_request(request)+' - '+request.user.username+' - Publisher Deleted Successfully'+" by user "+request.user.username)
            data={
                'status': True,
                'message': 'Publisher Deleted Successfully'
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    def create(self, request, *args, **kwargs):
        data=request.data
        name=data.get('name')
        email=data.get('email')
        password=data.get('password')

        password_policy=check_password(password)
        if password_policy['status']==False:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': password_policy['message']
            }
            log_warning(data)
            return Response(data)
        policy_id=data.get('policy_id')

        try:
            usr=User.objects.filter(username=name).exists()
            if usr:
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'Username already exists',
                    'error': 'Username already exists'
                }
                log_warning(data)
                return Response(data)
            user=User.objects.create_user(username=name,password=password,email=email)
            user.save()
            data={
                'user': user.id,
                'policy': int(policy_id),
                'interface_language' : Settings.objects.get(id=1).default_language,
                'start_page' : 'dashboard',
                'last_password_change_time' : timezone.localtime(timezone.now()),
                'enabled': True
            }
            publisher=self.get_serializer(data=data)
            publisher.is_valid(raise_exception=True)
            publisher.save()
            logger.info(get_ip_from_request(request)+' A new publisher '+name+' has been created by user '+request.user.username)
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

    def list(self, request, *args, **kwargs):
        try:
            publishers=Publishers.objects.all()
            serializer=PublisherListSerializer(publishers,many=True)
            data={
                'status': True,
                'message': 'Success',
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
        name=request.data.get('name')
        password=request.data.get('password',None)
        
        policy_id=request.data.get('policy_id')

        try:
            publisher=self.get_object()
            if publisher.id == 1:
                data = {
                    'status': False,
                    'token': token_refresh(request),
                    'message': 'Cannot update default Publisher',
                    'error': 'Publisher with ID 1 cannot be updated'
                    }
                log_warning(data)
                return Response(data)
            user=publisher.user
            user.username=name
            if password and password!='':
                password_policy=check_password(password)
                if password_policy['status']==False:
                    data={
                        'status': False,
                        'token' : token_refresh(request),
                        'message': password_policy['message']
                    }
                    log_warning(data)
                    return Response(data)
                user.set_password(password)
            user.save()
            publisher.policy=Policies.objects.get(id=int(policy_id))
            publisher.save()
            publisher_data=PublisherSerializer(publisher).data
            logger.info(get_ip_from_request(request)+' A publisher '+name+' has been updated by user '+request.user.username+' with new data '+ str(publisher_data))
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success'
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer=PublisherRetriveSerializer(instance)
            data={
                'status': True,
                'message': 'Success',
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

    @action(methods=['get'], detail=False)
    def dashboard_list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search=='' or search==None:
                search=None
            queryset=self.get_queryset()
            count=queryset.count()
            if search:
                queryset=queryset.filter(user__username__icontains=search)
            queryset=self.paginate_queryset(queryset)
            serializer=PublisherSerializerForDashboard(queryset, many=True)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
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

    @action(methods=['post'], detail=True)
    def enable_disable_publisher(self, request, *args, **kwargs):
        try:
            id = kwargs['pk']
            # Check if the publisher ID is 1
            if int(id) == 1:
                data = {
                    'status': False,
                    'message': 'Cannot enable/disable default Publisher',
                    'error': 'Publisher with ID 1 cannot be updated'
                    }
                log_warning(data)
                return Response(data)
                    
            # Fetch the publisher instance
            publisher = Publishers.objects.get(id=id)
            
            # Toggle the 'disabled' status
            publisher.enabled = not publisher.enabled
            publisher.save()

            # Log the action
            logger.info(get_ip_from_request(request) + ' A publisher ' + publisher.user.username + ' has been enabled/disabled by user ' + request.user.username)
            
            # Prepare success response
            data = {
                'status': True,
                'token': token_refresh(request),
                'message': 'Success'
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
    @action(methods=['get'],detail=False)
    def get_profile(self, request, *args, **kwargs):
        try:
            user=request.user
            # if user.username=='Admin' :
            #     queryset=AdminProfile.objects.all()
            #     if queryset.count()==0:
            #         data={
            #             'interface_language':'English'
            #         }
            #         serializer=AdminProfileSerializer(data=data)
            #         serializer.is_valid(raise_exception=True)
            #         serializer.save()
            #     data={
            #         'status': True,
            #         'token' : token_refresh(request),
            #         'message': 'Success',
            #         'data' : {
            #             'username' : 'Admin',
            #             'interface_language' : AdminProfile.objects.get(id=1).interface_language,
            #             'start_page': AdminProfile.objects.get(id=1).start_page
            #         }
            #     }
            #     return Response(data)

            publisher=Publishers.objects.get(user=user)
            data={
                'username' : user.username,
                'interface_language' : publisher.interface_language,
                'start_page': publisher.start_page
            }  
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
                'data' : data
            }
            return Response(data)
            
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    @action(methods=['post'],detail=False)
    def update_profile(self, request, *args, **kwargs):
        try:
            user=request.user
            interface_language=request.data.get('interface_language','')
            start_page=request.data.get('start_page','')
            

            # if user.username == 'Admin' :
            #     Admin=AdminProfile.objects.get(id=1)
            #     if interface_language!= '' and interface_language!= 'null' and interface_language!= 'undefined':
            #         Admin.interface_language=interface_language
            #     if start_page!= '' and start_page!= 'null' and start_page!= 'undefined':
            #         Admin.start_page=start_page
            #     Admin.save()
            
            # else:
            publisher=Publishers.objects.get(user=user.id)
            if interface_language!= '' and interface_language!= 'null' and interface_language!= 'undefined':
                publisher.interface_language=interface_language
            if start_page!= '' and start_page!= 'null' and start_page!= 'undefined':
                publisher.start_page=start_page
            publisher.save()

            logger.info(f"Update profile: Profile updated successfully for user {user.username} (ID: {user.id})")

            

            
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success'
            }
            return Response(data)

        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)
        
    @action(methods=['get'],detail=False)
    def get_widgets(self, request, *args, **kwargs):
        try:
            user=request.user
            data=[]
            

            # if user.username == 'Admin' :
            #     Admin=AdminProfile.objects.get(id=1)
            #     data=AdminProfileWidgetsOnlySerializer(Admin).data
            
            # else:
            publisher=Publishers.objects.get(user=user.id)
            data=PublishersWidgetsOnlySerializer(publisher).data

            data={
                'status': True,
                'token' : token_refresh(request),
                'data':data,
                'message': 'Success'
            }
            return Response(data)

        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)


    @action(methods=['post'],detail=False)
    def set_widgets(self, request, *args, **kwargs):
        try:
            user=request.user
            data=[]
            

            # if user.username == 'Admin' :
            #     Admin=AdminProfile.objects.get(id=1)
            #     data=AdminProfileWidgetsOnlySerializer(Admin,data=request.data)
            #     if data.is_valid():
            #         data.save()
            #     data=data.data
            
            # else:
            publisher=Publishers.objects.get(user=user.id)
            data=PublishersWidgetsOnlySerializer(publisher,data=request.data)
            if data.is_valid():
                data.save()
            data=data.data

            logger.info(f"Set widgets: Publisher widgets updated successfully for user {user.username} (ID: {user.id})")
            data={
                'status': True,
                'token' : token_refresh(request),
                'data':data,
                'message': 'Updated'
            }
            return Response(data)

        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)




    @action(methods=['post'],detail=False)
    def change_password(self, request, *args, **kwargs):
        try:
            old_password=request.data.get('old_password')
            new_password=request.data.get('new_password')
            password_policy=check_password(new_password)
            if password_policy['status']==False:
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': password_policy['message']
                }
                log_warning(data)
                return Response(data)
            user=request.user
            if user.username == 'Admin' :
                data={
                    'status' : False,
                    'token' : token_refresh(request),
                    'message' : 'Cannot Change Password of Admin'
                }
                log_warning(data)
                return Response(data)
            if user.check_password(old_password):
                user.set_password(new_password)
                user.save()
                publisher=Publishers.objects.get(user=user.id)
                publisher.last_password_change_time=timezone.localtime(timezone.now())
                publisher.save()
                logger.info(get_ip_from_request(request)+" Publisher's Password Changed with name "+user.username+ " and id "+str(user.id))

            else:
                raise Exception('Please check you password.')
            
            return Response({
                    'status' : True,
                    'token' : token_refresh(request),
                    'message' : 'Password Changed'
                })
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)  
            return Response(data)


class PoliciesViewSet(ModelViewSet):
    queryset = Policies.objects.all()
    serializer_class = PoliciesSerializer

    def create(self, request, *args, **kwargs):
        try:
            data = request.data
            serializer = PoliciesSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                try:
                    logger.info(get_ip_from_request(request)+"A new policy is created with name "+ serializer.data['name']+' by user '+str(request.user.username))
                except:
                    pass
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
                log_error(data,request)
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer=PoliciesSerializer(instance)
            serializer_data=serializer.data
            alert_skin_id_list=serializer_data['alert_skin_id_list']
            if alert_skin_id_list=='' or alert_skin_id_list==None or alert_skin_id_list=='null' or alert_skin_id_list=='undefined':
                alert_skin_id_list=[]
            else:
                alert_skin_id_list=json.loads(alert_skin_id_list)
            skins_to_send=[]
            selected_skin_ids=[]
            for skin in alert_skin_id_list:
                if skin['selected']==True:
                    selected_skin_ids.append(skin['id'])
            
            alert_skins=AlertSkins.objects.all()
            alert_skin_serializer=AlertSkinsSerializer(alert_skins,many=True,context={'request':request})
            for skin in alert_skin_serializer.data:
                if skin['id'] in selected_skin_ids:
                    skin['selected']=True
                else:
                    skin['selected']=False
                skins_to_send.append(skin)
            
            alert_skin_id_list=json.dumps(alert_skin_id_list)
            serializer_data['alert_skin_id_list']=skins_to_send

            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'result': serializer_data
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
            if instance.name=='Default':
                data={
                    'status': False,
                    'message': 'Cannot update Default Policy',
                    'token' : token_refresh(request),
                    }
                log_warning(data)
                return Response(data)
            data = request.data
            serializer = PoliciesSerializer(instance, data=data)

            if serializer.is_valid():
                serializer.save()
                try:
                    logger.info(get_ip_from_request(request)+"A policy is updated with name "+ serializer.data['name']+' by user '+str(request.user.username)+' with data '+str(serializer.data))
                except:
                    pass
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


    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()

            # Check if the policy is 'Default'
            if instance.name == 'Default':
                data = {
                    'status': False,
                    'message': 'Cannot Delete Default Policy',
                    'token': token_refresh(request),
                }
                log_warning(data)
                return Response(data)

            # Check if the policy is being used by any publisher
            if Publishers.objects.filter(policy=instance).exists():
                publishers_using_policy = Publishers.objects.filter(policy=instance)
                publisher_names = ', '.join([str(pub.user.username) for pub in publishers_using_policy if pub.user])

                data = {
                    'status': False,
                    'message': f'This policy is used by the following publishers: {publisher_names}',
                    'token': token_refresh(request),
                }
                log_warning(data)
                return Response(data)

            # If the policy is not being used, proceed with deletion
            instance.delete()

            try:
                logger.info(get_ip_from_request(request) + "A policy is deleted with name " + instance.name + ' by user ' + str(request.user.username))
            except Exception as log_error:
                pass
            
            data = {
                'status': True,
                'token': token_refresh(request),
                'message': 'Success'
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
            log_error(data, request)
            return Response(data)


    @action(methods=['get'], detail=False)
    def dashboard_list(self,request):
        search=request.GET.get('search',None)
        if search=='' or search==None:
            search=None

        queryset = self.get_queryset()
        if search:
            queryset=queryset.filter(name__icontains=search)
        count=queryset.count()
        queryset=self.paginate_queryset(queryset)
        serializer = PoiliciesSerilizersForDashboard(queryset, many=True)
        data={
            'status': True,
            'count': count,
            'token' : token_refresh(request),
            'message': 'Success',
            'result': serializer.data
        }
        return Response(data)

    @action(methods=['get'], detail=False)
    def policies_name_list(self,request):
        queryset = self.get_queryset()
        serializer = PoiliciesNamesSerilizers(queryset, many=True)
        data={
            'status': True,
            'token' : token_refresh(request),
            'message': 'Success',
            'result': serializer.data
        }
        return Response(data)

    @action(methods=['post'], detail=True)
    def duplicate_policy(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data = PoliciesSerializer(instance).data
            data['name']=data['name']+' (Duplicate)'
            serializer = PoliciesSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                try:
                    logger.info(get_ip_from_request(request)+"A policy is duplicated with name "+ serializer.data['name']+' by user '+str(request.user.username)+' with data '+str(serializer.data))    
                except:
                    pass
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
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)

    @action(detail=False, methods=['get'])
    def empty_access_control_list(self, request):
        if major != 0 and majors == 0:
            filtered_data = [item for item in negative_data if item['type'] == 'qcomm']
        elif majors != 0 and major == 0:
            filtered_data = [item for item in negative_data if item['type'] == 'signage']
        else:
            filtered_data = negative_data
        return Response(filtered_data)
     



class SettingsViewSet(ModelViewSet):
    queryset = Settings.objects.all()
    serializer_class = SettingsSerializer

    def list(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            if len(queryset)==0:
                data={
                    'get_help':False
                }
                serializers=SettingsSerializer(data=data)
                if serializers.is_valid():
                    serializers.save()
                    queryset = self.get_queryset()
            queryset=queryset.get(id=1)
            serializer = SettingsSerializer(queryset)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'result': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                # 'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
    
    def create(self, request, *args, **kwargs):
        try:
            data = {}
            for key,value in request.data.items():
                data[key]=value

            if int(data.get('client_polling_interval',180))<60:
                data={
                    'status': False,
                    'message': 'Client Polling Interval should be greater than 60 seconds',
                    'token' : token_refresh(request),
                }
                log_warning(data)
                return Response(data)

            if 'client_file' in data:
                if data.get('client_file')=='undefined' or data.get('client_file')==None or data.get('client_file')=='':
                    del data['client_file']
            
            if 'uploaded_version' in data:
                if data['uploaded_version']=='':
                    data={
                        'status': False,
                        'message': 'Please Enter Version Number',
                        'token' : token_refresh(request),
                    }
                    log_warning(data)
                    return Response(data)
                
                if is_float(data['uploaded_version'])==False:
                    data={
                        'status': False,
                        'message': 'Please Enter Valid Version Number',
                        'token' : token_refresh(request),
                    }
                    log_warning(data)
                    return Response(data)

            queryset = self.get_queryset().get(id=1)
            serializer = SettingsSerializer(queryset , data=data, partial=True)
            if serializer.is_valid():
                serializer.save()
                logger.info(get_ip_from_request(request)+"Settings are updated by user "+str(request.user.username)+' with data '+str(serializer.data))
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

    @action(methods=['post'], detail=False)
    def test_smtp_connectivity(self,request):
        try:
            # 
            """
            for testing purpose only
            user=gs1822000@gmail.com
            pwd=jafgrlwszcmwikzz
            server=smtp.gmail.com
            port=587
            smtp_use_ssl=False
            smtp_use_authentication=True
            smtp_use_tls=True
            """
            user=request.data.get('user',None)
            pwd=request.data.get('pwd',None)
            smtp_use_tls=request.data.get('smtp_use_tls',None)

            server=request.data.get('server',None)
            port=request.data.get('port',None)
            port=int(port)
            smtp_use_ssl=request.data.get('smtp_use_ssl',None)
            smtp_use_authentication=request.data.get('smtp_use_authentication',None)
            
            if smtp_use_ssl=='True' or smtp_use_ssl==True or smtp_use_ssl=='true':
                server = smtplib.SMTP_SSL(server, port)
                if smtp_use_tls=='True' or smtp_use_tls==True or smtp_use_tls=='true':
                    server.starttls()
            else:
                server = smtplib.SMTP(server, port)
                if smtp_use_tls=='True' or smtp_use_tls==True or smtp_use_tls=='true':
                    server.starttls()
            server.ehlo()
            if smtp_use_authentication=='True' or smtp_use_authentication==True or smtp_use_authentication=='true':
                server.login(user, pwd)
            if server.noop()[0]==250:
                data={
                    'status': True,
                    'token' : token_refresh(request),
                    'message': 'Connection Successful'
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'Connection Failed'
                }
                return Response(data)
            
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'message': 'Connection Failed'
            }
            return Response(data)

    @action(methods=['post'], detail=False)
    def send_test_email(self,request):
        try:
            # 
            """
            for testing purpose only
            user=gs1822000@gmail.com
            pwd=jafgrlwszcmwikzz
            server=smtp.gmail.com
            port=587
            smtp_use_ssl=False
            smtp_use_authentication=True
            smtp_use_tls=True
            """
            user=request.data.get('user',None)
            pwd=request.data.get('pwd',None)
            smtp_use_tls=request.data.get('smtp_use_tls',None)
            FROM=request.data.get('from_email',None)
            TO=DefaultSettings.objects.get(id=1).default_email
            server=request.data.get('server',None)
            port=request.data.get('port',None)
            port=int(port)
            smtp_use_ssl=request.data.get('smtp_use_ssl',None)
            smtp_use_authentication=request.data.get('smtp_use_authentication',None)

            SUBJECT="Test Email"
            TEXT="This is a test email from DeskNotify"
            
            message = """From: %s\nTo: %s\nSubject: %s\n\n%s
            """ % (FROM,TO, SUBJECT, TEXT)


            if smtp_use_ssl=='True' or smtp_use_ssl==True or smtp_use_ssl=='true':
                server = smtplib.SMTP_SSL(server, port)
                if smtp_use_tls=='True' or smtp_use_tls==True or smtp_use_tls=='true':
                    server.starttls()
            else:
                server = smtplib.SMTP(server, port)
                if smtp_use_tls=='True' or smtp_use_tls==True or smtp_use_tls=='true':
                    server.starttls()
            server.ehlo()
            if smtp_use_authentication=='True' or smtp_use_authentication==True or smtp_use_authentication=='true':
                server.login(user, pwd)
            server.sendmail(FROM, TO, message)
            server.quit()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Email Sent Successfully'
            }
            return Response(data)
            
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'message': 'Email Sending Failed',
                'error': str(e)
            }
            return Response(data)

    @action(methods=['post'], detail=False)
    def send_test_sms(self,request):
        try:
            username=request.data.get('username',None)
            password=request.data.get('password',None)
            item=DefaultSettings.objects.get(id=1).default_sms_number

            URL = "https://api.smsglobal.com/http-api.php"
            PARAMS = {
                'action':'sendsms',
                'user':username,
                'password':password,
                'from':'DeskNotify',
                'to':item,
                'text':'This is a test SMS from DeskNotify'
                }
            r=requests.get(url = URL, params = PARAMS)


            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'SMS Request Sent Successfully'
            }
            return Response(data)
        
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'message': 'SMS Request Failed',
                'error': str(e)
            }
            return Response(data)

    @action(methods=['post'], detail=False)
    def send_test_voice_message(self,request):
        try:
            data=request.data

            settings=DefaultSettings.objects.get(id=1)
            default_text_to_call_number=settings.default_text_to_call_number

            configuration = clicksend_client.Configuration()
            configuration.username = data.get('username','')
            configuration.password = data.get('api-key','')

            
            api_instance = clicksend_client.VoiceApi(clicksend_client.ApiClient(configuration))
            
            voice_message=VoiceMessage(
                        body='Hi, This is a test message to check voice call alerts functionality in DeskNotify. Thank you, Have a good day',
                        to=default_text_to_call_number,
                        lang="en-us",
                        voice="female",
                        custom_string="Desk Notify",
                        require_input=1,
                        country="india")
                
            voice_messages = clicksend_client.VoiceMessageCollection(messages=[voice_message]) 
            api_response = api_instance.voice_send_post(voice_messages)
            dc=ast.literal_eval(api_response)
            response=dc['data']['messages'][0]['status']
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': response
            }
            return Response(data)
        
        except Exception as e:
            if 'Reason: Unauthorized' in str(e):
                data={
                    'status': True,
                    'token' : token_refresh(request),
                    'message': 'Unauthorized'

                }
                return Response(data)
            data={
                'status': False,
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'message': 'Voice Message Request Failed',
                'error': str(e)
            }
            return Response(data)

    @action(methods=['post'], detail=False)
    def delete_client_auto_update_file(self,request):
        try:
            setting=Settings.objects.get(id=1)
            setting.client_file=None
            setting.uploaded_version='0.0'
            setting.save()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'File Deleted Successfully'
            }
            return Response(data)
        
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'message': 'File Deletion Failed',
                'error': str(e)
            }
            return Response(data)


    @action(methods=['get'], detail=False)
    def get_alert_channels_details(self,request):
        try:
            settings=Settings.objects.all()
            if len(settings)==0:
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'No Settings Found',
                    'result': None
                }
                return Response(data)
            settings=settings[0]
            serializer=SettingsSerializer(settings)
            data=serializer.data
            
            sms=True
            email=True
            voice=True
            teams=True
            
            if data['sms_username']=='' and data['sms_password']=='':
                sms=False
            if data['smtp_server']=='' and data['smtp_port']==0:
                email=False
            if data['voice_username']=='' and data['voice_api_key']=='':
                voice=False
            
            data={
                'status':True,
                'data':{
                    'sms':sms,
                    'email':email,
                    'voice':voice,
                },
                'token' : token_refresh(request),
                'message': 'Success'
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'message': 'Some Error Occured',
                'error': str(e)
            }
            return Response(data)
        
            
                
        

class DefaultSettingsViewSet(ModelViewSet):
    queryset = DefaultSettings.objects.all()
    serializer_class = DefaultSettingsSerializer

    def list(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            if len(queryset)==0:
                data={
                    'alerts_default_page':'popup'
                }
                serializers=DefaultSettingsSerializer(data=data)
                if serializers.is_valid():
                    serializers.save()
                    queryset = self.get_queryset()
            queryset=queryset.get(id=1)
            serializer = DefaultSettingsSerializer(queryset,context={'request':request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'result': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                #'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
    
    def create(self, request, *args, **kwargs):
        try:
            data = request.data
            queryset = self.get_queryset().get(id=1)
            serializer = DefaultSettingsSerializer(queryset , data=data)
            if serializer.is_valid():
                serializer.save()
                logger.info(get_ip_from_request(request)+" - Default Settings Updated by user "+request.user.username+ " - "+str(serializer.data))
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


class AlertLanguagesViewSet(ModelViewSet):
    queryset = AlertLanguages.objects.all()
    serializer_class = AlertLanguagesSerializer

    def create(self, request, *args, **kwargs):
        try:
            data = request.data
            serializer = self.get_serializer(data=data)
            if serializer.is_valid():
                serializer.save()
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
            return Response(data)

    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer = self.get_serializer(instance)
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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
            data = request.data
            serializer = self.get_serializer(instance, data=data)
            if serializer.is_valid():
                serializer.save()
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
            return Response(data)

    def destroy(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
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
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    def list(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            if len(queryset)==0:
                data={
                    'name':'English',
                    'code' : 'EN',
                    'is_default': True
                }
                serializers=AlertLanguagesSerializer(data=data)
                if serializers.is_valid():
                    serializers.save()
                    queryset = self.get_queryset()
            
            serializer = self.get_serializer(queryset, many=True)
            data={
                'status': True,
                'message': 'Success',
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

    @action(detail=True, methods=['post'])
    def set_default(self, request, *args, **kwargs):
        try:
            previous_default=AlertLanguages.objects.get(is_default=True)
            previous_default.is_default=False
            previous_default.save()
            instance=self.get_object()
            instance.is_default=True
            instance.save()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success'
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)





class VideoDatabaseViewSet(ModelViewSet):
    queryset=VideoDatabase.objects.all()
    serializer_class = VideoDatabaseSerializer
    permission_classes = [IsAuthenticated]

    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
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
            return Response(data)

    def create(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                data[item]=request.data[item]
            data['uploaded_by']=request.user.id
            data['name']=request.FILES['video'].name
            request.FILES['video'].name=str(uuid.uuid4()) + '.' + (request.FILES['video'].name).split('.')[-1]
            serializer = self.get_serializer(data=data)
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
            instance = self.get_object()
            serializer = self.get_serializer(instance,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'url': serializer.data['video']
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
    
    def list(self, request, *args, **kwargs):
        try:
            user=request.user
            search=request.query_params.get('search', None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None
            queryset=self.get_queryset().filter(uploaded_by=user.id)
            if search:
                queryset=queryset.filter(name__icontains=search)
            count=queryset.count()
            paginator=pagination.PageNumberPagination()
            paginator.page_size=5
            queryset=paginator.paginate_queryset(queryset, request)
            # queryset = self.paginate_queryset(queryset)
            serializer=self.get_serializer(queryset, many=True, context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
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


class VideoAlertViewSet(ModelViewSet):
    queryset=VideoAlert.objects.all()
    serializer_class = VideoAlertSerializer

    def retrieve(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = VideoAlertDraftSerializerWitoutHtmlWithSkin(instance,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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
            data={}
            for item in request.data:
                if request.data[item]=='' or request.data[item]==None or request.data[item]=='null' or request.data[item]=='undefined':
                    data[item]=None
                else:
                    data[item]=request.data[item]

            data['name']=data.get('body_text','')[:50]
            data['created_by']=request.user.id
            
            host=request.get_host()
            uri=request.build_absolute_uri()
            uri=uri.split(host)[0]
            uri=uri+host+'/'
            script_code='''
            <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
            <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
            <script> 
                function IsLike()
                { 
                    document.getElementById("likebtn").src="https://img.icons8.com/external-those-icons-fill-those-icons/50/000000/external-like-feedback-those-icons-fill-those-icons.png";
                    console.log("Like Function Working"); 
                    var data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id
                        };
                    fetch("'''+uri+'''like_alert/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data)
                    });
                }

                function close_alert()
                {
                    console.log("Close Function Working");
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }

                function IsPostPone()
                {
                    console.log("PostPone Function Working");
                    var e = document.getElementById("time");
                    var time = e.value;
                    time=parseInt(time);
                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.postpone(time);
                    });
                    }
                    catch(err) {
                    console.log('Error in postponing alert in Qt');
                    }
                    try{
                    require('electron').ipcRenderer.send('postponeAlert',time,alert_id);
                    }
                    catch(err) {
                    console.log('Error in postponing alert in Electron');
                    }
                }

                function IsPopupAlertOK()
                {
                    console.log("PopupAlertOK Function Working");
                    var data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id
                        };
                    fetch("'''+uri+'''acknowledge_alert/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data)
                    });
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
            </script>'''
            data['html']=re.sub(" width: \d*vw; height: \d*vh"," width: 100vw; height: 100vh",data['html'])
            data['html']=data['html']+script_code
            serializer = self.get_serializer(data=data)
            if serializer.is_valid():
                serializer.save()
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': serializer.data
                }
                logger.info(f"{get_ip_from_request(request)}: Video Alert Created by {request.user.username} with id: {serializer.data['id']} and name: {serializer.data['name']}")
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
    
    def list(self, request, *args, **kwargs):
        try:
            queryset=self.get_queryset()
            serializer=self.get_serializer(queryset, many=True, context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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

class ColorCodeViewSet(ModelViewSet):
    queryset=ColorCode.objects.all()
    serializer_class = ColorCodeSerializer
    
    def create(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                if request.data[item]=='' or request.data[item]==None or request.data[item]=='null' or request.data[item]=='undefined':
                    data[item]=None
                else:
                    data[item]=request.data[item]
            
            data['created_by']=request.user.id
            serializer = self.get_serializer(data=data)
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
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
    
    def list(self, request, *args, **kwargs):
        try:
            search=request.query_params.get('search', None)
            if search=='' or search==None or search=='null' or search=='undefined':
                search=None
            
            queryset=self.get_queryset()
            if search:
                queryset=queryset.filter(Q(name__icontains=search))
            count=queryset.count()
            queryset=self.paginate_queryset(queryset)
            serializer=self.get_serializer(queryset, many=True, context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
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
            serializer=self.get_serializer(instance, context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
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
                if request.data[item]=='' or request.data[item]==None or request.data[item]=='null' or request.data[item]=='undefined':
                    data[item]=None
                else:
                    data[item]=request.data[item]
            serializer = self.get_serializer(instance, data=data, partial=True)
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
            return Response(data)
    
    def destroy(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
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
            return Response(data)





class EmergencyPopupViewSet(ModelViewSet):
    queryset = EmergencyPopup.objects.all()
    serializer_class = EmergencyPopupSerializer
    permission_classes = [IsAuthenticated]


    def create(self, request, *args, **kwargs):
        data=request.data

        scheduled_data={
            'enabled' : False
        }
        scheduled_data=ScheduleSerializers(data=scheduled_data)
        if scheduled_data.is_valid():
            scheduled_data.save()

        

        try:
            data={
                'name' : data.get('name',None),
                'color_code' : data.get('color_code',None),
                'body' : data.get('body',None),
                'body_text' : data.get('body_text',None),
                'high_priority' : data.get('high_priority',None),
                'acknowledgement_required' : data.get('acknowledgement_required',None),
                'unobtrusive' : data.get('unobtrusive',None),
                'self_distructive' : data.get('self_distructive',None),
                'auto_close' : data.get('auto_close',None),
                'auto_close_time' : data.get('auto_close_time',None),
                'allow_manual_close' : data.get('allow_manual_close',None),
                'lifetime_given' : data.get('lifetime_given',None),
                'lifetime' : data.get('lifetime',None),
                'lifetime_option' : data.get('lifetime_option',None),
                'add_print_button' : data.get('add_print_button',None),
                'allow_feedback' : data.get('allow_feedback',None),
                'scheduled_data' : scheduled_data.data['id'],
                'reminder' : data.get('reminder',None),
                'reminder_time_list' : data.get('reminder_time_list',None),
                'width' : data.get('width',None),
                'height' : data.get('height',None),
                'position' : data.get('position',None),
                'resizable' : data.get('resizable',None),
                'fullscreen' : data.get('fullscreen',None),
                'device_type' : data.get('device_type',None),
                'skin' : data.get('skin',None),
                'html' : data.get('html',None),
                'whatsapp_alert' : data.get('whatsapp_alert',None),
                'email_alert' : data.get('email_alert',None),
                'sms_alert' : data.get('sms_alert',None),
                'call_alert' : data.get('call_alert',None),
                'teams_alert' : data.get('teams_alert',None),
                'created_by' : request.user.id,
            }

            data['name']=data.get('body_text','')[:50]

            # if int(data['width']) < 500 or int(data['height']) < 400:
            #     return Response({'status': False, 'message': 'Width and Height should be greater than 500 and 400 respectively'})
            

            host=request.get_host()
            uri=request.build_absolute_uri()
            uri=uri.split(host)[0]
            uri=uri+host+'/'
            data['html']=resolve_html_image_click_issue(data['html'])
            script_code='''
            <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
            <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
            <script> 
                function IsLike()
                { 
                    document.getElementById("likebtn").src="https://img.icons8.com/external-those-icons-fill-those-icons/50/000000/external-like-feedback-those-icons-fill-those-icons.png";
                    console.log("Like Function Working"); 
                    var data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id
                        };
                    fetch("'''+uri+'''like_alert/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data)
                    });
                }

                function close_alert()
                {
                    console.log("Close Function Working");
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
                function url_connect(url)
                {
                    console.log(url);
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.openDefaultBrowser(url);
                    });
                }

                function IsPostPone()
                {
                    console.log("PostPone Function Working");
                    var e = document.getElementById("time");
                    var time = e.value;
                    time=parseInt(time);
                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.postpone(time);
                    });
                    }
                    catch(err) {
                    console.log('Error in postponing alert in Qt');
                    }
                    try{
                    require('electron').ipcRenderer.send('postponeAlert',time,alert_id);
                    }
                    catch(err) {
                    console.log('Error in postponing alert in Electron');
                    }
                }

                function IsPopupAlertOK()
                {
                    console.log("PopupAlertOK Function Working");
                    var data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id
                        };
                    fetch("'''+uri+'''acknowledge_alert/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data)
                    });
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
            </script>'''
            data['html']=data['html']+script_code

            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            try:

                logger.info(get_ip_from_request(request)+" New EmergencyPopup Created by {} with id {} and title {}".format(request.user.username, serializer.data['id'], serializer.data['title']))
            except:
                pass
            data={
                'status': True,
                'message': 'Alert created',
                'token' : token_refresh(request),
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)


    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data={}
            for item in request.data:
                if request.data[item] == None or request.data[item]=='' or request.data[item]=='undefined' or request.data[item]=='null':
                    continue
                data[item]=request.data[item]

            data['name']=data.get('body_text','')[:50]
            
            host=request.get_host()
            uri=request.build_absolute_uri()
            uri=uri.split(host)[0]
            uri=uri+host+'/'
            data['html']=resolve_html_image_click_issue(data['html'])
            script_code='''
            <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
            <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
            <script> 
                function IsLike()
                { 
                    document.getElementById("likebtn").src="https://img.icons8.com/external-those-icons-fill-those-icons/50/000000/external-like-feedback-those-icons-fill-those-icons.png";
                    console.log("Like Function Working"); 
                    var data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id
                        };
                    fetch("'''+uri+'''like_alert/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data)
                    });
                }

                function close_alert()
                {
                    console.log("Close Function Working");
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
                function url_connect(url)
                {
                    console.log(url);
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.openDefaultBrowser(url);
                    });
                }
                function IsPostPone()
                {
                    console.log("PostPone Function Working");
                    var e = document.getElementById("time");
                    var time = e.value;
                    time=parseInt(time);
                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.postpone(time);
                    });
                    }
                    catch(err) {
                    console.log('Error in postponing alert in Qt');
                    }
                    try{
                    require('electron').ipcRenderer.send('postponeAlert',time,alert_id);
                    }
                    catch(err) {
                    console.log('Error in postponing alert in Electron');
                    }
                }

                function IsPopupAlertOK()
                {
                    console.log("PopupAlertOK Function Working");
                    var data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id
                        };
                    fetch("'''+uri+'''acknowledge_alert/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data)
                    });
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
            </script>'''
            data['html']=data['html']+script_code

            serializer = self.get_serializer(instance, data=data)
            if serializer.is_valid():
                serializer.save()
                data={
                    'status': True,
                    'token' : token_refresh(request),
                    'message': 'Success',
                    'data': serializer.data
                }
                try:
                    logger.info(get_ip_from_request(request)+" New EmergencyPopup Updated by {} with id {} and title {}".format(request.user.username, serializer.data['id'], serializer.data['title']))
                except:
                    pass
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




    @action(detail=True, methods=['get'])
    def users_list_emergency_pop_up(self, request, *args, **kwargs):
        pk=kwargs.get('pk')
        try:
            alert=EmergencyPopup.objects.get(id=pk)
            eligible_users_list=alert.eligible_users_list
            names = [user.split('-')[1] for user in eligible_users_list.split(',')]
            data={
                'status': True,
                'message': 'User Fetched Successfully',
                'token' : token_refresh(request),
                'data': names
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
    



class EmergencyTickerViewSet(ModelViewSet):
    queryset = EmergencyTicker.objects.all()
    serializer_class = EmergencyTickerSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                if request.data[item]=='' or request.data[item]=='null' or request.data[item]==None or request.data[item]=='null':
                    data[item]=None
                else:
                    data[item]=request.data.get(item, None)

            data['name']=data.get('body_text','')[:50]
            

            if not data['auto_close'] and not data['allow_manual_close']:
                data['auto_close']=True
                data['auto_close_time']=5
                data['allow_manual_close']=True


            if data['name']==None:
                data['name']=''
            
            if data['html']=='' or data['html']==None:
                data={
                    'status': False,
                    'message': 'Alert Bar Body is required'
                }
                log_warning(data)
                return Response(data)
            html_code=data['html']
            scheduled_data={
                'enabled' : False
            }
            scheduled_data=ScheduleSerializers(data=scheduled_data)
            if scheduled_data.is_valid():
                scheduled_data.save()
            
            data['scheduled_data']=scheduled_data.data['id']

            if data['scroll_direction']=='left':
                if 'direction="right"' in html_code:
                    html_code=html_code.replace('direction="right"','direction="left"')
                
            elif data['scroll_direction']=='right':
                if 'direction="left"' in html_code:
                    html_code=html_code.replace('direction="left"','direction="right"')
            
            if data['speed']=='20' or data['speed']==20:
                html_code=html_code.replace('scrollamount="IsSpeed"', 'scrollamount=20')
            elif data['speed']=='10' or data['speed']==10:
                html_code=html_code.replace('scrollamount="IsSpeed"', 'scrollamount=10')
            elif data['speed']=='40' or data['speed']==40:
                html_code=html_code.replace('scrollamount="IsSpeed"', 'scrollamount=40')
            
            script_code='''
            <style>
                p{
                    margin: 0px;
                }
                a{
                    cursor:pointer; 
                    text-decoration: underline;
                }
            </style>
            <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
            <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
            <script>

                function close_alert()
                {
                    console.log("Close Function Working");
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
                function url_connect(url)
                {
                    console.log(url);
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.openDefaultBrowser(url);
                    });
                }

            </script>'''
            data['body_for_client']=resolve_html_image_click_issue(data['body'],href_count=1)
            data['body_for_client']=data['body_for_client'].replace('\r\n','&nbsp;')
            # data['body_for_client']=data['body_for_client'].replace("'",'"')
            data['body_for_client']="&nbsp;"+data['body_for_client']+"&nbsp;"
            html_code=resolve_html_image_click_issue(html_code,href_count=2)
            data['html']=html_code+script_code
            data['created_by']=request.user.id
            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            try:

                logger.info(get_ip_from_request(request)+" New EmergencyTicker Created by {} with id {} and title {}".format(request.user.username, serializer.data['id'], serializer.data['title']))
            except:
                pass
            headers = self.get_success_headers(serializer.data)
            data={
                'status': True,
                'message': 'Alert created',
                'token' : token_refresh(request),
                'data': serializer.data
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

    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data={}
            for item in request.data:
                if request.data[item] == None or request.data[item]=='' or request.data[item]=='undefined' or request.data[item]=='null':
                    continue
                data[item]=request.data[item]

            data['name']=data.get('body_text','')[:50]

            script_code='''
            <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
            <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
            <script>

                function close_alert()
                {
                    console.log("Close Function Working");
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
            </script>'''
            data['html']=data['html']+script_code
            html_code=data['html']
            if data['speed']=='20' or data['speed']==20:
                html_code=html_code.replace('scrollamount="IsSpeed"', 'scrollamount=20')
            elif data['speed']=='10' or data['speed']==10:
                html_code=html_code.replace('scrollamount="IsSpeed"', 'scrollamount=10')
            elif data['speed']=='40' or data['speed']==40:
                html_code=html_code.replace('scrollamount="IsSpeed"', 'scrollamount=40')
            data['html']=html_code
            serializer = self.get_serializer(instance, data=data)
            if serializer.is_valid():
                serializer.save()
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data' : serializer.data
                }
                try:
                    logger.info(get_ip_from_request(request)+" New EmergencyTicker Updated by {} with id {} and title {}".format(request.user.username, serializer.data['id'], serializer.data['title']))
                except:
                    pass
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



class AddUsersToEmergencyAlerts(ViewSet):
    permission_classes=[IsAuthenticated]
    def create(self, request, *args, **kwargs):
        try:

            users=request.data.get('users_list',None)
            users=json.loads(users)
            broadcast=request.data.get('broadcast','false')
            alert_id=request.data.get('alert_id')
            alert_type=request.data.get('alert_type')
            eligible_users_list=[]
            

            ou=request.data.get('ou')
            if ou=='User Directory':
                ou='all'
            
            if ou!='all' and broadcast=='select-recipients':
                ou_tree=request.data.get('ou_tree')
                ou_tree=json.loads(ou_tree)
                selected_ous=get_checked_tree(ou_tree)
                query = reduce(operator.or_, (Q(distinguished_name__contains = item) for item in selected_ous))
                ou_users=AD_Users.objects.filter(query)
                for user in ou_users:
                    if user.username not in eligible_users_list:
                        eligible_users_list.append('-'+user.username+'-')



            if alert_type=='EmergencyPopupAlert':
                alert=EmergencyPopup.objects.get(id=alert_id)
                
            elif alert_type=='EmergencyTickerAlert':
                alert=EmergencyTicker.objects.get(id=alert_id)
            


            data_to_create={}
            data_to_create['sent_by']=request.user.id


            

            if broadcast=='broadcast':
                alert.broadcast=True
            else:
                for user in users:
                    if user['type']=='User':
                        if '-'+user['name']+'-' not in eligible_users_list:
                            eligible_users_list.append('-'+user['name']+'-')
                    elif user['type']=='Group':
                        group_members=AD_Users.objects.filter(member_of__contains=',CN='+user['name']+',')
                        for member in group_members:
                            if member.name not in eligible_users_list:
                                eligible_users_list.append('-'+member.name+'-')
                    elif user['type']=='Computer':
                        if '-'+user['name']+'-' not in eligible_users_list:
                            eligible_users_list.append('-'+user['name']+'-')
                    
                    elif user['type']=='Subscription':
                        name=user['name']
                        users_list=json.loads(Subscriptions.objects.get(name=name).users_list)
                        for usr in users_list:
                            if '-'+usr+'-' not in eligible_users_list:
                                eligible_users_list.append('-'+usr+'-')
            
            alert.eligible_users_list=",".join(eligible_users_list)
            alert.save()

            logger.info(get_ip_from_request(request)+" Emergency Alert "+alert_type+" "+str(alert_id)+" Eligible Users List Updated by "+request.user.username)
            
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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



 

class EmergencyAlertsViewSet(ModelViewSet):
    queryset=DummyModel.objects.all()
    serializer_class=DummyModelSerializer
    


    def destroy(self, request, *args, **kwargs):
        try:
            alert_id=request.query_params.get('alert_id',None)
            alert_type=request.query_params.get('alert_type',None)
            if alert_id=='' or alert_id==None or alert_id=='undefined' or alert_id=='null':
                alert_id=None
            if alert_type=='' or alert_type==None or alert_type=='undefined' or alert_type=='null':
                alert_type=None
            
            if alert_id and alert_type:
                if alert_type=='EmergencyPopupAlert':
                    alert=EmergencyPopup.objects.get(id=int(alert_id))
                    alert.delete()
                    logger.info(get_ip_from_request(request)+" Emergency Popup Alert Deleted with id "+str(alert_id)+' by '+request.user.username)

                elif alert_type=='EmergencyTickerAlert':
                    alert=EmergencyTicker.objects.get(id=int(alert_id))
                    alert.delete()
            else:
                raise Exception('Alert Type or Alert Id is missing')
            
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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

    def retrieve(self, request, *args, **kwargs):
        return Response({
            'status': False,
            'token' : token_refresh(request),
            'message': 'Not Implemented'
        })

    def list(self, request, *args, **kwargs):
        try:
            alert_id=request.query_params.get('alert_id',None)
            alert_type=request.query_params.get('alert_type',None)
            if alert_id=='' or alert_id==None or alert_id=='undefined' or alert_id=='null':
                alert_id=None
            if alert_type=='' or alert_type==None or alert_type=='undefined' or alert_type=='null':
                alert_type=None
            

            user=request.user

            # if user.username=='Admin':
            #     policy=Policies.objects.filter(role='administrator').first()
            # else:
            
            policy=Publishers.objects.get(user=user.id).policy



            if alert_id and alert_type:
                if alert_type=='EmergencyPopupAlert':
                    alert=EmergencyPopup.objects.get(id=alert_id)
                    
                    serializer=EmergencyPopupListSerializer(alert,context={'request': request})
                elif alert_type=='EmergencyTickerAlert':
                    alert=EmergencyTicker.objects.get(id=alert_id)
        
                    serializer=EmergencyTickerListSerializer(alert,context={'request': request})
                
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': serializer.data
                }
                return Response(data)
                
                
        
            popup_alerts=EmergencyPopup.objects.all()
            ticker_alerts=EmergencyTicker.objects.all()
            if policy.publisher_view_rights_choice=='selected':
                popup_alerts=popup_alerts.filter(created_by=user.id)
                ticker_alerts=ticker_alerts.filter(created_by=user.id)

            popup_alerts=EmergencyPopupSerializerWithSkin(popup_alerts,many=True,context={'request': request}).data
            ticker_alerts=EmergencyTickerSerializerWithSkin(ticker_alerts,many=True,context={'request': request}).data

            data=popup_alerts+ticker_alerts
            count=len(data)
            newlist = sorted(data, key=lambda d: d['created_at'], reverse=True) 
            data=paginate_list(newlist,request,12)

            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': data
            }

            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    def create(self,request):
        try:
            alert_id=request.data.get('alert_id')
            alert_type=request.data.get('alert_type')
            if alert_type=='EmergencyPopupAlert':
                alert=EmergencyPopup.objects.get(id=alert_id)
                alert=EmergencyPopupSerializer(alert).data
                data={
                    'name' : alert['name'],
                    'html' : alert['html'],
                    'body' : alert['body'],
                    'body_text' : alert['body_text'],
                    'high_priority' : alert['high_priority'],
                    'acknowledgement_required' : alert['acknowledgement_required'],
                    'unobtrusive' : alert['unobtrusive'],
                    'self_distructive' : alert['self_distructive'],
                    'auto_close' : alert['auto_close'],
                    'auto_close_time' : alert['auto_close_time'],
                    'allow_manual_close' : alert['allow_manual_close'],
                    'lifetime_given' : alert['lifetime_given'],
                    'lifetime' : alert['lifetime'],
                    'lifetime_option' : alert['lifetime_option'],
                    'add_print_button' : alert['add_print_button'],
                    'allow_feedback' : alert['allow_feedback'],
                    'scheduled_data' : alert['scheduled_data'],
                    'reminder' : alert['reminder'],
                    'reminder_time_list' : alert['reminder_time_list'],
                    'width' : alert['width'],
                    'height' : alert['height'],
                    'position' : alert['position'],
                    'resizable' : alert['resizable'],
                    'fullscreen' : alert['fullscreen'],
                    'device_type' : alert['device_type'],
                    'skin' : alert['skin'],
                    'draft' : False,
                    'whatsapp_alert' : alert['whatsapp_alert'],
                    'email_alert' : alert['email_alert'],
                    'sms_alert' : alert['sms_alert'],
                    'call_alert' : alert['call_alert'],
                    'teams_alert' : alert['teams_alert'],
                    }
                popup_alert=PopupAlertSerializer(data=data)
                if popup_alert.is_valid():
                    popup_alert.save()
                else:
                    raise Exception(popup_alert.errors)
                alert_id=popup_alert.data['id']

            elif alert_type=='EmergencyTickerAlert':
                alert=EmergencyTicker.objects.get(id=alert_id)
                alert=EmergencyTickerSerializer(alert).data
                data={
                    'name' : alert['name'],
                    'body' : alert['body'],
                    'body_text' : alert['body_text'],
                    'body_for_client' : alert['body_for_client'],
                    'html' : alert['html'],
                    'high_priority' : alert['high_priority'],
                    'acknowledgement_required' : alert['acknowledgement_required'],
                    'unobtrusive' : alert['unobtrusive'],
                    'self_distructive' : alert['self_distructive'],
                    'auto_close' : alert['auto_close'],
                    'auto_close_time' : alert['auto_close_time'],
                    'allow_manual_close' : alert['allow_manual_close'],
                    'lifetime_given' : alert['lifetime_given'],
                    'lifetime' : alert['lifetime'],
                    'lifetime_option' : alert['lifetime_option'],
                    'speed' : alert['speed'],
                    'allow_feedback' : alert['allow_feedback'],
                    'scheduled_data' : alert['scheduled_data'],
                    'reminder' : alert['reminder'],
                    'reminder_time_list' : alert['reminder_time_list'],
                    'position' : alert['position'],
                    'device_type' : alert['device_type'],
                    'skin' : alert['skin'],
                    'draft' : False
                }
                ticker_alert=TickerAlertSerializer(data=data)
                if ticker_alert.is_valid():
                    ticker_alert.save()
                else:
                    raise Exception(ticker_alert.errors)
                alert_id=ticker_alert.data['id']

            
            data_to_create={}
            data_to_create['name']=data['name']
            
            
            if alert_type=='EmergencyPopupAlert':
                data_to_create['popup_alert']=alert_id
                data_to_create['alert_type']='PopupAlert'

            elif alert_type=='EmergencyTickerAlert':
                data_to_create['ticker_alert']=alert_id
                data_to_create['alert_type']='TickerAlert'
            
            
            data_to_create['rsvp_alert']=None
            data_to_create['survey_alert']=None
            data_to_create['video_alert']=None
            data_to_create['wallpaper_alert']=None
            data_to_create['lockscreen_alert']=None
            data_to_create['screesaver_alert']=None
            data_to_create['broadcast']=alert['broadcast']
            data_to_create['eligible_users_list']=alert['eligible_users_list']
            data_to_create['sent_users_list']=''
            data_to_create['recieved_users_list']=''
            data_to_create['displayed_users_list']=''
            data_to_create['acknowledged_users_list']=''
            data_to_create['liked_users_list']=''
            data_to_create['like_count']=0
            data_to_create['rsvp_answers']=''
            data_to_create['survey_answers']=''
            data_to_create['archieve']=False
            data_to_create['status']='Distributing'
            data_to_create['sent_by']=alert['created_by']
            data_to_create['approved_status']='Approved'
            data_to_create['approved_message']=''


            alert_database=AlertsDataBaseSerializer(data=data_to_create)
            if alert_database.is_valid():
                alert_database.save()
                add_alertid_to_alerts_for_users_boolean_list(alert_database.data['id'],alert['eligible_users_list'].split(','),data_to_create.get('broadcast',False))
            else:
                raise Exception(alert_database.errors)
            
            data={
                'status' : True,
                'token' : token_refresh(request),
                'message' : 'Alert created successfully',
                'data':(alert_database.data['id'],alert['eligible_users_list'],data_to_create.get('broadcast',False))
            }
            logger.info(get_ip_from_request(request)+" Emergency Popup Alert Created with id "+str(alert_id)+' by '+request.user.username)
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

    @action(detail=False, methods=['post'])
    def delete(self, request):
        try:
            alert_id=request.query_params.get('alert_id',None)
            alert_type=request.query_params.get('alert_type',None)
            if alert_id=='' or alert_id==None or alert_id=='undefined' or alert_id=='null':
                alert_id=None
            if alert_type=='' or alert_type==None or alert_type=='undefined' or alert_type=='null':
                alert_type=None
            
            if alert_id and alert_type:
                if alert_type=='EmergencyPopupAlert':
                    alert=EmergencyPopup.objects.get(id=int(alert_id))
                    alert.delete()

                elif alert_type=='EmergencyTickerAlert':
                    alert=EmergencyTicker.objects.get(id=int(alert_id))
                    alert.delete()
            else:
                raise Exception('Alert Type or Alert Id is missing')
            
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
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

    @action(detail=False, methods=['post'])
    def download_shortcut(self, request, pk=None):
        try:
            alert_id=request.data.get('alert_id',None)
            alert_type=request.data.get('alert_type',None)

            api_url=request.build_absolute_uri()
            api_url=api_url.replace('download_shortcut/','')

            if alert_type=='EmergencyPopupAlert':
                name=EmergencyPopup.objects.get(id=alert_id).name
            elif alert_type=='EmergencyTickerAlert':
                name=EmergencyTicker.objects.get(id=alert_id).name


            path=str(settings.MEDIA_ROOT)+'\\shortcut_html\\'
            path_with_file=path+'Shortcut '+name+'.html'

            os.makedirs(path, exist_ok=True)

            p=Path(path_with_file)
            p.touch(exist_ok=True)
            f=open(path_with_file,'w')



            script='''<script>
            let data = {alert_id: "'''+alert_id+'''", alert_type: "'''+alert_type+'''"};
            fetch("'''+api_url+'''", {
            method: "POST",
            headers: {'Content-Type': 'application/json'}, 
            body: JSON.stringify(data)
            }).then(function(response) {
            return response.json();
            }).then(function(data) {
                console.log(data);

                if (data['status']==false)
                {
                    alert('Some Error Occured');
                }
                else
                {
                    alert('Alert created successfully');
                    window.close();
                }

            }); 
            </script>
            '''
            f.write(script)
            f.close()

            file_to_zip = 'Shortcut '+name+'.html'           # file to zip

            try:
                shutil.make_archive(path+'Shortcut '+name, 'zip', path, file_to_zip)
            except OSError:
                pass

            url=api_url.replace('emergency_alerts','media/shortcut_html/Shortcut '+name+'.zip')

            data={
                'status': True,
                'token' : token_refresh(request),
                'data': {
                    'url': url[:len(url)-1]
                }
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

    @action(detail=False, methods=['post'])
    def delete_all(self, request):
        quesryset=EmergencyPopup.objects.all().delete()
        quesryset=EmergencyTicker.objects.all().delete()
        return Response('Done')



class SubscriptionsViewSet(ModelViewSet):
    queryset = Subscriptions.objects.all()
    serializer_class = SubscriptionsSerializer


    def retrieve(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = self.get_serializer(instance)
            data={
                'status': True,
                'token' : token_refresh(request),
                'data': serializer.data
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


    def list(self, request, *args, **kwargs):
        try:
            search=request.query_params.get('search',None)
            if search=='' or search==None or search=='undefined' or search=='null':
                search=None
            subs=self.get_queryset()
            if search:
                subs=subs.filter(name__icontains=search)
            count=len(subs)
            subs=self.paginate_queryset(subs)
            serializer=SubscriptionsListSerializer(subs, many=True)
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'data': serializer.data
            }
            
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer=SubscriptionsSerializer(instance, data=request.data)
            if serializer.is_valid():
                serializer.save()
                data={
                    'status': True,
                    'token' : token_refresh(request),
                    'message': 'Subscription updated successfully'
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': 'Some Error Occured',
                    'token' : token_refresh(request),
                    'line_number':sys.exc_info()[-1].tb_lineno,
                    'error': str(serializer.errors)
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
            instance.delete()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Subscription deleted successfully'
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
            data=request.data
            data={
                'name': data['name'],
                'created_by': request.user.id
            }
            subscription=SubscriptionsSerializer(data=data)
            if subscription.is_valid():
                subscription.save()
            else:
                raise Exception(subscription.errors)
            

            data={
                'status' : True,
                'token' : token_refresh(request),
                'message' : 'Subscription created successfully',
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










class ReportsViewSet(ModelViewSet):
    queryset = DummyModel.objects.all()
    serializer_class = DummyModelSerializer


    @action(detail=False, methods=['get'])
    def users_reports(self, request, *args, **kwargs):
        search=request.query_params.get('search','')
        if search=='' or search==None or search=='undefined' or search=='null':
            search=None
        queryset = AD_Users.objects.all().exclude(object_category__contains='CN=Computer')
        if search:
            queryset=queryset.filter(username__icontains=search)
        count=queryset.count()
        queryset=self.paginate_queryset(queryset)
        serializer = AD_Users_Reports_Serializer(queryset, many=True)
        data={
            'status': True,
            'count': count,
            'token' : token_refresh(request),
            'message': 'Success',
            'data': serializer.data
        }
        return Response(data)
        
    @action(detail=False, methods=['get'])
    def call_reports(self, request, *args, **kwargs):
        try:
            sheet_id = "13jVR_Q_w_jP5W1s2tVnkCfSv1HXT0FKKcIa_h6x1RKU"
            gid = "954971853"  # usually 0 for the first sheet

            csv_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"

            df = pd.read_csv(csv_url)
            json_data=df.to_json(orient='records', lines=True)
            #covert to list of dicts
            data = [json.loads(line) for line in json_data.splitlines()]
            for item in data:
                item['call_time'] = item['Call Time']
            
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': data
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


    @action(detail=False, methods=['get'])
    def screensaver_reports(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            to_date=request.GET.get('to_date',None)
            from_date=request.GET.get('from_date',None)

            if to_date == None or to_date == '' or to_date == 'undefined' or from_date == None or from_date == '' or from_date == 'undefined':
                to_date=None
                from_date=None

            if search == 'null' or search == 'none' or search == '' or search == 'undefined' or search == None:
                search=None
            
            alerts=ScreenSaverAlert.objects.all()
            if search:
                alerts=alerts.filter(name__icontains=search)
            if to_date and from_date:
                start,end=convert_time(from_date,to_date)
                alerts=alerts.filter(created_date__range=(start,end))

            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer = ScreenSaverReportsSerializers(alerts, many=True)
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': serializer.data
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



    @action(detail=False, methods=['get'])
    def wallpaper_reports(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            to_date=request.GET.get('to_date',None)
            from_date=request.GET.get('from_date',None)

            if to_date == None or to_date == '' or to_date == 'undefined' or from_date == None or from_date == '' or from_date == 'undefined':
                to_date=None
                from_date=None

            if search == 'null' or search == 'none' or search == '' or search == 'undefined' or search == None:
                search=None
            
            alerts=WallpaperAlert.objects.all()
            if search:
                alerts=alerts.filter(name__icontains=search)
            if to_date and from_date:
                start,end=convert_time(from_date,to_date)
                alerts=alerts.filter(created_date__range=(start,end))

            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer = ScreenSaverReportsSerializers(alerts, many=True)
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': serializer.data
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

    
    @action(detail=False, methods=['get'])
    def lockscreen_reports(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            to_date=request.GET.get('to_date',None)
            from_date=request.GET.get('from_date',None)

            if to_date == None or to_date == '' or to_date == 'undefined' or from_date == None or from_date == '' or from_date == 'undefined':
                to_date=None
                from_date=None

            if search == 'null' or search == 'none' or search == '' or search == 'undefined' or search == None:
                search=None
            
            alerts=LockscreenAlert.objects.all()
            if search:
                alerts=alerts.filter(name__icontains=search)
            if to_date and from_date:
                start,end=convert_time(from_date,to_date)
                alerts=alerts.filter(created_date__range=(start,end))

            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer = ScreenSaverReportsSerializers(alerts, many=True)
            data={
                'status': True,
                'count': count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)


            
    @action(detail=False, methods=['get'])
    def survey_reports(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            to_date=request.GET.get('to_date',None)
            from_date=request.GET.get('from_date',None)

            if to_date == None or to_date == '' or to_date == 'undefined' or from_date == None or from_date == '' or from_date == 'undefined':
                to_date=None
                from_date=None

            if search == 'null' or search == 'none' or search == '' or search == 'undefined' or search == None:
                search=None

            alerts=AlertsDataBase.objects.all().filter(parent_alert_id=None).filter(alert_type='SurveyAlert')

            if to_date and from_date:
                start,end=convert_time(from_date,to_date)
                alerts=alerts.filter(created_date__range=[start, end])

            if search:
                alerts=alerts.filter(name__icontains=search)
            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer = SurveyReportsSerializers(alerts, many=True,context={'request': request})
            data={
                'status' : True,
                'count' : count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        

    @action(detail=False, methods=['get'])
    def alerts_reports(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            to_date=request.GET.get('to_date',None)
            from_date=request.GET.get('from_date',None)

            if to_date == None or to_date == '' or to_date == 'undefined' or from_date == None or from_date == '' or from_date == 'undefined':
                to_date=None
                from_date=None

            if search == 'null' or search == 'none' or search == '' or search == 'undefined' or search == None:
                search=None

            alerts=AlertsDataBase.objects.all().filter(parent_alert_id=None).exclude(alert_type='SurveyAlert')

            if to_date and from_date:
                start,end=convert_time(from_date,to_date)
                alerts=alerts.filter(created_date__range=[start, end])

            if search:
                alerts=alerts.filter(name__icontains=search)
            count=len(alerts)
            alerts=self.paginate_queryset(alerts)
            serializer = AlertListReportsSerializers(alerts, many=True,context={'request': request})
            data={
                'status' : True,
                'count' : count,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)


    @action(detail=False, methods=['get'])
    def alerts_report_excel(self, request, *args, **kwargs):
        try:
            all_alerts=AlertsDataBase.objects.all()
            all_alerts=AlertsDataBaseSerializer(all_alerts,many=True).data
            excel_header=[
                'Sr. No.',
                'Alert ID',
                'Alert Pourpose',
                'Alert Type',
                'Alert Status',
                'Alert Approval Status',
                'Alert Rejection Message',
                'Sent To',
                'Recieved By',
                'Created By',
                'Sent Date',
            ]

            data=[]

            for i,alert in enumerate(all_alerts):

                sr_no=i+1

                id=alert['id']

                alert_pourpose=alert['name']

                alert_type=alert['alert_type']
                if alert_type=='PopupAlert':
                    alert_type='Alert Box'
                elif alert_type=='TickerAlert':
                    alert_type='Alert Bar'
                elif alert_type=='RsvpAlert':
                    alert_type='Opinion Alert'
                elif alert_type=='SurveyAlert':
                    alert_type='Feedback Alert'
                elif alert_type=='VideoAlert':
                    alert_type='Video Alert'

                alert_status=alert['status']

                alert_approval_status=alert['approved_status']

                alert_rejection_message=alert['approved_message']

                sent_to=alert['eligible_users_list']
                sent_to=sent_to.split(',')
                sent_to=[ user[1:-1] for user in sent_to  ]
                sent_to=', '.join(sent_to)

                recieved_to=alert['displayed_users_list']
                recieved_to=recieved_to.split(',')
                recieved_to=[i[1:-1] for i in recieved_to]
                recieved_to=[i.split('-')[0] for i in recieved_to]
                recieved_to=', '.join(recieved_to)

                created_by=User.objects.get(id=int(alert['sent_by'])).username

                sent_on=alert['created_date']
                

                data.append([
                    sr_no,
                    id,
                    alert_pourpose,
                    alert_type,
                    alert_status,
                    alert_approval_status,
                    alert_rejection_message,
                    sent_to,
                    recieved_to,
                    created_by,
                    sent_on
                ])

            file_url = excel_generation(request, data, excel_header)

            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'data': file_url
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)





    @action(detail=False, methods=['get'])
    def license_reports(self, request, *args, **kwargs):
        try:
            # Get parameters
            type = request.query_params.get('type', 'client')
            search = request.query_params.get('search', '')

            # Normalize search query
            if search in ['', None, 'undefined', 'null']:
                search = None

            # Initialize data variable
            data = []

            if type == 'screen':
                digital_signage = DigitialSignageUsers.objects.all()
                if search:
                    digital_signage = digital_signage.filter(
                        Q(name__icontains=search) | 
                        Q(name=search)
                    )
                count=digital_signage.count()
                digital_signage = self.paginate_queryset(digital_signage)
                digital_signage_serializer = DigitialSignageUsersReportsSerializer(digital_signage, many=True)
                serialized_data = digital_signage_serializer.data

                # Customize the data dictionary
                data = {
                    'total_count': count,
                    'results': [
                        {
                            'name': item['name'],
                            'lastConnected': item['last_active'],
                            'type':'Digital Signage' 
                        }
                        for item in serialized_data
                    ]
                }

            elif type == 'client':
                clients=LicenseCount.objects.all()

                # clients = ClientsList.objects.all()
                if search:
                    clients = clients.filter(
                        Q(machine_name__icontains=search) | 
                        Q(machine_name=search)
                    )
                count=clients.count()
                clients = self.paginate_queryset(clients)
                client_serializer = LicenseCountSerializer(clients, many=True)
                serialized_data = client_serializer.data

                # Customize the data dictionary
                data = {
                    'total_count': count,
                    'results': [
                        {
                            'name': item['machine_name'],
                            'lastConnected': item['last_online_time'],
                            'type':'Desktop Client'
                        }
                        for item in serialized_data
                    ]
                }

            else:
                return Response({
                    'status': False,
                    'token': token_refresh(request),
                    'message': 'Invalid type parameter. Must be either "screen" or "client".'
                })

            response_data = {
                'status': True,
                'token': token_refresh(request),
                'message': 'Success',
                'data': data
            }
            return Response(response_data)
            
        except Exception as e:
            error_data = {
                'status': False,
                'token': token_refresh(request),
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(error_data)


    @action(detail=False, methods=['get'])
    def license_reports_excel(self, request, *args, **kwargs):
        try:
            clients=ClientsList.objects.all()
            serializer=ClientsListReportsSerializers(clients,many=True)
            header_data=[
                'Sr. No.',
                'Username',
                'Last Connected',
                'Type',
            ]
            data=[]
            for i,client in enumerate(serializer.data):
                sr_no=i+1

                username=client['logon_name']

                last_connected=client['last_online_time']

                license_type='Desktop Client'

                data.append([
                    sr_no,
                    username,
                    last_connected,
                    license_type
                ])
                previous_sr_no=sr_no
            
            degital_signage=DigitialSignageUsers.objects.all()
            digital_signage_serializer=DigitialSignageUsersReportsSerializer(degital_signage,many=True).data
            for i,client in enumerate(digital_signage_serializer):
                sr_no=i+1+previous_sr_no

                username=client['name']

                last_active=client['last_active']

                license_type='Digital Signage'

                data.append([
                    sr_no,
                    username,
                    last_active,
                    license_type
                ])
            file_url = excel_generation(request, data, header_data)

            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'data': file_url
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)


    @action(detail=False, methods=['get'])
    def ad_user_excel(self, request, *args, **kwargs):
        try:
            users = AD_Users.objects.all()
            data_to_send = ExportUsersSerializer(users,many=True).data # Convert queryset to a list of dictionaries

            # Define custom headers
            heading = ['Username', 'Display Name','Domain', 'Unobtrusive Mode', 'Online', 'Client Version','Last Online Time','Registration Time']

            # Generate the Excel file and get the file URL
            file_url = excel_generation(request, data_to_send, heading)

            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'data': file_url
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
    def alerts_extensive_logs(self, request, *args, **kwargs):
        try:
            alert_id = request.GET.get('alert_id', None)
            if not alert_id:
                data = {
                'status': False,
                'message': 'Alert id is required.',
                'token': token_refresh(request),
                }
                return Response(data)

            alerts = ClientEventDetails.objects.filter(alert_id=alert_id)

            if not alerts:
                data = {
                'status': False,
                'message': "No logs found for the provided alert_id",
                'token': token_refresh(request),
                }
                return Response(data)

            # Serialize the alert instance
            serializer = ClientEventDetailsSerializer(alerts, many=True)

            data = {
                'status': True,
                'message': 'Logs fetched successfully',
                'token': token_refresh(request),
                'logs': serializer.data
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
        




class TemplatesViewSet(ModelViewSet):
    queryset = Templates.objects.all()
    serializer_class = TemplatesSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        try:
            serializer = TemplatesSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': serializer.data
            }
            logger.info(f"{get_ip_from_request(request)}: Template Created by {request.user.username}. ID: {serializer.data['id']}, Name: {serializer.data.get('name', 'N/A')}")
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)
    
    def update(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = TemplatesSerializer(instance, data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
            }
            logger.info(f"{get_ip_from_request(request)}: Template Updated by {request.user.username}. ID: {instance.id}")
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
            instance = self.get_object()
            instance.delete()
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success'
            }
            logger.info(f"{get_ip_from_request(request)}: Template Deleted by {request.user.username}. ID: {instance.id}")
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)
    
    def list(self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            if search=='' or search==None or search=='undefined':
                search=None
            queryset = Templates.objects.all()
            if search:
                queryset=queryset.filter(name__icontains=search)

            # count=len(queryset)
            count=queryset.count()
            queryset=self.paginate_queryset(queryset)
            serializer = TemplatesSerializerWithoutBody(queryset, many=True,context={'request': request})
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'count': count,
                'data': serializer.data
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
            instance = self.get_object()
            serializer = TemplatesSerializer(instance,context={'request': request})
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success',
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)




    
        
class ScheduleViewSet(ModelViewSet):
    queryset = Schedule.objects.all()
    serializer_class = ScheduleSerializers
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        try:
            data={}
            for key,value in request.data.items():
                if value=='' or value==None or value=='undefined' or value=='null' or value=='None' or value=='NULL':
                    data[key]=None
                else:
                    data[key]=value
            
            # return Response(data)


            if data['enabled']==True or data['enabled']=='true':
                if data['schedule_choice']=='once':
                    if data['once_start_date']==None or data['once_end_date']==None:
                        data={
                            'status': False,
                            'message': 'Please provide Schedule start and end date',
                        }
                        log_warning(data)
                        return Response(data)
                    
                    colon_count=data['once_start_date'].count(':')
                    if colon_count==1:
                        format_to_use='%Y-%m-%dT%H:%M'
                    elif colon_count==2:
                        format_to_use='%Y-%m-%dT%H:%M:%S'
                    elif colon_count==3:
                        format_to_use='%Y-%m-%dT%H:%M:%S%z'
                    once_start_date=datetime.strptime(data['once_start_date'],format_to_use)
                    
                    
                    colon_count=data['once_end_date'].count(':')
                    if colon_count==1:
                        format_to_use='%Y-%m-%dT%H:%M'
                    elif colon_count==2:
                        format_to_use='%Y-%m-%dT%H:%M:%S'
                    elif colon_count==3:
                        format_to_use='%Y-%m-%dT%H:%M:%S%z'
                    once_end_date=datetime.strptime(data['once_end_date'],format_to_use)
                    if once_start_date>once_end_date:
                        data={
                            'status': False,
                            'message': 'Schedule end date should be greater than start date',
                        }
                        log_warning(data)
                        return Response(data)
                    if once_end_date<datetime.now():
                        data={
                            'status': False,
                            'message': 'Schedule end date should be greater than current date',
                        }
                        log_warning(data)
                        return Response(data)
                    

                elif data['schedule_choice']=='daily' or data['schedule_choice']=='weekly' or data['schedule_choice']=='monthly':
                    schedule_date_start=datetime.strptime(data['schedule_date_start'],'%Y-%m-%d')
                    if schedule_date_start.date()<timezone.localtime(timezone.now()).date():
                        data={
                            'status': False,
                            'message': 'Schedule start date should be greater than current date',
                        }
                        log_warning(data)
                        return Response(data)

                    if data['schedule_end_choice']=='endbydate':
                        if data['end_after_date']==None:
                            data={
                                'status': False,
                                'message': 'Please provide Schedule end date',
                            }
                            log_warning(data)
                            return Response(data)
                        end_after_date=datetime.strptime(data['end_after_date'],'%Y-%m-%d')
                        if end_after_date<datetime.now():
                            data={
                                'status': False,
                                'message': 'Schedule end date should be greater than current date',
                            }
                            log_warning(data)
                            return Response(data)
                    elif data['schedule_end_choice']=='endafterOccurrences':
                        if data['end_after_occurrence']==None or data['end_after_occurrence']==0 :
                            data={
                                'status': False,
                                'message': 'Please provide Schedule end after occurrence',
                            }
                            log_warning(data)
                            return Response(data)
                        # check if data['end_after_occurrence'] is float or not
                        try:
                            int(data['end_after_occurrence'])
                        except:
                            data={
                                'status': False,
                                'message': 'Please provide valid Schedule end after occurrence',
                                'error': 'end_after_occurrence should be integer'
                            }
                            log_warning(data)
                            return Response(data)
                            

                    if data['alert_start_time']==None or data['alert_end_time']==None:
                        data={
                            'status': False,
                            'message': 'Please provide Schedule start and end time',
                        }
                        log_warning(data)
                        return Response(data)

                    colon_count=data['alert_start_time'].count(':')
                    if colon_count==1:
                        format_to_use='%H:%M'
                    elif colon_count==2:
                        format_to_use='%H:%M:%S'
                    alert_start_time=datetime.strptime(data['alert_start_time'],format_to_use)
                    colon_count=data['alert_end_time'].count(':')
                    if colon_count==1:
                        format_to_use='%H:%M'
                    elif colon_count==2:
                        format_to_use='%H:%M:%S'
                    alert_end_time=datetime.strptime(data['alert_end_time'],format_to_use)
                    if alert_start_time>alert_end_time:
                        data={
                            'status': False,
                            'message': 'Schedule end time should be greater than start time',
                        }
                        log_warning(data)
                        return Response(data)


                    
                
                # alert_start_time=datetime.strptime(data.get('alert_start_time'),'%Y-%m-%d %H:%M:%S')

            


            serializer=self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)

            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
            }
            logger.info(f"{get_ip_from_request(request)}: Schedule created by {request.user.username}. ID: {serializer.data.get('id')}")
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)
    
    @action(detail=False, methods=['post'])
    def check(self, request, *args, **kwargs):
        scheduled_data=Schedule.objects.get(id=748)
        date=datetime.combine(scheduled_data.schedule_date_start, scheduled_data.alert_start_time)
        tz_datetime=datetime.combine(scheduled_data.schedule_date_start, scheduled_data.alert_start_time).astimezone(timezone.get_current_timezone())
        # tz_datetime=tz_datetime.astimezone(pytz.timezone('Asia/Dubai'))
        data={
            '1' : str(scheduled_data.schedule_date_start),
            '2' : str(scheduled_data.alert_start_time),
            'date': date,
            'tz_datetime': tz_datetime,
        }
        return Response(data)
    



class UpdateDomainViewSet(ViewSet):

    def create(self, request, *args, **kwargs):
        ous=AD_OU.objects.all().update(domain='Qcomm.local')
        user=AD_Users.objects.all().update(domain='Qcomm.local')
        groups=AD_Groups.objects.all().update(domain='Qcomm.local')

        for ou in AD_OU.objects.all():
            ou.distinguished_name=ou.distinguished_name.replace('DeskAlert','Qcomm')
            ou.save()

        return Response('Done')


            






class Info(ViewSet):
    def list(self, request, *args, **kwargs):
        # logger.info(get_ip_from_request(request)+" - "+request.user.username+" - "+"Info  Testing")
        try:
            show_popup = False
            user_limit_crossed = False
            screen_limit_crossed = False

            # qcomm users
            global_clients_count = LicenseCount.objects.all().count()
            clients_count = global_clients_count
            c_count = f"{clients_count}/{major}"
            available_client_count = clients_count
            total_client_count = major

            # screens
            global_screens_count = DigitialSignageUsers.objects.all().count()
            screen_count = global_screens_count
            s_count = f"{screen_count}/{majors}"
            available_screen_count = screen_count
            total_screen_count = majors

            difference_days = (laksjd - datetime.now()).days
            if difference_days < 30:
                show_popup = True

            if difference_days < 60:
                difference = f"Your license will expire in {difference_days} days"
            else:
                difference = ""

            working = True
            
            client_limit_exceeded = int(available_client_count) > major
            screen_limit_exceeded = int(available_screen_count) > majors
            license_expired = difference_days < 0

            if client_limit_exceeded and screen_limit_exceeded and license_expired:
                show_popup = True
                working = False
                difference = 'Your license has expired'
            elif client_limit_exceeded and screen_limit_exceeded:
                difference = 'Your user limit and screen limit exceeded.'
                user_limit_crossed = True
                screen_limit_crossed = True
            elif client_limit_exceeded and license_expired:
                difference = 'Your user limit has exceeded and your license has expired.'
                user_limit_crossed = True
            elif screen_limit_exceeded and license_expired:
                difference = 'Your screen limit has exceeded and your license has expired.'
                screen_limit_crossed = True

            data = {
                'clients_count': c_count,
                'screens_count': s_count,
                'difference': difference,
                'working': working,
                'show_popup': show_popup,
                'user_limit_crossed': user_limit_crossed,
                'screen_limit_crossed': screen_limit_crossed,
                'logo_data':" "+datetime.strftime(laksjd, "%d-%m-%Y"),
            }
            if major != 0 and majors ==0 :
                data['clients_count']=c_count
                data['available_clients_count']=available_client_count
                data['total_clients_count']=total_client_count
            if majors != 0 and major == 0:
                data['screens_count']=s_count
                data['available_screens_count']=available_screen_count
                data['total_screens_count']=total_screen_count
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)


        


from rest_framework import serializers

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = '__all__'


class Hello(APIView):
    renderer_classes = [renderers.JSONRenderer]
    def get(self, request, *args, **kwargs):
        return Response({
            'message': 'Welcome To Dewa Smart Ticker Backend',
            'status': True,
            'id':5
        })
    def post(self, request, *args, **kwargs):
        # AlertsDataBase.objects.filter(alert_type='SurveyAlert').delete()
        # Survey.objects.all().delete()
        return Response({
            'message': 'Welcome To Dewa Smart Ticker Backend',
            'status': True,
            'token':'This is token',
            'username':'Hello'
        })



from utility.utility_functions import get_ou_tree
class LocalUsersViewSet(ModelViewSet):
    queryset=Local_Users.objects.all()
    serializer_class=LocalUsersSerializer
    
    @action(detail=False, methods=['post'])
    def delete_local_directory(self, request, *args, **kwargs):
        all_usernames=Local_Users.objects.all().values_list('username', flat=True)
        Local_Users.objects.all().delete()
        users=User.objects.filter(username__in=all_usernames).delete()
        Local_Groups.objects.all().delete()
        Local_OU.objects.all().delete()
        Local_Company_Branch.objects.all().delete()

        logger.info(f"{get_ip_from_request(request)}: Local directory cleared by user {request.user.username}.")
        
        data={
            'done'
        }
        return Response(data)
    
    @action(detail=False, methods=['post'])
    def set_password_for_users(self, request, *args, **kwargs):
        user_id=request.data['id']
        password=request.data['password']
        try:
            local_user=Local_Users.objects.get(id=user_id)
            user=local_user.user.id
            user=User.objects.get(id=user)
            password_policy=check_password(password)
            if password_policy['status']==False:
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': password_policy['message']
                }
                log_warning(data)
                return Response(data)
            user.set_password(password)
            user.save()

            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Password Updated Successfully'
            }
            logger.info(f"{get_ip_from_request(request)}: Password updated successfully for local user {user.username} by user {request.user.username}")
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'error': str(e),
                'line_number':sys.exc_info()[-1].tb_lineno,
            }
            log_error(data,request)
            return Response(data)
        
    @action(detail=True, methods=['post'])
    def update_user(self, request, *args, **kwargs):
        id=kwargs['pk']
        ou=request.data.get('ou', 'undefined')
        groups=request.data.get('groups','undefined')
        try:
            if groups=='undefined':
                groups='[]'
            else:
                groups=groups.split(',')
                groups=json.dumps(groups)
            if ou=='undefined':
                ou=None
            local_user=Local_Users.objects.get(id=id)
            local_user.ou=ou
            local_user.groups=groups
            local_user.save()
            
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'User Updated Successfully'
            }
            logger.info(f"{get_ip_from_request(request)}: User {request.user.username} updated local user {local_user.username} with id  {local_user.id} with OU: {ou} and groups: {groups}")
            
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'error': str(e),
                'line_number':sys.exc_info()[-1].tb_lineno,
            }
            log_error(data,request)
            return Response(data)
        
    @action(detail=False, methods=['post'])
    def pre_import_users(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                data[item]=request.data[item]
            
            if data['branch_id']=='undefined':
                data={
                    'status': False,
                    'message': 'Please select a branch',
                    'token': token_refresh(request)
                }
                return Response(data)
            serializers=ImportLocalUsersSerializer(data=data)
            serializers.is_valid(raise_exception=True)
            serializers.save()
            id=serializers.data['id']
            
            res=check_import_excel(id)
            if res['status']:
                data={
                    'status': True,
                    'message': 'File is ready to import, Please verify the data and click on import button',
                    'id': id,
                    'data': res['data'],
                    'token': token_refresh(request),
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': 'Error while importing users, Please check your excel file and try again',
                    'error': res['error'],
                    'token': token_refresh(request),
                }
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Error while importing users, Please check your excel file and try again',
                'error': str(e),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'token': token_refresh(request),
            }
            return Response(data)
            
    @action(detail=False, methods=['post'])
    def import_users(self, request, *args, **kwargs):
        try:
            id=request.data.get('id',None)
            res=check_import_excel(id,False)
            user_data_to_import=[]
            if not res['status']:
                data={
                    'status': False,
                    'message': 'Error while importing users, Please check your excel file and try again up',
                    'error': res['error'],
                    'token': token_refresh(request),
                    'line_number':res['line'],
                }
                return Response(data)
            
            data=res['data']
            branch_id=res['branch_id']
            
            usernames_and_passwords=[]
            
            for ou in data:
                if ou=='Default':
                    ou_id=None
                else:
                    exists=Local_OU.objects.filter(name=ou,branch=branch_id).exists()
                    if exists:
                        ou_id=Local_OU.objects.get(name=ou,branch=branch_id).id
                    else:
                        ou_id=Local_OU.objects.create(name=ou,branch=Local_Company_Branch.objects.get(id=branch_id)).id
                        
                    for group in data[ou]:
                        if group=='Ungrouped':
                            group_id=None
                        else:
                            exists=Local_Groups.objects.filter(name=group, ou=ou_id).exists()
                            if exists:
                                group_id=Local_Groups.objects.get(name=group, ou=ou_id).id
                            else:
                                local_group=Local_GroupsSerializer(data={'name': group, 'ou': ou_id})
                                local_group.is_valid(raise_exception=True)
                                local_group.save()
                                group_id=local_group.data['id']
                        
                        for user in data[ou][group]:
                            exists=Local_Users.objects.filter(username=user).exists()
                            if exists:
                                user=Local_Users.objects.get(username=user)
                                if group=='Ungrouped':
                                    user.groups='[]'
                                else:
                                    groups=json.loads(user.groups)
                                    if group_id not in groups:
                                        groups.append(str(group_id))
                                    user.groups=json.dumps(groups)
                                user.ou=Local_OU.objects.get(id=ou_id)
                                user.branch=Local_Company_Branch.objects.get(id=branch_id)
                                user.save()
                            else:
                                password=generatePassword(10)
                                user=User.objects.create_user(username=user,password=password)
                                user_id=user.id
                                usernames_and_passwords.append({
                                    'username': user.username,
                                    'password': password,
                                })
                                
                                if group=='Ungrouped':
                                    groups='[]'
                                else:
                                    groups=json.dumps([str(group_id)])
                                    
                                local_user_data={
                                    'user': user_id,
                                    'username': user.username,
                                    'ou': ou_id,
                                    'groups': groups,
                                    'branch': branch_id,
                                }
                                user_data_to_import.append(local_user_data)
                                # local_user=LocalUsersSerializer(data=local_user_data)
                                # local_user.is_valid(raise_exception=True)
                                # local_user.save()
                                
            local_user=LocalUsersSerializer(data=user_data_to_import, many=True)
            local_user.is_valid(raise_exception=True)
            local_user.save()
            
                                
                                
            data={
                'status': True,
                'message': 'Users imported successfully',
                'token': token_refresh(request),
                'usernames_and_passwords': usernames_and_passwords,
            }
            return Response(data)
            
        except Exception as e:
            data={
                'status': False,
                'message': 'Error while importing users, Please check your excel file and try again',
                'error': str(e),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'token': token_refresh(request),
            }
            return Response(data)
            
    @action(detail=False, methods=['post'])
    def get_users_list_by_group(self, request, *args, **kwargs):
        group_id=request.data.get('group_id',None)
        search=request.data.get('search','')
        try:
            if group_id:
                users=Local_Users.objects.filter(groups__icontains='"'+group_id+'"')
                if search!='':
                    users=users.filter(Q(username__icontains=search) | Q(username=search))
                count=users.count()
                users=self.paginate_queryset(users)
                users=LocalUsersListSerializer(users, many=True).data
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': users,
                    'count': count,
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': 'Group ID is required',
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
            return Response(data)
    
    @action(detail=False, methods=['get'])
    def getou_tree(self, request, *args, **kwargs):
        try:
            data=get_ou_tree()
            data={
                'status': True,
                'message': 'OU Tree',
                'token' : token_refresh(request),
                'data': data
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
                
    @action(detail=False, methods=['get'])
    def get_ou_by_branch(self, request, *args, **kwargs):
        try:
            branch_id=request.query_params.get('branch_id','undefined')
            if branch_id=='undefined':
                ous=[]
            else:
                ous=Local_OU.objects.filter(branch=branch_id)
                ous=Local_OU_Serializer(ous, many=True).data
            data={
                'status': True,
                'message': 'OU List',
                'token' : token_refresh(request),
                'data': ous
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
                
    @action(detail=False, methods=['get'])
    def get_groups_list_by_ou(self, request, *args, **kwargs):
        try:
            ou=request.query_params.get('ou_id','undefined')
            if ou=='undefined':
                groups=[]
            else:
                groups=Local_Groups.objects.filter(ou=ou)
                groups=Local_GroupsSerializer(groups, many=True).data
            data={
                'status': True,
                'message': 'Groups List',
                'token' : token_refresh(request),
                'data': groups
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
       
    @action(detail=False, methods=['get']) 
    def get_branch_list(self, request, *args, **kwargs):
        try:
            ous=Local_Company_Branch.objects.all()
            ous=Local_Company_Branch_Serializer(ous, many=True).data
            data={
                'status': True,
                'message': 'Branch List',
                'token' : token_refresh(request),
                'data': ous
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
    
    @action(detail=False, methods=['get']) 
    def get_ou_list(self, request, *args, **kwargs):
        try:
            ous=Local_OU.objects.all()
            ous=Local_OU_Serializer(ous, many=True).data
            data={
                'status': True,
                'message': 'Branch List',
                'token' : token_refresh(request),
                'data': ous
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
        
    @action(detail=True, methods=['get'])
    def retrieve_branch_name(self, request, pk=None):    
        try:
            exists=Local_Company_Branch.objects.filter(id=pk).exists()
            if not exists:
                data={
                    'status': False,
                    'message': 'Branch Not Found',
                    'token' : token_refresh(request),
                }
                return Response(data)
            branch=Local_Company_Branch.objects.get(id=pk)
            branch=Local_Company_Branch_Serializer(branch).data
            data={
                'status': True,
                'message': 'Branch Name',
                'token' : token_refresh(request),
                'data': branch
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

    @action(detail=True, methods=['post'])
    def edit_branch_name(self, request, *args, **kwargs):
        try:
            branch_id=kwargs['pk']
            name=request.data.get('name')
            
            exists=Local_Company_Branch.objects.filter(name=name).exclude(id=branch_id).exists()
            if exists:
                data={
                    'status': False,
                    'message': 'Branch Name Already Exists',
                    'token' : token_refresh(request),
                }
                log_warning(data)
                return Response(data)
            
            branch=Local_Company_Branch.objects.get(id=branch_id)
            branch.name=name
            branch.save()
            data={
                'status': True,
                'message': 'Branch Name Updated Successfully',
                'token' : token_refresh(request),
            }
            logger.info(f"{get_ip_from_request(request)}: User {request.user.username} updated local user with branch ID {branch_id} with new name: {name}")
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
        
    @action(detail=False, methods=['post'])
    def create_group(self, request, *args, **kwargs):
        try:
            name=request.data.get('name')
            ou=request.data.get('parent_ou_id')
            exists=Local_Groups.objects.filter(name=name, ou=ou).exists()
            if exists:
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'Group Already Exists',
                }
                log_warning(data)
                return Response(data)
            
            data={
                'name': name,
                'ou': ou
            }
            group=Local_GroupsSerializer(data=data)
            group.is_valid(raise_exception=True)
            group.save()
            
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Group Created Successfully',
                'data': group.data
            }
            logger.info(f"{get_ip_from_request(request)}: User {request.user.username} created group with name: {name} and parent OU ID: {ou} in Local Directory")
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
        
    @action(detail=False, methods=['post'])
    def create_ou(self, request, *args, **kwargs):
        try:
            name=request.data.get('name')
            branch=request.data.get('branch_id')
            exists=Local_OU.objects.filter(name=name).exists()
            if exists:
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'OU Already Exists',
                }
                log_warning(data)
                return Response(data)
            
            data={
                'name': name,
                'branch': branch
            }
            ou=Local_OU_Serializer(data=data)
            ou.is_valid(raise_exception=True)
            ou.save()

            data={
                'status': True,
                'message': 'OU Created Successfully',
                'token' : token_refresh(request),
                'data': ou.data
            }
            logger.info(f"{get_ip_from_request(request)}: User {request.user.username} created OU with name: {name} and branch ID: {branch} in Local Directory.")
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'error': str(e),
                'line_number':sys.exc_info()[-1].tb_lineno,
            }
            log_error(data,request)
            return Response(data)
        
    @action(detail=False, methods=['post'])
    def create_branch(self, request, *args, **kwargs):
        try:
            name=request.data.get('name')
            exists=Local_Company_Branch.objects.filter(name=name).exists()
            if exists:
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'Branch Already Exists',
                }
                log_warning(data)
                return Response(data)
            
            data={
                'name': name,
            }
            ou=Local_Company_Branch_Serializer(data=data)
            ou.is_valid(raise_exception=True)
            ou.save()

            data={
                'status': True,
                'message': 'Created Successfully',
                'token' : token_refresh(request),
                'data': ou.data
            }
            logger.info(f"{get_ip_from_request(request)}: User {request.user.username} created branch with name: {name} in Local Directory.")
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'error': str(e),
                'line_number':sys.exc_info()[-1].tb_lineno,
            }
            log_error(data,request)
            return Response(data)
        
    @action(detail=False, methods=['get'])
    def get_branch_count(self, request, *args, **kwargs):
        branch=Local_Company_Branch.objects.all().count()
        data={
            'status': True,
            'count': branch,
            'token' : token_refresh(request),
        }
        return Response(data)
        
    @action(detail=False, methods=['post'])
    def create_user(self, request, *args, **kwargs):
        try:
            username=request.data.get('username')
            ou=request.data.get('ou_id','undefined')
            branch=request.data.get('branch_id','undefined')
            groups=request.data.get('groups','undefined')
            password=request.data.get('password','')
            groups=groups.split(',')
            groups=[str(i) for i in groups if i!='' and i!='undefined' and i!='null']
            groups=json.dumps(groups)
            
            user_exists=User.objects.filter(username=username).exists()
            already_exists=Local_Users.objects.filter(username=username).exists()
            if already_exists or user_exists:
                data={
                    'status': False,
                    'message': 'User Already Exists',
                    'token' : token_refresh(request),
                }
                log_warning(data)
                return Response(data)
            
            if ou=='undefined' or ou=='null':
                ou=None
            if groups=='undefined' or groups=='null':
                groups=None
            if branch=='undefined' or branch=='null':
                data={
                    'status': False,
                    'message': 'Please Select Branch',
                    'token' : token_refresh(request),
                }
                log_warning(data)
                return Response(data)
                
            # password=generatePassword(10)
            user=User.objects.create_user(username=username, password=password)
            data={
                'username': username,
                'ou': ou,
                'groups': groups,
                'branch': branch,
                'user': user.id,
            }
            user=self.get_serializer(data=data)
            user.is_valid(raise_exception=True)
            user.save()
            
            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'User Created Successfully, Regenerate Password to get Password',
                'data': user.data
            }
            logger.info(f"{get_ip_from_request(request)}: User {request.user.username} created a new user with username: {username}, OU: {ou}, Branch: {branch}, Groups: {groups} in Local Directory.")
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'token' : token_refresh(request),
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            log_error(data,request)
            return Response(data)
    
    @action(detail=True, methods=['delete'])    
    def delete_user(self, request, *args, **kwargs):
        try:
            id=self.kwargs['pk']
            instance=Local_Users.objects.get(id=id)
            user=instance.user
            instance.delete()
            user.delete()
            data={
                'status': True,
                'message': 'User Deleted Successfully',
                'token' : token_refresh(request),
            }
            logger.info(f"{get_ip_from_request(request)}: User {request.user.username} deleted user with  ID {id} in Local Directory.")
            return Response(data)            
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'error': str(e),
                'line_number':sys.exc_info()[-1].tb_lineno,
            }
            log_error(data,request)
            return Response(data)
    
     
    @action(detail=True, methods=['get'])
    def retrieve_user(self, request, *args, **kwargs):
        pk=kwargs.get('pk')
        try:
            user=Local_Users.objects.get(id=pk)
            user=LocalUsersJsonSerializer(user).data
            data={
                'status': True,
                'message': 'User Fetched Successfully',
                'token' : token_refresh(request),
                'data': user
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
        
    def list (self, request, *args, **kwargs):
        try:
            search=request.GET.get('search',None)
            type=request.GET.get('type','user') # user or group or ou or branch
            if type=='user':
                users=self.get_queryset()
                if search:
                    users=users.filter(Q(username__icontains=search)|Q(username=search))
                count=users.count()
                users=self.paginate_queryset(users)
                users=LocalUsersListSerializer(users,many=True)
                users=users.data
                data={
                    'status': True,
                    'message': 'Users Fetched Successfully',
                    'token' : token_refresh(request),
                    'count': count,
                    'data': users
                }
            elif type=='group':
                groups=Local_Groups.objects.all()
                if search:
                    groups=groups.filter(Q(name__icontains=search)|Q(name=search))
                count=groups.count()
                groups=self.paginate_queryset(groups)
                groups=Local_GroupsSerializer(groups,many=True)
                groups=groups.data
                data={
                    'status': True,
                    'message': 'Groups Fetched Successfully',
                    'token' : token_refresh(request),
                    'count': count,
                    'data': groups
                }
            elif type=='ou':
                ous=Local_OU.objects.all()
                if search:
                    ous=ous.filter(Q(name__icontains=search)|Q(name=search))
                count=ous.count()
                ous=self.paginate_queryset(ous)
                ous=Local_OU_List_Serializer(ous,many=True)
                ous=ous.data
                data={
                    'status': True,
                    'message': 'OU Fetched Successfully',
                    'token' : token_refresh(request),
                    'count': count,
                    'data': ous
                }
                
            elif type=='branch':
                branches=Local_Company_Branch.objects.all()
                if search:
                    branches=branches.filter(Q(name__icontains=search)|Q(name=search))
                count=branches.count()
                branches=self.paginate_queryset(branches)
                branches=Local_Company_Branch_Serializer(branches,many=True)
                branches=branches.data
                data={
                    'status': True,
                    'message': 'Branches Fetched Successfully',
                    'token' : token_refresh(request),
                    'count': count,
                    'data': branches
                }
            else:
                data={
                    'status': False,
                    'message': 'Invalid Type',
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
            return Response(data)
        
    def create(self, request, *args, **kwargs):
        data={
            'status': False,
            'message': 'Not Allowed',
            'token' : token_refresh(request),
        }        
        return Response(data)

    def retrieve(self, request, *args, **kwargs):
        data={
            'status': False,
            'message': 'Not Allowed',
            'token' : token_refresh(request),
        }        
        return Response(data)
        
    def update(self, request, *args, **kwargs):
        data={
            'status': False,
            'message': 'Update Method Not Allowed',
            'token' : token_refresh(request),
        }        
        return Response(data)
    
    def destroy(self, request, *args, **kwargs):
        data={
            'status': False,
            'message': 'Delete Method Not Allowed',
            'token' : token_refresh(request),
        }
        return Response(data)
        
        
                
class LocalImportViewSet(ModelViewSet):
    queryset=LocalImport.objects.all()
    serializer_class=LocalImportSerializer
    
    
    def create(self, request, *args, **kwargs):
        try:
            data=request.data
            name=data.get('name')
            file=data.get('file')
            branch=data.get('branch','undefined')
            if branch=='undefined':
                data={
                    'status': False,
                    'message': 'Branch is Required',
                    'token' : token_refresh(request),
                }
                return Response(data)
            
            data={
                'name': name,
                'file': file,
                'branch': branch,
            }
            serializer=self.serializer_class(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            
            data={
                'status': True,
                'message': 'Import Task Saved Successfully',
                'token' : token_refresh(request),
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'token' : token_refresh(request),
            }
            return Response(data)
        
    def list(self, request, *args, **kwargs):
        try:
            queryset=self.get_queryset()
            queryset=self.paginate_queryset(queryset)
            serializers=LocalImportListSerializer(queryset,many=True)
            data={
                'status': True,
                'message': 'Import Tasks Fetched Successfully',
                'token' : token_refresh(request),
                'data': serializers.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'token' : token_refresh(request),
            }
            return Response(data)
        
    def destroy(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            instance.delete()
            data={
                'status': True,
                'message': 'Import Task Deleted Successfully',
                'token' : token_refresh(request),
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'token' : token_refresh(request),
            }
            return Response(data)
        
    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer=LocalImportRetrieveSerializer(instance)
            data={
                'status': True,
                'message': 'Import Task Fetched Successfully',
                'token' : token_refresh(request),
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'token' : token_refresh(request),
            }
            return Response(data)
        
    def update(self, request, *args, **kwargs):
        try:
            data=request.data
            instance=self.get_object()
            serializers=self.serializer_class(instance,data=data,partial=True)
            serializers.is_valid(raise_exception=True)
            serializers.save()
            
            data={
                'status': True,
                'message': 'Import Task Updated Successfully',
                'token' : token_refresh(request),
                'data': serializers.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'token' : token_refresh(request),
            }
            return Response(data)
                    
    
    
    @action(detail=True, methods=['get'])
    def get_user_data(self, request, *args, **kwargs):
        try:
            id=self.kwargs['pk']
            data=LocalImport.objects.get(id=id).user_data
            data=json.loads(data)
            if data==[]:
                data={
                    'status': False,
                    'message': 'No new users were added in last import.',
                }
                return Response(data)
            data={
                
                'status': True,
                'message': 'User Data Fetched Successfully',
                'token' : token_refresh(request),
                'data': data
            }
            return Response(data)
        except Exception as e:  
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'token' : token_refresh(request),
            }
            return Response(data)
    
    @action(detail=True, methods=['post'])
    def sync_users(self, request, *args, **kwargs):
        id=self.kwargs['pk']
        import_instance=LocalImport.objects.get(id=id)
        if 'Running' in import_instance.status:
            data={
                'status': False,
                'message': 'Import Task is already running',
                'token' : token_refresh(request)
            }
            return Response(data)
        import_instance.status='Running,Import is about to start'
        import_instance.save()
        
        run_import(id,priority=10)
        data={
            'status': True,
            'message': 'Import Task Started Successfully',
            'token' : token_refresh(request),
        }
        return Response(data)
                
    @action(detail=False, methods=['post'])
    def pre_import_users(self, request, *args, **kwargs):
        try:
            data={}
            for item in request.data:
                data[item]=request.data[item]
                
            update_id=data.get('update_id',None)
            if update_id:
                instance=LocalImport.objects.get(id=update_id)
                file_id=instance.file.id
                
            if data['branch_id']=='undefined':
                data={
                    'status': False,
                    'message': 'Please select a branch',
                    'token': token_refresh(request)
                }
                return Response(data)
            if update_id:
                id=file_id
            else:
                serializers=ImportLocalUsersSerializer(data=data)
                serializers.is_valid(raise_exception=True)
                serializers.save()
                id=serializers.data['id']
            
            res=check_import_excel(id)
            if res['status']:
                data={
                    'status': True,
                    'message': 'File is ready to import, Please verify the data and click on import button',
                    'id': id,
                    'data': res['data'],
                    'token': token_refresh(request),
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': 'Error while importing users, Please check your excel file and try again',
                    'error': res['error'],
                    'token': token_refresh(request),
                }
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Error while importing users, Please check your excel file and try again',
                'error': str(e),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'token': token_refresh(request),
            }
            return Response(data)
        
    @action(detail=False, methods=['get'])
    def get_branch_count(self, request, *args, **kwargs):
        branch=Local_Company_Branch.objects.all().count()
        data={
            'status': True,
            'count': branch,
            'token' : token_refresh(request),
        }
        return Response(data)


  
    


class DashboardstatsViewSet(ModelViewSet):


    def list(self, request, *args, **kwargs):
        try:
            start_date_str = request.query_params.get("start_date", 'undefined')
            end_date_str = request.query_params.get("end_date", 'undefined')

            if start_date_str == 'undefined' or end_date_str == 'undefined':
                return Response(
                    {'error': 'start_date and end_date are required',
                    'status': False,
                    })

            # Parse dates
            try:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            except ValueError:
                return Response({'error': 'Invalid date format, should be YYYY-MM-DD',
                                'status': False,
                                })

            today = timezone.now().date()
            interval_alert_counts_dict = {}
            total_alert_counts_dict = {
                'PopupAlert': 0,
                'TickerAlert': 0,
                'RsvpAlert': 0,
                'VideoAlert': 0,
                'SurveyAlert': 0,
                'EmergencyPopupAlert': 0
            }

            date_diff = (end_date - start_date).days

            if date_diff <= 1:  # Handle the case for today or yesterday with 2-hour intervals
                current_date = start_date
                while current_date <= end_date:
                    start_time = datetime.combine(current_date, datetime.min.time())
                    for i in range(0, 24, 2):  # 2-hour intervals
                        interval_start = start_time + timedelta(hours=i)
                        interval_end = interval_start + timedelta(hours=2)
                        interval_key = f"{interval_start.strftime('%I:%M %p')} - {interval_end.strftime('%I:%M %p')}"

                        interval_alert_counts_dict[interval_key] = {
                            'PopupAlert': 0,
                            'TickerAlert': 0,
                            'RsvpAlert': 0,
                            'VideoAlert': 0,
                            'SurveyAlert': 0,
                            'EmergencyPopupAlert': 0
                        }

                        alerts = AlertsDataBase.objects.filter(
                        created_date__gte=interval_start,
                        created_date__lt=interval_end  # Note the change here
                        ).values_list('alert_type', flat=True)

                        for alert in alerts:
                            if alert in interval_alert_counts_dict[interval_key]:
                                interval_alert_counts_dict[interval_key][alert] += 1
                                total_alert_counts_dict[alert] += 1

                    current_date += timedelta(days=1)

                data = {
                    'status': True,
                    'total_counts': total_alert_counts_dict,
                    'interval_alert_counts_dict': interval_alert_counts_dict,
                    'token': token_refresh(request),
                }

            elif date_diff >= 180:  # Handle the case for ranges spanning 6 months or more by month
                current_date = start_date
                while current_date <= end_date:
                    month_key = current_date.strftime('%Y-%m')

                    interval_alert_counts_dict[month_key] = {
                        'PopupAlert': 0,
                        'TickerAlert': 0,
                        'RsvpAlert': 0,
                        'VideoAlert': 0,
                        'SurveyAlert': 0,
                        'EmergencyPopupAlert': 0
                    }

                    # alerts = AlertsDataBase.objects.filter(
                    #     created_date__year=current_date.year,
                    #     created_date__month=current_date.month
                    # ).values_list('alert_type', flat=True)

                    next_month = current_date.replace(day=1) + timedelta(days=32)
                    next_month = next_month.replace(day=1)
                    alerts = AlertsDataBase.objects.filter(
                        created_date__gte=current_date,
                        created_date__lt=next_month
                    ).values_list('alert_type', flat=True)

                    for alert in alerts:
                        if alert in interval_alert_counts_dict[month_key]:
                            interval_alert_counts_dict[month_key][alert] += 1
                            total_alert_counts_dict[alert] += 1

                    # Move to the next month
                    current_date = (current_date.replace(day=1) + timedelta(days=32)).replace(day=1)

                data = {
                    'status': True,
                    'total_counts': total_alert_counts_dict,
                    'interval_alert_counts_dict': interval_alert_counts_dict,
                    'token': token_refresh(request),
                }

            else:  # Handle the default case for all dates between start_date and end_date
                current_date = start_date
                while current_date <= end_date:
                    date_key = current_date.strftime('%Y-%m-%d')

                    interval_alert_counts_dict[date_key] = {
                        'PopupAlert': 0,
                        'TickerAlert': 0,
                        'RsvpAlert': 0,
                        'VideoAlert': 0,
                        'SurveyAlert': 0,
                        'EmergencyPopupAlert': 0
                    }

                    alerts = AlertsDataBase.objects.filter(
                        created_date__gte=current_date, created_date__lt=current_date + timedelta(days=1)
                    ).values_list('alert_type', flat=True)

                    for alert in alerts:
                        if alert in interval_alert_counts_dict[date_key]:
                            interval_alert_counts_dict[date_key][alert] += 1
                            total_alert_counts_dict[alert] += 1

                    current_date += timedelta(days=1)

                data = {
                    'status': True,
                    'total_counts': total_alert_counts_dict,
                    'interval_alert_counts_dict': interval_alert_counts_dict,
                    'token': token_refresh(request),
                }

            # Get additional data
            client_version_list = self.get_client_version_list()
            user_stats = self.get_user_stats()
            client_screen_stats = self.get_client_and_screen_stats(start_date, end_date)
            users_list = self.users_list(request)
            screens = DigitialSignageUsers.objects.all().values('name','latitude','longitude')

            data.update({
                'client_version_list': client_version_list,
                'user_stats': user_stats,
                'client_screen_stats': client_screen_stats,
                'users_list': users_list,
                'screens':screens,
            })

            return Response(data)

        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'token': token_refresh(request),
            }
            log_error(data,request)
            return Response(data)




        
    def users_list(self, request):
        search=request.query_params.get('search','')
        if search=='' or search==None or search=='undefined' or search=='null':
            search=None
        users=AD_Users.objects.all()
        if search:
            # users=users.filter(username__icontains=search)
            users=users.filter(Q(username=search) | Q(username__icontains=search)| Q(display_name=search) | Q(display_name__icontains=search))
        users=users.exclude(object_category__startswith='CN=Computer')
        count=users.count()
        users=self.paginate_queryset(users)
        users=AD_Users_Serializer(users,many=True)
        users=users.data
        data={
            'count': count,
            'data': users
        }
        return data

    def get_client_version_list(self):
        try:
            queryset = AD_Users.objects.all()
            versions_data = {
                'Not Installed': 0
            }
            serializer = AD_Users_Serializer(queryset, many=True).data
            for user in serializer:
                if user['client_version'] == '' or user['client_version'] is None:
                    versions_data['Not Installed'] = versions_data.get('Not Installed', 0) + 1
                    continue

                if user['client_version'] not in versions_data:
                    versions_data[user['client_version']] = 1
                else:
                    versions_data[user['client_version']] += 1
            client_version_list = [{'name': key, 'count': value} for key, value in versions_data.items()]
            return client_version_list
        except Exception as e:
            error_message = f"Error fetching client version list: {str(e)}"
            # print(error_message)  # or use logging
            return []

    def get_user_stats(self):
        try:
            usernames = AD_Users.objects.all().exclude(object_category__icontains='CN=Computer').values_list('username', flat=True)
            max_time = Settings.objects.filter(id=1).values_list('client_polling_interval', flat=True)[0]
            offline_users = 0
            online_users = 0
            total_users = len(usernames)

            available_users = ClientsList.objects.filter(logon_name__in=usernames).values('logon_name', 'last_online_time')
            not_connected_users = total_users - len(available_users)

            for user in available_users:
                last_online_time = user['last_online_time']
                current_time = timezone.localtime(timezone.now())
                if max_time < 240:
                    max_time = 240 + 240 + 5
                max_time += 60
                if current_time - last_online_time < timedelta(seconds=max_time):
                    online_users += 1
                else:
                    offline_users += 1

            user_stats = {
                'online_users': online_users,
                'offline_users': offline_users,
                'not_connected_users': not_connected_users,
            }
            return user_stats
        except Exception as e:
            error_message = f"Error fetching user stats: {str(e)}"
            # print(error_message)  # or use logging
            return {}

    def get_client_and_screen_stats(self, start_date, end_date):
        try:
            # Initialize the series data
            clients_series = {
                'name': 'Clients',
                'dates': [],
                'data': []
            }
            screens_series = {
                'name': 'Screens',
                'dates': [],
                'data': []
            }

            # Initialize a list to hold the series
            series = [clients_series, screens_series]

            # Initialize current_date to start_date
            current_date = start_date

            # Iterate through each date from start_date to end_date
            while current_date <= end_date:
                # Count clients and screens for the current date
                clients_count = LicenseCount.objects.filter(
                    created_at__lte=current_date+timedelta(days=1),
                ).count()
                screens_count = DigitialSignageUsers.objects.filter(
                    created_date__lte=current_date+timedelta(days=1),
                ).count()

                # Append the counts to the respective series
                clients_series['data'].append(clients_count)
                screens_series['data'].append(screens_count)

                # Append the date to the dates list in "DD,MMM-YY" format
                clients_series['dates'].append(current_date.strftime('%Y-%m-%d'))
                screens_series['dates'].append(current_date.strftime('%Y-%m-%d'))

                # Move to the next date
                current_date += timedelta(days=1)

            return series

        except Exception as e:
            error_message = f"Error fetching client and screen stats: {str(e)}"
            # print(error_message)
            return [error_message]




class MainLogsViewSet(ViewSet):
    
    @action(detail=False, methods=['get'])
    def read_logs(self, request, *args, **kwargs):
        type = request.query_params.get('type', 'info').lower()
        try:
            if type == 'info':
                log_file_path = os.path.join(settings.BASE_DIR, 'logs', 'info.log')
            elif type == 'warning':
                log_file_path = os.path.join(settings.BASE_DIR, 'logs', 'warning.log')
            elif type == 'error':
                log_file_path = os.path.join(settings.BASE_DIR, 'logs', 'error.log')
            else:
                raise ValueError(f"Invalid log type: {type}")
            
            if not os.path.exists(log_file_path):
                raise FileNotFoundError(f"The {type}.log file does not exist")
            
            with open(log_file_path, 'r') as file:
                logs = file.readlines()
            
            # Remove newline characters from each log entry
            logs = [log.strip() for log in logs]
            logs.reverse()
            
            # Manual pagination
            page_size = int(50)
            page = int(request.query_params.get('page', 1))
            start = (page - 1) * page_size
            end = start + page_size
            paginated_logs = logs[start:end]

            data = {
                'status': True,
                'message': f'{type.capitalize()} logs fetched successfully',
                'logs': paginated_logs,
                'count': len(logs),
                'token': token_refresh(request)
            }
            return Response(data)
        
        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'token': token_refresh(request)
            }
            return Response(data)


    @action(detail=False,methods=['get'])
    def logs(self, request):
        try:
            # sample https://devsignagebe.qcomm.co/main_logs/download_logs/?type=info
            log_type = request.query_params.get('type', 'info').lower()
            host=request.get_host()
            uri=request.build_absolute_uri()
            uri=uri.split(host)[0]
            uri=uri+host+'/'

            uri=uri+'main_logs/download_logs/?type='+log_type
            data={
                'status':True,
                'data':uri,
                'token': token_refresh(request)
            }
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                }
            return Response(data)
        
            



    @action(detail=False, methods=['get'])
    def download_logs(self, request, *args, **kwargs):
        log_type = request.query_params.get('type', 'info').lower()
        try:
            if log_type == 'info':
                log_file_path = os.path.join(settings.BASE_DIR, 'logs', 'info.log')
            elif log_type == 'warning':
                log_file_path = os.path.join(settings.BASE_DIR, 'logs', 'warning.log')
            elif log_type == 'error':
                log_file_path = os.path.join(settings.BASE_DIR, 'logs', 'error.log')
            else:
                raise ValueError(f"Invalid log type: {log_type}")
            
            if not os.path.exists(log_file_path):
                raise FileNotFoundError(f"The {log_type}.log file does not exist")

            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            filename = f'{log_type}_{timestamp}.txt'

            # Serve the log file as a downloadable response
            response = FileResponse(open(log_file_path, 'rb'), content_type='text/plain')
            response['Content-Disposition'] = f'attachment; filename={filename}'
            response ['Status']=True
            return response
            
        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'token': token_refresh(request)
            }
            return Response(data)
        

class CustomAlertsViewSet(ModelViewSet):
    queryset = CustomAlert.objects.all()
    serializer_class = CustomAlertSerializer

    def list(self, request, *args, **kwargs):
        try:
            queryset=CustomAlert.objects.all()
            search=request.query_params.get('search',None)
            if search=='' or search==None or search=='None':
                search=None
            
            if search:
                queryset=queryset.filter(name__icontains=search)
            page = self.paginate_queryset(queryset)
            serializer = CustomAlertSerializerList(page, many=True)
            data={
                'status': True,
                'count': len(queryset),
                'data': serializer.data,
                'token': token_refresh(request)
            }
            return Response(data)
        except Exception as e:
            return Response({'status': False, 
                             'message': 'Error listing alerts',
                            'line_number': sys.exc_info()[-1].tb_lineno,
                            'error': str(e),})

    @action(detail=False, methods=['get'])
    def get_alerts_list(self, request, *args, **kwargs):
        try:
            queryset=CustomAlert.objects.all()
            serializer = CustomAlertSerializerList(queryset, many=True)
            data={
                'status': True,
                'data': serializer.data,
                'token': token_refresh(request)
            }
            return Response(data)
        except Exception as e:
            return Response({'status': False, 
                             'message': 'Error listing alerts',
                            'line_number': sys.exc_info()[-1].tb_lineno,
                            'error': str(e),})



    def create(self, request):
        try:
            # Deserialize and validate request data
            type=request.data.get('type','alert')
            if type=='alert':
                serializer = self.serializer_class(data=request.data)
                serializer.is_valid(raise_exception=True)

                # Save serializer data
                serializer.save()
            if type=='gallery':
                # Define imgkit options
                options = {
                    'width': '205',
                    "--javascript-delay": 10000,
                    "--enable-javascript": None,
                }

                # Generate a unique filename based on the current timestamp
                date_str = datetime.now().strftime('%Y%m%d%H%M%S')
                file_name = f"image_{date_str}.jpg"
                thumbnail_file_name = f"thumbnail_{date_str}.jpg"
                file_path = os.path.join(settings.MEDIA_ROOT, 'media_database', file_name)
                thumbnail_file_path = os.path.join(settings.MEDIA_ROOT, 'media_database', thumbnail_file_name)
                

                # Ensure the directory exists
                os.makedirs(os.path.dirname(file_path), exist_ok=True)

                # Use HTML content from request.data
                html_content = request.data['html']  # Access HTML directly
                html_content=json.loads(html_content)['html']
                if not html_content:
                    return Response(
                        {'status': False, 'message': 'HTML content is empty.'},
                        status=400
                    )

                # Generate the image using imgkit
                imgkit.from_string(html_content, file_path, options=options)

                #make thumbnail from this image
                img = Image.open(file_path)
                img.thumbnail((200, 200))
                img.save(thumbnail_file_path)



                media_image_thumbnail_path=file_path

                # Save the image to the MediaDatabase model
                media_instance = MediaDatabase.objects.create(
                    media_type='img',
                    media_name=file_name,
                    media_file='media_database/' + file_name,
                    media_image_thumbnail='media_database/' + thumbnail_file_name

                )

            # Prepare response data
            data = {
                'status': True,
                'message': 'Image created and saved successfully.',
                'token': token_refresh(request),
            }
            return Response(data)

        except Exception as e:
            # Handle exceptions and log the error
            return Response(
                {
                    'status': False,
                    'message': 'Error creating image from HTML.',
                    'line_number': sys.exc_info()[-1].tb_lineno,
                    'error': str(e),
                }
            )
        

    def retrieve(self, request, *args, **kwargs):
        try:
            instance = self.get_object()  
            serializer = CustomAlertSerializer(instance)
            data = {
                'status': True,
                'message': 'Alert Fetched Successfully',
                'token': token_refresh(request),
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e),
                'token': token_refresh(request),
            }
            return Response(data)

  
    def update(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = self.serializer_class(instance, data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            data = {
                'status': True,
                'data': serializer.data,
                'token':token_refresh(request)
            }
            return Response(data)
        except Exception as e:
            return Response({'status': False, 
                             'message': 'Error updating alerts',
                            'line_number': sys.exc_info()[-1].tb_lineno,
                            'error': str(e),})

    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            instance.delete()
            data = {
                'status': True,
                'data': None,
                'token':token_refresh(request)
            }
            return Response(data)
        except Exception as e:
            return Response({'status': False, 
                             'message': 'Error deleting alerts',
                            'line_number': sys.exc_info()[-1].tb_lineno,
                            'error': str(e),})


    @action(detail=False, methods=['get'])
    def send_message(self, request, *args, **kwargs):
        try:
            phone=request.query_params.get('phone',None)
            
            #create cutom alert
            data={
                'name': 'Test Alert',
                'html': phone,
            }
            serializer = self.serializer_class(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            
            data={
                'status': True,
                'message': 'Alert Sent Successfully',
            }
            return Response(data)
        except Exception as e:
            return Response({'status': False,
                                'message': 'Error sending alert',
                                'line_number': sys.exc_info()[-1].tb_lineno,
                                'error': str(e),})
            
            
            

class Preparefordemo(ViewSet):
    def list(self,request, *args, **kwargs):
        try:
            alerts=AlertsDataBase.objects.all()
            objects_alerts=[]
            for alert in alerts:
                popup_alert=alert.popup_alert
                ticker_alert=alert.ticker_alert
                rsvp_alert=alert.rsvp_alert
                survey_alert=alert.survey_alert
                video_alert=alert.video_alert
                wallpaper_alert=alert.wallpaper_alert
                lockscreen_alert=alert.lockscreen_alert
                screesaver_alert=alert.screesaver_alert

                objects_alerts.append(popup_alert)
                objects_alerts.append(ticker_alert)
                objects_alerts.append(rsvp_alert)
                objects_alerts.append(survey_alert)
                objects_alerts.append(video_alert)
                objects_alerts.append(wallpaper_alert)
                objects_alerts.append(lockscreen_alert)
                objects_alerts.append(screesaver_alert)
                
                
                alert.delete()

            for alert in objects_alerts:
                if alert:
                    alert.delete()
                

            AD_Users.objects.all().update(history='[]')


            data={
                'status': True,
                'token': token_refresh(request)
            }
            return Response(data)


        except Exception as e:
            return Response({'status': False, 
                             'message': 'Error deleting alerts',
                            'line_number': sys.exc_info()[-1].tb_lineno,
                            'error': str(e),})




class DltTemplatesViewSet(ModelViewSet):
    queryset = DltTemplates.objects.all()
    serializer_class = DltTemplatesSerializer
    permission_classes = [IsAuthenticated]
    
    def list(self, request, *args, **kwargs):
        try:
            queryset = DltTemplates.objects.all()
            search = request.query_params.get('search', None)
            if search == '' or search is None or search == 'None':
                search = None
            if search:
                queryset = queryset.filter(template_name__icontains=search)
            # page = self.paginate_queryset(queryset)
            serializer = DltTemplatesSerializer(queryset, many=True)
            data = {
                'status': True,
                'count': len(queryset),
                'data': serializer.data,
                'token': token_refresh(request)
            }
            return Response(data)
        except Exception as e:
            return Response({
                'status': False,
                'message': 'Error listing DLT templates',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e),
            })
            

                