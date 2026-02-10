import random
import calendar
# import sys
# import time
# from django.utils import timezone
from api.models import *
from main.web.serializers import *
# from background_task import background
# from background_task.models import Task
# from ldap3 import Server, Connection, ALL, SUBTREE, ALL_ATTRIBUTES, Tls
# import json
# import smtplib
# from django.contrib.auth.models import User
from datetime import datetime
# import requests
# from django.db.models import Q
# from utility.utility_functions import *

# import clicksend_client
# from clicksend_client import VoiceMessage
# from clicksend_client.rest import ApiException
# import ssl
# from datetime import  timedelta
# import requests

# from alerts.settings import  set_org_tree
# import pandas as pd
# from functools import reduce




# def check_import_excel(id, convert_to_json=True):
#     try:
#         object=ImportLocalUsers.objects.get(id=id)
#         serializers=ImportLocalUsersSerializer(object).data
#         file=serializers['file']
#         # print(serializers)
#         file_full_path= str(settings.MEDIA_ROOT)+str(file).replace('media/','')
#         excel = pd.ExcelFile(file_full_path)
#         sheets=excel.sheet_names
#         data={}
#         for ou in sheets:
#             df1 = pd.read_excel(excel, ou)
#             data[ou]={}
#             #read all columns of this sheet
#             columns_list=df1.columns.tolist()
#             for col in columns_list:
#                 # read all rows of this column
#                 internal_data=df1[col].tolist()
#                 for user in internal_data:
#                     user_exists=AD_Users.objects.filter(username=user).exists()
#                     if user_exists:
#                         data={
#                             'status':False,
#                             'error':'User '+user+' already exists in the Active Directory',
#                         }
#                         return data


#                 data[ou][col]=internal_data
        
#         if convert_to_json:
#             json_data=json.dumps(data, indent=4)
#         else:
#             json_data=data
            
#         data={
#             'status':True,
#             'data':json_data,
#             'branch_id':serializers['branch_id'],
#         }
#         return data
#     except Exception as e:
#         data={
#             'status':False,
#             'error':str(e),
#             'line':str(sys.exc_info()[-1].tb_lineno),
#         }
#         return data
        
                
            
    
generatePassword=lambda n: "".join(random.choice('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ123456789!@#$%^&*()') for _ in range(n))


        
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
#         ClientsList.objects.filter(logon_name__in=usernames_to_update).update(has_alert=True, has_alert_mobile=True)
            
#         # for user in users:
#         #     username=user[0]
#         #     alert_id_list=user[1]

#         #     alert_id_list=json.loads(alert_id_list)
#         #     if alert_id not in alert_id_list:
#         #         alert_id_list.append(alert_id)
#         #         usernames_to_update.append(username)

#         #         AlertsForUser.objects.filter(username=username).update(alert_id_list=json.dumps(alert_id_list))
#         #         # user.alert_id_list=json.dumps(alert_id_list)
#         #         # user.save()
#         # ClientsList.objects.filter(logon_name__in=usernames_to_update).update(has_alert=True, has_alert_mobile=True)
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
#         ClientsList.objects.filter(logon_name__in=usernames_to_update).update(has_alert=True, has_alert_mobile=True)




def add_months(sourcedate, months):
    month = sourcedate.month - 1 + months
    year = sourcedate.year + month // 12
    month = month % 12 + 1
    day = min(sourcedate.day, calendar.monthrange(year,month)[1])
    return datetime(year, month, day, sourcedate.hour, sourcedate.minute, sourcedate.second)

# import firebase_admin
# from firebase_admin import credentials, messaging

# def send_notifications(local_users,id,title):
#     local_users=list(set(local_users))
#     # print(f'Sending Notifications to {local_users}')
#     creds={
#         "type": "service_account",
#         "project_id": "pushnotification-90c7d",
#         "private_key_id": "6fca1923a87ddfb2daab1a2fca7151c7ab312587",
#         "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC9XEGa8mgd3EUI\neEx3Qy2ZDFi7i+Y+pEdq1X5Oki2GF7iEw9q3z/cZs/DvCAxIIcRHPQpB7FjpDCfw\nWq6OlCvmArxTuJHpw7MTtiVb6NCX8UqnuUHn3KoqOeNhKXEol+4K1hK+YkEHDEPv\nEQFktYXK6Z6CuKYl0qJLAkSjVE0g7XzTRXy8WbNDOcB2nQHuFq4VfyszqLwfGJje\nndoCKFrpj9s4VQeKCq2yjX90f28FWFIjoZW9btFM2tHvevIXXgUfslQxobbdOfhb\ndJLM8QOnP7KF3LHEd59l+FvoFLwhKUPgRGi7CYfTTqRDxebUjmM5tgEhnrl9tN3B\n488d152zAgMBAAECggEAAWtOFeZdhQ/FYq1ddq1bC6EYjyXwGVBrippEApG84/A3\nPU4nIaaI2w6gA81DI6KWe9QyHfwH+eMnRM62godgwYNhZvKPVrmqlL9njfCePkKc\nL8qcewDf3kYlypt1Z3ulWJEcfdnIU/sHDU/K0LboOZ+WRQjePJKqDbbcIynlaWrq\n6Epa5BO1jDLx83PyPzzh0svqG/mpBtPPqXU/xk9REgCARDgACvQ0KjaN5RKOMhVj\nilqra26rQuF6xcN33znWUvc4dFYSpah9ATEpJYmUEoJo79xPdkwIg7Cu6gHkB1BF\ngzkT3Bj8qXNLJkzckiXvuLCLZ0/QxpVqBC9UUWtnsQKBgQDDl8PetHUUWdxNy7ZJ\nV3rO8VoAsYIQIZWtr4QXHiJMoNDmKU7TRoNDnnHzWUNkbbIjVxKxZNWDR+SbVDi0\nl2Ve5LcrY7kdR47BeN5j9pPlGQPRR9akFiJmPQKKQvChXaDbg1AJGKt4bB5jTB0Z\nU/IyqLQsIdea9cnbw9R2TUH9owKBgQD317tgehKCSwIoiROHEIEVmearkJq5+4LW\nXn1zjKx4ccwbr/BDk5Rh9M7JXn8M88WmuVZ1cwwhV+HOaXHcMYHf7TYCugBpFCo3\nqOgu/qPcDklfUgxQQLU5TdzrmyqDmAd/0gFykSkb8dpgRyNEVSwcbynqngYjy6m3\nwWts7N/AsQKBgQCrLUtSwQQmR26y9zIVheYI7tkh+jgl/f6M/yrPQKQsBCJPDJ/b\n7745k5WOr/R3FDnvC+lkLyddubGs70yhYE5reieEZcZAhbu+PxYCzm4o9neM1R5Y\nhLaeW465ilQmJVb+RjHphBmtTpJZvOdKn1k8VME6TnPvPmTnXL+4uWyjmQKBgF2W\nFchBcDnI7yC1Wi1XOxcYDTVdnj96TJZ8Ca0XQo0ck3ElB3nNAWvX0DnTt/ABIPJq\n683fyoXQtJCH2pnGC/+tiAaRi9Qh7CsmWb5dIyzWLDiVN9caCBSCZViGOBCG2NYY\nS7miPL6znb1bP2LvMn/uLgrM7w6XOhgMLm9sJrWRAoGAD/Hd1EMPFjt7ks3hNNW8\nmY5BL+innQstNMMVKsGYpMgqrUsoOCuQFq7QgSkbgYFiqR6vyKBs3zqodCd3uOHb\nvCjkTeXWn3QexZGr5CiWywZJLcTDbkIMJ/BfKGtCL7nigxIM26b1gvxWUw4LRLVE\nbSvh8+q8i1PmYvbnhFFC15U=\n-----END PRIVATE KEY-----\n",
#         "client_email": "firebase-adminsdk-a1h8z@pushnotification-90c7d.iam.gserviceaccount.com",
#         "client_id": "104484705331656787502",
#         "auth_uri": "https://accounts.google.com/o/oauth2/auth",
#         "token_uri": "https://oauth2.googleapis.com/token",
#         "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
#         "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/firebase-adminsdk-a1h8z%40pushnotification-90c7d.iam.gserviceaccount.com",
#         "universe_domain": "googleapis.com"
#         }


#     cred = credentials.Certificate(creds)
#     # # firebase_admin.initialize_app(cred)

#     # #check if firebase_admin is already initialized
#     try:
#         firebase_admin.get_app()
#     except ValueError as e:
#         firebase_admin.initialize_app(cred)

#     for user in local_users:
#         if Local_Users.objects.filter(username=user).exists():
#             pass
#         else:
#             continue
#         to=Local_Users.objects.get(username=user).device_id
#         if to=='':
#             continue
        
#         # print('Sending Notification to:',to, 'Title:',title, 'ID:',id)
#         # See documentation on defining a message payload.
#         message = messaging.Message(
#             notification=messaging.Notification(
#                 title='Hi, You have recieved a new Alert.',
#                 body='Title: '+title,
#             ),
#             data={
#                 'id': str(id),
#             },
#             token=to,
#         )

#         # Send a message to the device corresponding to the provided registration token.
#         response = messaging.send(message)
#         # print('Titiel:',title)
#         # print('Successfully sent message:', response)


#         # serverToken = 'AAAADp-A4Dk:APA91bFc7HHxMB_VMDC6xq42dHErAYi0oV4tkGgk_5Z_a70MxInEvVw2PMGLpKfUYiej6ex11cbjT4Sy6GyB00A3QQCc0ulPEyCx9L1mhQMAhglbrf1g5bzA0E6k-l0ROBBDJqWPWNe6'
#         # headers = {'Content-Type': 'application/json','Authorization': 'key=' + serverToken,}
#         # body = {
#         # 'notification': {
#         #     'title': 'Hi, You have recieved a new Alert.',
#         #     'body': 'Title: '+title,
#         #     'color': 'green',
#         #     'priority': 'high',
#         #     'visibility': 'public',
#         #     'vibrate': True,
#         #     'vibration':300,
#         # },
#         # 'data': {
#         # 'id': '',
#         # },
#         # 'to':to,
#         # 'priority': 'high',
#         # }
#         # response = requests.post("https://fcm.googleapis.com/fcm/send", headers=headers, data=json.dumps(body))
#         # print(local_users,id)
#         # print(response.text)



# @background(schedule=0)
# def create_alert(data,dummy_alert_id,username):
#     # print('Creating New Alert in Background'+str(timezone.localtime(timezone.now()))+'by '+username)
#     try:
#         users=data.get('users',None)
#         broadcast=data.get('broadcast','false')
#         alert_id=data.get('alert_id')
#         # print('Alert ID Before',alert_id)
#         alert_type=data.get('alert_type')
#         ou=data.get('ou')
#         ou_tree=data.get('ou_tree')

#         local_users=[]

#         eligible_users_list=[]
#         email=False
#         email_recievers=[]
#         email_title=''
#         email_body=''

#         message=False
#         message_recievers=[]
#         message_body=''

#         call=False
#         call_recievers=[]
#         call_body=''
#         status='Distributing'

        

#         #getting policy of user

#         update_alerts_for_users_boolean_list=True


#         user_id=data.get('user_id')
#         # policy=Publishers.objects.get(user=user.id).policy
#         publisher=Publishers.objects.filter(user=user_id).values_list('policy',flat=True)
#         if len(publisher)>0:
#             policy_id=publisher[0]
#             policy=Policies.objects.filter(id=policy_id).values_list('role','users_list','groups_list','computers_list','ous_list','recipients_list_choice','access_control_list').first()
            
#             role=policy[0]
#             users_list=policy[1]
#             groups_list=policy[2]
#             computers_list=policy[3]
#             ous_list=policy[4]
#             recipients_list_choice=policy[5]
#             access_control_list=policy[6]
            
#         else:
#             policy=Policies.objects.filter(role='administrator').values_list('role','users_list','groups_list','computers_list','ous_list','recipients_list_choice','access_control_list').first()
#             role=policy[0]
#             users_list=policy[1]
#             groups_list=policy[2]
#             computers_list=policy[3]
#             ous_list=policy[4]
#             recipients_list_choice=policy[5]
#             access_control_list=policy[6]

        

        

        

            


#         #users_list
#         #groups_list
#         #computers_list
#         #ous_list
#         #recipients_list_choice
#         #role
#         #access_control_list


        
#         # try:
#         #     policy=Publishers.objects.get(user=request.user.id).policy
#         # except:
#         #     policy=Policies.objects.filter(role='administrator').first()

#         users_list=json.loads(users_list)
#         usernames_list=[]
#         for user in users_list:
#             usernames_list.append(user['username'])
            

        
#         groups_list=json.loads(groups_list)
#         groups_names_list=[]
#         for group in groups_list:
#             groups_names_list.append(group['group_name'])
#         computers_list=json.loads(computers_list)
#         computers_names_list=[]
#         for computer in computers_list:
#             computers_names_list.append(computer['username'])
#         ous_list=json.loads(ous_list)
        
#         # if ou!='all' and broadcast=='select-recipients':
#         #     ou_tree=json.loads(ou_tree)
#         #     ous=get_checked_tree(ou_tree)
#         #     if role=='publisher' and recipients_list_choice=='selected':
#         #         for item in ous:
#         #             if item not in ous_list:
#         #                 alert=AlertsDataBase.objects.filter(id=dummy_alert_id).update(status='Failed')
#         #                 return ''
#         #         # if len(item.split('-'))>1:
#         #         #     ous.append(',OU='+item.split('-')[0]+',')
#         #         #     if item.split('-')[1] not in domains:
#         #         #         domains.append(item.split('-')[1])
                
            
#         #     query = reduce(operator.or_, (Q(distinguished_name__contains = item) for item in ous))
#         #     ou_users=AD_Users.objects.filter(query).values_list('username','email','phone')
#         #     for user in ou_users:
#         #         username=user[0]
#         #         email=user[1]
#         #         phone=user[2]
#         #         if username not in eligible_users_list:
#         #             eligible_users_list.append('-'+username+'-')
#         #         if email!='':
#         #             if email not in email_recievers:
#         #                 email_recievers.append(email)
#         #         if phone!='':
#         #             if phone not in message_recievers:
#         #                 message_recievers.append(phone)
                    
#         #             if phone not in call_recievers:
#         #                 call_recievers.append(phone)



#         data_to_create={}
#         data_to_create['sent_by']=user_id

        
        


#         if alert_type=='PopupAlert':
#             data_to_create['popup_alert']=alert_id
#             PopupAlert.objects.filter(id=alert_id).update(draft=False)
#             popup_alert=PopupAlert.objects.filter(id=alert_id).values_list('name','body_text','sms_alert','call_alert','email_alert','scheduled_data')
#             popup_alert=popup_alert[0]

#             name=popup_alert[0]
#             body_text=popup_alert[1]
#             sms_alert=popup_alert[2]
#             call_alert=popup_alert[3]
#             email_alert=popup_alert[4]
#             scheduled_data_id=popup_alert[5]
#             schedule_data=Schedule.objects.filter(id=scheduled_data_id).values_list('enabled','schedule_choice','once_start_date','once_end_date')
#             schedule_data=schedule_data[0]
#             schedule_enabled=schedule_data[0]
#             schedule_choice=schedule_data[1]
#             once_start_date=schedule_data[2]
#             once_end_date=schedule_data[3]


#             # popup_alert.draft=False
#             # popup_alert.save()
#             data_to_create['name']=name
#             if sms_alert==True:
#                 message=True
#                 message_body='Hi There,\n'+'There is a new Alert for you from DeskNotify. '+'Titled: \n'+name+'\n'+body_text
            
#             if call_alert==True:
#                 call=True
#                 call_body='Hi There,\n'+'There is a new Alert for you from DeskNotify. '+'Titled: \n'+name+'\n'+body_text

#             if email_alert==True:
#                 email=True
#                 email_title='New Popup Alert Titled:'+data_to_create['name']
#                 email_body=body_text
            
