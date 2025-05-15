import base64
from api.models import *
from main.web_signage.serializers import *
from email.message import EmailMessage
import jwt
import cv2
import sys
import numpy as np
import random
import smtplib
import re


#import timezone
from django.utils import timezone

def generate_otp():
    #generate random 6 digits otp
    otp=random.randint(100000,999999)

    return str(otp)

def convert_seconds_to_hms(seconds):
    # Convert seconds to hours, minutes, and seconds
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    seconds = seconds % 60

    # Format the time as a tuple
    return (hours, minutes, seconds)

def send_otp_email(email,otp):
    #outlook
    #send otp to email

    FROM = 'support@2binnovations.com'
    user='support@2binnovations.com'
    pwd=os.getenv('EMAIL_PASSWORD','')
    server='smtp.office365.com'
    port=587
    smtp_use_ssl=False
    smtp_use_authentication=True
    smtp_use_tls=True

    FROM = user
    TO = [email]
    SUBJECT = 'Otp for Digital Signage Login'
    TEXT = 'Hi, Your otp for Digital Signage Login is '+str(otp)+' . This otp is valid for 10 minutes only.'

    if smtp_use_ssl:
        server = smtplib.SMTP_SSL(server, port)
    else:
        server = smtplib.SMTP(server, port)
    if smtp_use_tls:
        server.starttls()
    # server.ehlo()
    if smtp_use_authentication:
        server.login(user, pwd)

    for mailId in TO:
        email = EmailMessage()
        email['Subject'] = SUBJECT
        email['From'] = FROM
        email['To'] = mailId
        email.set_content(TEXT)

        server.send_message(email)
    server.quit()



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


def iimage(image_name, n_bits=2, in_bytes=False):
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

def with_opencv(filename):
    import cv2
    video = cv2.VideoCapture(filename)

    duration = video.get(cv2.CAP_PROP_POS_MSEC)
    frame_count = video.get(cv2.CAP_PROP_FRAME_COUNT)

    return duration, frame_count


def base64ToString(b):
    return base64.b64decode(b).decode('utf-8')



# DeviceGroupTreeSerializer


def get_group_tree_rec(group,all_groups=None):
    if all_groups==None:
        all_groups=DeviceGroupTreeSerializer(DeviceGroup.objects.all(),many=True).data
    data={
        "text": group['name'],
        "value": group['id'],
        "checked": False,
        "children": [
        ]
    }
    for child in all_groups:
        if child['parent']==group['id']:
            data['children'].append(get_group_tree_rec(child,all_groups))
    return data


def get_group_tree():
    data={
        "text": "Groups",
        "value": "Groups",
        "checked": False,
        "children": [
        ]
    }
    all_groups=DeviceGroupTreeSerializer(DeviceGroup.objects.all(),many=True).data
    for group in all_groups:
        if group['parent']==None:
            data['children'].append(get_group_tree_rec(group,all_groups))
    return data





def check_password(password):
    # Define the minimum requirements
    min_length = 8
    max_length = 16
    min_digits = 1
    min_uppercase = 1
    min_lowercase = 1
    min_symbols = 1

    if len(password) < min_length:
        return {'status': False, 'message': 'Password must be at least 8 characters long'}
    
    if len(password) > max_length:
        return {'status': False, 'message': 'Password must be less than 16 characters long'}

    digits_count = 0
    lower_count = 0
    upper_count = 0
    symbol_count = 0
    for char in password:
        if char.isdigit():
            digits_count += 1
        elif char.islower():
            lower_count += 1
        elif char.isupper():
            upper_count += 1
        else:
            symbol_count += 1

    if digits_count < min_digits:
        return {'status': False, 'message': f'Password must contain at least {min_digits} digit(s)'}
    
    if upper_count < min_uppercase:
        return {'status': False, 'message': f'Password must contain at least {min_uppercase} uppercase letter(s)'}
    
    if lower_count < min_lowercase:
        return {'status': False, 'message': f'Password must contain at least {min_lowercase} lowercase letter(s)'}
    
    if symbol_count < min_symbols:
        return {'status': False, 'message': f'Password must contain at least {min_symbols} symbol(s)'}
    
    return {'status': True, 'message': 'Password is valid'}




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
    



def get_embedded_link(youtube_url):
    if 'embed' in youtube_url:
        return youtube_url
    # Regex patterns for different YouTube URL formats
    patterns = [
        r'youtu\.be\/([^\?]+)',  # Matches youtu.be/<video_id>
        r'youtube\.com\/watch\?v=([^\&]+)'  # Matches youtube.com/watch?v=<video_id>
    ]
    
    video_id = None
    
    # Try to match each pattern and extract the video ID
    for pattern in patterns:
        match = re.search(pattern, youtube_url)
        if match:
            video_id = match.group(1)
            break
    
    if not video_id:
        raise ValueError("Invalid YouTube URL")
    
    # Extract the additional parameters if any
    params = youtube_url.split('?')[1] if '?' in youtube_url else ''
    
    # Construct the embedded URL
    embedded_url = f"https://www.youtube.com/embed/{video_id}"
    
    if params:
        embedded_url += f"?{params}"
    
    return embedded_url




from datetime import timedelta

# def track_inactivity(user):
#     # for user in DigitialSignageUsers.objects.all():
#         if user.last_active and user.second_last_active:
#             group = user.group
#             if group:
#                 time_diff = user.last_active - user.second_last_active
#                 if time_diff.total_seconds() > group.refresh_time_seconds:
#                     # Save the inactivity period to the InactivityPeriod model
#                     ScreensInactivityPeriod.objects.create(
#                         user=user,
#                         inactivity_start=user.second_last_active,
#                         inactivity_end=user.last_active,
#                         screen_name=user.name,        
#                         screen_code=user.unique_code   
#                     )


def track_inactivity(user):
    last_active=user.last_active
    current_time=timezone.now()
    if last_active:
        time_diff=current_time-last_active
        if time_diff.total_seconds()>300:
            ScreensInactivityPeriod.objects.create(
                user=user,
                inactivity_start=last_active,
                inactivity_end=current_time,
                screen_name=user.name,
                screen_code=user.unique_code
            )


def record_history(user,content):

    history=ScreenContentHistory.objects.filter(user=user).last()
    
    if content==None:
        content_name='None'
    else:
        content_name=content.name

    if history and history.content_name==content_name:
        history.content_name=content_name
        history.save()
    else:
        ScreenContentHistory.objects.create(
            user=user,
            screen_name=user.name,
            screen_code=user.unique_code,
            content_name=content_name
        )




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
