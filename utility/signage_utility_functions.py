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


def generate_otp():
    #generate random 6 digits otp
    otp=random.randint(100000,999999)

    return str(otp)



def send_otp_email(email,otp):
    #outlook
    #send otp to email

    FROM = 'support@2binnovations.com'
    user='support@2binnovations.com'
    pwd='Q@1~3eT51427'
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
    """
    Tracks the inactivity period of a user and saves it to the InactivityPeriod model.
    
    Args:
        user (DigitialSignageUsers): The user object to track the inactivity for.
    """
    # Iterate over all users and check if the last active time and second last active time are present
    # If present, calculate the time difference and check if it is greater than the refresh time set for the user's group
    # If it is, save the inactivity period to the InactivityPeriod model
    if user.last_active and user.second_last_active:
        group = user.group
        if group:
            time_diff = user.last_active - user.second_last_active
            if time_diff.total_seconds() > group.refresh_time_seconds:
                # Print the time difference and refresh time for debugging purposes
                print('Time Diff',time_diff.total_seconds(),'seconds')
                print('Refresh Time',group.refresh_time_seconds,'seconds')
                print('------------------------------------------------')
                # Save the inactivity period to the InactivityPeriod model
                ScreensInactivityPeriod.objects.create(
                    user=user,
                    inactivity_start=user.second_last_active,
                    inactivity_end=user.last_active,
                    screen_name=user.name,
                    screen_code=user.unique_code
                )


def record_history(user, content):
    """
    Records the history of content displayed on a user's screen.

    Args:
        user (DigitialSignageUsers): The user object to record the history for.
        content (Content): The content object to record the history for.
    """

    # Get the last history entry for the user
    history = ScreenContentHistory.objects.filter(user=user).last()

    # If the history entry exists and the content name is the same, update the history entry
    if history and history.content_name == content.name:
        history.content_name = content.name
        history.save()
    # If the history entry does not exist or the content name is different, create a new history entry
    else:
        ScreenContentHistory.objects.create(
            user=user,
            screen_name=user.name,
            screen_code=user.unique_code,
            content_name=content.name
        )