#             if schedule_enabled and schedule_choice=='once':
#                 status=status+',Scheduled'
#                 data_to_create['once_start_date']=once_start_date
#                 data_to_create['once_end_date']=once_end_date
#                 update_alerts_for_users_boolean_list=False
#             elif schedule_enabled and schedule_choice=='daily':
#                 update_alerts_for_users_boolean_list=False
#                 status='Scheduled,Recurring'
#             elif schedule_enabled and schedule_choice=='weekly':
#                 update_alerts_for_users_boolean_list=False
#                 status='Scheduled,Recurring'
#             elif schedule_enabled and schedule_choice=='monthly':
#                 update_alerts_for_users_boolean_list=False
#                 status='Scheduled,Recurring'
#             elif schedule_enabled and schedule_choice=='yearly':
#                 update_alerts_for_users_boolean_list=False
#                 status='Scheduled,Recurring'

#         elif alert_type=='TickerAlert':
#             data_to_create['ticker_alert']=alert_id
#             TickerAlert.objects.filter(id=alert_id).update(draft=False)
#             ticker_alert=TickerAlert.objects.filter(id=alert_id).values_list('name','body_text','sms_alert','email_alert','scheduled_data')
#             ticker_alert=ticker_alert[0]

#             name=ticker_alert[0]
#             body_text=ticker_alert[1]
#             sms_alert=ticker_alert[2]
#             email_alert=ticker_alert[3]
#             scheduled_data_id=ticker_alert[4]
#             schedule_data=Schedule.objects.filter(id=scheduled_data_id).values_list('enabled','schedule_choice','once_start_date','once_end_date')
#             schedule_data=schedule_data[0]
#             schedule_enabled=schedule_data[0]
#             schedule_choice=schedule_data[1]
#             once_start_date=schedule_data[2]
#             once_end_date=schedule_data[3]

            
#             data_to_create['name']=name
#             if email_alert==True:
#                 email=True
#                 email_title='New Ticker Alert Titled:'+data_to_create['name']
#                 email_body=body_text

#             if sms_alert==True:
#                 message=True
#                 message_body='Hi There,\n'+'There is a new Alert for you from DeskNotify. '+'Titled: \n'+name+'\n'+body_text


#             if schedule_enabled and schedule_choice=='once':
#                 status=status+',Scheduled'
#                 data_to_create['once_start_date']=once_start_date
#                 data_to_create['once_end_date']=once_end_date
#                 update_alerts_for_users_boolean_list=False

#             elif schedule_enabled and schedule_choice=='daily':
#                 status='Scheduled,Recurring'
#                 update_alerts_for_users_boolean_list=False
#             elif schedule_enabled and schedule_choice=='weekly':
#                 status='Scheduled,Recurring'
#                 update_alerts_for_users_boolean_list=False
#             elif schedule_enabled and schedule_choice=='monthly':
#                 status='Scheduled,Recurring'
#                 update_alerts_for_users_boolean_list=False
#             elif schedule_enabled and schedule_choice=='yearly':
#                 status='Scheduled,Recurring'
#                 update_alerts_for_users_boolean_list=False


#         elif alert_type=='RsvpAlert':
#             data_to_create['rsvp_alert']=alert_id
#             RsvpAlert.objects.filter(id=alert_id).update(draft=False)
#             rsvp_alert=RsvpAlert.objects.filter(id=alert_id).values_list('name','scheduled_data')
#             rsvp_alert=rsvp_alert[0]

#             name=rsvp_alert[0]
#             scheduled_data_id=rsvp_alert[1]
#             schedule_data=Schedule.objects.filter(id=scheduled_data_id).values_list('enabled','schedule_choice','once_start_date','once_end_date')
#             schedule_data=schedule_data[0]
#             schedule_enabled=schedule_data[0]
#             schedule_choice=schedule_data[1]
#             once_start_date=schedule_data[2]
#             once_end_date=schedule_data[3]


#             data_to_create['name']=name


#             if schedule_enabled and schedule_choice=='once':
#                 status=status+',Scheduled'
#                 data_to_create['once_start_date']=once_start_date
#                 data_to_create['once_end_date']=once_end_date
#                 update_alerts_for_users_boolean_list=False

#             elif schedule_enabled and schedule_choice=='daily':
#                 status='Scheduled,Recurring'
#                 update_alerts_for_users_boolean_list=False
#             elif schedule_enabled and schedule_choice=='weekly':
#                 status='Scheduled,Recurring'
#                 update_alerts_for_users_boolean_list=False
#             elif schedule_enabled and schedule_choice=='monthly':
#                 status='Scheduled,Recurring'
#                 update_alerts_for_users_boolean_list=False
#             elif schedule_enabled and schedule_choice=='yearly':
#                 status='Scheduled,Recurring'
#                 update_alerts_for_users_boolean_list=False

        
        
#         elif alert_type=='SurveyAlert':
#             data_to_create['survey_alert']=alert_id
#             survey_alert=Survey.objects.filter(id=alert_id).update(template=False)
#             survey_alert=Survey.objects.get(id=alert_id)
#             data_to_create['name']=survey_alert.name
        
#         elif alert_type=='VideoAlert':
#             VideoAlert.objects.filter(id=alert_id).update(draft=False)
#             video_alert=VideoAlert.objects.get(id=alert_id)
#             data_to_create['video_alert']=alert_id
#             # print('Alert ID after',alert_id)
#             data_to_create['name']=VideoAlert.objects.get(id=alert_id).name

#             if video_alert.scheduled_data.enabled and video_alert.scheduled_data.schedule_choice=='once':
#                 status=status+',Scheduled'
#             elif video_alert.scheduled_data.enabled and video_alert.scheduled_data.schedule_choice=='daily':
#                 status='Scheduled,Recurring'
#             elif video_alert.scheduled_data.enabled and video_alert.scheduled_data.schedule_choice=='weekly':
#                 status='Scheduled,Recurring'
#             elif video_alert.scheduled_data.enabled and video_alert.scheduled_data.schedule_choice=='monthly':
#                 status='Scheduled,Recurring'
#             elif video_alert.scheduled_data.enabled and video_alert.scheduled_data.schedule_choice=='yearly':
#                 status='Scheduled,Recurring'
        
#         data_to_create['alert_type']=alert_type
        
        

#         if broadcast=='broadcast':
#             data_to_create['broadcast']=True
#         else:
            

#             for user in users:
#                 if user['type']=='User':
#                     if user['name'] not in usernames_list and recipients_list_choice!='all':
#                         alert=AlertsDataBase.objects.filter(id=dummy_alert_id).update(status='Failedd')
#                         return ''
#                     if '-'+user['name']+'-' not in eligible_users_list:
#                         eligible_users_list.append('-'+user['name']+'-')
#                         local_users.append(user['name'])
                        
#                     if user['email']!='':
#                         if user['email'] not in email_recievers:
#                             email_recievers.append(user['email'])
#                     if user['phone']!='':
#                         if user['phone'] not in message_recievers:
#                             message_recievers.append(user['phone'])
                        
#                         if user['phone'] not in call_recievers:
#                             call_recievers.append(user['phone'])

#                 elif user['type']=='Group':
#                     if user['name'] not in groups_names_list and recipients_list_choice!='all':
#                         alert=AlertsDataBase.objects.filter(id=dummy_alert_id).update(status='Failed')
#                         return ''
#                     group_members=AD_Users.objects.filter(member_of__contains='CN='+user['name']).exclude(object_category__icontains='CN=Computer').values_list('username',flat=True)
#                     for username in group_members:
#                         if username not in eligible_users_list:
#                             eligible_users_list.append('-'+username+'-')
#                             local_users.append(user['name'])
                
#                 elif user['type']=='Computer':
#                     if user['name'] not in computers_names_list and recipients_list_choice!='all':
#                         alert=AlertsDataBase.objects.filter(id=dummy_alert_id).update(status='Failed')
#                         return ''
#                     if '-'+user['name']+'-' not in eligible_users_list:
#                         eligible_users_list.append('-'+user['name']+'-')
#                         local_users.append(user['name'])

#                     if user['email']!='':
#                         if user['email'] not in email_recievers:
#                             email_recievers.append(user['email'])
                    
#                     if user['phone']!='':
#                         if user['phone'] not in message_recievers:
#                             message_recievers.append(user['phone'])
                        
#                         if user['phone'] not in call_recievers:
#                             call_recievers.append(user['phone'])
                
#                 elif user['type']=='OU':
#                     distinguished_name=user['distinguished_name']
#                     if role=='publisher' and recipients_list_choice=='selected':
#                         if distinguished_name not in ous_list:
#                             alert=AlertsDataBase.objects.filter(id=dummy_alert_id).update(status='Failed')
#                             return ''
							

#                     ou_members=AD_Users.objects.filter(distinguished_name__contains=distinguished_name).exclude(object_category__icontains='CN=Computer').values_list('username',flat=True)
#                     for username in ou_members:
#                         if username not in eligible_users_list:
#                             eligible_users_list.append('-'+username+'-')
#                             local_users.append(user['name'])


#                 elif user['type']=='Subscription':
#                     name=user['name']
#                     users_list=json.loads(Subscriptions.objects.get(name=name).users_list)
#                     for usr in users_list:
#                         try:
#                             user=AD_Users.objects.get(username=usr)
#                             if user.email!='':
#                                 if user.email not in email_recievers:
#                                     email_recievers.append(user.email)
#                             if user.phone!='':
#                                 if user.phone not in message_recievers:
#                                     message_recievers.append(user.phone)
                                
#                                 if user.phone not in call_recievers:
#                                     call_recievers.append(user.phone)
                            
#                         except:
#                             pass

#                         if '-'+usr+'-' not in eligible_users_list:
#                             eligible_users_list.append('-'+usr+'-')
#                             local_users.append(user['name'])
                            
                            
                          
        
        
        
#         data_to_create['eligible_users_list']=",".join(eligible_users_list)
#         data_to_create['sent_users_list']=''
#         data_to_create['recieved_users_list']=''
#         data_to_create['displayed_users_list']=''
#         data_to_create['status']=status


#         if email==True:
#             send_mail(email_recievers,email_title,email_body)
        
#         if message==True:
#             send_message(message_recievers,message_body)
        
#         if call==True:
#             send_voice_call(call_recievers,call_body)

        
#         if role=='publisher':
#             if data_to_create.get('broadcast',False):
#                 alert=AlertsDataBase.objects.filter(id=dummy_alert_id).update(status='Publishers are not allowed broadcast alerts')
#                 return ''
            
            
#             for item in json.loads(access_control_list):
#                 if item['name']=='Alerts' and (alert_type=='PopupAlert' or alert_type=='TickerAlert' or alert_type=='RsvpAlert'):
#                     if item['approve']==False:
#                         data_to_create['approved_status']='Unapproved'
#                         break
#                 elif item['name']=='Surveys' and alert_type=='SurveyAlert':
#                     if item['approve']==False:
#                         data_to_create['approved_status']='Unapproved'
#                         break
                    
                    
        
#         try:
#             if alert_type=='PopupAlert':
#                 alerts=AlertsDataBase.objects.filter(popup_alert=int(alert_id),approved_status='Unapproved').values_list('id','sent_by')
#                 if len(alerts)==0:
#                     raise Exception
#                 alert=alerts[0]
#                 id=alert[0]
#                 data_to_create['sent_by']=alert[1]
#                 data_to_create['approved_status']='Approved'
#                 alert=AlertsDataBase.objects.filter(id=id).update(**data_to_create)
#                 AlertsDataBase.objects.filter(id=dummy_alert_id).delete()


#             elif alert_type=='TickerAlert':
#                 alert=AlertsDataBase.objects.filter(ticker_alert=alert_id,approved_status='Unapproved').values_list('id','sent_by')
#                 if len(alert)==0:
#                     raise Exception
#                 alert=alert[0]
#                 id=alert[0]
#                 data_to_create['sent_by']=alert[1]
#                 data_to_create['approved_status']='Approved'
#                 alert=AlertsDataBase.objects.filter(id=id).update(**data_to_create)
#                 AlertsDataBase.objects.filter(id=dummy_alert_id).delete()

#             elif alert_type=='RsvpAlert':
#                 alert=AlertsDataBase.objects.filter(rsvp_alert=alert_id,approved_status='Unapproved').values_list('id','sent_by')
#                 if len(alert)==0:
#                     raise Exception
#                 alert=alert[0]
#                 id=alert[0]
#                 data_to_create['sent_by']=alert[1]
#                 data_to_create['approved_status']='Approved'
#                 alert=AlertsDataBase.objects.filter(id=id).update(**data_to_create)
#                 AlertsDataBase.objects.filter(id=dummy_alert_id).delete()


#             elif alert_type=='SurveyAlert':
#                 alert=AlertsDataBase.objects.filter(survey_alert=alert_id,approved_status='Unapproved').values_list('id','sent_by')
#                 if len(alert)==0:
#                     raise Exception
#                 alert=alert[0]
#                 id=alert[0]
#                 data_to_create['sent_by']=alert[1]
#                 data_to_create['approved_status']='Approved'
#                 alert=AlertsDataBase.objects.filter(id=id).update(**data_to_create)
#                 AlertsDataBase.objects.filter(id=dummy_alert_id).delete()
#             elif alert_type=='VideoAlert':
#                 alert=AlertsDataBase.objects.filter(video_alert=alert_id,approved_status='Unapproved').values_list('id','sent_by')
#                 if len(alert)==0:
#                     raise Exception
#                 alert=alert[0]
#                 id=alert[0]
#                 data_to_create['sent_by']=alert[1]
#                 data_to_create['approved_status']='Approved'
#                 alert=AlertsDataBase.objects.filter(id=id).update(**data_to_create)
#                 AlertsDataBase.objects.filter(id=dummy_alert_id).delete()
#         except:
#             alert=AlertsDataBase.objects.get(id=dummy_alert_id)
#             serializer=AlertsDataBaseSerializer(alert,data=data_to_create)
        
        

#         serializer.is_valid(raise_exception=True)
#         serializer.save()
#         if update_alerts_for_users_boolean_list:
#             # add_alertid_to_alerts_for_users_boolean_list(serializer.data['id'],eligible_users_list,data_to_create.get('broadcast',False))
#             send_notifications(local_users,serializer.data['id'],data_to_create['name'])


        
#     except Exception as e:
#         data={
#             'status':'Failed',
#             'message':str(e),
#             'line':str(sys.exc_info()[-1].tb_lineno)
#         }
#         # print(data)
#         alert=AlertsDataBase.objects.filter(id=dummy_alert_id).update(status=data)


                
# @background(schedule=0)
# def make_user_online(id):
#     try:
#         user=AD_Users.objects.get(id=int(id))
#         user.last_online_time=timezone.localtime(timezone.now())
#         user.save()
#     except:
#         pass
        

# # offline_users(repeat=300, repeat_until=None) 

# @background(schedule=0)
# def reset_license_count():

#     # LicenseCount.objects.all().delete()
#     #delete all with last_online_time more than 24 hours
#     LicenseCount.objects.filter(last_online_time__lt=timezone.now()-timedelta(hours=24)).delete()




# @background(schedule=0)
# def expire_alerts():
#     # print('Expire Alerts Started'+str(timezone.localtime(timezone.now())))
#     alerts=AlertsDataBase.objects.filter(Q(status__icontains='Distributing')|Q(status='Scheduled,Recurring')|Q(status='Stopped'))
#     for alert in alerts:
#         if alert.alert_type == 'PopupAlert':
#             popup_alert=alert.popup_alert
#             scheduled_data=popup_alert.scheduled_data
#             scheduled_data={
#                 'enabled':scheduled_data.enabled,
#                 'schedule_choice':scheduled_data.schedule_choice,
#                 'once_end_date':scheduled_data.once_end_date
#             }
#             if scheduled_data:
#                 if scheduled_data['enabled']:
#                     if scheduled_data['schedule_choice']=='once':
#                         if timezone.localtime(timezone.now()) > scheduled_data['once_end_date']:
#                             alert.status='Expired'
#                             alert.save()
                            
