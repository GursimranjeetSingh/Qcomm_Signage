from rest_framework_simplejwt.tokens import AccessToken
import uuid
from main.client.serializers import *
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


from logging import getLogger

logger = getLogger(__name__)




class ClientHistoryViewSet(ViewSet):
    
    def list(self, request, *args, **kwargs):
        try:
            logon_name=request.GET.get('logonName')
            search=request.GET.get('search')
            type=request.GET.get('type','All')
            important=request.GET.get('important','false')
            page_size=7
            
            user=AD_Users.objects.get(username=logon_name)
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
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
    

    def retrieve(self, request, *args, **kwargs):
        try:
            item = AlertsDataBase.objects.get(id=kwargs['pk'])
            logon_name=request.GET.get('logonName')
            machine_name=request.GET.get('machineName')
            if item.popup_alert:
                serializer=PopupAlertSerializerForClient(item.popup_alert,context={'request': request})
                serializer_data=serializer.data
                serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+'''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                             
                    </style>'''+serializer_data['html']
            
            elif item.ticker_alert:
                serializer=TickerAlertForClientSerializer(item.ticker_alert,context={'request': request})
                serializer_data=serializer.data
                serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+'''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                             
                    </style>'''+serializer_data['html']
                
            elif item.rsvp_alert:
                serializer=RsvpAlertForClientSerializer(item.rsvp_alert,context={'request': request})
                serializer_data=serializer.data
                serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+'''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                             
                    </style>'''+serializer_data['html']
                
            elif item.survey_alert:
                serializer=SurveyAlertForClientSerializer(item.survey_alert,context={'request': request})
                serializer_data=serializer.data
                serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+'''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                             
                    </style>'''+serializer_data['html']

            elif item.video_alert:
                serializer=VideoAlertForClientSerializer(item.video_alert,context={'request': request})
                serializer_data=serializer.data
                serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+'''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                             
                    </style>'''+serializer_data['html']
            
            data={
                'alert_id': item.id,
                'alert_details': serializer_data,
                }
            data={
                'status': True,
                'message': 'Success',
                'data': data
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
        machine_name=request.GET.get('machineName')
        logon_name=request.GET.get('logonName')
        try:
            user=AD_Users.objects.get(username=logon_name)
            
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
        logon_name = request.data.get('logonName')
        
 
        # logon_name=request.user.logonName

        try:
            user=AD_Users.objects.get(username=logon_name)
            history = json.loads(user.history)

            for alert in history:
                if alert['alert_id'] == alert_id:
                    alert['important'] = not alert.get('important', False)
                    after=alert['important']
                    break

            user.history = json.dumps(history)
            user.save()

            data = {
                'status': True,
                'message': 'Success',
                'after': after,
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





    @action(detail=False, methods=['post'])
    def delete_all(self, request, *args, **kwargs):
        logon_name=request.data.get('logonName')
        machine_name=request.data.get('machineName')
        try:
            user=AD_Users.objects.get(username=logon_name)
            user.history='[]'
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
    def retrieve_alert(self, request, *args, **kwargs):
        logon_name=request.data.get('logonName')
        machine_name=request.data.get('machineName')
        alert_id=request.data.get('alertID')

        user=AD_Users.objects.get(username=logon_name)
        try:
            item = AlertsDataBase.objects.get(id=int(alert_id))
            if item.popup_alert:
                serializer=PopupAlertSerializerForClient(item.popup_alert,context={'request': request})
                serializer_data=serializer.data
                serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+serializer_data['html']
                serializer_data['html']='''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                             
                    </style>'''+serializer_data['html']

            elif item.ticker_alert:
                serializer=TickerAlertForClientSerializer(item.ticker_alert,context={'request': request})
                serializer_data=serializer.data
                serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+serializer_data['html']
                serializer_data['html']='''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                             
                    </style>'''+serializer_data['html']


            elif item.rsvp_alert:
                serializer=RsvpAlertForClientSerializer(item.rsvp_alert,context={'request': request})
                serializer_data=serializer.data
                serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+serializer_data['html']
                serializer_data['html']='''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                             
                    </style>'''+serializer_data['html']

            elif item.survey_alert:
                serializer=SurveyAlertForClientSerializer(item.survey_alert,context={'request': request})
                serializer_data=serializer.data
                serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+serializer_data['html']

            elif item.video_alert:
                serializer=VideoAlertForClientSerializer(item.video_alert,context={'request': request})
                serializer_data=serializer.data
                serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+serializer_data['html']
                serializer_data['html']='''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                             
                    </style>'''+serializer_data['html']


            data={
                'alert_id': item.id,
                'alert_details': serializer_data,
                }
            data={
                'status': True,
                'play_sound' : user.play_sound,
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




class ClientAlertRecievedViewSet(ViewSet):
    
    def create(self, request, *args, **kwargs):
        try:
            alert_id=request.data.get('alert_id')
            logon_name=request.data.get('logonName',None)
            machine_name=request.data.get('computerName',None)
            alert=AlertsDataBase.objects.get(id=int(alert_id))
            recieved_users_list=alert.recieved_users_list
            if '-'+logon_name+'-'+machine_name+'-' in recieved_users_list:
                data={
                    'status': False,
                    'message': 'Already Recieved',
                }
                return Response(data)
            else:
                recieved_users_list=recieved_users_list.split(',')
                try:
                    recieved_users_list.remove('')
                except ValueError:
                    pass
                recieved_users_list.append('-'+logon_name+'-'+machine_name+'-')
                recieved_users_list=",".join(recieved_users_list)
                alert.recieved_users_list=recieved_users_list
                alert.save()
                data={
                    'status': True,
                    'message': 'Alert Recieved',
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
                

class ClientAlertDisplayedViewSet(ViewSet):
    
    def create(self, request, *args, **kwargs):
        try:
            alert_id=request.data.get('alert_id')
            logon_name=request.data.get('logonName',None)
            machine_name=request.data.get('computerName',None)
            alert=AlertsDataBase.objects.get(id=int(alert_id))

            user=AD_Users.objects.get(username=logon_name)
            alert_type=alert.alert_type
            if alert_type=='PopupAlert':
                self_distructive=alert.popup_alert.self_distructive
                body_text=alert.popup_alert.body_text
                
            elif alert_type=='TickerAlert':
                self_distructive=alert.ticker_alert.self_distructive
                body_text=alert.ticker_alert.body_text
                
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
            if '-'+logon_name+'-'+machine_name+'-' in displayed_users_list:
                data={
                    'status': False,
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
                displayed_users_list.append('-'+logon_name+'-'+machine_name+'-')
                displayed_users_list=",".join(displayed_users_list)
                alert.displayed_users_list=displayed_users_list
                alert.save()


                alerts_for_user=AlertsForUser.objects.filter(username=logon_name)
                for temp_user in alerts_for_user:
                    alert_id_list=json.loads(temp_user.alert_id_list)
                    if alert.id in alert_id_list:
                        alert_id_list.remove(alert.id)
                        if len(alert_id_list)==0:
                            ClientsList.objects.filter(logon_name=logon_name).update(has_alert=False)
                        temp_user.alert_id_list=json.dumps(alert_id_list)
                        temp_user.save()
                        
                    
                date_time=timezone.localtime(timezone.now())
                date_time=date_time.strftime("%Y-%m-%d %H:%M %p")
                if self_distructive==False:
                    data={
                        'alert_id': alert_id,
                        'alert_name': alert.name,
                        'alert_type': alert.alert_type,
                        'body_text':body_text,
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
                logger.info(f"{get_ip_from_request(request)} Alert displayed in Client: {alert_id} for user: {logon_name} on machine: {machine_name}")
                return Response(data)
            
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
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
        



class SurveySubmitViewSet(ViewSet):

    def create(self,request,*args,**kwargs):
        try:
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


class ClientPollingViewSet(ViewSet):

    def list(self, request, *args, **kwargs):
        settings=Settings.objects.filter(id=1).values_list('client_polling_interval', flat=True)
        if len(settings)==0:
            settings=Settings.objects.create(id=1)
            settings=Settings.objects.filter(id=1).values_list('client_polling_interval', flat=True)
        data={
            'time': settings[0]
            }
        return Response(data)

    def create(self, request):
        try:
            logon_name=request.data.get('logonName',None)
            machine_name=request.data.get('computerName',None)
            play_sound=request.data.get('playSound',True)
            unobtrusive_mode=request.data.get('unobtrusiveMode',False)
            visibleAlerts=request.data.get('visibleAlerts',[])
            alerts_to_stop=[]
            data_to_send=[]


            if logon_name==None or machine_name==None:
                data={
                    'status': False,
                    'message': 'Logon Name or Machine Name not provided',
                }
                return Response(data)
            
            if logon_name.endswith('$'):
                return Response({'status': False, 'message': 'Machine name provided instead of logon name'})
            
            selected_language_id=''
            # if len(visibleAlerts)>0:
            #     alerts=AlertsDataBase.objects.filter(id__in=visibleAlerts).values_list('id','status')
            #     if len(alerts)==0:
            #         pass
            #     else:
            #         for alert in alerts:
            #             id=alert[0]
            #             status=alert[1]
            #             if status=='Stopped':
            #                 alerts_to_stop.append(id)
            alerts_to_stop=AlertsDataBase.objects.filter(status='Stopped').values_list('id', flat=True)
            
            # if len(alerts_to_stop)>0:
            #     data={
            #     'status': True,
            #     'message': 'Success',
            #     'play_sound': play_sound,
            #     'alerts_to_stop': alerts_to_stop,
            #     'data': data_to_send
            #     }
            #     return Response(data)

            ## find machine name in LicenseCount model
            license_available=LicenseCount.objects.filter(machine_name=machine_name).exists()
            total_used_license=int(LicenseCount.objects.all().count())
            if license_available==False:
                if total_used_license>=major:
                    data={
                        'status': False,
                        'message': 'No License Available',
                        'alerts_to_stop': alerts_to_stop,
                    }
                    return Response(data)

                license=LicenseCount.objects.create(machine_name=machine_name,last_online_time=timezone.localtime(timezone.now()))
                license.save()
            else:
                license=LicenseCount.objects.filter(machine_name=machine_name).update(last_online_time=timezone.localtime(timezone.now()))
                
                
            client=ClientsList.objects.filter(logon_name=logon_name).values_list("id", "has_alert","last_online_time")
            if len(client)>0:

                id_has_alert=client[0]
                id=id_has_alert[0]
                has_alert=id_has_alert[1]
                last_online_time=id_has_alert[2]


                if last_online_time==None or timezone.localtime(timezone.now())-last_online_time>timedelta(minutes=4):
                    ClientsList.objects.filter(id=id).update(last_online_time=timezone.localtime(timezone.now()))
                if has_alert:
                    pass
                else:
                    data={
                        'status': False,
                        'message': 'No Alert',
                        'alerts_to_stop': alerts_to_stop,
                        'client':client,
                    }
                    return Response(data)
        
            else:
                client=ClientsList.objects.create(logon_name=logon_name,last_online_time=timezone.localtime(timezone.now()),has_alert=False)
                client.save()

            
            
            

        
            queryset=AlertsDataBase.objects.filter(status__icontains='Distributing',approved_status='Approved')
            queryset=queryset.filter(Q(eligible_users_list__contains='-'+logon_name+'-') | Q(eligible_users_list__contains='-'+machine_name+'-') | Q(broadcast=True)).exclude(displayed_users_list__contains='-'+logon_name+'-'+machine_name+'-')
            queryset=queryset.filter(Q(once_start_date=None,once_end_date=None) | Q(once_start_date__lte=timezone.localtime(timezone.now()),once_end_date__gte=timezone.localtime(timezone.now())))

            count=''
            data_to_send=[]

            if len(queryset)==0:
                ClientsList.objects.filter(logon_name=logon_name).update(has_alert=False)
                AlertsForUser.objects.filter(username=logon_name).update(alert_id_list='[]')
                data={
                    'status': False,
                    'message': 'No Alerts',
                    'alerts_to_stop': alerts_to_stop
                }
                return Response(data)
            

            alert_ids=[]
            for item in queryset:
                alert_ids.append(item.id)
                count=str(item.id)

                if item.popup_alert:
                    serializer=PopupAlertSerializerForClient(item.popup_alert,context={'request': request})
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

                    serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+'''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                             
                    </style>'''+serializer_data['html']
                
                elif item.ticker_alert:
                    
                    serializer=TickerAlertForClientSerializer(item.ticker_alert,context={'request': request})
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

                    serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+'''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                        
                    </style>'''+serializer_data['html']
                    
                elif item.rsvp_alert:
                    
                    serializer=RsvpAlertForClientSerializer(item.rsvp_alert,context={'request': request})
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
                                    
                    serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+'''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                        
                    </style>'''+serializer_data['html']
                    
                elif item.survey_alert:
                    
                    serializer=SurveyAlertForClientSerializer(item.survey_alert,context={'request': request})
                    serializer_data=serializer.data
                    if item.survey_alert.scheduled==True:
                        if item.survey_alert.schedule_start_date and item.survey_alert.schedule_end_date:
                            if item.survey_alert.schedule_start_date>timezone.localtime(timezone.now()):
                                continue
                            if item.survey_alert.schedule_end_date<timezone.localtime(timezone.now()):
                                continue

                    serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+serializer_data['html']

                elif item.video_alert:
                    
                    serializer=VideoAlertForClientSerializer(item.video_alert,context={'request': request})
                    serializer_data=serializer.data
                    if serializer_data['high_priority']==False:
                        if unobtrusive_mode==True:
                            continue
                    serializer_data['html']='<script> var logon_name="{}"; var alert_id="{}"; var machine_name="{}"; </script>'.format(logon_name,str(item.id),machine_name)+'''<style>
                    body {
                        margin:0px;
                        }                                                                                                                                                        
                    </style>'''+serializer_data['html']
                
                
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
                'play_sound': play_sound,
                'alerts_to_stop': alerts_to_stop,
                'alert_ids': alert_ids,
                'data': data_to_send
            }
            return Response(data)

        except Exception as e:
            logger.info(get_ip_from_request(request)+" Exception in client polling exception: "+str(e))
            data={
                'status': False,
                'message': 'Some Error Occured',
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)



class ClientSubscribeViewSet(ViewSet):
    def list(self, request, *args, **kwargs):
        try:
            logon_name=request.query_params.get('logonName',None)
            subs_list=Subscriptions.objects.all()
            serializer=SubscriptionsListSerializerForClient(subs_list, many=True)
            lst=[]
            for item in serializer.data:
                data={}
                data['id']=item['id']
                data['name']=item['name']
                data['user_count']=item['user_count']
                user_list=json.loads(item['user_list'])
                if logon_name in user_list:
                    data['is_subscribed']=True
                else:
                    data['is_subscribed']=False
                lst.append(data)
            data={
                'status': True,
                'data': lst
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
    
    def create(self, request, *args, **kwargs):
        id=request.data['id']
        logon_name=request.data['logonName']
        try:
            subs=Subscriptions.objects.get(id=id)
            user_list=json.loads(subs.user_list)
            if logon_name in user_list:
                user_list.remove(logon_name)
            else:
                user_list.append(logon_name)
            subs.user_list=json.dumps(user_list)
            subs.save()
            data={
                'status': True,
                'message': 'Subscription updated successfully'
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




class ClientProfile(ViewSet):
    def create(self, request, *args, **kwargs):
        try:
            logon_name=request.data.get('logonName',None)
            client_version=request.data.get('clientVersion',None)
            play_sound=request.data.get('playSound',None)
            selected_language_id=request.data.get('selectedLanguageId',None)
            unobtrusive_mode=request.data.get('unobtrusiveMode',None)
            

            if unobtrusive_mode=='true' or unobtrusive_mode=='True' or unobtrusive_mode==True or unobtrusive_mode=='TRUE':
                unobtrusive_mode=True
            
            if unobtrusive_mode=='false' or unobtrusive_mode=='False' or unobtrusive_mode==False or unobtrusive_mode=='FALSE':
                unobtrusive_mode=False

            try:
                user=AD_Users.objects.get(username=logon_name)
                user.client_version=client_version
                user.unobtrusive_mode=unobtrusive_mode
                user.play_sound=play_sound
                user.selected_language_id=selected_language_id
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




class ClientUpdate(ViewSet):
    def create(self, request, *args, **kwargs):
        try:
            client_version=request.data.get('client_version')
            logon_name=request.data.get('logonName',None)
            machine_name=request.data.get('computerName',None)
            if client_version:
                if is_float(client_version):

                    user=AD_Users.objects.get(username=logon_name)
                    user.client_version=client_version
                    user.save()

                    client_version=float(client_version)
                    settings=Settings.objects.get(id=1)
                    settings=SettingsSerializer(settings,context={'request': request})
                    settings=settings.data
                    if settings['uploaded_version']=='' or settings['uploaded_version']==None:
                        data={
                            'status': False,
                            'message': 'No Client File Available',
                        }
                        return Response(data)
                    
                    if client_version<float(settings['uploaded_version']):
                        data={
                            'status': True,
                            'message': 'New Client File Available',
                            'new_version' : settings['uploaded_version'],
                            'download_name' : settings['client_file'].split('client_msi/')[1],
                            'download_url': settings['client_file']
                        }
                        return Response(data)
                    
                    data={
                        'status': False,
                        'message': 'No New Client File Available',
                    }
                    return Response(data)


                else:
                    data={
                        'status': False,
                        'message': 'Client Version is not valid',
                    }
                    return Response(data)
            
            else:
                data={
                    'status': False,
                    'message': 'Client Version is not valid',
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



# class ChangeTokenViewSet(ViewSet):
#     def create(self, request, *args, **kwargs):
#         user=User.objects.get(username='Admin')
#         token=AccessToken.for_user(user)
#         token.set_exp(lifetime=timedelta(seconds=1))
#         return Response({'token': str(token)})
    
#     def list(self, request, *args, **kwargs):
#         token=request.GET.get('token')
#         return Response(validate_token(token))




class GetUserAlertURL(ViewSet):

    def list(self, request):
        try:
            logon_name = request.GET.get('logonName')

            if logon_name is None:
                return Response({'status': False, 'message': 'Logon Name not provided'})
            elif not logon_name.strip():  
                return Response({'status': False, 'message': 'Logon Name cannot be empty'})

            # queryset=AlertsDataBase.objects.filter(status__icontains='Distributing',approved_status='Approved')
            # queryset=queryset.filter(Q(eligible_users_list__contains='-'+logon_name+'-') | Q(eligible_users_list__contains='-'+machine_name+'-') | Q(broadcast=True)).exclude(displayed_users_list__contains='-'+logon_name+'-'+machine_name+'-')
            # queryset=queryset.filter(Q(once_start_date=None,once_end_date=None) | Q(once_start_date__lte=timezone.localtime(timezone.now()),once_end_date__gte=timezone.localtime(timezone.now())))

            walpapers=WallpaperAlert.objects.filter(status__icontains='Active',approved_status='Approved')
            walpapers=walpapers.filter(Q(eligible_users_list__contains='-'+logon_name+'-') | Q(broadcast=True))
            walpapers=walpapers.filter(Q(start_date_time=None,end_date_time=None,scheduled=False) | Q(start_date_time__lte=timezone.localtime(timezone.now()),end_date_time__gte=timezone.localtime(timezone.now())))
            walpapers=walpapers.order_by('-created_date').first()

            if walpapers!=None and walpapers.image!='' and walpapers.image!=None:
                walpapers = {'image_url': walpapers.image, 'position': walpapers.position}
            else:
                walpapers={}


            lockscreens=LockscreenAlert.objects.filter(status__icontains='Active',approved_status='Approved')
            lockscreens=lockscreens.filter(Q(eligible_users_list__contains='-'+logon_name+'-') | Q(broadcast=True))
            lockscreens=lockscreens.filter(Q(start_date_time=None,end_date_time=None,scheduled=False) | Q(start_date_time__lte=timezone.localtime(timezone.now()),end_date_time__gte=timezone.localtime(timezone.now())))
            lockscreens=lockscreens.order_by('-created_date').first()

            if lockscreens!=None and lockscreens.image!='' and lockscreens.image!=None:
                lockscreens=[lockscreens.image]
            else:
                lockscreens=[]


            screensavers=ScreenSaverAlert.objects.filter(status__icontains='Active',approved_status='Approved')
            screensavers=screensavers.filter(Q(eligible_users_list__contains='-'+logon_name+'-') | Q(broadcast=True))
            screensavers=screensavers.filter(Q(start_date_time=None,end_date_time=None,scheduled=False) | Q(start_date_time__lte=timezone.localtime(timezone.now()),end_date_time__gte=timezone.localtime(timezone.now())))
            screensavers=screensavers.order_by('-created_date').first()

            if screensavers is not None:
                if screensavers.image and screensavers.image is not None:
                    screensavers = [screensavers.image]
                elif screensavers.video and screensavers.video is not None:
                    screensavers = [screensavers.video]
                else:
                    screensavers = []
            else:
                screensavers = None


            data={
                'walpapers': walpapers,
                'lockscreens': lockscreens,
                'screensavers': screensavers
            }

            return Response({
                'status': True,
                'message': 'URLs retrieved successfully',
                'data': data
            })

        except Exception as e:
            return Response({
                'status': False,
                'message': 'An error occurred while retrieving the URLs',
                'details': str(e)
            })
        


class StatisticDashboard(ViewSet):
    def list(self, request, *args, **kwargs):
        try:
            # logged_in_user = request.user.username 
            logged_in_user = request.GET.get('logonName')
            unique_identifier = '-' + logged_in_user + '-' 
            local_user=AD_Users.objects.get(username=logged_in_user)
            # local_user = Local_Users.objects.get(user=request.user)
            user_alerts_history = json.loads(local_user.history)

            sent_count = AlertsDataBase.objects.filter(eligible_users_list__icontains=unique_identifier).count()
            like_count = AlertsDataBase.objects.filter(liked_users_list__icontains=unique_identifier).count()
            received_count = AlertsDataBase.objects.filter(displayed_users_list__icontains=unique_identifier).count()
            # total_alerts_count = len(user_alerts_history)
            not_received_count = sent_count - received_count

            important_count = 0
            for alert in user_alerts_history:  
                if alert.get('important', False):
                    important_count += 1
            


            alert_box_count = AlertsDataBase.objects.filter(
                Q(alert_type='PopupAlert') & 
                Q(
                    Q(eligible_users_list__icontains=unique_identifier) | 
                    Q(broadcast=True)
                    )
                    ).count()
            alert_bar_count = AlertsDataBase.objects.filter(Q(alert_type='TickerAlert') &  Q(Q(eligible_users_list__icontains=unique_identifier) | Q(broadcast=True))).count()
            opinion_alert_count = AlertsDataBase.objects.filter(Q(alert_type='RsvpAlert') & Q(Q(eligible_users_list__icontains=unique_identifier) | Q(broadcast=True))).count()
            feedback_alert_count = AlertsDataBase.objects.filter(Q(alert_type='SurveyAlert') & Q(Q(eligible_users_list__icontains=unique_identifier) | Q(broadcast=True))).count()
            video_alert_count= AlertsDataBase.objects.filter(Q(alert_type='VideoAlert') & Q(Q(eligible_users_list__icontains=unique_identifier) | Q(broadcast=True))).count()

            # alert_box_count = AlertsDataBase.objects.filter(alert_type='TickerAlert', eligible_users_list__icontains=unique_identifier).count()
            # opinion_alert_count = AlertsDataBase.objects.filter(alert_type='RsvpAlert', eligible_users_list__icontains=unique_identifier).count()
            # feedback_alert_count = AlertsDataBase.objects.filter(alert_type='SurveyAlert', eligible_users_list__icontains=unique_identifier).count()
            # video_alert_count= AlertsDataBase.objects.filter(alert_type='VideoAlert', eligible_users_list__icontains=unique_identifier).count()

            all_counts = {
                'sent_count': sent_count,
                'liked_count': like_count,
                'received_count': received_count,
                'not_received_count': not_received_count,
                'important': important_count,
                'alert_bar_count': alert_bar_count,
                'alert_box_count': alert_box_count,
                'opinion_alert_count': opinion_alert_count,
                'feedback_alert_count': feedback_alert_count,
                'video_alert_count': video_alert_count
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







class ClientEventDetailsViewSet(ViewSet):
    queryset = ClientEventDetails.objects.all()
    serializer_class = ClientEventDetailsSerializer

    def create(self, request, *args, **kwargs):
        try:
            alert_id=request.data.get('alert_id', None)
            logon_name = request.data.get('logon_name', None)
            event_name = request.data.get('event_name', None)
            data = {
                'alert_id': alert_id,
                'logon_name': logon_name,
                'event_name': event_name,
            }

            serializer = ClientEventDetailsSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                data={
                    "status":True,
                    "message": "Client Event Details created successfully.",
                    "data": serializer.data
                }
                return Response(data)
            else:
                data={
                    "status":False,
                    "message": "Some error occurred.",
                    "data":serializer.errors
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
        
    def list(self,request,*args,**kwargs):
        try:
            pass
        except Exception as e:
            data = {
                'status': False,
                'message': 'Some error occurred.',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        
        


