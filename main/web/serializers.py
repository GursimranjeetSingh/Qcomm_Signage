import base64
import sys
import json
from rest_framework import serializers

from api.models import *
from django.contrib.auth.models import User


from django.utils import timezone
from datetime import datetime, timedelta


# from versatileimagefield.serializers import VersatileImageFieldSerializer

class AlertSkinsSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertSkins
        fields = '__all__'

class PopupAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = PopupAlert
        fields = '__all__'

class ScheduleSerializers(serializers.ModelSerializer):
    class Meta:
        model = Schedule
        fields='__all__'

class PopupAlertSerializerWithScheduledData(serializers.ModelSerializer):
    scheduled_data=ScheduleSerializers()
    class Meta:
        model = PopupAlert
        fields = '__all__'

class PopupAlertWithSkinSerializer(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    class Meta:
        model = PopupAlert
        fields = '__all__'







class TickerAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = TickerAlert
        fields = '__all__'
class TickerAlertSerializerWithScheduledData(serializers.ModelSerializer):
    scheduled_data=ScheduleSerializers()
    class Meta:
        model = TickerAlert
        fields = '__all__'

class TickerAlertSerializerWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    class Meta:
        model = TickerAlert
        fields = '__all__'

class RsvpAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = RsvpAlert
        fields = '__all__'


class RsvpAlertSerializerWithScheduleData(serializers.ModelSerializer):
    scheduled_data=ScheduleSerializers()
    class Meta:
        model = RsvpAlert
        fields = '__all__'

class RsvpAlertSerializerWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    class Meta:
        model = RsvpAlert
        fields = '__all__'
    
class ScreenSaverAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScreenSaverAlert
        fields = '__all__'

class ScreenSaverAlertSerializerWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    class Meta:
        model = ScreenSaverAlert
        fields = '__all__'




class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email','date_joined']


def convert_seconds_to_readable(seconds):
    if seconds>3600:
        hours=seconds//3600
        minutes=(seconds%3600)//60
        seconds=(seconds%3600)%60
        readable_time=str(hours)+' hours '+str(minutes)+' minutes '+str(int(seconds))+' seconds'
    
    elif seconds>60:
        minutes=seconds//60
        seconds=seconds%60
        readable_time=str(minutes)+' minutes '+str(int(seconds))+' seconds'
    
    else:
        readable_time=str(int(seconds))+' seconds'
    
    return readable_time
    

class SynchronizationSerializer(serializers.ModelSerializer):
    status=serializers.SerializerMethodField()
    def get_status(self,obj):
        if 'Running' in obj.status and obj.running_time:
            start_time=obj.running_time
            current_time=timezone.localtime(timezone.now())
            elapsed_seconds=(current_time-start_time).seconds
            elapsed_time=convert_seconds_to_readable(elapsed_seconds)
            return obj.status+' ,elapsed time: '+str(elapsed_time)
        else:
            return obj.status
            
    class Meta:
        model = Synchronization
        fields = '__all__'



class AD_Users_Serializer(serializers.ModelSerializer):
    unobtrusive_mode=serializers.SerializerMethodField()
    selected=serializers.BooleanField(default=False)
    online=serializers.SerializerMethodField()

    last_online_time=serializers.SerializerMethodField()

    def get_last_online_time(self,obj):
        last_online_time=ClientsList.objects.filter(logon_name=obj.username).values('last_online_time')
        if len(last_online_time)>0:
            last_online_time=last_online_time[0]['last_online_time']
        else:
            last_online_time=None
        return last_online_time


    def get_online(self,obj):
        last_online_time=ClientsList.objects.filter(logon_name=obj.username).values('last_online_time')
        if len(last_online_time)>0:
            last_online_time=last_online_time[0]['last_online_time']
        else:
            last_online_time=None
        if last_online_time:
            current_time=timezone.localtime(timezone.now())
            max_time=Settings.objects.filter(id=1).values_list('client_polling_interval',flat=True)[0]
            if max_time<240:
                max_time=240+240+5
            max_time=max_time+60
            if current_time-last_online_time<timedelta(seconds=max_time):
                return True
            else:
                return False

    def get_unobtrusive_mode(self,obj):
        if obj.unobtrusive_mode:
            return 'On'
        else:
            return 'Off'
    class Meta:
        model = AD_Users
        fields = [
            'id',
            'username',
            'domain',
            'display_name',
            'distinguished_name',
            'object_category',
            'member_of',
            'user_account_control',
            'email',
            'phone',
            'online',
            'client_version',
            'last_online_time',
            'reg_date',
            'play_sound',
            'selected_language_id',
            'unobtrusive_mode',
            'selected',
        ]

class  AD_Users_Only_Name_Serializer(serializers.ModelSerializer):
    class Meta:
        model = AD_Users
        fields = ['id','username','client_version']





class  AD_Users_Reports_Serializer(serializers.ModelSerializer):
    online=serializers.SerializerMethodField()
    last_online_time=serializers.SerializerMethodField()

    def get_last_online_time(self,obj):
        last_online_time=ClientsList.objects.filter(logon_name=obj.username).values('last_online_time')
        if len(last_online_time)>0:
            last_online_time=last_online_time[0]['last_online_time']
        else:
            last_online_time=None
        return last_online_time

    def get_online(self,obj):
        last_online_time=ClientsList.objects.filter(logon_name=obj.username).values('last_online_time')
        if len(last_online_time)>0:
            last_online_time=last_online_time[0]['last_online_time']
        else:
            last_online_time=None
        if last_online_time:
            current_time=timezone.localtime(timezone.now())
            # elapsed_seconds=(current_time-last_online_time).seconds
            max_time=Settings.objects.filter(id=1).values_list('client_polling_interval',flat=True)[0]
            if max_time<240:
                max_time=240+240+5
            max_time=max_time+60
            if current_time-last_online_time<timedelta(seconds=max_time):
                return True
            else:
                return False
    class Meta:
        model = AD_Users
        fields = ['id','username','online','last_online_time','reg_date']

class AD_Users_SerializerForAddUsersToAlertPage(serializers.ModelSerializer):
    name=serializers.CharField(source='username')
    type=serializers.CharField(default='User')
    selected=serializers.BooleanField(default=False)

    online=serializers.SerializerMethodField()

    def get_online(self,obj):
        last_online_time=ClientsList.objects.filter(logon_name=obj.username).values('last_online_time')
        if len(last_online_time)>0:
            last_online_time=last_online_time[0]['last_online_time']
        else:
            last_online_time=None
        if last_online_time:
            current_time=timezone.localtime(timezone.now())
            # elapsed_seconds=(current_time-last_online_time).seconds
            max_time=Settings.objects.filter(id=1).values_list('client_polling_interval',flat=True)[0]
            if max_time<240:
                max_time=240+240+5
            max_time=max_time+60
            if current_time-last_online_time<timedelta(seconds=max_time):
                return True
            else:
                return False

    class Meta:
        model = AD_Users
        fields = ['name','type','display_name','domain','online','email','phone','selected']
        
        
class Local_Users_SerializerForAddUsersToAlertPage(serializers.ModelSerializer):
    name=serializers.CharField(source='username')
    display_name=serializers.CharField(source='username')
    domain=serializers.CharField(default='Local')
    type=serializers.CharField(default='User')
    selected=serializers.BooleanField(default=False)
    online=serializers.SerializerMethodField()
    email=serializers.CharField(default='')
    phone=serializers.CharField(default='')
    
    def get_online(self,obj):
        last_online_time=ClientsList.objects.filter(logon_name=obj.username).values('last_online_time')
        if len(last_online_time)>0:
            last_online_time=last_online_time[0]['last_online_time']
        else:
            last_online_time=None
        if last_online_time:
            current_time=timezone.localtime(timezone.now())
            # elapsed_seconds=(current_time-last_online_time).seconds
            max_time=Settings.objects.filter(id=1).values_list('client_polling_interval',flat=True)[0]
            if max_time<240:
                max_time=240+240+5
            max_time=max_time+60
            if current_time-last_online_time<timedelta(seconds=max_time):
                return True
            else:
                return False
    
    class Meta:
        model = Local_Users
        fields = ['name','type','display_name','domain','online','email','phone','selected']
    

class AD_OU_SerializerForAddUsersToAlertPage(serializers.ModelSerializer):
    name=serializers.CharField(source='ou_name')
    type=serializers.CharField(default='OU')
    display_name=serializers.CharField(default='')
    online=serializers.CharField(default='')
    unregistered=serializers.BooleanField(default=False)
    selected=serializers.BooleanField(default=False)
    class Meta:
        model = AD_OU
        fields = ['name','type','display_name','domain','online','unregistered','selected','distinguished_name']


class Local_OU_SerializerForAddUsersToAlertPage(serializers.ModelSerializer):
    type=serializers.CharField(default='OU')
    display_name=serializers.CharField(default='')
    online=serializers.CharField(default='')
    unregistered=serializers.BooleanField(default=False)
    selected=serializers.BooleanField(default=False)
    domain=serializers.CharField(default='Local')
    distinguished_name=serializers.CharField(default='')
    class Meta:
        model = Local_OU
        fields = ['name','type','display_name','domain','online','unregistered','selected','distinguished_name']


class AD_UsersSerializersForAlertStats(serializers.ModelSerializer):
    type=serializers.SerializerMethodField()
    online=serializers.SerializerMethodField()

    def get_online(self,obj):
        last_online_time=ClientsList.objects.filter(logon_name=obj.username).values('last_online_time')
        if len(last_online_time)>0:
            last_online_time=last_online_time[0]['last_online_time']
        else:
            last_online_time=None
        if last_online_time:
            current_time=timezone.localtime(timezone.now())
            # elapsed_seconds=(current_time-last_online_time).seconds
            max_time=Settings.objects.filter(id=1).values_list('client_polling_interval',flat=True)[0]
            if max_time<240:
                max_time=240+240+5
            max_time=max_time+60
            if current_time-last_online_time<timedelta(seconds=max_time):
                return True
            else:
                return False

    def get_type(self,obj):
        if 'CN=Computer' in obj.object_category:
            return 'Computer'
        else:
            return 'User' 
    class Meta:
        model = AD_Users
        fields = ['username','display_name','domain','online','type']

class AD_Groups_Serializer(serializers.ModelSerializer):
    selected=serializers.BooleanField(default=False)
    class Meta:
        model = AD_Groups
        fields = '__all__'

class AD_Groups_SerializerForAddUsersToAlertPage(serializers.ModelSerializer):
    name=serializers.CharField(source='group_name')
    type=serializers.CharField(default='Group')
    display_name=serializers.CharField(default='')
    online=serializers.CharField(default='')
    unregistered=serializers.BooleanField(default=False)
    selected=serializers.BooleanField(default=False)
    class Meta:
        model = AD_Groups
        fields = ['name','type','display_name','domain','online','unregistered','selected','distinguished_name']


class Local_Groups_SerializerForAddUsersToAlertPage(serializers.ModelSerializer):
    type=serializers.CharField(default='Group')
    display_name=serializers.CharField(default='')
    online=serializers.CharField(default='')
    unregistered=serializers.BooleanField(default=False)
    selected=serializers.BooleanField(default=False)
    domain=serializers.CharField(default='Local')
    distinguished_name=serializers.CharField(default='')
    class Meta:
        model = Local_Groups
        fields = ['name','type','display_name','domain','online','unregistered','selected','distinguished_name']


class AD_ComputerUsers_SerializerForAddUsersToAlertPage(serializers.ModelSerializer):
    name=serializers.CharField(source='display_name')
    type=serializers.CharField(default='Computer')
    display_name=serializers.CharField(default='')
    unregistered=serializers.BooleanField(default=False)
    selected=serializers.BooleanField(default=False)

    online=serializers.SerializerMethodField()

    def get_online(self,obj):
        last_online_time=ClientsList.objects.filter(logon_name=obj.username).values('last_online_time')
        if len(last_online_time)>0:
            last_online_time=last_online_time[0]['last_online_time']
        else:
            last_online_time=None
        if last_online_time:
            current_time=timezone.localtime(timezone.now())
            # elapsed_seconds=(current_time-last_online_time).seconds
            max_time=Settings.objects.filter(id=1).values_list('client_polling_interval',flat=True)[0]
            if max_time<240:
                max_time=240+240+5
            max_time=max_time+60
            if current_time-last_online_time<timedelta(seconds=max_time):
                return True
            else:
                return False

    class Meta:
        model = AD_Users
        fields = ['name','type','display_name','domain','online','email','phone','unregistered','selected']


class AD_OU_Serializer(serializers.ModelSerializer):
    class Meta:
        model = AD_OU
        fields = '__all__'



#dynamic skin code
# class AlertSkinsSerializerWithUser(serializers.ModelSerializer):
#     created_by=UserSerializer()
#     selected=serializers.BooleanField(default=False)
#     class Meta:
#         model = AlertSkins
#         fields = [
#                 'id',
#                 'name',
#                 'border_thickness',
#                 'border_color',
#                 'team_image_boolean',
#                 'team_image',
#                 'team_image_align',
#                 'header_custom_message',
#                 'header_custom_message_font_color',
#                 'header_background_color',
#                 'alert_background_color',
#                 'alert_background_image',
#                 'show_alert_title',
#                 'show_alert_footer',
#                 'footer_align',
#                 'footer_background_image',
#                 'alternate_footer_image',
#                 'footer_font_size',
#                 'footer_background_color',
#                 'footer_text_color',
#                 'footer_text',
#                 'new_logo',
#                 'new_footer_image',
#                 'created_by',
#                 'created_at',
#                 'updated_at',
#                 'selected'
#                 ]
class AlertSkinsSerializerWithUser(serializers.ModelSerializer):
    created_by=UserSerializer()
    selected=serializers.BooleanField(default=False)
    class Meta:
        model = AlertSkins
        fields = [
                'id',
                'manual_footer',
                'name',
                'header_bar_height',
                'footer_text',
                'show_alert_title',
                'created_at',
                'footer_text_color',
                'header_background_color',
                'show_header_logo',
                'created_by',
                'header_custom_message',
                'new_footer_image',
                'alert_background_image',
                'footer_background_color',
                'header_text_color',
                'header_logo_height',
                'alternate_footer_image',
                'footer_logo_height',
                'team_image_boolean',
                'header_custom_message_font_color',
                'border_thickness',
                'info_logo',
                'footer_bar_height',
                'alert_background_color',
                'show_footer_logo',
                'team_image_align',
                'new_logo',
                'border_color',
                'footer_background_image',
                'updated_at',
                'header_logo_width',
                'footer_logo_width',
                'footer_font_size',
                'footer_align',
                'team_image',
                'show_alert_footer',
                'enable_custom_header_width',
                'enable_custom_header_height',
                'enable_custom_footer_width',
                'enable_custom_footer_height',
                'enable_ticker_custom_header_width',
                'enable_ticker_custom_header_height',
                'enable_ticker_custom_width',
                'enable_ticker_custom_height',
                'body_text_color',
                'selected',
                'ticker_border_thickness',
                'ticker_border_color',
                'ticker_header_logo',
                'ticker_background_color',
                'ticker_body_text_color',
                'skin_type',
                'footer_image'
                ]


class ScreenSaverAlertSerializerWithUser(serializers.ModelSerializer):
    sent_by=UserSerializer()
    class Meta:
        model = ScreenSaverAlert
        fields = '__all__'


class WallpaperAlertSerializerWithUser(serializers.ModelSerializer):
    sent_by=UserSerializer()
    class Meta:
        model = WallpaperAlert
        fields = '__all__'



class WallpaperAlertSerializerForDasboard(serializers.ModelSerializer):
    scheduled=serializers.SerializerMethodField()
    sender=serializers.CharField(source='sent_by.username')

    def get_scheduled(self,obj):
        if obj.scheduled:
            return 'Yes'
        else:
            return 'No'
    
    class Meta:
        model = WallpaperAlert
        fields = [
            'id',
            'name','approved_status',
            'created_date',
            'status',
            'scheduled',
            'sender',
        ]


class LockscreenAlertSerializerForDasboard(serializers.ModelSerializer):
    scheduled=serializers.SerializerMethodField()
    sender=serializers.CharField(source='sent_by.username')

    def get_scheduled(self,obj):
        if obj.scheduled:
            return 'Yes'
        else:
            return 'No'
    
    class Meta:
        model = LockscreenAlert
        fields = [
            'id',
            'name',
            'approved_status',
            'created_date',
            'status',
            'scheduled',
            'sender',
        ]

class ScreenSaverAlertSerializerForDasboard(serializers.ModelSerializer):
    scheduled=serializers.SerializerMethodField()
    sender=serializers.CharField(source='sent_by.username')

    def get_scheduled(self,obj):
        if obj.scheduled:
            return 'Yes'
        else:
            return 'No'
    
    class Meta:
        model = ScreenSaverAlert
        fields = [
            'id',
            'name','approved_status',
            'created_date',
            'status',
            'scheduled',
            'sender',
            'content_type'
        ]


class WallpaperAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = WallpaperAlert
        fields = '__all__'


class WallpaperAlertSerializerWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    class Meta:
        model = WallpaperAlert
        fields = '__all__'
        


class LockscreenAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = LockscreenAlert
        fields = '__all__'

class LockscreenAlertSerializerWithUser(serializers.ModelSerializer):
    sent_by=UserSerializer()
    class Meta:
        model = LockscreenAlert
        fields = '__all__'

class LockscreenAlertSerializerWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    class Meta:
        model = LockscreenAlert
        fields = '__all__'

class VideoAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = VideoAlert
        fields='__all__'

class VideoAlertSerializerWithScheduledData(serializers.ModelSerializer):
    scheduled_data=ScheduleSerializers()
    class Meta:
        model = VideoAlert
        fields='__all__'

class VideoAlertSkinSerializer(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    class Meta:
        model = VideoAlert
        exclude=['html']
        


class AlertsDataBaseSerializer(serializers.ModelSerializer):
    created_date=serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S",read_only=True)
    class Meta:
        model = AlertsDataBase
        fields='__all__'

class AlertDatabaseApprovalSerializers(serializers.ModelSerializer):
    sent_by=serializers.SerializerMethodField()

    def get_sent_by(self,obj):
        return obj.sent_by.username
    class Meta:
        model = AlertsDataBase
        fields = ['id','alert_type','name','sent_by','created_date','approved_status']

class AlertListWidgetDashboardSerializers(serializers.ModelSerializer):
    class Meta:
        model = AlertsDataBase
        fields = ['id','name','created_date','alert_type']

class AlertListReportsSerializers(serializers.ModelSerializer):
    created_date=serializers.SerializerMethodField()
    sent_date=serializers.DateTimeField(source='created_date')
    sent_by=serializers.CharField(source='sent_by.username')
    recipients=serializers.SerializerMethodField()
    open_ratio=serializers.SerializerMethodField()


    def get_recipients(self,obj):
        if obj.broadcast:
            return 'Broadcast'
        else:
            return 'Click to view'

    def get_open_ratio(self,obj):
        try:
            if obj.broadcast:
                users_list=AD_Users.objects.all()
                displayed_users=obj.displayed_users_list

                if displayed_users=='':
                    displayed_users=[]
                else:
                    displayed_users=displayed_users.split(',')

                if len(displayed_users)==0:
                    return '0%'
                ratio=len(displayed_users)/len(users_list)
                ratio=round(ratio*100,2)
                return str(ratio)+'%'
            else:
                users_list=obj.eligible_users_list
                displayed_users=obj.displayed_users_list
                if users_list=='':
                    users_list=[]
                else:
                    users_list=users_list.split(',')

                if displayed_users=='':
                    displayed_users=[]
                else:
                    displayed_users=displayed_users.split(',')
                if len(displayed_users)==0:
                    return '0%'
                ratio=len(displayed_users)/len(users_list)
                ratio=round(ratio*100,2)
                return str(ratio)+'%'
        except Exception as e:
            
            data={
                'error':str(e),
                'line':sys.exc_info()[-1].tb_lineno
            }
            return str(data)
            



    def get_created_date(self,obj):
        alert_type=obj.alert_type
        if alert_type=='PopupAlert':
            return obj.popup_alert.created_at
        elif alert_type=='TickerAlert':
            return obj.ticker_alert.created_at
        elif alert_type=='RsvpAlert':
            return obj.rsvp_alert.created_at
        elif alert_type=='SurveyAlert':
            return obj.survey_alert.created_at
    class Meta:
        model = AlertsDataBase
        fields = ['id','alert_type','name','created_date','sent_date','sent_by','recipients','open_ratio']

class WalpaperApprovalSerializers(serializers.ModelSerializer):
    class Meta:
        model = WallpaperAlert
        fields = ['id','alert_type','name','sent_by','created_date','approved_status']

class LockScreenApprovalSerializers(serializers.ModelSerializer):
    class Meta:
        model = LockscreenAlert
        fields = ['id','alert_type','name','sent_by','created_date','approved_status']

class ScreenSaverApprovalSerializers(serializers.ModelSerializer):
    class Meta:
        model = ScreenSaverAlert
        fields = ['id','alert_type','name','content_type','sent_by','created_date','approved_status']


class AlertDatabaseRejectedSerializers(serializers.ModelSerializer):
    class Meta:
        model = AlertsDataBase
        fields = ['id','alert_type','name','approved_message']


class WallpaperRejectedSerializers(serializers.ModelSerializer):
    class Meta:
        model = WallpaperAlert
        fields = ['id','alert_type','name','approved_message']


class LockScreenRejectedSerializers(serializers.ModelSerializer):

    class Meta:
        model = LockscreenAlert
        fields = ['id','alert_type','name','approved_message']


class ScreenSaverRejectedSerializers(serializers.ModelSerializer):
    class Meta:
        model = ScreenSaverAlert
        fields = ['id','alert_type','name','approved_message']


class SurveySerializersWithoutHtml(serializers.ModelSerializer):
    class Meta:
        model = Survey
        exclude=['html']


class SurveySerializersWithoutHtmlWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    class Meta:
        model = Survey
        exclude=['html']

## to retrieve alert details with main alert
class AlertsDataBaseSerializerRetrieve(serializers.ModelSerializer):
    popup_alert=PopupAlertSerializerWithScheduledData()
    ticker_alert=TickerAlertSerializerWithScheduledData()
    rsvp_alert=RsvpAlertSerializerWithScheduleData()
    video_alert=VideoAlertSerializerWithScheduledData()
    survey_alert=SurveySerializersWithoutHtml()
    class Meta:
        model = AlertsDataBase
        fields='__all__'
class PopupAlertSerializerWitoutHtml(serializers.ModelSerializer):
    class Meta:
        model = PopupAlert
        fields=['name','body','body_text','high_priority','acknowledgement_required','unobtrusive','self_distructive','auto_close','auto_close_time','alert_type','allow_manual_close','lifetime_given','lifetime','lifetime_option','add_print_button','allow_feedback','scheduled_data','reminder','reminder_time_list','width','height','position','resizable','fullscreen','device_type','skin','created_at','updated_at',]


class PopupAlertSerializerWitoutHtmlOnlyHtmlPart(serializers.ModelSerializer):
    class Meta:
        model = PopupAlert
        fields=['name','body','body_text']



class PopupAlertSerializerWitoutHtmlForDasboard(serializers.ModelSerializer):
    class Meta:
        model = PopupAlert
        fields=['high_priority','acknowledgement_required','unobtrusive','self_distructive','auto_close','auto_close_time','alert_type','allow_manual_close','lifetime_given','lifetime','lifetime_option','add_print_button','allow_feedback','scheduled_data','reminder','reminder_time_list','width','height','position','resizable','fullscreen','device_type','skin','created_at','updated_at',]

class PopupAlertSerializerWitoutHtmlWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    class Meta:
        model = PopupAlert
        fields=['name','body','body_text','high_priority','acknowledgement_required','unobtrusive','self_distructive','auto_close','auto_close_time','alert_type','allow_manual_close','lifetime_given','lifetime','lifetime_option','add_print_button','allow_feedback','scheduled_data','reminder','reminder_time_list','width','height','position','resizable','fullscreen','device_type','skin','created_at','updated_at',]

class PopupAlertDraftSerializerWitoutHtmlWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    status=serializers.CharField(default='Draft')
    scheduled_data=ScheduleSerializers()
    created_by=UserSerializer()
    class Meta:
        model = PopupAlert
        fields=['id','name','body','body_text','status','high_priority','acknowledgement_required','unobtrusive','self_distructive','auto_close','auto_close_time','alert_type','allow_manual_close','lifetime_given','lifetime','lifetime_option','add_print_button','allow_feedback','scheduled_data','reminder','reminder_time_list','width','height','position','resizable','fullscreen','device_type','skin','email_alert','sms_alert','call_alert','teams_alert','created_at','updated_at','created_by']


class VideoAlertDraftSerializerWitoutHtmlWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    status=serializers.CharField(default='Draft')
    scheduled_data=ScheduleSerializers()
    created_by=UserSerializer()
    class Meta:
        model = VideoAlert
        fields=[
            'id',
            'name',
            'body',
            'i_frame',
            'body_text',
            'mute',
            'video_url',
            'controls',
            'loop',
            'autoplay',
            'high_priority',
            'self_distructive',
            'acknowledgement_required',
            'auto_close',
            'auto_close_time',
            'allow_manual_close',
            'lifetime_given',
            'lifetime',
            'status',
            'lifetime_option',
            'scheduled_data',
            'fullscreen',
            'width',
            'height',
            'position',
            'resizable',
            'draft',
            'skin',
            'alert_type',
            'created_by',
            'created_at',
            'updated_at',
        ]

class PopupAlertDraftSerializerWitoutHtmlBodyWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    status=serializers.CharField(default='Draft')
    scheduled_data=ScheduleSerializers()
    created_by=UserSerializer()
    class Meta:
        model = PopupAlert
        fields=['id','name','body_text','status','high_priority','acknowledgement_required','unobtrusive','self_distructive','auto_close','auto_close_time','alert_type','allow_manual_close','lifetime_given','lifetime','lifetime_option','add_print_button','allow_feedback','scheduled_data','reminder','reminder_time_list','width','height','position','resizable','fullscreen','device_type','skin','email_alert','sms_alert','call_alert','teams_alert','created_at','updated_at','created_by']


class TickerAlertSerializerWitoutHtml(serializers.ModelSerializer):
    class Meta:
        model = TickerAlert
        fields=['name','body','body_text','high_priority','acknowledgement_required','unobtrusive','self_distructive','auto_close','auto_close_time','alert_type','allow_manual_close','lifetime_given','lifetime','lifetime_option','speed','allow_feedback','scheduled_data','reminder','reminder_time_list','position','device_type','skin','created_at','updated_at',
        ]


class TickerAlertSerializerWitoutHtmlOnlyHtmlPart(serializers.ModelSerializer):
    class Meta:
        model = TickerAlert
        fields=['name','body','body_text'
        ]


class TickerAlertSerializerWitoutHtmlForDasboard(serializers.ModelSerializer):
    class Meta:
        model = TickerAlert
        fields=['high_priority','acknowledgement_required','unobtrusive','self_distructive','auto_close','auto_close_time','alert_type','allow_manual_close','lifetime_given','lifetime','lifetime_option','speed','allow_feedback','scheduled_data','reminder','reminder_time_list','position','device_type','skin','created_at','updated_at',
        ]

class TickerAlertSerializerWitoutHtmlWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    class Meta:
        model = TickerAlert
        fields=['name','body','body_text','html','high_priority','acknowledgement_required','unobtrusive','self_distructive','auto_close','auto_close_time','alert_type','allow_manual_close','lifetime_given','lifetime','lifetime_option','speed','allow_feedback','scheduled_data','reminder','reminder_time_list','position','device_type','skin','created_at','updated_at',
        ]

class TickerAlertDraftSerializerWitoutHtmlWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    status=serializers.CharField(default='Draft')
    scheduled_data=ScheduleSerializers()
    created_by=UserSerializer()
    class Meta:
        model = TickerAlert
        fields=['id','name','body','body_text','status','html','high_priority','acknowledgement_required','unobtrusive','self_distructive','auto_close','auto_close_time','alert_type','allow_manual_close','lifetime_given','lifetime','lifetime_option','speed','allow_feedback','scheduled_data','reminder','reminder_time_list','position','device_type','skin','email_alert','sms_alert','call_alert','teams_alert','created_at','updated_at',
        'created_by']
class TickerAlertDraftSerializerWitoutHtmlBodyWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    status=serializers.CharField(default='Draft')
    scheduled_data=ScheduleSerializers()
    created_by=UserSerializer()
    class Meta:
        model = TickerAlert
        fields=['id','name','body_text','status','html','high_priority','acknowledgement_required','unobtrusive','self_distructive','auto_close','auto_close_time','alert_type','allow_manual_close','lifetime_given','lifetime','lifetime_option','speed','allow_feedback','scheduled_data','reminder','reminder_time_list','position','device_type','skin','email_alert','sms_alert','call_alert','teams_alert','created_at','updated_at',
        'created_by']


class RsvpAlertSerializerWitoutHtml(serializers.ModelSerializer):
    class Meta:
        model = RsvpAlert
        fields=[ 
            'name',
            'body',
            'body_text',
            # 'html',
            'high_priority',
            'self_distructive',
            'auto_close',
            'auto_close_time',
            'lifetime_given',
            'lifetime',
            'alert_type',
            'lifetime_option',
            'allow_feedback',
            'height',
            'width',
            'position',
            'resizable',
            'fullscreen',
            'question_1',
            'question1_option_1',
            'question1_option_2',
            'question_2_selected',
            'question_2',
            'scheduled_data',
            'skin',
            'device_type',
            'created_at',
            'updated_at',
        ]


class RsvpAlertSerializerWitoutHtmlonlyhtmlpart(serializers.ModelSerializer):
    class Meta:
        model = RsvpAlert
        fields=[ 
            'name',
            'body',
            'body_text',
            # 'html',
            # 'high_priority',
            # 'self_distructive',
            # 'auto_close',
            # 'auto_close_time',
            # 'lifetime_given',
            # 'lifetime',
            'alert_type',
            # 'lifetime_option',
            'allow_feedback',
            'height',
            'width',
            # 'position',
            'resizable',
            'fullscreen',
            'question_1',
            'question1_option_1',
            'question1_option_2',
            'question_2_selected',
            'question_2',
            # 'scheduled_data',
            # 'skin',
            # 'device_type',
            # 'created_at',
            # 'updated_at',
        ]


class SurveyAlertSerializerWitoutHtmlonlyhtmlpart(serializers.ModelSerializer):
    class Meta:
        model = Survey
        fields=[ 
            'title',
            'type',
            'name',
            # 'html',
            'allow_to_close',
            'anonymous_survey',
            'alert_type',
            'questions',
            'lifetime_boolean',
            'lifetime',
            'lifetime_choice',
            'scheduled',
            'schedule_start_date',
            'schedule_end_date',
            'skin',
            'width',
            'height',
            'template',
            'fullscreen_or_size',
            'resizable',
            'position',
            # 'created_by',
            # 'created_date',
            # 'updated_date',
        ]

class VideoAlertSerializerWitoutHtml(serializers.ModelSerializer):
    class Meta:
        model = VideoAlert
        exclude=['html']

class RsvpAlertSerializerWitoutHtmlForDashboard(serializers.ModelSerializer):
    class Meta:
        model = RsvpAlert
        fields=[ 
            # 'title',
            # 'name',
            # 'body',
            # 'body_text',
            # 'html',
            'high_priority',
            'self_distructive',
            'auto_close',
            'auto_close_time',
            'lifetime_given',
            'lifetime',
            'alert_type',
            'lifetime_option',
            'allow_feedback',
            'height',
            'width',
            'position',
            'resizable',
            'fullscreen',
            'question_1',
            'question1_option_1',
            'question1_option_2',
            'question_2_selected',
            'question_2',
            'scheduled_data',
            'skin',
            'device_type',
            'created_at',
            'updated_at',
        ]


class RsvpAlertSerializerWitoutHtmlWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    class Meta:
        model = RsvpAlert
        fields=[ 
            'name',
            'body',
            'body_text',
            'html',
            'high_priority',
            'self_distructive',
            'auto_close',
            'auto_close_time',
            'lifetime_given',
            'lifetime',
            'alert_type',
            'lifetime_option',
            'allow_feedback',
            'height',
            'width',
            'position',
            'resizable',
            'fullscreen',
            'question_1',
            'question1_option_1',
            'question1_option_2',
            'question_2_selected',
            'question_2',
            'scheduled_data',
            'skin',
            'device_type',
            'created_at',
            'updated_at',
        ]

class RsvpAlertDraftSerializerWitoutHtmlWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    status=serializers.CharField(default='Draft')
    scheduled_data=ScheduleSerializers()
    created_by=UserSerializer()
    class Meta:
        model = RsvpAlert
        fields=[ 
            'id',
            'name',
            'body',
            'body_text',
            'status',
            'html',
            'high_priority',
            'self_distructive',
            'auto_close',
            'auto_close_time',
            'lifetime_given',
            'lifetime',
            'alert_type',
            'lifetime_option',
            'allow_feedback',
            'height',
            'width',
            'position',
            'resizable',
            'fullscreen',
            'question_1',
            'question1_option_1',
            'question1_option_2',
            'question_2_selected',
            'question_2',
            'scheduled_data',
            'skin',
            'device_type',
            'created_at',
            'created_by',
            'updated_at',
        ]
class RsvpAlertDraftSerializerWitoutHtmlBodyWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    status=serializers.CharField(default='Draft')
    scheduled_data=ScheduleSerializers()
    created_by=UserSerializer()
    class Meta:
        model = RsvpAlert
        fields=[ 
            'id',
            'name',
            'body_text',
            'status',
            'html',
            'high_priority',
            'self_distructive',
            'auto_close',
            'auto_close_time',
            'lifetime_given',
            'lifetime',
            'alert_type',
            'lifetime_option',
            'allow_feedback',
            'height',
            'width',
            'position',
            'resizable',
            'fullscreen',
            'question_1',
            'question1_option_1',
            'question1_option_2',
            'question_2_selected',
            'question_2',
            'scheduled_data',
            'skin',
            'device_type',
            'created_at',
            'created_by',
            'updated_at',
        ]


class VideoAlertDraftSerializerWitoutHtmlBodyWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    status=serializers.CharField(default='Draft')
    scheduled_data=ScheduleSerializers()
    created_by=UserSerializer()
    class Meta:
        model = VideoAlert
        fields=[ 
            'id',
            'name',
            'body',
            'i_frame',
            'body_text',
            'html',
            'mute',
            'video_url',
            'controls',
            'loop',
            'autoplay',
            'high_priority',
            'self_distructive',
            'acknowledgement_required',
            'auto_close',
            'auto_close_time',
            'allow_manual_close',
            'lifetime_given',
            'lifetime',
            'lifetime_option',
            'scheduled_data',
            'fullscreen',
            'width',
            'height',
            'status',
            'position',
            'resizable',
            'draft',
            'skin',
            'alert_type',
            'created_by',
            'created_at',
            'updated_at',
        ]

## for listing of alerts in sent page for popup,rsvp,ticker
class AlertsDataBaseSerializerForDashboard(serializers.ModelSerializer):
    scheduled=serializers.SerializerMethodField()
    like_count=serializers.SerializerMethodField()
    skin_id=serializers.SerializerMethodField()
    popup_alert=PopupAlertSerializerWitoutHtmlForDasboard()
    ticker_alert=TickerAlertSerializerWitoutHtmlForDasboard()
    rsvp_alert=RsvpAlertSerializerWitoutHtmlForDashboard()
    is_parent=serializers.SerializerMethodField()
    sent_by=serializers.CharField(source='sent_by.username')

    def get_is_parent(self,obj):
        if obj.alert_type=='PopupAlert':
            if obj.popup_alert==None:
                return False
            if obj.popup_alert.scheduled_data==None:
                return False
            if obj.popup_alert.scheduled_data.enabled:
                if obj.popup_alert.scheduled_data.schedule_choice != 'once':
                    return True
                else:
                    return False
            else:
                return False
            
        elif obj.alert_type=='TickerAlert':
            if obj.ticker_alert==None:
                return False
            if  obj.ticker_alert.scheduled_data==None:
                return False
            if obj.ticker_alert.scheduled_data.enabled:
                if obj.ticker_alert.scheduled_data.schedule_choice != 'once':
                    return True
                else:
                    return False
            else:
                return False
            
        elif obj.alert_type=='RsvpAlert':
            if obj.rsvp_alert==None:
                return False
            if obj.rsvp_alert.scheduled_data==None:
                return False
            if obj.rsvp_alert.scheduled_data.enabled:
                if obj.rsvp_alert.scheduled_data.schedule_choice != 'once':
                    return True
                else:
                    return False
            else:
                return False
            


    def get_skin_id(self,obj):
        if obj.alert_type=='PopupAlert':
            if obj.popup_alert==None:
                return None
            return AlertSkinsSerializer(obj.popup_alert.skin, context={'request': self.context['request']}).data
        elif obj.alert_type=='TickerAlert':
            if obj.ticker_alert==None:
                return None
            return AlertSkinsSerializer(obj.ticker_alert.skin, context={'request': self.context['request']}).data
        elif obj.alert_type=='RsvpAlert':
            if obj.rsvp_alert==None:
                return None
            return AlertSkinsSerializer(obj.rsvp_alert.skin, context={'request': self.context['request']}).data

    def get_scheduled(self,obj):
        try:
            if obj.alert_type=='PopupAlert':
                if obj.popup_alert==None:
                    return None
                if obj.popup_alert.scheduled_data== None:
                    return 'No'
                if obj.popup_alert.scheduled_data.enabled:
                    return 'Yes'
                else:
                    return 'No'
            elif obj.alert_type=='TickerAlert':
                if obj.ticker_alert==None:
                    return None
                if obj.ticker_alert.scheduled_data== None:
                    return 'No'
                if obj.ticker_alert.scheduled_data.enabled:
                    return 'Yes'
                else:
                    return 'No'
            elif obj.alert_type=='RsvpAlert':
                if obj.rsvp_alert==None:
                    return None
                if obj.rsvp_alert.scheduled_data== None:
                    return 'No'
                if obj.rsvp_alert.scheduled_data.enabled:
                    return 'Yes'
                else:
                    return 'No'
            elif obj.alert_type=='SurveyAlert':
                if obj.survey_alert==None:
                    return None
                if obj.survey_alert.scheduled_data== None:
                    return 'No'
                if obj.survey_alert.scheduled:
                    return 'Yes'
                else:
                    return 'No'
        except:
            return 'No'
            

        
    def get_like_count(self,obj):
        if obj.alert_type=='PopupAlert':
            if obj.popup_alert==None:
                return None
            if obj.popup_alert.allow_feedback:
                ls=obj.liked_users_list.split(',')
                if '' in ls:
                    ls.remove('')
                return len(ls)
            else:
                return 'Not Rated'
        elif obj.alert_type=='TickerAlert':
            if obj.ticker_alert==None:
                return None
            if obj.ticker_alert.allow_feedback:
                ls=obj.liked_users_list.split(',')
                if '' in ls:
                    ls.remove('')
                return len(ls)
            else:
                return 'Not Rated'
        elif obj.alert_type=='RsvpAlert':
            if obj.rsvp_alert==None:
                return None
            if obj.rsvp_alert.allow_feedback:
                ls=obj.liked_users_list.split(',')
                if '' in ls:
                    ls.remove('')
                return len(ls)
            else:
                return 'Not Rated'
        elif obj.alert_type=='SurveyAlert':
            return 'Not Rated'
        
        
    class Meta:
        model = AlertsDataBase
        fields = ['id','alert_type','name','created_date','skin_id','status','approved_status','scheduled','is_parent','sent_by','like_count','popup_alert','ticker_alert','rsvp_alert']



class AlertsDataBaseSerializerForDashboardForPreview(serializers.ModelSerializer):
    # scheduled=serializers.SerializerMethodField()
    # like_count=serializers.SerializerMethodField()
    skin_id=serializers.SerializerMethodField()
    popup_alert=PopupAlertSerializerWitoutHtmlOnlyHtmlPart()
    ticker_alert=TickerAlertSerializerWitoutHtmlOnlyHtmlPart()
    rsvp_alert=RsvpAlertSerializerWitoutHtmlonlyhtmlpart()
    survey_alert=SurveyAlertSerializerWitoutHtmlonlyhtmlpart()
    video_alert=VideoAlertSerializer()
    # is_parent=serializers.SerializerMethodField()
    # sent_by=serializers.CharField(source='sent_by.username')

    # def get_is_parent(self,obj):
    #     if obj.alert_type=='PopupAlert':
    #         if obj.popup_alert.scheduled_data==None:
    #             return False
    #         if obj.popup_alert.scheduled_data.enabled:
    #             if obj.popup_alert.scheduled_data.schedule_choice != 'once':
    #                 return True
    #             else:
    #                 return False
    #         else:
    #             return False
            
    #     elif obj.alert_type=='TickerAlert':
    #         if  obj.ticker_alert.scheduled_data==None:
    #             return False
    #         if obj.ticker_alert.scheduled_data.enabled:
    #             if obj.ticker_alert.scheduled_data.schedule_choice != 'once':
    #                 return True
    #             else:
    #                 return False
    #         else:
    #             return False
            
    #     elif obj.alert_type=='RsvpAlert':
    #         if obj.rsvp_alert.scheduled_data==None:
    #             return False
    #         if obj.rsvp_alert.scheduled_data.enabled:
    #             if obj.rsvp_alert.scheduled_data.schedule_choice != 'once':
    #                 return True
    #             else:
    #                 return False
    #         else:
    #             return False
            


    def get_skin_id(self,obj):
        if obj.alert_type=='PopupAlert':
            return AlertSkinsSerializer(obj.popup_alert.skin, context={'request': self.context['request']}).data
        elif obj.alert_type=='TickerAlert':
            return AlertSkinsSerializer(obj.ticker_alert.skin, context={'request': self.context['request']}).data
        elif obj.alert_type=='RsvpAlert':
            return AlertSkinsSerializer(obj.rsvp_alert.skin, context={'request': self.context['request']}).data
        elif obj.alert_type=='VideoAlert':
            return AlertSkinsSerializer(obj.video_alert.skin, context={'request': self.context['request']}).data
        elif obj.alert_type=='SurveyAlert':
            return AlertSkinsSerializer(obj.survey_alert.skin, context={'request': self.context['request']}).data

    # def get_scheduled(self,obj):
    #     try:
    #         if obj.alert_type=='PopupAlert':
    #             if obj.popup_alert.scheduled_data== None:
    #                 return 'No'
    #             if obj.popup_alert.scheduled_data.enabled:
    #                 return 'Yes'
    #             else:
    #                 return 'No'
    #         elif obj.alert_type=='TickerAlert':
    #             if obj.ticker_alert.scheduled_data== None:
    #                 return 'No'
    #             if obj.ticker_alert.scheduled_data.enabled:
    #                 return 'Yes'
    #             else:
    #                 return 'No'
    #         elif obj.alert_type=='RsvpAlert':
    #             if obj.rsvp_alert.scheduled_data== None:
    #                 return 'No'
    #             if obj.rsvp_alert.scheduled_data.enabled:
    #                 return 'Yes'
    #             else:
    #                 return 'No'
    #         elif obj.alert_type=='SurveyAlert':
    #             if obj.survey_alert.scheduled_data== None:
    #                 return 'No'
    #             if obj.survey_alert.scheduled:
    #                 return 'Yes'
    #             else:
    #                 return 'No'
    #     except:
    #         return 'No'
            

        
    # def get_like_count(self,obj):
    #     if obj.alert_type=='PopupAlert':
    #         if obj.popup_alert.allow_feedback:
    #             ls=obj.liked_users_list.split(',')
    #             if '' in ls:
    #                 ls.remove('')
    #             return len(ls)
    #         else:
    #             return 'Not Rated'
    #     elif obj.alert_type=='TickerAlert':
    #         if obj.ticker_alert.allow_feedback:
    #             ls=obj.liked_users_list.split(',')
    #             if '' in ls:
    #                 ls.remove('')
    #             return len(ls)
    #         else:
    #             return 'Not Rated'
    #     elif obj.alert_type=='RsvpAlert':
    #         if obj.rsvp_alert.allow_feedback:
    #             ls=obj.liked_users_list.split(',')
    #             if '' in ls:
    #                 ls.remove('')
    #             return len(ls)
    #         else:
    #             return 'Not Rated'
    #     elif obj.alert_type=='SurveyAlert':
    #         return 'Not Rated'
        
        


    class Meta:
        model = AlertsDataBase
        fields = [
            'id',
            'alert_type',
            'name',
            'created_date',
            'status',
            'skin_id',
            'approved_status',
            # 'scheduled',
            # 'is_parent',
            'sent_by',
            # 'like_count',
            'popup_alert',
            'ticker_alert',
            'rsvp_alert',
            'video_alert',
            'survey_alert'
        ]




class ScheduledAlertsDataBaseSerializerForDashboard(serializers.ModelSerializer):
    schedule_start=serializers.SerializerMethodField()
    schedule_end=serializers.SerializerMethodField()
    like_count=serializers.SerializerMethodField()
    skin_id=serializers.SerializerMethodField()
    popup_alert=PopupAlertSerializerWitoutHtml()
    ticker_alert=TickerAlertSerializerWitoutHtml()
    rsvp_alert=RsvpAlertSerializerWitoutHtml()
    is_parent=serializers.SerializerMethodField()
    sent_by=serializers.CharField(source='sent_by.username')

    

    def get_is_parent(self,obj):
        if obj.alert_type=='PopupAlert':
            if obj.popup_alert.scheduled_data==None:
                return False
            if obj.popup_alert.scheduled_data.enabled:
                if obj.popup_alert.scheduled_data.schedule_choice != 'once':
                    return True
                else:
                    return False
            else:
                return False
            
        elif obj.alert_type=='TickerAlert':
            if  obj.ticker_alert.scheduled_data==None:
                return False
            if obj.ticker_alert.scheduled_data.enabled:
                if obj.ticker_alert.scheduled_data.schedule_choice != 'once':
                    return True
                else:
                    return False
            else:
                return False
            
        elif obj.alert_type=='RsvpAlert':
            if obj.rsvp_alert.scheduled_data==None:
                return False
            if obj.rsvp_alert.scheduled_data.enabled:
                if obj.rsvp_alert.scheduled_data.schedule_choice != 'once':
                    return True
                else:
                    return False
            else:
                return False
            


    def get_skin_id(self,obj):
        if obj.alert_type=='PopupAlert':
            return AlertSkinsSerializer(obj.popup_alert.skin, context={'request': self.context['request']}).data
        elif obj.alert_type=='TickerAlert':
            return AlertSkinsSerializer(obj.ticker_alert.skin, context={'request': self.context['request']}).data
        elif obj.alert_type=='RsvpAlert':
            return AlertSkinsSerializer(obj.rsvp_alert.skin, context={'request': self.context['request']}).data

    def get_schedule_start(self,obj):
        try:
            if obj.alert_type=='PopupAlert':
                if obj.popup_alert.scheduled_data==None:
                    return ''
                if obj.popup_alert.scheduled_data.enabled:
                    return obj.popup_alert.scheduled_data.once_start_date
                else:
                    return ''
            elif obj.alert_type=='TickerAlert':
                if obj.ticker_alert.scheduled_data==None:
                    return ''
                if obj.ticker_alert.scheduled_data.enabled:
                    return obj.ticker_alert.scheduled_data.once_start_date
                else:
                    return ''
            elif obj.alert_type=='RsvpAlert':
                if obj.rsvp_alert.scheduled_data==None:
                    return ''
                if obj.rsvp_alert.scheduled_data.enabled:
                    return obj.rsvp_alert.scheduled_data.once_start_date
                else:
                    return ''
            elif obj.alert_type=='VideoAlert':
                if obj.video_alert.scheduled_data==None:
                    return ''
                if obj.video_alert.scheduled:
                    return obj.video_alert.scheduled_data.once_start_date
                else:
                    return ''
        except:
            return ''

    def get_schedule_end(self,obj):
        try:
            if obj.alert_type=='PopupAlert':
                if obj.popup_alert.scheduled_data==None:
                    return ''
                if obj.popup_alert.scheduled_data.enabled:
                    return obj.popup_alert.scheduled_data.once_end_date
                else:
                    return ''
            elif obj.alert_type=='TickerAlert':
                if obj.ticker_alert.scheduled_data==None:
                    return ''
                if obj.ticker_alert.scheduled_data.enabled:
                    return obj.ticker_alert.scheduled_data.once_end_date
                else:
                    return ''
            elif obj.alert_type=='RsvpAlert':
                if obj.rsvp_alert.scheduled_data==None:
                    return ''
                if obj.rsvp_alert.scheduled_data.enabled:
                    return obj.rsvp_alert.scheduled_data.once_end_date
                else:
                    return ''
            elif obj.alert_type=='VideoAlert':
                if obj.video_alert.scheduled_data==None:
                    return ''
                if obj.video_alert.scheduled:
                    return obj.video_alert.scheduled_data.once_end_date
                else:
                    return ''
        except:
            return ''
            

        
    def get_like_count(self,obj):
        if obj.alert_type=='PopupAlert':
            if obj.popup_alert.allow_feedback:
                ls=obj.liked_users_list.split(',')
                if '' in ls:
                    ls.remove('')
                return len(ls)
            else:
                return 'Not Rated'
        elif obj.alert_type=='TickerAlert':
            if obj.ticker_alert.allow_feedback:
                ls=obj.liked_users_list.split(',')
                if '' in ls:
                    ls.remove('')
                return len(ls)
            else:
                return 'Not Rated'
        elif obj.alert_type=='RsvpAlert':
            if obj.rsvp_alert.allow_feedback:
                ls=obj.liked_users_list.split(',')
                if '' in ls:
                    ls.remove('')
                return len(ls)
            else:
                return 'Not Rated'
        elif obj.alert_type=='SurveyAlert':
            return 'Not Rated'
        
        


    class Meta:
        model = AlertsDataBase
        fields = ['id','alert_type','name','created_date','status','approved_status','schedule_start','schedule_end','is_parent','sent_by','skin_id','like_count','popup_alert','ticker_alert','rsvp_alert']


class SurveySerializers(serializers.ModelSerializer):
    class Meta:
        model = Survey
        fields='__all__'

class SurveyTemplateSerializers(serializers.ModelSerializer):
    class Meta:
        model = Survey
        fields=['id','name','type']




class AlertDatabaseSerializerSurveyDashboardList(serializers.ModelSerializer):
    type=serializers.SerializerMethodField()
    people_answered=serializers.SerializerMethodField()
    scheduled=serializers.SerializerMethodField()
    skin=serializers.SerializerMethodField()
    survey_alert=SurveySerializersWithoutHtml()
    sent_by=serializers.CharField(source='sent_by.username')
    anonymous_survey=serializers.SerializerMethodField()


    def get_type(self,obj):
        if obj.survey_alert:
            return obj.survey_alert.type
        else:
            return ''


    def get_anonymous_survey(self,obj):
        if obj.survey_alert:
            return obj.survey_alert.anonymous_survey
        else:
            return False
    

    def get_people_answered(self,obj):
        try:
            answers=obj.survey_answers
            if answers=='':
                answers=[]
            else:
                answers=json.loads(answers)
            return len(answers)
        except:
            return 'Error'

    def get_scheduled(self,obj):
        try:
            if obj.survey_alert.scheduled:
                return 'Yes'
            else:
                return 'No'
        except:
            return 'Error'

    def get_skin(self,obj):
        try:
            return AlertSkinsSerializer(obj.survey_alert.skin, context={'request': self.context['request']}).data
        except:
            return 'Error'

    class Meta:
        model = AlertsDataBase
        fields=[
            'id',
            'type',
            'name',
            'created_date',
            'people_answered',
            'scheduled',
            'sent_by',
            'anonymous_survey',
            'survey_alert',
            'survey_answers',
            'skin',
        ]



class WallpaperSerializerForClient(serializers.ModelSerializer):
    class Meta:
        model = WallpaperAlert
        fields=[
            'image',
            'position',
            'display_time',
        ]

class LockscreenSerializerForClient(serializers.ModelSerializer):
    class Meta:
        model = LockscreenAlert
        fields=[
            'image',
            'position',
            'display_time',
        ]

class ScreenSaverSerializerForClient(serializers.ModelSerializer):
    class Meta:
        model = ScreenSaverAlert
        fields=[
            'image',
            'video',
            'html_image',
            'content_type',
            'display_time',
        ]

class ImageDatabaseSerializers(serializers.ModelSerializer):
    class Meta:
        model = ImageDatabase
        fields='__all__'

class ImageDatabaseThumbnailSerializers(serializers.ModelSerializer):
    # image=VersatileImageFieldSerializer(
    #     sizes=[
    #         ('full', 'url'),
    #         ('thumbnail', 'crop__100x100')
    #     ]
    # )

    class Meta:
        model = ImageDatabase
        fields=['id','image','name','created_date','updated_date']
        

class PoliciesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Policies
        fields='__all__'

class PoiliciesSerilizersForDashboard(serializers.ModelSerializer):
    user_count=serializers.SerializerMethodField()

    def get_user_count(self,obj):
        return len(Publishers.objects.filter(policy=obj.id))
    class Meta:
        model = Policies
        fields=[
            'id',
            'name',
            'user_count'
        ]

class PoiliciesNamesSerilizers(serializers.ModelSerializer):
    
    class Meta:
        model = Policies
        fields=['id','name']

class PublisherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publishers
        fields='__all__'
class PublisherListSerializer(serializers.ModelSerializer):
    email=serializers.CharField(source='user.email')
    class Meta:
        model = Publishers
        extra_fields=['email']

class PublisherSerializerList(serializers.ModelSerializer):
    user=UserSerializer()

    class Meta:
        model = Publishers
        fields='__all__'

class PublisherRetriveSerializer(serializers.ModelSerializer):
    name=serializers.CharField(source='user.username')
    email=serializers.CharField(source='user.email')
    policy_id=serializers.CharField(source='policy.id')
    class Meta:
        model = Publishers
        fields=['id','name','policy_id','email']


class PublisherSerializerForDashboard(serializers.ModelSerializer):
    name=serializers.CharField(source='user.username')
    email=serializers.CharField(source='user.email')
    policy_name=serializers.CharField(source='policy.name')
    class Meta:
        model = Publishers
        fields=[
            'id',
            'name',
            'policy_name',
            'created_date',
            'email',
            'updated_date',
            'last_password_change_time',
            'number_of_logins',
            'number_of_failed_logins',
            'last_login_time',
            'enabled'
        ]



class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields='__all__'


class SettingsSerializer(serializers.ModelSerializer):
    smtp_logs=serializers.SerializerMethodField()

    def get_smtp_logs(self,obj):
        return json.loads(obj.smtp_logs)
    class Meta:
        model = Settings
        fields='__all__'


class DefaultSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = DefaultSettings
        fields='__all__'

        
class AlertLanguagesSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertLanguages
        fields='__all__'

class PopupAlertDetailsApprovalPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PopupAlert
        fields=['high_priority','acknowledgement_required','self_distructive','auto_close_time','fullscreen','resizable','height','width','lifetime','lifetime_option','device_type','position','allow_feedback','add_print_button','allow_manual_close']

class TickerAlertDetailsApprovalPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = TickerAlert
        fields=['high_priority','acknowledgement_required','self_distructive','auto_close_time','lifetime','lifetime_option','device_type','position','allow_manual_close']


class RsvpAlertDetailsApprovalPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = RsvpAlert
        fields=['high_priority','self_distructive','auto_close_time','fullscreen','resizable','height','width','lifetime','lifetime_option','device_type','position']




class AdminProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model= AdminProfile
        fields='__all__'

class AlertsDataBaseSerializerDashboard(serializers.ModelSerializer):
    popup_alert=PopupAlertSerializerWitoutHtmlWithSkin()
    ticker_alert=TickerAlertSerializerWitoutHtmlWithSkin()
    rsvp_alert=RsvpAlertSerializerWitoutHtmlWithSkin()
    survey_alert=SurveySerializersWithoutHtmlWithSkin()
    is_parent=serializers.SerializerMethodField()

    def get_is_parent(self,obj):
        if obj.alert_type=='PopupAlert':
            if obj.popup_alert==None:
                return False
            if obj.popup_alert.scheduled_data==None:
                return False
            if obj.popup_alert.scheduled_data.enabled:
                if obj.popup_alert.scheduled_data.schedule_choice != 'once':
                    return True
                else:
                    return False
            else:
                return False
            
        elif obj.alert_type=='TickerAlert':
            if obj.ticker_alert==None:
                return False
            if obj.ticker_alert.scheduled_data==None:
                return False
            if obj.ticker_alert.scheduled_data.enabled:
                if obj.ticker_alert.scheduled_data.schedule_choice != 'once':
                    return True
                else:
                    return False
            else:
                return False
            
        elif obj.alert_type=='RsvpAlert':
            if obj.rsvp_alert==None:
                return False
            if obj.rsvp_alert.scheduled_data==None:
                return False
            if obj.rsvp_alert.scheduled_data.enabled:
                if obj.rsvp_alert.scheduled_data.schedule_choice != 'once':
                    return True
                else:
                    return False
            else:
                return False
        
        else:
            return False
    class Meta:
        model = AlertsDataBase
        fields=['id','alert_type','name','popup_alert','is_parent','ticker_alert','rsvp_alert','survey_alert','created_date']


class WallpaperSerializerDashboard(serializers.ModelSerializer):
    class Meta:
        model = WallpaperAlert
        fields=[
                'id',
                'name',
                'image',
                'position',
                'alert_type',
                'display_time',
                'scheduled',
                'start_date_time',
                'end_date_time',
                'created_date',
                ]



class LockscreenSerializerDashboard(serializers.ModelSerializer):
    class Meta:
        model = LockscreenAlert
        fields=[
                'id',
                'name',
                'image',
                'position',
                'alert_type',
                'display_time',
                'scheduled',
                'start_date_time',
                'end_date_time',
                'created_date',
                ]




class ScreenSaverSerializerDashboard(serializers.ModelSerializer):
    class Meta:
        model = ScreenSaverAlert
        fields=[
                'id',
                'name',
                'content_type',
                'image',
                'video',
                'html_image',
                'html',
                'alert_type',
                'display_time',
                'scheduled',
                'start_date_time',
                'end_date_time',
                'created_date',
                ]




class VideoDatabaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = VideoDatabase
        fields='__all__'




class AlertDatabaseSerializerVideoAlertList(serializers.ModelSerializer):
    video_alert=VideoAlertSkinSerializer()
    scheduled=serializers.SerializerMethodField()
    sent_by=serializers.CharField(source='sent_by.username')
    skin_id=serializers.SerializerMethodField()

    def get_skin_id(self,obj):
        return AlertSkinsSerializer(obj.video_alert.skin, context={'request': self.context['request']}).data

    def get_scheduled(self,obj):
        try:
            if obj.video_alert.scheduled_data.enabled:
                return 'Yes'
            else:
                return 'No'
        except:
            return 'Error'
    class Meta:
        model = AlertsDataBase
        fields=['id','alert_type','name','video_alert','created_date','approved_status','status','scheduled','sent_by','skin_id']


class ColorCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ColorCode
        fields='__all__'


class EmergencyPopupListSerializer(serializers.ModelSerializer):
    color_code=ColorCodeSerializer()
    class Meta:
        model = EmergencyPopup
        fields='__all__'

class EmergencyPopupSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmergencyPopup
        fields='__all__'


        
class ColorCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ColorCode
        fields='__all__'




class EmergencyPopupSerializerWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    color_code=ColorCodeSerializer()
    class Meta:
        model = EmergencyPopup
        fields='__all__'


class EmergencyTickerListSerializer(serializers.ModelSerializer):
    color_code=ColorCodeSerializer()
    class Meta:
        model = EmergencyTicker
        fields='__all__'

class EmergencyTickerSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmergencyTicker
        fields='__all__'


class EmergencyTickerSerializerWithSkin(serializers.ModelSerializer):
    skin=AlertSkinsSerializer()
    color_code=ColorCodeSerializer()
    class Meta:
        model = EmergencyTicker
        fields='__all__'


class SubscriptionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscriptions
        fields='__all__'

class SubscriptionsListSerializer(serializers.ModelSerializer):
    created_by=UserSerializer()
    user_count=serializers.SerializerMethodField()

    def get_user_count(self,obj):
        return len(json.loads(obj.users_list))
    class Meta:
        model = Subscriptions
        fields=['id','name','user_count','created_by','created_at','updated_at',
        ]


class SubscriptionsSerializerForAddUsersToAlertPage(serializers.ModelSerializer):
    type=serializers.CharField(default='Subscription')
    display_name=serializers.CharField(default='')
    domain=serializers.CharField(default='')
    online=serializers.BooleanField(default=False)
    unregistered=serializers.BooleanField(default=False)
    selected=serializers.BooleanField(default=False)

    class Meta:
        model = Subscriptions
        fields=['name','type','display_name','domain','online','unregistered','selected']



class DummyModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = DummyModel
        fields='__all__'

class ScreenSaverReportsSerializers(serializers.ModelSerializer):
    sent_date=serializers.DateTimeField(source='updated_date')
    sent_by=serializers.CharField(source='sent_by.username')
    recipients=serializers.SerializerMethodField()
    open_ratio=serializers.SerializerMethodField()


    def get_recipients(self,obj):
        if obj.broadcast:
            return 'Broadcast'
        else:
            return 'Click to view'

    def get_open_ratio(self,obj):
        if obj.broadcast:
            users_list=AD_Users.objects.all()
            active_users=obj.active_users
            active_users=json.loads(active_users)
            ratio=len(active_users)/len(users_list)
            ratio=round(ratio*100,2)
            return str(ratio)+'%'
        else:
            users_list=obj.eligible_users_list
            if len(users_list)==0:
                return '0%'
            active_users=obj.active_users
            if users_list=='':
                users_list=[]
            else:
                users_list=users_list.split(',')

            active_users=json.loads(active_users)

            ratio=len(active_users)/len(users_list)
            ratio=round(ratio*100,2)
            return str(ratio)+'%'
            

    class Meta:
        model = ScreenSaverAlert
        fields = ['id','alert_type','name','created_date','sent_date','sent_by','recipients','open_ratio']



class SurveyReportsSerializers(serializers.ModelSerializer):
    created_date=serializers.SerializerMethodField()
    sent_date=serializers.DateTimeField(source='created_date')
    sent_by=serializers.CharField(source='sent_by.username')
    recipients=serializers.SerializerMethodField()
    open_ratio=serializers.SerializerMethodField()
    anonymous_survey=serializers.SerializerMethodField()
    type=serializers.CharField(source='survey_alert.type')


    def get_anonymous_survey(self,obj):
        if obj.survey_alert.anonymous_survey:
            return 'Yes'
        else:
            return 'No'

    def get_recipients(self,obj):
        if obj.broadcast:
            return 'Broadcast'
        else:
            return 'Click to view'

    def get_open_ratio(self,obj):
        if obj.broadcast:
            users_list=AD_Users.objects.all()
            displayed_users=obj.displayed_users_list

            if displayed_users=='':
                displayed_users=[]
            else:
                displayed_users=displayed_users.split(',')

            ratio=len(displayed_users)/len(users_list)
            ratio=round(ratio*100,2)
            return str(ratio)+'%'
        else:
            users_list=obj.eligible_users_list
            displayed_users=obj.displayed_users_list
            if users_list=='':
                users_list=[]
            else:
                users_list=users_list.split(',')

            if displayed_users=='':
                displayed_users=[]
            else:
                displayed_users=displayed_users.split(',')

            ratio=len(displayed_users)/len(users_list)
            ratio=round(ratio*100,2)
            return str(ratio)+'%'
            



    def get_created_date(self,obj):
        alert_type=obj.alert_type
        if alert_type=='PopupAlert':
            return obj.popup_alert.created_at
        elif alert_type=='TickerAlert':
            return obj.ticker_alert.created_at
        elif alert_type=='RsvpAlert':
            return obj.rsvp_alert.created_at
        elif alert_type=='SurveyAlert':
            return obj.survey_alert.created_date
    class Meta:
        model = AlertsDataBase
        fields = ['id','alert_type','name','created_date','sent_date','sent_by','type','recipients','open_ratio','anonymous_survey']


class TemplatesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Templates
        fields='__all__'


class TemplatesSerializerWithoutBody(serializers.ModelSerializer):
    class Meta:
        model = Templates
        # fields='__all__'
        exclude=['body']



class ClientsListSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientsList
        fields='__all__'



class AlertsForUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertsForUser
        fields='__all__'


class LocalUsersSerializer(serializers.ModelSerializer):
    class Meta:
        model = Local_Users
        fields='__all__'
        
        

class LocalUsersListOrganizationSerializer(serializers.ModelSerializer):
    display_name=serializers.CharField(source='username')
    domain=serializers.CharField(default='Local')
    class Meta:
        model = Local_Users
        fields='__all__'
        extra_fields=['domain','display_name']





class LocalUsersListSerializer(serializers.ModelSerializer):
    last_online_time=serializers.SerializerMethodField()
    online=serializers.SerializerMethodField()
    
    def get_last_online_time(self,obj):
        last_online_time=ClientsList.objects.filter(logon_name=obj.username).values('last_online_time')
        if len(last_online_time)>0:
            last_online_time=last_online_time[0]['last_online_time']
        else:
            last_online_time=None
        return last_online_time
    
    def get_online(self,obj):
        last_online_time=ClientsList.objects.filter(logon_name=obj.username).values('last_online_time')
        if len(last_online_time)>0:
            last_online_time=last_online_time[0]['last_online_time']
        else:
            last_online_time=None
        if last_online_time:
            current_time=timezone.localtime(timezone.now())
            max_time=Settings.objects.filter(id=1).values_list('client_polling_interval',flat=True)[0]
            if max_time<240:
                max_time=240+240+5
            max_time=max_time+60
            if current_time-last_online_time<timedelta(seconds=max_time):
                return True
            else:
                return False
            
    class Meta:
        model = Local_Users
        fields='__all__'
        extra_fields=['last_online_time','online']



class Local_GroupsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Local_Groups
        fields='__all__'
        
class Local_GroupsPolicySerializer(serializers.ModelSerializer):
    group_name=serializers.CharField(source='name',read_only=True)
    domain=serializers.CharField(default='Local')
    class Meta:
        model = Local_Groups
        fields='__all__'
        extra_fields=['group_name','domain']

class Local_OU_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Local_OU
        fields='__all__'
        
class Local_Company_Branch_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Local_Company_Branch
        fields='__all__'
        
class Local_Company_List_Branch_Serializer(serializers.ModelSerializer):
    type=serializers.CharField(default='Branch')
    class Meta:
        model = Local_Company_Branch
        fields='__all__'
        extra_fields=['type']
        
class Local_OU_List_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Local_OU
        fields='__all__'
        

class ImportLocalUsersSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImportLocalUsers
        fields='__all__'
        
        
class LocalUsersJsonSerializer(serializers.ModelSerializer):
    groups=serializers.SerializerMethodField()
    groups_list=serializers.SerializerMethodField()
    
    def get_groups_list(self,obj):
        ou_id=obj.ou_id
        if ou_id==None:
            return []
        else:
            groups=Local_Groups.objects.filter(ou_id=ou_id)
            groups=Local_GroupsSerializer(groups,many=True)
            return groups.data
            
    def get_groups(self,obj):
        groups=obj.groups
        groups=json.loads(groups)
        groups=','.join(groups)
        return groups

    class Meta:
        model = Local_Users
        fields='__all__'
        
        
class LocalImportSerializer(serializers.ModelSerializer):
    class Meta:
        model = LocalImport
        fields='__all__'

class LocalImportListSerializer(serializers.ModelSerializer):
    branch=serializers.CharField(source='branch.name')
    class Meta:
        model = LocalImport
        exclude=['user_data']
        
class LocalImportRetrieveSerializer(serializers.ModelSerializer):
    class Meta:
        model = LocalImport
        fields=['id','name','file','branch']


class AdminProfileWidgetsOnlySerializer(serializers.ModelSerializer):

    class Meta:
        model=AdminProfile
        fields=[
            'isLastAlerts',
            'isEmergencyAlert',
            'isCreateAlert',
            'isUserDetails',
            'isUserStatistics',
            'isAlertDetails',
            'isSurveyDetails',
            'isClientVersion'
        ]


class PublishersWidgetsOnlySerializer(serializers.ModelSerializer):

    class Meta:
        model=Publishers
        fields=[
            'isLastAlerts',
            'isEmergencyAlert',
            'isCreateAlert',
            'isUserDetails',
            'isUserStatistics',
            'isAlertDetails',
            'isSurveyDetails',
            'isClientVersion'
        ]



class ExportUsersSerializer(serializers.ModelSerializer):
    reg_date=serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S")
    last_online_time=serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S")
    class Meta:
        model = AD_Users
        fields=['username', 'display_name','domain','unobtrusive_mode', 'online', 'client_version','last_online_time','reg_date']





class ClientsListReportsSerializers(serializers.ModelSerializer):
    last_online_time=serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S")
    class Meta:
        model = ClientsList
        fields = ['logon_name','last_online_time','machine_name']


class LicenseCountSerializer(serializers.ModelSerializer):
    class Meta:
        model = LicenseCount
        fields = '__all__'




class DigitialSignageUsersReportsSerializer(serializers.ModelSerializer):
    last_active=serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S")
    class Meta:
        model = DigitialSignageUsers
        fields='__all__'



class ClientEventDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientEventDetails
        fields = '__all__'



class CustomAlertSerializer(serializers.ModelSerializer):
    # html=serializers.SerializerMethodField(read_only=True)

    def get_html(self,obj):
        html=obj.html
        unescaped_html=html.encode('utf-8').decode('unicode_escape')
        string_bytes = unescaped_html.encode('utf-8')

        # Encode the bytes to Base64
        base64_bytes = base64.b64encode(string_bytes)

        # Convert the Base64 bytes back to a string
        base64_string = base64_bytes.decode('utf-8')
        return base64_string

    class Meta:
        model = CustomAlert
        fields = '__all__'
        # fields = ['id', 'name','html']

class CustomAlertSerializerList(serializers.ModelSerializer):
    class Meta:
        model = CustomAlert  # Replace with your actual model
        fields = ['id', 'name','created_date']  # Only include 'id' and 'name'



class DltTemplatesSerializer(serializers.ModelSerializer):
    class Meta:
        model = DltTemplates
        fields = '__all__'