#                             alerts_for_user=AlertsForUser.objects.all()
#                             for user in alerts_for_user:
#                                 alert_id_list=json.loads(user.alert_id_list)
#                                 if alert.id in alert_id_list:
#                                     alert_id_list.remove(alert.id)
#                                     user.alert_id_list=json.dumps(alert_id_list)
#                                     user.save()
#                                     continue
#                         else:
#                             continue
#             if popup_alert.lifetime_given:
#                 if popup_alert.lifetime_option =='seconds' or popup_alert.lifetime_option =='second':
#                     lifetime=popup_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(seconds=lifetime):
#                         alert.status='Expired'
#                         alert.save()
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()
                        
                    
#                 elif popup_alert.lifetime_option =='minutes' or popup_alert.lifetime_option =='minute':
#                     lifetime=popup_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(minutes=lifetime):
#                         alert.status='Expired'
#                         alert.save()
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()

                    
#                 elif popup_alert.lifetime_option =='hours' or popup_alert.lifetime_option =='hour':
#                     lifetime=popup_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(hours=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()

#                 elif popup_alert.lifetime_option =='days' or popup_alert.lifetime_option =='day':
#                     lifetime=popup_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(days=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()
                    
#         elif alert.alert_type == 'TickerAlert':
#             ticker_alert=alert.ticker_alert
#             scheduled_data=ticker_alert.scheduled_data
#             scheduled_data={
#                 'enabled':scheduled_data.enabled,
#                 'schedule_choice':scheduled_data.schedule_choice,
#                 'once_end_date':scheduled_data.once_end_date
#             }
#             if scheduled_data:
#                 if scheduled_data['enabled']:
#                     if scheduled_data['schedule_choice']=='once':
#                         if timezone.localtime(timezone.now()) > scheduled_data['once_end_date']:
#                             alert.status='Expired'
#                             alert.save()
                            
#                             alerts_for_user=AlertsForUser.objects.all()
#                             for user in alerts_for_user:
#                                 alert_id_list=json.loads(user.alert_id_list)
#                                 if alert.id in alert_id_list:
#                                     alert_id_list.remove(alert.id)
#                                     user.alert_id_list=json.dumps(alert_id_list)
#                                     user.save()
#                                     continue
#                         else:
#                             continue
#             if ticker_alert.lifetime_given:
#                 if ticker_alert.lifetime_option =='seconds' or ticker_alert.lifetime_option =='second':
#                     lifetime=ticker_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(seconds=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()
                    
#                 elif ticker_alert.lifetime_option =='minutes' or ticker_alert.lifetime_option =='minute':
#                     lifetime=ticker_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(minutes=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()
                    
#                 elif ticker_alert.lifetime_option =='hours' or ticker_alert.lifetime_option =='hour':
#                     lifetime=ticker_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(hours=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()
                
#                 elif ticker_alert.lifetime_option =='days' or ticker_alert.lifetime_option =='day':
#                     lifetime=ticker_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(days=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()
            
#         elif alert.alert_type == 'RsvpAlert':
#             rsvp_alert=alert.rsvp_alert
#             scheduled_data=rsvp_alert.scheduled_data
#             scheduled_data={
#                 'enabled':scheduled_data.enabled,
#                 'schedule_choice':scheduled_data.schedule_choice,
#                 'once_end_date':scheduled_data.once_end_date
#             }
#             if scheduled_data:
#                 if scheduled_data['enabled']:
#                     if scheduled_data['schedule_choice']=='once':
#                         if timezone.localtime(timezone.now()) > scheduled_data['once_end_date']:
#                             alert.status='Expired'
#                             alert.save()
                            
#                             alerts_for_user=AlertsForUser.objects.all()
#                             for user in alerts_for_user:
#                                 alert_id_list=json.loads(user.alert_id_list)
#                                 if alert.id in alert_id_list:
#                                     alert_id_list.remove(alert.id)
#                                     user.alert_id_list=json.dumps(alert_id_list)
#                                     user.save()
#                                     continue
#                         else:
#                             continue
#             if rsvp_alert.lifetime_given:
#                 if rsvp_alert.lifetime_option =='seconds' or rsvp_alert.lifetime_option =='second':
#                     lifetime=rsvp_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(seconds=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()
                    
#                 elif rsvp_alert.lifetime_option =='minutes' or rsvp_alert.lifetime_option =='minute':
#                     lifetime=rsvp_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(minutes=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()
                    
#                 elif rsvp_alert.lifetime_option =='hours' or rsvp_alert.lifetime_option =='hour':
#                     lifetime=rsvp_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(hours=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()

#                 elif rsvp_alert.lifetime_option =='days' or rsvp_alert.lifetime_option =='day':
#                     lifetime=rsvp_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(days=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()
            
#         elif alert.alert_type == 'SurveyAlert':
#             survey_alert=alert.survey_alert
#             schedule_start_date=survey_alert.schedule_start_date
#             schedule_end_date=survey_alert.schedule_end_date
#             scheduled=survey_alert.scheduled
#             if scheduled:
#                 if timezone.localtime(timezone.now()) > schedule_end_date:
#                     alert.status='Expired'
#                     alert.save()
                    
#                     alerts_for_user=AlertsForUser.objects.all()
#                     for user in alerts_for_user:
#                         alert_id_list=json.loads(user.alert_id_list)
#                         if alert.id in alert_id_list:
#                             alert_id_list.remove(alert.id)
#                             user.alert_id_list=json.dumps(alert_id_list)
#                             user.save()
#                             continue
#                 else:
#                     continue

#             if survey_alert.lifetime_boolean:
#                 if survey_alert.lifetime_choice =='seconds' or survey_alert.lifetime_choice =='second':
#                     lifetime=survey_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(seconds=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()
                    
#                 elif survey_alert.lifetime_choice =='minutes' or survey_alert.lifetime_choice =='minute':
#                     lifetime=survey_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(minutes=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()
                    
#                 elif survey_alert.lifetime_choice =='hours' or survey_alert.lifetime_choice =='hour':
#                     lifetime=survey_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(hours=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()

#                 elif survey_alert.lifetime_choice =='days' or survey_alert.lifetime_choice =='day':
#                     lifetime=survey_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(days=lifetime):
#                         alert.status='Expired'
#                         alert.save()
                        
#                         alerts_for_user=AlertsForUser.objects.all()
#                         for user in alerts_for_user:
#                             alert_id_list=json.loads(user.alert_id_list)
#                             if alert.id in alert_id_list:
#                                 alert_id_list.remove(alert.id)
#                                 user.alert_id_list=json.dumps(alert_id_list)
#                                 user.save()
            
#         elif alert.alert_type == 'VideoAlert':
#             video_alert=alert.video_alert
#             scheduled_data=video_alert.scheduled_data
#             scheduled_data={
#                 'enabled':scheduled_data.enabled,
#                 'schedule_choice':scheduled_data.schedule_choice,
#                 'once_end_date':scheduled_data.once_end_date
#             }
#             if scheduled_data:
#                 if scheduled_data['enabled']:
#                     if scheduled_data['schedule_choice']=='once':
#                         if timezone.localtime(timezone.now()) > scheduled_data['once_end_date']:
#                             alert.status='Expired'
#                             alert.save()
#                             alerts_for_user=AlertsForUser.objects.all()
#                             for user in alerts_for_user:
#                                 alert_id_list=json.loads(user.alert_id_list)
#                                 if alert.id in alert_id_list:
#                                     alert_id_list.remove(alert.id)
#                                     user.alert_id_list=json.dumps(alert_id_list)
#                                     user.save()
#                                     continue
#                         else:
#                             continue



#             if video_alert.lifetime_given:
#                 if video_alert.lifetime_option =='seconds' or video_alert.lifetime_option =='second':
#                     lifetime=video_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(seconds=lifetime):
#                         alert.status='Expired'
#                         alert.save()
#                         # print('Expired Video Alert with id: ', alert.id)
                    
#                 elif video_alert.lifetime_option =='minutes' or video_alert.lifetime_option =='minute':
#                     lifetime=video_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(minutes=lifetime):
#                         alert.status='Expired'
#                         alert.save()
#                         # print('Expired Video Alert with id: ', alert.id)
                    
#                 elif video_alert.lifetime_option =='hours' or video_alert.lifetime_option =='hour':
#                     lifetime=video_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(hours=lifetime):
#                         alert.status='Expired'
#                         alert.save()
#                         # print('Expired Video Alert with id: ', alert.id)

#                 elif video_alert.lifetime_option =='days' or video_alert.lifetime_option =='day':
#                     lifetime=video_alert.lifetime
#                     if (timezone.now() - alert.created_date) > timedelta(days=lifetime):
#                         alert.status='Expired'
#                         alert.save()
#                         # print('Expired Video Alert with id: ', alert.id)
        

#         # alerts=AlertsDataBase.objects.filter(status='Expired')
#         # for alert in alerts.values():
#         #     ExpiredAlertsDataBase.objects.create(**alert)

#         # alerts=AlertsDataBase.objects.filter(status='Expired').delete()

# def get_day_of_week(date_to_check):
#     schedule_date_start_day=date_to_check.weekday()
#     if schedule_date_start_day==0:
#         schedule_date_start_day='Monday'
#     elif schedule_date_start_day==1:
#         schedule_date_start_day='Tuesday'
#     elif schedule_date_start_day==2:
#         schedule_date_start_day='Wednesday'
#     elif schedule_date_start_day==3:
#         schedule_date_start_day='Thursday'
#     elif schedule_date_start_day==4:
#         schedule_date_start_day='Friday'
#     elif schedule_date_start_day==5:
#         schedule_date_start_day='Saturday'
#     elif schedule_date_start_day==6:
#         schedule_date_start_day='Sunday'
    
#     return schedule_date_start_day

# @background(schedule=0)
# def schedule_alert_initiater():
#     try:
#         # print('Running Schedule Alert Initiater'+str(timezone.localtime(timezone.now())))

#         alerts=AlertsDataBase.objects.filter(status='Scheduled,Recurring')

#         for alert in alerts:
#             if alert.alert_type =='PopupAlert':
#                 scheduled_data=alert.popup_alert.scheduled_data
            
#             elif alert.alert_type =='TickerAlert':
#                 scheduled_data=alert.ticker_alert.scheduled_data

#             elif alert.alert_type =='RsvpAlert':
#                 scheduled_data=alert.rsvp_alert.scheduled_data
            
#             elif alert.alert_type =='VideoAlert':
#                 scheduled_data=alert.video_alert.scheduled_data


#             if scheduled_data.schedule_choice=='daily':
#                 parent_alert=alert
#                 scheduled_alerts=AlertsDataBase.objects.filter(parent_alert_id=parent_alert.id)
#                 if len(scheduled_alerts)>0:
                    
#                     latest_alert=scheduled_alerts.latest('created_date')
#                     if latest_alert.alert_type =='PopupAlert':
#                         latest_alert_scheduled_data=latest_alert.popup_alert.scheduled_data
#                     elif latest_alert.alert_type =='TickerAlert':
#                         latest_alert_scheduled_data=latest_alert.ticker_alert.scheduled_data
#                     elif latest_alert.alert_type =='RsvpAlert':
#                         latest_alert_scheduled_data=latest_alert.rsvp_alert.scheduled_data
#                     elif latest_alert.alert_type =='VideoAlert':
#                         latest_alert_scheduled_data=latest_alert.video_alert.scheduled_data
                    
#                     if timezone.localtime(timezone.now()).date() < latest_alert_scheduled_data.once_start_date.date():
#                        continue
                    
#                     if scheduled_data.schedule_end_choice=='endbydate':
#                         if timezone.localtime(timezone.now()).date() > scheduled_data.end_after_date:
#                             continue
#                     if scheduled_data.schedule_end_choice=='endafterOccurrences':
#                         if int(len(scheduled_alerts))>=int(int(scheduled_data.end_after_occurrence)):
#                             continue
                    
#                     daily_day_choice=scheduled_data.daily_day_choice
#                     days_to_increment=0
#                     if daily_day_choice=='every-1st-day':
#                         days_to_increment=1
#                     elif daily_day_choice=='every-2nd-day':
#                         days_to_increment=2
#                     elif daily_day_choice=='every-3rd-day':
#                         days_to_increment=3
#                     elif daily_day_choice=='every-4th-day':
#                         days_to_increment=4
#                     elif daily_day_choice=='every-5th-day':
#                         days_to_increment=5
#                     elif daily_day_choice=='every-6th-day':
#                         days_to_increment=6
#                     elif daily_day_choice=='every-7th-day':
#                         days_to_increment=7
#                     elif daily_day_choice=='every-8th-day':
#                         days_to_increment=8
#                     elif daily_day_choice=='every-9th-day':
#                         days_to_increment=9
#                     elif daily_day_choice=='every-10th-day':
#                         days_to_increment=10

                    
#                     once_start_date=latest_alert_scheduled_data.once_start_date+timedelta(days=days_to_increment)
#                     once_end_date=latest_alert_scheduled_data.once_end_date+timedelta(days=days_to_increment)


#                     if scheduled_data.schedule_end_choice=='endbydate':
#                         if once_start_date.date() > scheduled_data.end_after_date:
#                             continue

#                     data={
#                         'enabled' : True,
#                         'schedule_choice' : 'once',
#                         'once_start_date' : once_start_date,
#                         'once_end_date' : once_end_date,
#                         'daily_day_choice' : None,
#                         'weekly_choice' : None,
#                         'weekly_day' : None,
#                         'monthly_choice' : None,
#                         'monthly_date' : None,
#                         'monthly_day_count' : None,
#                         'monthly_day_choice' : None,
#                         'month_count_by_day' : None,
#                         'month_count_by_date' : None,
#                         'yearly_choice' : None,
#                         'yearly_date' : None,
#                         'yearly_month_by_day' : None,
#                         'yearly_month_by_date' : None,
#                         'yearly_day_count' : None,
#                         'yearly_day' : None,
#                         'schedule_date_start' : None,
#                         'schedule_end_choice' : None,
#                         'end_after_occurrence' : None,
#                         'end_after_date' : None,
#                         'alert_start_time' : None,
#                         'alert_end_time' : None
#                     }

#                     scheduled_data=Schedule.objects.create(**data)
#                     scheduled_data.save()
                    

#                     popup_alert=None
#                     ticker_alert=None
#                     rsvp_alert=None
#                     video_alert=None
#                     if alert.alert_type=='PopupAlert':
#                         popup_alert=alert.popup_alert
#                         popup_alert.id=None
#                         popup_alert.lifetime_given=True
#                         popup_alert.lifetime=24
#                         popup_alert.lifetime_option='hours'
#                         popup_alert.scheduled_data=scheduled_data
#                         popup_alert.save()
                        
                    
#                     elif alert.alert_type=='TickerAlert':
#                         ticker_alert=alert.ticker_alert
#                         ticker_alert.id=None
#                         ticker_alert.lifetime_given=True
#                         ticker_alert.lifetime=24
#                         ticker_alert.lifetime_option='hours'
#                         ticker_alert.scheduled_data=scheduled_data
#                         ticker_alert.save()
                        
                    
#                     elif alert.alert_type=='RsvpAlert':
#                         rsvp_alert=alert.rsvp_alert
#                         rsvp_alert.id=None
#                         rsvp_alert.lifetime_given=True
#                         rsvp_alert.lifetime=24
#                         rsvp_alert.lifetime_option='hours'
#                         rsvp_alert.scheduled_data=scheduled_data
#                         rsvp_alert.save()
                        
                    
#                     elif alert.alert_type=='VideoAlert':
#                         video_alert=alert.video_alert
#                         video_alert.id=None
#                         video_alert.lifetime_given=True
#                         video_alert.lifetime=24
#                         video_alert.lifetime_option='hours'
#                         video_alert.scheduled_data=scheduled_data
#                         video_alert.save()
                    
#                     data={
#                         'name' : alert.name,
#                         'parent_alert_id' : alert.id,
#                         'alert_type' : alert.alert_type,
#                         'popup_alert' : popup_alert,
#                         'ticker_alert' : ticker_alert,
#                         'rsvp_alert' : rsvp_alert,
#                         'survey_alert' : None,
#                         'video_alert' : video_alert,
#                         'broadcast' : alert.broadcast,
#                         'eligible_users_list' : alert.eligible_users_list,
#                         'once_start_date' : once_start_date,
#                         'once_end_date' : once_end_date,
#                         'sent_users_list' : '',
#                         'recieved_users_list' : '',
#                         'displayed_users_list' : '',
#                         'acknowledged_users_list' : '',
#                         'liked_users_list' : '',
#                         'like_count' : 0,
#                         'rsvp_answers' : '',
#                         'survey_answers' : '',
#                         'archieve' : False,
#                         'status' : 'Distributing, Scheduled',
#                         'sent_by' : alert.sent_by,
#                         'approved_status' : alert.approved_status,
#                         'approved_message': alert.approved_message,
#                         'created_date' : timezone.localtime(timezone.now()),
#                         'updated_date' : timezone.localtime(timezone.now()),
#                     }
#                     scheduled_alert=AlertsDataBase.objects.create(**data)
#                     scheduled_alert.save()

#                     # print('Scheduled Alert with id: ', scheduled_alert.id)

#                 else:

#                     current_datetime=timezone.localtime(timezone.now())
#                     once_start_date=datetime.combine(scheduled_data.schedule_date_start, scheduled_data.alert_start_time).astimezone(timezone.get_current_timezone())
#                     once_end_date=datetime.combine(scheduled_data.schedule_date_start, scheduled_data.alert_end_time).astimezone(timezone.get_current_timezone())
#                     data={
#                         'enabled' : True,
#                         'schedule_choice' : 'once',
#                         'once_start_date' : once_start_date,
#                         'once_end_date' : once_end_date,
#                         'daily_day_choice' : None,
#                         'weekly_choice' : None,
#                         'weekly_day' : None,
#                         'monthly_choice' : None,
#                         'monthly_date' : None,
#                         'monthly_day_count' : None,
#                         'monthly_day_choice' : None,
#                         'month_count_by_day' : None,
#                         'month_count_by_date' : None,
#                         'yearly_choice' : None,
#                         'yearly_date' : None,
#                         'yearly_month_by_day' : None,
#                         'yearly_month_by_date' : None,
#                         'yearly_day_count' : None,
#                         'yearly_day' : None,
#                         'schedule_date_start' : None,
#                         'schedule_end_choice' : None,
#                         'end_after_occurrence' : None,
#                         'end_after_date' : None,
#                         'alert_start_time' : None,
#                         'alert_end_time' : None
#                     }
#                     scheduled_data=Schedule.objects.create(**data)
#                     scheduled_data.save()
                    

#                     popup_alert=None
#                     ticker_alert=None
#                     rsvp_alert=None
#                     video_alert=None
#                     if alert.alert_type=='PopupAlert':
#                         popup_alert=alert.popup_alert
#                         popup_alert.id=None
#                         popup_alert.lifetime_given=True
#                         popup_alert.lifetime=24
#                         popup_alert.lifetime_option='hours'
#                         popup_alert.scheduled_data=scheduled_data
#                         popup_alert.save()
                        
                    
#                     elif alert.alert_type=='TickerAlert':
#                         ticker_alert=alert.ticker_alert
#                         ticker_alert.id=None
#                         ticker_alert.lifetime_given=True
#                         ticker_alert.lifetime=24
#                         ticker_alert.lifetime_option='hours'
#                         ticker_alert.scheduled_data=scheduled_data
#                         ticker_alert.save()
                        
                    
#                     elif alert.alert_type=='RsvpAlert':
#                         rsvp_alert=alert.rsvp_alert
#                         rsvp_alert.id=None
#                         rsvp_alert.lifetime_given=True
#                         rsvp_alert.lifetime=24
#                         rsvp_alert.lifetime_option='hours'
#                         rsvp_alert.scheduled_data=scheduled_data
#                         rsvp_alert.save()
                        
                    
#                     elif alert.alert_type=='VideoAlert':
#                         video_alert=alert.video_alert
#                         video_alert.id=None
#                         video_alert.lifetime_given=True
#                         video_alert.lifetime=24
#                         video_alert.lifetime_option='hours'
#                         video_alert.scheduled_data=scheduled_data
#                         video_alert.save()
                        

#                     data={
#                         'name' : alert.name,
#                         'parent_alert_id' : alert.id,
#                         'alert_type' : alert.alert_type,
#                         'popup_alert' : popup_alert,
#                         'ticker_alert' : ticker_alert,
#                         'rsvp_alert' : rsvp_alert,
#                         'survey_alert' : None,
#                         'video_alert' : video_alert,
#                         'broadcast' : alert.broadcast,
#                         'eligible_users_list' : alert.eligible_users_list,
#                         'sent_users_list' : '',
#                         'recieved_users_list' : '',
#                         'once_start_date' : once_start_date,
#                         'once_end_date' : once_end_date,
#                         'displayed_users_list' : '',
#                         'acknowledged_users_list' : '',
#                         'liked_users_list' : '',
#                         'like_count' : 0,
#                         'rsvp_answers' : '',
#                         'survey_answers' : '',
#                         'archieve' : False,
#                         'status' : 'Distributing, Scheduled',
#                         'sent_by' : alert.sent_by,
#                         'approved_status' : alert.approved_status,
#                         'approved_message': alert.approved_message,
#                         'created_date' : timezone.localtime(timezone.now()),
#                         'updated_date' : timezone.localtime(timezone.now()),
#                     }
#                     scheduled_alert=AlertsDataBase.objects.create(**data)
#                     scheduled_alert.save()

#                     # print('Scheduled Alert with id: ', scheduled_alert.id)

#             elif scheduled_data.schedule_choice=='weekly':
#                 parent_alert=alert
#                 scheduled_alerts=AlertsDataBase.objects.filter(parent_alert_id=parent_alert.id).order_by('-created_date')
#                 if len(scheduled_alerts)>0:
#                     latest_alert_scheduled_data=scheduled_alerts[0]
#                     scheduled_alert=latest_alert_scheduled_data
#                     id=latest_alert_scheduled_data.id
#                     if latest_alert_scheduled_data.alert_type =='PopupAlert':
#                         latest_alert_scheduled_data=latest_alert_scheduled_data.popup_alert.scheduled_data
#                     elif latest_alert_scheduled_data.alert_type =='TickerAlert':
#                         latest_alert_scheduled_data=latest_alert_scheduled_data.ticker_alert.scheduled_data
#                     elif latest_alert_scheduled_data.alert_type =='RsvpAlert':
#                         latest_alert_scheduled_data=latest_alert_scheduled_data.rsvp_alert.scheduled_data
#                     elif latest_alert_scheduled_data.alert_type =='VideoAlert':
#                         latest_alert_scheduled_data=latest_alert_scheduled_data.video_alert.scheduled_data
                    
#                     latest_alert_once_start_date=latest_alert_scheduled_data.once_start_date
#                     latest_alert_day=get_day_of_week(latest_alert_once_start_date)
#                     previous_alerts_count=len(scheduled_alerts)
#                     weekly_day=json.loads(scheduled_data.weekly_day)


#                     if timezone.localtime(timezone.now()).date() < latest_alert_scheduled_data.once_start_date.date():
#                        continue
                    
#                     if scheduled_data.schedule_end_choice=='endbydate':
#                         if timezone.localtime(timezone.now()).date() > scheduled_data.end_after_date:
#                             continue
#                     if scheduled_data.schedule_end_choice=='endafterOccurrences':
#                         if previous_alerts_count>=int(int(scheduled_data.end_after_occurrence)):
#                             continue

#                     if latest_alert_day=='Sunday':
#                         latest_alert_day=7
#                     elif latest_alert_day=='Monday':
#                         latest_alert_day=6
#                     elif latest_alert_day=='Tuesday':
#                         latest_alert_day=5
#                     elif latest_alert_day=='Wednesday':
#                         latest_alert_day=4
#                     elif latest_alert_day=='Thursday':
#                         latest_alert_day=3
#                     elif latest_alert_day=='Friday':
#                         latest_alert_day=2
#                     elif latest_alert_day=='Saturday':
#                         latest_alert_day=1


#                     schedule_date_start=latest_alert_once_start_date+timedelta(days=latest_alert_day)
#                     weekly_choice=scheduled_data.weekly_choice
#                     days_to_increment=0
#                     if weekly_choice=='every-1st-weekly':
#                         pass
#                     elif weekly_choice=='every-2nd-weekly':
#                         days_to_increment=7
#                     elif weekly_choice=='every-3rd-weekly':
#                         days_to_increment=14
#                     elif weekly_choice=='every-4th-weekly':
#                         days_to_increment=21
#                     elif weekly_choice=='every-5th-weekly':
#                         days_to_increment=28
#                     elif weekly_choice=='every-6th-weekly':
#                         days_to_increment=35
#                     elif weekly_choice=='every-7th-weekly':
#                         days_to_increment=42
#                     elif weekly_choice=='every-8th-weekly':
#                         days_to_increment=49
#                     elif weekly_choice=='every-9th-weekly':
#                         days_to_increment=56
#                     elif weekly_choice=='every-10th-weekly':
#                         days_to_increment=63
                    
#                     schedule_date_start=schedule_date_start+timedelta(days=days_to_increment)

#                     weekly_alerts_start_date_l=[]

#                     for day,selected in weekly_day.items():
#                         if selected:
#                             if scheduled_data.schedule_end_choice=='endbydate':
#                                 if schedule_date_start.date()<=scheduled_data.end_after_date:
#                                     weekly_alerts_start_date_l.append(schedule_date_start)
#                             elif scheduled_data.schedule_end_choice=='endafterOccurrences':
#                                 previous_alerts_count=len(scheduled_alerts)+len(weekly_alerts_start_date_l)
#                                 if previous_alerts_count<int(scheduled_data.end_after_occurrence):
#                                     weekly_alerts_start_date_l.append(schedule_date_start)
#                             else:
#                                 weekly_alerts_start_date_l.append(schedule_date_start)

#                         schedule_date_start=schedule_date_start+timedelta(days=1)
                    

                    
    

                    
#                     alert_start_time=scheduled_data.alert_start_time
#                     alert_end_time=scheduled_data.alert_end_time
#                     for date in weekly_alerts_start_date_l:
#                         once_start_date=datetime.combine(date, alert_start_time).astimezone(timezone.get_current_timezone())
#                         once_end_date=datetime.combine(date, alert_end_time).astimezone(timezone.get_current_timezone())


#                         data={
#                             'enabled' : True,
#                             'schedule_choice' : 'once',
#                             'once_start_date' : once_start_date,
#                             'once_end_date' : once_end_date,
#                             'daily_day_choice' : None,
#                             'weekly_choice' : None,
#                             'weekly_day' : None,
#                             'monthly_choice' : None,
#                             'monthly_date' : None,
#                             'monthly_day_count' : None,
#                             'monthly_day_choice' : None,
#                             'month_count_by_day' : None,
#                             'month_count_by_date' : None,
#                             'yearly_choice' : None,
#                             'yearly_date' : None,
#                             'yearly_month_by_day' : None,
#                             'yearly_month_by_date' : None,
#                             'yearly_day_count' : None,
#                             'yearly_day' : None,
#                             'schedule_date_start' : None,
#                             'schedule_end_choice' : None,
#                             'end_after_occurrence' : None,
#                             'end_after_date' : None,
#                             'alert_start_time' : None,
#                             'alert_end_time' : None
#                         }

#                         scheduled_data=Schedule.objects.create(**data)
#                         scheduled_data.save()
                        

#                         popup_alert=None
#                         ticker_alert=None
#                         rsvp_alert=None
#                         video_alert=None
#                         if scheduled_alert.alert_type=='PopupAlert':
#                             popup_alert=scheduled_alert.popup_alert
#                             popup_alert.id=None
#                             popup_alert.lifetime_given=True
#                             popup_alert.lifetime=24
#                             popup_alert.lifetime_option='hours'
#                             popup_alert.scheduled_data=scheduled_data
#                             popup_alert.save()
                            
                        
#                         elif scheduled_alert.alert_type=='TickerAlert':
#                             ticker_alert=scheduled_alert.ticker_alert
#                             ticker_alert.id=None
#                             ticker_alert.lifetime_given=True
#                             ticker_alert.lifetime=24
#                             ticker_alert.lifetime_option='hours'
#                             ticker_alert.scheduled_data=scheduled_data
#                             ticker_alert.save()
                            
                        
#                         elif scheduled_alert.alert_type=='RsvpAlert':
#                             rsvp_alert=scheduled_alert.rsvp_alert
#                             rsvp_alert.id=None
#                             rsvp_alert.lifetime_given=True
#                             rsvp_alert.lifetime=24
#                             rsvp_alert.lifetime_option='hours'
#                             rsvp_alert.scheduled_data=scheduled_data
#                             rsvp_alert.save()
                            
                        
#                         elif scheduled_alert.alert_type=='VideoAlert':
#                             video_alert=scheduled_alert.video_alert
#                             video_alert.id=None
#                             video_alert.lifetime_given=True
#                             video_alert.lifetime=24
#                             video_alert.lifetime_option='hours'
#                             video_alert.scheduled_data=scheduled_data
#                             video_alert.save()
                        
#                         data={
#                             'name' : scheduled_alert.name,
#                             'parent_alert_id' : alert.id,
#                             'alert_type' : alert.alert_type,
#                             'popup_alert' : popup_alert,
#                             'ticker_alert' : ticker_alert,
#                             'rsvp_alert' : rsvp_alert,
#                             'survey_alert' : None,
#                             'video_alert' : video_alert,
#                             'broadcast' : alert.broadcast,
#                             'eligible_users_list' : alert.eligible_users_list,
#                             'sent_users_list' : '',
#                             'recieved_users_list' : '',
#                             'once_start_date': once_start_date,
#                             'once_end_date': once_end_date,
#                             'displayed_users_list' : '',
#                             'acknowledged_users_list' : '',
#                             'liked_users_list' : '',
#                             'like_count' : 0,
#                             'rsvp_answers' : '',
#                             'survey_answers' : '',
#                             'archieve' : False,
#                             'status' : 'Distributing, Scheduled',
#                             'sent_by' : alert.sent_by,
#                             'approved_status' : alert.approved_status,
#                             'approved_message': alert.approved_message,
#                             'created_date' : timezone.localtime(timezone.now()),
#                             'updated_date' : timezone.localtime(timezone.now()),
#                         }
#                         scheduled_alert=AlertsDataBase.objects.create(**data)
#                         scheduled_alert.save()

#                         # print('Scheduled Alert with id: ', scheduled_alert.id)
                        
#                 else:
                    
#                     weekly_day=json.loads(scheduled_data.weekly_day)
#                     weekly_alerts_start_date_l=[]
#                     schedule_date_start=scheduled_data.schedule_date_start
#                     #check scheduled date day or increment it to next day
#                     # for day,selected in weekly_day.items():
#                     #     if selected:
#                     #         loop_controller=True
#                     #         while loop_controller:
#                     #             if get_day_of_week(schedule_date_start)==day:
#                     #                 weekly_alerts_start_date_l.append(schedule_date_start)
#                     #                 loop_controller=False
#                     #             else:
#                     #                 schedule_date_start=schedule_date_start+timedelta(days=1)


#                     days_list=[]
#                     for day,selected in weekly_day.items():
#                         data={
#                             'day' : day,
#                             'selected' : selected,
#                         }
#                         days_list.append(data)
                    
#                     index=0
#                     schedule_start_day = get_day_of_week(schedule_date_start)
#                     for item in days_list:
#                         if item['day']==schedule_start_day:
#                             index=days_list.index(item)
#                             break

#                     modified_days_list={}
#                     second_modified_days_list={}
#                     for i in days_list[index:]:
#                         modified_days_list[i['day']]=i['selected']

#                     for i in days_list[:index]:
#                         second_modified_days_list[i['day']]=i['selected']


#                     for day,selected in modified_days_list.items():
#                         if selected:
#                             if scheduled_data.schedule_end_choice=='endbydate':
#                                 if schedule_date_start<=scheduled_data.end_after_date:
#                                     weekly_alerts_start_date_l.append(schedule_date_start)
#                             elif scheduled_data.schedule_end_choice=='endafterOccurrences':
#                                 if len(weekly_alerts_start_date_l)<int(scheduled_data.end_after_occurrence):
#                                     weekly_alerts_start_date_l.append(schedule_date_start)
#                             else:
#                                 weekly_alerts_start_date_l.append(schedule_date_start)

#                         schedule_date_start=schedule_date_start+timedelta(days=1)
                    
#                     if len(weekly_alerts_start_date_l)<1:
#                         for day,selected in second_modified_days_list.items():
#                             if selected:
#                                 if scheduled_data.schedule_end_choice=='endbydate':
#                                     if schedule_date_start<=scheduled_data.end_after_date:
#                                         weekly_alerts_start_date_l.append(schedule_date_start)
#                                 elif scheduled_data.schedule_end_choice=='endafterOccurrences':
#                                     if len(weekly_alerts_start_date_l)<int(scheduled_data.end_after_occurrence):
#                                         weekly_alerts_start_date_l.append(schedule_date_start)
#                                 else:
#                                     weekly_alerts_start_date_l.append(schedule_date_start)
                                
                        
#                             schedule_date_start=schedule_date_start+timedelta(days=1)

                    
#                     #simran sir logic for weekly
#                     # for day,selected in weekly_day.items():
#                     #     if get_day_of_week(schedule_date_start)==day:
#                     #         if selected:
#                     #             if scheduled_data.schedule_end_choice=='endbydate':
#                     #                 if schedule_date_start<=scheduled_data.end_after_date:
#                     #                     weekly_alerts_start_date_l.append(schedule_date_start)
#                     #             elif scheduled_data.schedule_end_choice=='endafterOccurrences':
#                     #                 if len(weekly_alerts_start_date_l)<int(scheduled_data.end_after_occurrence):
#                     #                     weekly_alerts_start_date_l.append(schedule_date_start)
#                     #             else:
#                     #                 weekly_alerts_start_date_l.append(schedule_date_start)
                                
                        
#                     #         schedule_date_start=schedule_date_start+timedelta(days=1)


#                     #only one alert will be created in below logic
#                     # selected_days=[]
#                     # for day,selected in weekly_day.items():
#                     #     if selected:
#                     #         selected_days.append(day)
                    
#                     # start_date_day=get_day_of_week(schedule_date_start)
#                     # if start_date_day in selected_days:
#                     #     weekly_alerts_start_date_l.append(schedule_date_start)
#                     # else:
#                     #     while True:
#                     #         schedule_date_start=schedule_date_start+timedelta(days=1)
#                     #         if get_day_of_week(schedule_date_start) in selected_days:
#                     #             weekly_alerts_start_date_l.append(schedule_date_start)
#                     #             break

#                     alert_start_time=scheduled_data.alert_start_time
#                     alert_end_time=scheduled_data.alert_end_time
#                     for date in weekly_alerts_start_date_l:
#                         once_start_date=datetime.combine(date, alert_start_time).astimezone(timezone.get_current_timezone())
#                         once_end_date=datetime.combine(date, alert_end_time).astimezone(timezone.get_current_timezone())
#                         data={
#                             'enabled' : True,
#                             'schedule_choice' : 'once',
#                             'once_start_date' : once_start_date,
#                             'once_end_date' : once_end_date,
#                             'daily_day_choice' : None,
#                             'weekly_choice' : None,
#                             'weekly_day' : None,
#                             'monthly_choice' : None,
#                             'monthly_date' : None,
#                             'monthly_day_count' : None,
#                             'monthly_day_choice' : None,
#                             'month_count_by_day' : None,
#                             'month_count_by_date' : None,
#                             'yearly_choice' : None,
#                             'yearly_date' : None,
#                             'yearly_month_by_day' : None,
#                             'yearly_month_by_date' : None,
#                             'yearly_day_count' : None,
#                             'yearly_day' : None,
#                             'schedule_date_start' : None,
#                             'schedule_end_choice' : None,
#                             'end_after_occurrence' : None,
#                             'end_after_date' : None,
#                             'alert_start_time' : None,
#                             'alert_end_time' : None
#                         }
#                         scheduled_data=Schedule.objects.create(**data)
#                         scheduled_data.save()

#                         popup_alert=None
#                         ticker_alert=None
#                         rsvp_alert=None
#                         video_alert=None
#                         if alert.alert_type=='PopupAlert':
#                             popup_alert=alert.popup_alert
#                             popup_alert.id=None
#                             popup_alert.lifetime_given=True
#                             popup_alert.lifetime=24
#                             popup_alert.lifetime_option='hours'
#                             popup_alert.scheduled_data=scheduled_data
#                             popup_alert.save()
                            
                        
#                         elif alert.alert_type=='TickerAlert':
#                             ticker_alert=alert.ticker_alert
#                             ticker_alert.id=None
#                             ticker_alert.lifetime_given=True
#                             ticker_alert.lifetime=24
#                             ticker_alert.lifetime_option='hours'
#                             ticker_alert.scheduled_data=scheduled_data
#                             ticker_alert.save()
                            
                        
#                         elif alert.alert_type=='RsvpAlert':
#                             rsvp_alert=alert.rsvp_alert
#                             rsvp_alert.id=None
#                             rsvp_alert.lifetime_given=True
#                             rsvp_alert.lifetime=24
#                             rsvp_alert.lifetime_option='hours'
#                             rsvp_alert.scheduled_data=scheduled_data
#                             rsvp_alert.save()
                            
                        
#                         elif alert.alert_type=='VideoAlert':
#                             video_alert=alert.video_alert
#                             video_alert.id=None
#                             video_alert.lifetime_given=True
#                             video_alert.lifetime=24
#                             video_alert.lifetime_option='hours'
#                             video_alert.scheduled_data=scheduled_data
#                             video_alert.save()
                            

#                         data={
#                             'name' : alert.name,
#                             'parent_alert_id' : alert.id,
#                             'alert_type' : alert.alert_type,
#                             'popup_alert' : popup_alert,
#                             'ticker_alert' : ticker_alert,
#                             'rsvp_alert' : rsvp_alert,
#                             'survey_alert' : None,
#                             'video_alert' : video_alert,
#                             'broadcast' : alert.broadcast,
#                             'eligible_users_list' : alert.eligible_users_list,
#                             'sent_users_list' : '',
#                             'recieved_users_list' : '',
#                             'once_start_date' : once_start_date,
#                             'once_end_date' : once_end_date,
#                             'displayed_users_list' : '',
#                             'acknowledged_users_list' : '',
#                             'liked_users_list' : '',
#                             'like_count' : 0,
#                             'rsvp_answers' : '',
#                             'survey_answers' : '',
#                             'archieve' : False,
#                             'status' : 'Distributing, Scheduled',
#                             'sent_by' : alert.sent_by,
#                             'approved_status' : alert.approved_status,
#                             'approved_message': alert.approved_message,
#                             'created_date' : timezone.localtime(timezone.now()),
#                             'updated_date' : timezone.localtime(timezone.now()),
#                         }
#                         scheduled_alert=AlertsDataBase.objects.create(**data)
#                         scheduled_alert.save()

#                         # print('Scheduled Alert with id: ', scheduled_alert.id)
                        
#             elif scheduled_data.schedule_choice=='monthly':

#                 monthly_choice=scheduled_data.monthly_choice  #bydate  byday
                
#                 monthly_date=scheduled_data.monthly_date # 1to31  last
#                 month_count_by_date=scheduled_data.month_count_by_date # every-1st-month every-2nd-month  every-3rd-month  every-4th-month  every-5th-month  every-6th-month  every-7th-month  every-8th-month  every-9th-month  every-10th-month
                
#                 monthly_day_count=scheduled_data.monthly_day_count # 1st 2nd  3rd  4th  last
#                 monthly_day_choice=scheduled_data.monthly_day_choice  #Tuesday  Wednesday  Thursday  Friday  Saturday  Sunday  Monday
#                 month_count_by_day=scheduled_data.month_count_by_day # every-1st-month every-2nd-month  every-3rd-month  every-4th-month  every-5th-month  every-6th-month  every-7th-month  every-8th-month  every-9th-month  every-10th-month
                
#                 schedule_date_start=scheduled_data.schedule_date_start
#                 schedule_end_choice=scheduled_data.schedule_end_choice
#                 end_after_occurrence=scheduled_data.end_after_occurrence
#                 end_after_date=scheduled_data.end_after_date
                
#                 alert_start_time=scheduled_data.alert_start_time
#                 alert_end_time=scheduled_data.alert_end_time
                
                
#                 parent_alert=alert
#                 scheduled_alerts=AlertsDataBase.objects.filter(parent_alert_id=parent_alert.id)
                
#                 if len(scheduled_alerts)>0:
#                     latest_alert=scheduled_alerts.latest('created_date')
#                     if latest_alert.alert_type =='PopupAlert':
#                         latest_alert_scheduled_data=latest_alert.popup_alert.scheduled_data
#                     elif latest_alert.alert_type =='TickerAlert':
#                         latest_alert_scheduled_data=latest_alert.ticker_alert.scheduled_data
#                     elif latest_alert.alert_type =='RsvpAlert':
#                         latest_alert_scheduled_data=latest_alert.rsvp_alert.scheduled_data
#                     elif latest_alert.alert_type =='VideoAlert':
#                         latest_alert_scheduled_data=latest_alert.video_alert.scheduled_data
                    
#                     # if timezone.localtime(timezone.now()).date() < latest_alert_scheduled_data.once_start_date.date():
#                     #    continue
                    
#                     schedule_end_choice=scheduled_data.schedule_end_choice
#                     if schedule_end_choice=='endbydate':
#                         if timezone.localtime(timezone.now()).date() > scheduled_data.end_after_date:
#                             continue
#                     if schedule_end_choice=='endafterOccurrences':
#                         if int(len(scheduled_alerts))>=int(int(scheduled_data.end_after_occurrence)):
#                             continue
                        
                    
#                     schedule_date_start=latest_alert_scheduled_data.once_start_date
#                     schedule_end_date=scheduled_data.end_after_date
                    
                    
                        
#                     #check alert choice=bydate or byday
#                     if monthly_choice=='bydate':
#                         schedule_date_start=schedule_date_start+timedelta(days=1)
                        
#                         if month_count_by_date=='every-1st-month':
#                             pass
#                         elif month_count_by_date=='every-2nd-month':
#                             schedule_date_start=add_months(schedule_date_start, 1)
#                         elif month_count_by_date=='every-3rd-month':
#                             schedule_date_start=add_months(schedule_date_start, 2)
#                         elif month_count_by_date=='every-4th-month':
#                             schedule_date_start=add_months(schedule_date_start, 3)
#                         elif month_count_by_date=='every-5th-month':
#                             schedule_date_start=add_months(schedule_date_start, 4)
#                         elif month_count_by_date=='every-6th-month':
#                             schedule_date_start=add_months(schedule_date_start, 5)
#                         elif month_count_by_date=='every-7th-month':
#                             schedule_date_start=add_months(schedule_date_start, 6)
#                         elif month_count_by_date=='every-8th-month':
#                             schedule_date_start=add_months(schedule_date_start, 7)
#                         elif month_count_by_date=='every-9th-month':
#                             schedule_date_start=add_months(schedule_date_start, 8)
#                         elif month_count_by_date=='every-10th-month':
#                             schedule_date_start=add_months(schedule_date_start, 9)
                                        
#                         schedule_startdate=monthly_date
#                         start_month=schedule_date_start.month
#                         start_day=schedule_date_start.day
#                         last_date_of_month=calendar.monthrange(schedule_date_start.year,schedule_date_start.month)[1]
                        
                        
#                         if schedule_startdate=='last':
#                             schedule_startdate=last_date_of_month
#                         else:
#                             # changing schedule_startdate to int if it is not month
#                             schedule_startdate=int(schedule_startdate)
                        
#                         #check if schedule_startdate exists in this start_month
#                         if int(last_date_of_month)<schedule_startdate:
#                             start_month=start_month+1

                        
                        
#                         date_to_create_alert=''
                        
#                         if int(start_day)<=int(schedule_startdate) and int(schedule_startdate)<=int(last_date_of_month):
#                             date_to_create_alert=datetime(schedule_date_start.year,schedule_date_start.month,schedule_startdate)
#                         else:
#                             month=schedule_date_start.month+1
#                             if month>12:
#                                 month=1
#                                 schedule_date_start=schedule_date_start.replace(year=schedule_date_start.year+1)
#                             date_to_create_alert=datetime(schedule_date_start.year,month,schedule_startdate)
                            
#                         # print(date_to_create_alert)
                            
                        
#                     else: #byday
                        
#                         if month_count_by_day=='every-1st-month':
#                             schedule_date_start=add_months(schedule_date_start, 1)
#                         elif month_count_by_day=='every-2nd-month':
#                             schedule_date_start=add_months(schedule_date_start, 2)
#                         elif month_count_by_day=='every-3rd-month':
#                             schedule_date_start=add_months(schedule_date_start, 3)
#                         elif month_count_by_day=='every-4th-month':
#                             schedule_date_start=add_months(schedule_date_start, 4)
#                         elif month_count_by_day=='every-5th-month':
#                             schedule_date_start=add_months(schedule_date_start, 5)
#                         elif month_count_by_day=='every-6th-month':
#                             schedule_date_start=add_months(schedule_date_start, 6)
#                         elif month_count_by_day=='every-7th-month':
#                             schedule_date_start=add_months(schedule_date_start, 7)
#                         elif month_count_by_day=='every-8th-month':
#                             schedule_date_start=add_months(schedule_date_start, 8)
#                         elif month_count_by_day=='every-9th-month':
#                             schedule_date_start=add_months(schedule_date_start, 9)
#                         elif month_count_by_day=='every-10th-month':
#                             schedule_date_start=add_months(schedule_date_start, 10)
                        
                        
#                         monthly_day_count=monthly_day_count
#                         monthly_day_choice=monthly_day_choice
#                         start_month=schedule_date_start.month
#                         start_day=schedule_date_start.day
#                         last_date_of_month=calendar.monthrange(schedule_date_start.year,schedule_date_start.month)[1]
                        
#                         if monthly_day_choice=='Monday':
#                             weekday=0
#                         elif monthly_day_choice=='Tuesday':
#                             weekday=1
#                         elif monthly_day_choice=='Wednesday':
#                             weekday=2
#                         elif monthly_day_choice=='Thursday':
#                             weekday=3
#                         elif monthly_day_choice=='Friday':
#                             weekday=4
#                         elif monthly_day_choice=='Saturday':
#                             weekday=5
#                         elif monthly_day_choice=='Sunday':
#                             weekday=6
#                         dates=[]
                        
#                         for i in range(1,calendar.monthrange(schedule_date_start.year,schedule_date_start.month)[1]+1):
#                             if datetime(schedule_date_start.year,schedule_date_start.month,i).weekday()==weekday:
#                                 dates.append(i)
                                
                        
#                         if monthly_day_count=='1st':
#                             schedule_startdate=dates[0]
#                         elif monthly_day_count=='2nd':
#                             schedule_startdate=dates[1]
#                         elif monthly_day_count=='3rd':
#                             schedule_startdate=dates[2]
#                         elif monthly_day_count=='4th':
#                             schedule_startdate=dates[3]
#                         elif monthly_day_count=='last':
#                             schedule_startdate=dates[-1]
                            
                        
                            
#                         date_to_create_alert=''

#                         # if int(start_day)<=int(schedule_startdate) and int(schedule_startdate)<=int(last_date_of_month):
#                         #     date_to_create_alert=datetime(schedule_date_start.year,schedule_date_start.month,schedule_startdate)
#                         # else:
#                         #     dates=[]
#                         #     last_date_of_month=calendar.monthrange(schedule_date_start.year,schedule_date_start.month+1)[1]
#                         #     for i in range(1,last_date_of_month+1):
#                         #         if datetime(schedule_date_start.year,schedule_date_start.month+1,i).weekday()==weekday:
#                         #             dates.append(i)
#                         #     if monthly_day_count=='1st':
#                         #         schedule_startdate=dates[0]
#                         #     elif monthly_day_count=='2nd':
#                         #         schedule_startdate=dates[1]
#                         #     elif monthly_day_count=='3rd':
#                         #         schedule_startdate=dates[2]
#                         #     elif monthly_day_count=='4th':
#                         #         schedule_startdate=dates[3]
#                         #     elif monthly_day_count=='last':
#                         #         schedule_startdate=dates[-1]
                                
                            
#                         date_to_create_alert=datetime(schedule_date_start.year,schedule_date_start.month,schedule_startdate)
#                         # print(date_to_create_alert)
                        
                        
#                     date_to_start=date_to_create_alert.replace(hour=alert_start_time.hour,minute=alert_start_time.minute,second=alert_start_time.second)
#                     once_start_date=date_to_start.astimezone(timezone.get_current_timezone())
                    
#                     date_to_end=date_to_create_alert.replace(hour=alert_end_time.hour,minute=alert_end_time.minute,second=alert_end_time.second)
#                     once_end_date=date_to_end.astimezone(timezone.get_current_timezone())
                    
                    
#                     if once_start_date.date() > schedule_end_date and schedule_end_choice=='endbydate':
#                         continue
                    
                    
#                     data={
#                         'enabled' : True,
#                         'schedule_choice' : 'once',
#                         'once_start_date' : once_start_date,
#                         'once_end_date' : once_end_date,
#                         'daily_day_choice' : None,
#                         'weekly_choice' : None,
#                         'weekly_day' : None,
#                         'monthly_choice' : None,
#                         'monthly_date' : None,
#                         'monthly_day_count' : None,
#                         'monthly_day_choice' : None,
#                         'month_count_by_day' : None,
#                         'month_count_by_date' : None,
#                         'yearly_choice' : None,
#                         'yearly_date' : None,
#                         'yearly_month_by_day' : None,
#                         'yearly_month_by_date' : None,
#                         'yearly_day_count' : None,
#                         'yearly_day' : None,
#                         'schedule_date_start' : None,
#                         'schedule_end_choice' : None,
#                         'end_after_occurrence' : None,
#                         'end_after_date' : None,
#                         'alert_start_time' : None,
#                         'alert_end_time' : None
#                     }
#                     scheduled_data=Schedule.objects.create(**data)
#                     scheduled_data.save()
                    
                    
#                     popup_alert=None
#                     ticker_alert=None
#                     rsvp_alert=None
#                     video_alert=None
#                     if alert.alert_type=='PopupAlert':
#                         popup_alert=alert.popup_alert
#                         popup_alert.id=None
#                         popup_alert.lifetime_given=True
#                         popup_alert.lifetime=24
#                         popup_alert.lifetime_option='hours'
#                         popup_alert.scheduled_data=scheduled_data
#                         popup_alert.save()
                        
                    
#                     elif alert.alert_type=='TickerAlert':
#                         ticker_alert=alert.ticker_alert
#                         ticker_alert.id=None
#                         ticker_alert.lifetime_given=True
#                         ticker_alert.lifetime=24
#                         ticker_alert.lifetime_option='hours'
#                         ticker_alert.scheduled_data=scheduled_data
#                         ticker_alert.save()
                        
                    
#                     elif alert.alert_type=='RsvpAlert':
#                         rsvp_alert=alert.rsvp_alert
#                         rsvp_alert.id=None
#                         rsvp_alert.lifetime_given=True
#                         rsvp_alert.lifetime=24
#                         rsvp_alert.lifetime_option='hours'
#                         rsvp_alert.scheduled_data=scheduled_data
#                         rsvp_alert.save()
                        
                    
#                     elif alert.alert_type=='VideoAlert':
#                         video_alert=alert.video_alert
#                         video_alert.id=None
#                         video_alert.lifetime_given=True
#                         video_alert.lifetime=24
#                         video_alert.lifetime_option='hours'
#                         video_alert.scheduled_data=scheduled_data
#                         video_alert.save()
                        

#                     data={
#                         'name' : alert.name,
#                         'parent_alert_id' : alert.id,
#                         'alert_type' : alert.alert_type,
#                         'popup_alert' : popup_alert,
#                         'ticker_alert' : ticker_alert,
#                         'rsvp_alert' : rsvp_alert,
#                         'survey_alert' : None,
#                         'video_alert' : video_alert,
#                         'broadcast' : alert.broadcast,
#                         'eligible_users_list' : alert.eligible_users_list,
#                         'sent_users_list' : '',
#                         'recieved_users_list' : '',
#                         'once_start_date' : once_start_date,
#                         'once_end_date' : once_end_date,
#                         'displayed_users_list' : '',
#                         'acknowledged_users_list' : '',
#                         'liked_users_list' : '',
#                         'like_count' : 0,
#                         'rsvp_answers' : '',
#                         'survey_answers' : '',
#                         'archieve' : False,
#                         'status' : 'Distributing, Scheduled',
#                         'sent_by' : alert.sent_by,
#                         'approved_status' : alert.approved_status,
#                         'approved_message': alert.approved_message,
#                         'created_date' : timezone.localtime(timezone.now()),
#                         'updated_date' : timezone.localtime(timezone.now()),
#                     }
#                     scheduled_alert=AlertsDataBase.objects.create(**data)
#                     scheduled_alert.save()

#                     # print('Scheduled Alert with id: ', scheduled_alert.id)
                    
                    
                    
#                 else:
                    
#                     #check alert choice=bydate or byday
#                     if monthly_choice=='bydate':
#                         schedule_startdate=monthly_date
#                         start_month=schedule_date_start.month
#                         start_day=schedule_date_start.day
#                         last_date_of_month=calendar.monthrange(schedule_date_start.year,schedule_date_start.month)[1]
                        
                        
#                         if schedule_startdate=='last':
#                             schedule_startdate=last_date_of_month
#                         else:
#                             # changing schedule_startdate to int if it is not month
#                             schedule_startdate=int(schedule_startdate)
                        
#                         #check if schedule_startdate exists in this start_month
#                         if int(last_date_of_month)<schedule_startdate:
#                             start_month=start_month+1

                        
                        
#                         date_to_create_alert=''
                        
#                         if int(start_day)<=int(schedule_startdate) and int(schedule_startdate)<=int(last_date_of_month):
#                             date_to_create_alert=datetime(schedule_date_start.year,schedule_date_start.month,schedule_startdate)
#                         else:
#                             date_to_create_alert=datetime(schedule_date_start.year,schedule_date_start.month+1,schedule_startdate)
                            
#                         # print(date_to_create_alert)
                            
                        
#                     else: #byday
#                         monthly_day_count=monthly_day_count #2nd 
#                         monthly_day_choice=monthly_day_choice #tuesday
#                         start_month=schedule_date_start.month #6
#                         start_day=schedule_date_start.day #23
#                         last_date_of_month=calendar.monthrange(schedule_date_start.year,schedule_date_start.month)[1]  #30
                        
#                         # find date of monthly_day_choice in start_month
#                         if monthly_day_choice=='Monday':
#                             weekday=0
#                         elif monthly_day_choice=='Tuesday':
#                             weekday=1
#                         elif monthly_day_choice=='Wednesday':
#                             weekday=2
#                         elif monthly_day_choice=='Thursday':
#                             weekday=3
#                         elif monthly_day_choice=='Friday':
#                             weekday=4
#                         elif monthly_day_choice=='Saturday':
#                             weekday=5
#                         elif monthly_day_choice=='Sunday':
#                             weekday=6
#                         dates=[]
                        
                        
#                         for i in range(1,calendar.monthrange(schedule_date_start.year,schedule_date_start.month)[1]+1):
#                             if datetime(schedule_date_start.year,schedule_date_start.month,i).weekday()==weekday:
#                                 dates.append(i)
                                
                        
#                         if monthly_day_count=='1st':
#                             schedule_startdate=dates[0]
#                         elif monthly_day_count=='2nd':
#                             schedule_startdate=dates[1]
#                         elif monthly_day_count=='3rd':
#                             schedule_startdate=dates[2]
#                         elif monthly_day_count=='4th':
#                             schedule_startdate=dates[3]
#                         elif monthly_day_count=='last':
#                             schedule_startdate=dates[-1]
                            
                        
                            
#                         date_to_create_alert=''

#                         if int(start_day)<=int(schedule_startdate) and int(schedule_startdate)<=int(last_date_of_month):
#                             date_to_create_alert=datetime(schedule_date_start.year,schedule_date_start.month,schedule_startdate)
#                         else:
#                             dates=[]
#                             last_date_of_month=calendar.monthrange(schedule_date_start.year,schedule_date_start.month+1)[1]
#                             for i in range(1,last_date_of_month+1):
#                                 if datetime(schedule_date_start.year,schedule_date_start.month+1,i).weekday()==weekday:
#                                     dates.append(i)
#                             if monthly_day_count=='1st':
#                                 schedule_startdate=dates[0]
#                             elif monthly_day_count=='2nd':
#                                 schedule_startdate=dates[1]
#                             elif monthly_day_count=='3rd':
#                                 schedule_startdate=dates[2]
#                             elif monthly_day_count=='4th':
#                                 schedule_startdate=dates[3]
#                             elif monthly_day_count=='last':
#                                 schedule_startdate=dates[-1]
                                
#                             date_to_create_alert=datetime(schedule_date_start.year,schedule_date_start.month+1,schedule_startdate)
                            
#                         # print(date_to_create_alert)
                        
                        
#                     date_to_start=date_to_create_alert.replace(hour=alert_start_time.hour,minute=alert_start_time.minute,second=alert_start_time.second)
#                     once_start_date=date_to_start.astimezone(timezone.get_current_timezone())
                    
#                     date_to_end=date_to_create_alert.replace(hour=alert_end_time.hour,minute=alert_end_time.minute,second=alert_end_time.second)
#                     once_end_date=date_to_end.astimezone(timezone.get_current_timezone())
                    
                    
#                     data={
#                         'enabled' : True,
#                         'schedule_choice' : 'once',
#                         'once_start_date' : once_start_date,
#                         'once_end_date' : once_end_date,
#                         'daily_day_choice' : None,
#                         'weekly_choice' : None,
#                         'weekly_day' : None,
#                         'monthly_choice' : None,
#                         'monthly_date' : None,
#                         'monthly_day_count' : None,
#                         'monthly_day_choice' : None,
#                         'month_count_by_day' : None,
#                         'month_count_by_date' : None,
#                         'yearly_choice' : None,
#                         'yearly_date' : None,
#                         'yearly_month_by_day' : None,
#                         'yearly_month_by_date' : None,
#                         'yearly_day_count' : None,
#                         'yearly_day' : None,
#                         'schedule_date_start' : None,
#                         'schedule_end_choice' : None,
#                         'end_after_occurrence' : None,
#                         'end_after_date' : None,
#                         'alert_start_time' : None,
#                         'alert_end_time' : None
#                     }
#                     scheduled_data=Schedule.objects.create(**data)
#                     scheduled_data.save()
                    
                    
#                     popup_alert=None
#                     ticker_alert=None
#                     rsvp_alert=None
#                     video_alert=None
#                     if alert.alert_type=='PopupAlert':
#                         popup_alert=alert.popup_alert
#                         popup_alert.id=None
#                         popup_alert.lifetime_given=True
#                         popup_alert.lifetime=24
#                         popup_alert.lifetime_option='hours'
#                         popup_alert.scheduled_data=scheduled_data
#                         popup_alert.save()
                        
                    
#                     elif alert.alert_type=='TickerAlert':
#                         ticker_alert=alert.ticker_alert
#                         ticker_alert.id=None
#                         ticker_alert.lifetime_given=True
#                         ticker_alert.lifetime=24
#                         ticker_alert.lifetime_option='hours'
#                         ticker_alert.scheduled_data=scheduled_data
#                         ticker_alert.save()
                        
                    
#                     elif alert.alert_type=='RsvpAlert':
#                         rsvp_alert=alert.rsvp_alert
#                         rsvp_alert.id=None
#                         rsvp_alert.lifetime_given=True
#                         rsvp_alert.lifetime=24
#                         rsvp_alert.lifetime_option='hours'
#                         rsvp_alert.scheduled_data=scheduled_data
#                         rsvp_alert.save()
                        
                    
#                     elif alert.alert_type=='VideoAlert':
#                         video_alert=alert.video_alert
#                         video_alert.id=None
#                         video_alert.lifetime_given=True
#                         video_alert.lifetime=24
#                         video_alert.lifetime_option='hours'
#                         video_alert.scheduled_data=scheduled_data
#                         video_alert.save()
                        

#                     data={
#                         'name' : alert.name,
#                         'parent_alert_id' : alert.id,
#                         'alert_type' : alert.alert_type,
#                         'popup_alert' : popup_alert,
#                         'ticker_alert' : ticker_alert,
#                         'rsvp_alert' : rsvp_alert,
#                         'survey_alert' : None,
#                         'video_alert' : video_alert,
#                         'broadcast' : alert.broadcast,
#                         'eligible_users_list' : alert.eligible_users_list,
#                         'sent_users_list' : '',
#                         'recieved_users_list' : '',
#                         'once_start_date' : once_start_date,
#                         'once_end_date' : once_end_date,
#                         'displayed_users_list' : '',
#                         'acknowledged_users_list' : '',
#                         'liked_users_list' : '',
#                         'like_count' : 0,
#                         'rsvp_answers' : '',
#                         'survey_answers' : '',
#                         'archieve' : False,
#                         'status' : 'Distributing, Scheduled',
#                         'sent_by' : alert.sent_by,
#                         'approved_status' : alert.approved_status,
#                         'approved_message': alert.approved_message,
#                         'created_date' : timezone.localtime(timezone.now()),
#                         'updated_date' : timezone.localtime(timezone.now()),
#                     }
#                     scheduled_alert=AlertsDataBase.objects.create(**data)
#                     scheduled_alert.save()

#                     # print('Scheduled Alert with id: ', scheduled_alert.id)
                    
                    
#             elif scheduled_data.schedule_choice=='yearly':
#                 pass
            
#     except Exception as e:
#         # print('Error in schedule_alert_initiater: ', e, ' at line: ', sys.exc_info()[-1].tb_lineno)
#         pass
            


# # expire_alerts(repeat=300, repeat_until=None)



# @background(schedule=0)
# def set_available_alerts_in_alerts_for_users_boolean_list():
#     # print('Setting Available Alert ' , timezone.localtime(timezone.now()))
#     alerts=AlertsDataBase.objects.filter(status__icontains='Distributing',approved_status='Approved')
#     alerts_for_users=AlertsForUser.objects.all()

#     alerts_id_available=[]
#     for item in alerts:
#         if item.popup_alert:
#             if item.popup_alert.scheduled_data:
#                 if item.popup_alert.scheduled_data.enabled and item.popup_alert.scheduled_data.schedule_choice=='once':
#                     if item.popup_alert.scheduled_data.once_start_date and item.popup_alert.scheduled_data.once_end_date:
#                         if item.popup_alert.scheduled_data.once_start_date>timezone.localtime(timezone.now()):
#                             continue
                        
#                         if item.popup_alert.scheduled_data.once_end_date<timezone.localtime(timezone.now()):
#                             continue
#                     else:
#                         continue
            
        
#             for user in alerts_for_users:
#                 alert_id_list=user.alert_id_list
#                 username=user.username
#                 alert_id_list=json.loads(alert_id_list)
#                 if item.broadcast==True:
#                     if '-'+username+'-' not in item.displayed_users_list:
#                         if item.id not in alert_id_list:
#                             alert_id_list.append(item.id)
#                             ClientsList.objects.filter(logon_name=username).update(has_alert=True, has_alert_mobile=True)
#                             user.alert_id_list=json.dumps(alert_id_list)
#                             user.save()
#                 else:
#                     if '-'+username+'-' in item.eligible_users_list and '-'+username+'-' not in item.displayed_users_list:
#                         if item.id not in alert_id_list:
#                             alert_id_list.append(item.id)
#                             ClientsList.objects.filter(logon_name=username).update(has_alert=True, has_alert_mobile=True)
#                             user.alert_id_list=json.dumps(alert_id_list)
#                             user.save()

                        

#         elif item.ticker_alert:
#             if item.ticker_alert.scheduled_data:
#                 if item.ticker_alert.scheduled_data.enabled and item.ticker_alert.scheduled_data.schedule_choice=='once':
#                     if item.ticker_alert.scheduled_data.once_start_date and item.ticker_alert.scheduled_data.once_end_date:
#                         if item.ticker_alert.scheduled_data.once_start_date>timezone.localtime(timezone.now()):
#                             continue
                        
#                         if item.ticker_alert.scheduled_data.once_end_date<timezone.localtime(timezone.now()):
#                             continue
#                     else:
#                         continue
            
#             for user in alerts_for_users:
#                 alert_id_list=user.alert_id_list
#                 username=user.username
#                 alert_id_list=json.loads(alert_id_list)
#                 if item.broadcast==True:
#                     if '-'+username+'-' not in item.displayed_users_list:
#                         if item.id not in alert_id_list:
#                             alert_id_list.append(item.id)
#                             ClientsList.objects.filter(logon_name=username).update(has_alert=True, has_alert_mobile=True)
#                             user.alert_id_list=json.dumps(alert_id_list)
#                             user.save()
#                 else:
#                     if '-'+username+'-' in item.eligible_users_list and '-'+username+'-' not in item.displayed_users_list:
#                         if item.id not in alert_id_list:
#                             alert_id_list.append(item.id)
#                             ClientsList.objects.filter(logon_name=username).update(has_alert=True, has_alert_mobile=True)
#                             user.alert_id_list=json.dumps(alert_id_list)
#                             user.save()
                            
#         elif item.rsvp_alert:
#             if item.rsvp_alert.scheduled_data:
#                 if item.rsvp_alert.scheduled_data.enabled and item.rsvp_alert.scheduled_data.schedule_choice=='once':
#                     if item.rsvp_alert.scheduled_data.once_start_date and item.rsvp_alert.scheduled_data.once_end_date:
#                         if item.rsvp_alert.scheduled_data.once_start_date>timezone.localtime(timezone.now()):
#                             continue
                        
#                         if item.rsvp_alert.scheduled_data.once_end_date<timezone.localtime(timezone.now()):
#                             continue
#                     else:
#                         continue
            
#             for user in alerts_for_users:
#                 alert_id_list=user.alert_id_list
#                 username=user.username
#                 alert_id_list=json.loads(alert_id_list)
#                 if item.broadcast==True:
#                     if '-'+username+'-' not in item.displayed_users_list:
#                         if item.id not in alert_id_list:
#                             alert_id_list.append(item.id)
#                             ClientsList.objects.filter(logon_name=username).update(has_alert=True, has_alert_mobile=True)
#                             user.alert_id_list=json.dumps(alert_id_list)
#                             user.save()
#                 else:
#                     if '-'+username+'-' in item.eligible_users_list and '-'+username+'-' not in item.displayed_users_list:
#                         if item.id not in alert_id_list:
#                             alert_id_list.append(item.id)
#                             ClientsList.objects.filter(logon_name=username).update(has_alert=True, has_alert_mobile=True)
#                             user.alert_id_list=json.dumps(alert_id_list)
#                             user.save()

#         elif item.video_alert:
#             if item.video_alert.scheduled_data:
#                 if item.video_alert.scheduled_data.enabled and item.video_alert.scheduled_data.schedule_choice=='once':
#                     if item.video_alert.scheduled_data.once_start_date and item.video_alert.scheduled_data.once_end_date:
#                         if item.video_alert.scheduled_data.once_start_date>timezone.localtime(timezone.now()):
#                             continue
                        
#                         if item.video_alert.scheduled_data.once_end_date<timezone.localtime(timezone.now()):
#                             continue
#                     else:
#                         continue
            
#             for user in alerts_for_users:
#                 alert_id_list=user.alert_id_list
#                 username=user.username
#                 alert_id_list=json.loads(alert_id_list)
#                 if item.broadcast==True:
#                     if '-'+username+'-' not in item.displayed_users_list:
#                         if item.id not in alert_id_list:
#                             alert_id_list.append(item.id)
#                             ClientsList.objects.filter(logon_name=username).update(has_alert=True, has_alert_mobile=True)
#                             user.alert_id_list=json.dumps(alert_id_list)
#                             user.save()
#                 else:
#                     if '-'+username+'-' in item.eligible_users_list and '-'+username+'-' not in item.displayed_users_list:
#                         if item.id not in alert_id_list:
#                             alert_id_list.append(item.id)
#                             ClientsList.objects.filter(logon_name=username).update(has_alert=True, has_alert_mobile=True)
#                             user.alert_id_list=json.dumps(alert_id_list)
#                             user.save()
        
        
                        
# @background(schedule=0)
# def update_alerts_for_user_table():
#     # print('Updating Alerts For User Table ' , timezone.localtime(timezone.now()))
#     users=AD_Users.objects.all().exclude(object_category__icontains='CN=Computer').values_list('username',flat=True)
#     local_users=Local_Users.objects.all().values_list('username',flat=True)
#     users=list(users)+list(local_users)
#     for user in users:
#         # alert_for_user=AlertsForUser.objects.get_or_create(username=user,alert_id_list='[]')
#         if AlertsForUser.objects.filter(username=user).exists():
#             pass
#         else:
#             alert_for_user=AlertsForUser.objects.create(username=user,alert_id_list='[]')
#             alert_for_user.save()
        







# @background(schedule=0)
# def send_mail(recipient, subject, text):
#     settings=Settings.objects.get(id=1)
#     FROM = settings.smtp_from_address
#     user=settings.smtp_username
#     pwd=settings.smtp_password
#     TO = recipient if isinstance(recipient, list) else [recipient]
#     SUBJECT = subject
#     TEXT = text

#     server=settings.smtp_server
#     port=settings.smtp_port

#     # Prepare actual message
#     message = """From: %s\nTo: %s\nSubject: %s\n\n%s
#     """ % (FROM,", ".join(TO), SUBJECT, TEXT)
#     try:
#         if settings.smtp_use_ssl:
#             server = smtplib.SMTP_SSL(server, port)
#             if settings.smtp_use_tls:
#                 server.starttls()
#         else:
#             server = smtplib.SMTP(server, port)
#             if settings.smtp_use_tls:
#                 server.starttls()
#         server.ehlo()
#         if settings.smtp_use_authentication:
#             server.login(user, pwd)
#         server.sendmail(FROM, TO, message)
#         server.close()
#         return True
#     except Exception as e:
#         pass


# @background(schedule=0)
# def send_message(phone=None, message=None):
#     try:
#         settings=Settings.objects.get(id=1)
#         sms_username=settings.sms_username
#         sms_password=settings.sms_password
#         URL = "https://api.smsglobal.com/http-api.php"
#         for item in phone:
#             PARAMS = {
#                 'action':'sendsms',
#                 'user':sms_username,
#                 'password':sms_password,
#                 'from':'DeskNotify',
#                 'to':item,
#                 'text':message
#                 }
#             requests.get(url = URL, params = PARAMS, timeout=5)
#     except:
#         pass
    
# def send_voice_call(phone=None, message=None):
#     try:
#         settings=Settings.objects.get(id=1)
#         username=settings.voice_username
#         api_key=settings.voice_api_key

#         configuration = clicksend_client.Configuration()
#         configuration.username = username
#         configuration.password = api_key

#         messages=[]
#         api_instance = clicksend_client.VoiceApi(clicksend_client.ApiClient(configuration))
#         for number in phone:
#             voice_message=VoiceMessage(
#                         body=message,
#                         to=number,
#                         lang="en-us",
#                         voice="female",
#                         custom_string="Desk Notify",
#                         require_input=1,
#                         country="uae")
#             messages.append(voice_message)
            
#         voice_messages = clicksend_client.VoiceMessageCollection(messages=messages) 
#         api_response = api_instance.voice_send_post(voice_messages)
#     except:
#         return False



import base64

# def get_checked_tree(tree):
#     checked = []
#     for item in tree:
#         if item.get('internalChecked', False):
#             checked.append(item['value'])
#         if 'internalChildren' in item:
#             checked.extend(get_checked_tree(item['internalChildren']))
#     return checked

def base64ToString(b):
    return base64.b64decode(b).decode('utf-8')


# @background(schedule=0)
# def run_sync(id):
#     # print("Running sync")
#     try:
#         #seconds counter start
#         start_time = time.time()
#         queryset=Synchronization.objects.get(id=id)
#         queryset.status='Running'
#         queryset.running_time=timezone.localtime(timezone.now())
#         queryset.save()
#         # print(queryset.status+'test')

        
#         domain=queryset.domain
#         port=queryset.port
#         username=queryset.username
#         password=queryset.password
#         password=base64ToString(password)
#         use_ssl=queryset.use_ssl

#         if use_ssl=='true' or use_ssl==True or use_ssl=='True':
#             use_ssl=True

#         tls_configuration = Tls(validate=ssl.CERT_REQUIRED, version=ssl.PROTOCOL_TLSv1_2)
#         tls_configuration.validate = ssl.CERT_NONE
#         pure_domain=domain
#         server = Server(domain, use_ssl=use_ssl, tls=tls_configuration, get_info=ALL)
#         # server = Server('192.168.223.72', use_ssl=True, get_info=ALL)
#         # server = Server(domain, use_ssl=True, get_info=ALL)
#         conn = Connection(server, auto_bind=True)
#         server_info=json.loads(server.info.to_json())

#         domain=server_info['raw']['defaultNamingContext'][0]
#         dc_list=domain.split(',')
#         pure_domain=''    #like abc.def.com
#         for dc in dc_list:
#             if dc.startswith('DC='):
#                 dc=dc.replace('DC=','')
#                 pure_domain=pure_domain+dc+'.'
#         pure_domain=pure_domain[:-1]
#         # print(pure_domain)

#         # raw_domain=domain
#         #domain=domain.split(',')[0].split('=')[1]+'.'+domain.split(',')[1].split('=')[1]+'.'+domain.split(',')[2].split('=')[1]
#         try:
#             # username=username+'@'+domain
#             username=username+'@'+pure_domain
#             conn=Connection(server,username,password,auto_bind=True)
#             # conn.bind()
#             user=conn.extend.standard.who_am_i()
#             # return Response(str(user))
#         except Exception as e:
#             raise Exception(str(e))

        

        
        
#         # server = Server(domain, get_info=ALL)
#         # conn = Connection(server, auto_bind=True)
#         # server_info=json.loads(server.info.to_json())
#         # domain=server_info['raw']['defaultNamingContext'][0]
#         # raw_domain=domain
#         # domain=domain.split(',')[0].split('=')[1]+'.'+domain.split(',')[1].split('=')[1]
#         # username=username+'@'+domain
#         # conn=Connection(server,user=username,password=password,auto_bind=True)
        

#         queryset=Synchronization.objects.get(id=id)
#         queryset.status='Fetching All Users, Running'
#         # queryset.running_time=timezone.localtime(timezone.now())
#         queryset.save()
        
#         user_entries=[]
#         conn.search(search_base=domain, search_filter='(objectClass=user)', search_scope=SUBTREE, attributes=ALL_ATTRIBUTES, paged_size = 500)
#         user_entries.extend(conn.entries)
#         cookie = conn.result['controls']['1.2.840.113556.1.4.319']['value']['cookie']
#         while cookie:
#             conn.search(search_base = domain,
#                     search_filter = '(objectClass=user)',
#                     search_scope = SUBTREE,
#                     attributes = ALL_ATTRIBUTES,
#                     paged_size = 500,
#                     paged_cookie = cookie)
#             user_entries.extend(conn.entries)
#             cookie = conn.result['controls']['1.2.840.113556.1.4.319']['value']['cookie']

#         queryset=Synchronization.objects.get(id=id)
#         queryset.status='Fetching All Groups, Running'
#         # queryset.running_time=timezone.localtime(timezone.now())
#         queryset.save()
        
       
        
#         groups_entries=[]
#         conn.search(search_base=domain, search_filter='(objectClass=group)', search_scope=SUBTREE, attributes=ALL_ATTRIBUTES, paged_size = 500)
#         groups_entries.extend(conn.entries)
#         cookie = conn.result['controls']['1.2.840.113556.1.4.319']['value']['cookie']
#         while cookie:
#             conn.search(search_base = domain,
#                     search_filter = '(objectClass=group)',
#                     search_scope = SUBTREE,
#                     attributes = ALL_ATTRIBUTES,
#                     paged_size = 500,
#                     paged_cookie = cookie)
#             groups_entries.extend(conn.entries)
#             cookie = conn.result['controls']['1.2.840.113556.1.4.319']['value']['cookie']

#         queryset=Synchronization.objects.get(id=id)
#         queryset.status='Fetching All Ous, Running'
#         # queryset.running_time=timezone.localtime(timezone.now())
#         queryset.save()

    
#         ou_entries=[]
#         conn.search(search_base=domain, search_filter='(objectClass=organizationalUnit)', search_scope=SUBTREE, attributes=ALL_ATTRIBUTES, paged_size = 500)
#         ou_entries.extend(conn.entries)
#         cookie = conn.result['controls']['1.2.840.113556.1.4.319']['value']['cookie']
#         while cookie:
#             conn.search(search_base = domain,
#                     search_filter = '(objectClass=organizationalUnit)',
#                     search_scope = SUBTREE,
#                     attributes = ALL_ATTRIBUTES,
#                     paged_size = 500,
#                     paged_cookie = cookie)
#             ou_entries.extend(conn.entries)
#             cookie = conn.result['controls']['1.2.840.113556.1.4.319']['value']['cookie']

        
        
#         # Resolving User Based Filters
#         if queryset.add_new_items_only:
#             temp=AD_Groups.objects.filter(domain=pure_domain).delete()
#             # for item in temp:
#             #     item.delete()
            
#             temp=AD_Users.objects.filter(domain=pure_domain).delete()
#             # for item in temp:
#             #     item.delete()

#             temp=AD_OU.objects.filter(domain=pure_domain).delete()
#             # for item in temp:
#             #     item.delete()
        

#         queryset=Synchronization.objects.get(id=id)
#         queryset.status='Saving Ous in database, Running'
#         # queryset.running_time=timezone.localtime(timezone.now())
#         queryset.save()


        
#         for entry in ou_entries:
#             if queryset.sync_ou=='all':
#                 ou=entry.entry_attributes_as_dict
#                 ou_name=ou['name'][0]
#                 distinguished_name=ou['distinguishedName'][0]
                
#                 try:
#                     temp=AD_OU.objects.get(distinguished_name=distinguished_name)
#                     temp.distinguished_name=distinguished_name
#                     temp.save()
#                 except:
#                     temp=AD_OU.objects.create(ou_name=ou_name, distinguished_name=distinguished_name, domain=pure_domain)
#                     temp.save()
#             elif queryset.sync_ou=='selected':
#                 ou=entry.entry_attributes_as_dict
#                 ou_name=ou['name'][0]
#                 distinguishedName=ou['distinguishedName'][0]
#                 ou_tree=json.loads(queryset.ou_tree)
#                 ou_list=get_checked_tree(ou_tree)
#                 # print(ou_list)
#                 # print("Check if "+ou_name)
#                 distinguished_name=ou['distinguishedName'][0]
#                 if distinguishedName in ou_list:
#                     try:
#                         temp=AD_OU.objects.get(distinguished_name=distinguished_name)
#                         temp.distinguished_name=distinguished_name
#                         temp.save()
#                     except:
#                         temp=AD_OU.objects.create(ou_name=ou_name, distinguished_name=distinguished_name, domain=pure_domain)
#                         temp.save()

        
#         queryset=Synchronization.objects.get(id=id)
#         queryset.status='Saving Groups in database, Running'
#         # queryset.running_time=timezone.localtime(timezone.now())
#         queryset.save()
        
        
#         for entry in groups_entries:

#             if queryset.sync_ou=='all':
#                 pass
#             elif queryset.sync_ou=='selected' and queryset.sync_group=='selected':
#                 distinguishedName=entry.entry_attributes_as_dict['distinguishedName'][0]
#                 distinguishedName=distinguishedName.split(',')
#                 ou=''
#                 group_name=''
#                 if '=' in distinguishedName:
#                     ou=distinguishedName[1].split('=')[1]
#                     group_name=distinguishedName[0].split('=')[1]
#                 else:
#                     continue
#                 ou_list=json.loads(queryset.ou_list)
#                 if group_name not in queryset.group_list.split(','):
#                     if ou in ou_list:
#                         pass
#                     else:
#                         continue
                
#             try:
#                 temp=AD_Groups.objects.get(group_name=entry.entry_attributes_as_dict['name'][0])
#             except:
#                 temp=AD_Groups.objects.create(
#                     group_name=entry.entry_attributes_as_dict['name'][0],
#                     distinguished_name=entry.entry_attributes_as_dict['distinguishedName'][0],
#                     domain=pure_domain
#                 )
#                 temp.save()

#         users=[]
#         for entry in user_entries:
#             entry=entry.entry_to_json()
#             entry=json.loads(entry)

#             ou_filter=False
#             group_filter=False
#             disable_account_filter=True
#             sync_computer_filter=True


#             # Resolving OU Based Filters
#             if queryset.sync_ou=='all':
#                 ou_filter=True
            
#             if queryset.sync_ou=='selected':
#                 ou_list=json.loads(queryset.ou_list)
#                 # print(entry)
#                 dn_ou_list=entry['dn']
#                 for ou in ou_list:
#                     if ou in dn_ou_list:
#                         ou_filter=True
#                         break

            
#             if queryset.sync_ou=='none':
#                 if entry['dn'].find('OU=')==-1:
#                     ou_filter=True
                
            
#             # Resolving Group Based Filters
#             if queryset.sync_group=='all':
#                 group_filter=True
            
#             if queryset.sync_group=='selected':
#                 group_list=queryset.group_list.split(',')
#                 for item in AD_Groups.objects.filter(domain=pure_domain):
#                     if item.group_name  not in group_list:
#                         group_list.append(item.group_name)
                        
#                 dn_group_list=entry['attributes'].get('memberOf',[''])
#                 dn_group_list=','.join(dn_group_list)
#                 ous_of_this_user=[]
#                 for item in entry['dn'].split(','):
#                     if item.find('OU=')!=-1:
#                         ous_of_this_user.append(item.split('=')[1])
                
#                 for group in group_list:
#                     group='CN='+group
#                     if group in dn_group_list :
#                         group_filter=True
#                         ou_filter=True
#                         break
                
#                 for ou in ous_of_this_user:
#                     if ou in ou_list:
#                         group_filter=True
#                         ou_filter=True
#                         break


#             # Resolving Disable Account Based Filters
#             if queryset.disabled_account_sync:
#                 pass
#             else:
#                 disabled_list=[514,546,66050,66082,262658,262690,328194,328226]
#                 userAccountControl=entry['attributes']['userAccountControl'][0]
#                 if userAccountControl in disabled_list:
#                     disable_account_filter=False

#             # Resolving Sync Computer Based Filters

#             if queryset.sync_computers:
#                 pass
#             else:
#                 if entry['attributes']['objectCategory'][0].find('CN=Computer')>-1 :
#                     sync_computer_filter=False
                

#             # print("For User: "+entry['attributes']['name'][0]+" ou_filter: "+str(ou_filter)+" group_filter: "+str(group_filter)+" disable_account_filter: "+str(disable_account_filter)+" sync_computer_filter: "+str(sync_computer_filter))
#             if ou_filter and group_filter and disable_account_filter and sync_computer_filter:
#                 users.append(entry)
            
        

#         queryset=Synchronization.objects.get(id=id)
#         queryset.status='Saving Users in Database, Running'
#         # queryset.running_time=timezone.localtime(timezone.now())
#         queryset.save()

#         for user in users:
#             try:
#                 temp=AD_Users.objects.get(username=user['attributes']['sAMAccountName'][0])
#                 temp.domain=pure_domain
#                 temp.display_name=user['attributes']['cn'][0]
#                 temp.distinguished_name=user['attributes']['distinguishedName'][0]
#                 temp.object_category=user['attributes']['objectCategory'][0]
#                 groups_list=user['attributes'].get('memberOf',[''])
#                 groups_list=','.join(groups_list)
#                 temp.member_of=groups_list
#                 # temp.member_of=user['attributes'].get('memberOf',[''])[0]
#                 temp.user_account_control=user['attributes']['userAccountControl'][0]
#                 temp.email=user['attributes'].get('mail',[''])[0]
#                 temp.phone=user['attributes'].get('telephoneNumber',[''])[0]
#                 temp.save()
#             except:
#                 groups_list=user['attributes'].get('memberOf',[''])
#                 groups_list=','.join(groups_list)
#                 temp=AD_Users.objects.create(
#                     username=user['attributes']['sAMAccountName'][0],
#                     domain=pure_domain,
#                     display_name=user['attributes']['cn'][0],
#                     distinguished_name=user['attributes']['distinguishedName'][0],
#                     object_category=user['attributes']['objectCategory'][0],
#                     member_of=groups_list,
#                     user_account_control=user['attributes']['userAccountControl'][0],
#                     email=user['attributes'].get('mail',[''])[0],
#                     phone=user['attributes'].get('telephoneNumber',[''])[0]
#                 )
#                 temp.save()

            
        
#         #seconds counter ends
#         end_time=time.time()
#         seconds=end_time-start_time
#         #convert seconds to readable format
#         readable_time=convert_seconds_to_readable(seconds)

#         readable_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#         queryset.status='Sync Completed at '+readable_date+ ' in '+readable_time
#         queryset.last_sync_time=timezone.now()
#         queryset.save()
#         data={
#             'status': True,
#             'message': 'Success',
#         }
#         # print(data)
#         if queryset.auto_sync:
#             run_sync(id,schedule=queryset.auto_sync_seconds_gap)
            
#         #update alerts for users table run task
#         update_alerts_for_user_table(schedule=0)
            
#     except Exception as e:
#         data={
#             'status': False,
#             'message': 'Some Error Occured',
#             'line_number':sys.exc_info()[-1].tb_lineno,
#             'error': str(e)
#         }
#         try:
#             queryset=Synchronization.objects.get(id=id)
#             queryset.status=str(data)
#             queryset.save()
#         except:
#             pass
        
#         # print(data)



# @background(schedule=0)
# def run_import(id):
#     # print("Running import")
#     try:
#         queryset=LocalImport.objects.get(id=id)
#         queryset.status='Running'
#         queryset.running_time=timezone.localtime(timezone.now())
#         file_id=queryset.file.id
#         queryset.save()
#         # print(queryset.status+'test')
        
        
        
#         res=check_import_excel(file_id,False)
#         user_data_to_import=[]
#         if not res['status']:
#             data={
#                 'status': False,
#                 'message': 'Error while importing users, Please check your excel file and try again up',
#                 'error': res['error'],
#             }
#             # print(data)
#             queryset.status='Failed'
#             queryset.save() 
#             return data
        
#         data=res['data']
#         branch_id=res['branch_id']
#         # print(branch_id,'branch_id')
        
#         usernames_and_passwords=[]
        
#         for ou in data:
#             if ou=='Default':
#                 ou_id=None
#             else:
#                 exists=Local_OU.objects.filter(name=ou,branch=branch_id).exists()
#                 if exists:
#                     ou_id=Local_OU.objects.get(name=ou,branch=branch_id).id
#                 else:
#                     ou_id=Local_OU.objects.create(name=ou,branch=Local_Company_Branch.objects.get(id=branch_id)).id
                    
#                 for group in data[ou]:
#                     if group=='Ungrouped':
#                         group_id=None
#                     else:
#                         exists=Local_Groups.objects.filter(name=group, ou=ou_id).exists()
#                         if exists:
#                             group_id=Local_Groups.objects.get(name=group, ou=ou_id).id
#                         else:
#                             local_group=Local_GroupsSerializer(data={'name': group, 'ou': ou_id})
#                             local_group.is_valid(raise_exception=True)
#                             local_group.save()
#                             group_id=local_group.data['id']
                    
#                     for user in data[ou][group]:
#                         exists=Local_Users.objects.filter(username=user).exists()
#                         if exists:
#                             user=Local_Users.objects.get(username=user)
#                             if group=='Ungrouped':
#                                 user.groups='[]'
#                             else:
#                                 groups=json.loads(user.groups)
#                                 if group_id not in groups:
#                                     groups.append(str(group_id))
#                                 user.groups=json.dumps(groups)
#                             user.ou=Local_OU.objects.get(id=ou_id)
#                             user.branch=Local_Company_Branch.objects.get(id=branch_id)
#                             user.save()
#                         else:
#                             password=generatePassword(10)
#                             user=User.objects.create_user(username=user,password=password)
#                             user_id=user.id
#                             usernames_and_passwords.append({
#                                 'username': user.username,
#                                 'password': password,
#                             })
                            
#                             if group=='Ungrouped':
#                                 groups='[]'
#                             else:
#                                 groups=json.dumps([str(group_id)])
                                
#                             local_user_data={
#                                 'user': user_id,
#                                 'username': user.username,
#                                 'ou': ou_id,
#                                 'groups': groups,
#                                 'branch': branch_id,
#                             }
#                             user_data_to_import.append(local_user_data)
#                             # local_user=LocalUsersSerializer(data=local_user_data)
#                             # local_user.is_valid(raise_exception=True)
#                             # local_user.save()
                            
#         local_user=LocalUsersSerializer(data=user_data_to_import, many=True)
#         local_user.is_valid(raise_exception=True)
#         local_user.save()
        
#         queryset.status='Completed'
#         queryset.data_available=True
#         queryset.user_data=json.dumps(usernames_and_passwords)
#         queryset.save()
        
        
#         # print('Import Completed')
#     except Exception as e:
#         try:
#             queryset=LocalImport.objects.get(id=id)
#             queryset.status='Failed'
#             queryset.save()
#         except:
#             pass
#         data={
#             'status': False,
#             'message': 'Some Error Occured',
#             'line_number':sys.exc_info()[-1].tb_lineno,
#             'error': str(e)
#         }
#         # print(data)
        
        
        
        





# def convert_seconds_to_readable(seconds):
#     if seconds>3600:
#         hours=seconds//3600
#         minutes=(seconds%3600)//60
#         seconds=(seconds%3600)%60
#         readable_time=str(hours)+' hours '+str(minutes)+' minutes '+str(int(seconds))+' seconds'
    
#     elif seconds>60:
#         minutes=seconds//60
#         seconds=seconds%60
#         readable_time=str(minutes)+' minutes '+str(int(seconds))+' seconds'
    
#     else:
#         readable_time=str(int(seconds))+' seconds'
    
#     return readable_time


    

# def delete_alert_from_alerts_for_users_boolean_list(alert_id):
#     alerts_for_users_boolean_list=get_alerts_for_users_boolean_list()
#     for user in alerts_for_users_boolean_list:
#         if alert_id in user['alerts_list']:
#             user['alerts_list'].remove(alert_id)
#     set_alerts_for_users_boolean_list(alerts_for_users_boolean_list)

   
# def update_organizations_tree():

#     try:
#         error_dis_names=[]
#         all_ous=AD_OU.objects.all()
#         if len(all_ous)==0:
#             return 
#         data={
#             'text': 'Organization/Audience',
#             'value': 'Organization/Audience',
#             'children': []
#         }

#         domains=[]
#         for ou in all_ous:
#             if ou.domain not in domains:
#                 domains.append(ou.domain)

#         for domain in domains:
#             ous=all_ous.filter(domain=domain)

#             ou_distinguished_names=[]
#             for ou in ous:
#                 ou_distinguished_names.append(ou.distinguished_name)
            
#             entries=[]
            

#             for name in ou_distinguished_names:
#                 distinguishedName=name
#                 dn_count=distinguishedName.count('DC=')
#                 distinguishedName=distinguishedName.split(',')
#                 temp=''
#                 for dis_name in reversed(distinguishedName):
#                     if '=' in dis_name:
#                         dis_name=dis_name.split('=')[1]
#                         temp=temp+'/'+dis_name
#                     else:
#                         error_dis_names.append(dis_name+' Name:'+name)
#                         continue
#                 temp2=temp[1:]
#                 dcs_list=[]
#                 for i in range(dn_count):
#                     dcs_list.append(temp2.split('/')[i])
#                 # temp=temp2.split('/')[1]+'.'+temp2.split('/')[0]
#                 temp='.'.join(reversed(dcs_list))
#                 temp=temp+temp2[len(temp):]
#                 entries.append(temp)

                
        
        
#             data2=[]
#             id=1
#             for entry in entries:
#                 entry=entry.split('/')
#                 if len(entry)==2:
#                     data2.append({'id':id,'parent_id':0,'text':entry[1]})
#                     id=id+1
#                 else:
#                     parent_id=0
#                     for d in data2:
#                         if d['text']==entry[len(entry)-2]:
#                             parent_id=d['id']
#                     data2.append({'id':id,'parent_id':parent_id,'text':entry[len(entry)-1]})
#                     id=id+1



#             def list_to_tree(data):
#                 out = { 
#                     0: { 'text': entries[0].split('/')[0], 'children': [] }
#                 }

#                 for p in data:
#                     out.setdefault(p['parent_id'], { 'children': [] })
#                     out.setdefault(p['id'], { 'children': [] })
#                     out[p['id']]['text'] = p['text']
#                     out[p['parent_id']]['children'].append(out[p['id']])

#                 return out[0]

#             data2=list_to_tree(data2)


#             def add_value(data2):
#                 data2['value']=data2['text']+'-'+domain
#                 for d in data2['children']:
#                     d['value']=d['text']+'-'+domain
#                     d['checked']=False
#                     if len(d['children'])>0:
#                         add_value(d)
#             add_value(data2)

            
#             data['children'].append(data2)

#         set_org_tree(data)

#     except Exception as e:
#         # print(e)
#         pass






# @background(schedule=0)
# def postponed_alerts_notification_sender():
#     try:
#         # print('Postponed Alerts Notification Sender')
#         postpone_alerts=PostponeAlerts.objects.filter(postpone_date__lte=timezone.localtime(timezone.now()),notification_sent=False)
#         for alert in postpone_alerts:
#             username=alert.username
#             alert_id=alert.alert_id
#             name=AlertsDataBase.objects.get(id=alert_id).name
#             send_notifications([username],alert_id,name)
#             alert.notification_sent=True
#             alert.save()
#     except Exception as e:
#         data={
#             'status': False,
#             'message': 'Some Error Occured',
#             'line_number':sys.exc_info()[-1].tb_lineno,
#             'error': str(e)
#         }
#         # print(data)