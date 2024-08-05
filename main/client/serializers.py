import json
from rest_framework import serializers
from api.models import *


class PopupAlertSerializerForClient(serializers.ModelSerializer):
    cross_button=serializers.SerializerMethodField()

    def get_cross_button(self, obj):
        if obj.auto_close:
            return obj.allow_manual_close
        else:
            return True
    class Meta:
        model = PopupAlert
        fields = [
            'html',
            'high_priority',
            'auto_close',
            'auto_close_time',
            'alert_type',
            'width',
            'height',
            'position',
            'allow_manual_close',
            'cross_button',
            'resizable',
            'fullscreen',
            'created_at'
            ]
        
        
        
class TickerAlertForClientSerializer(serializers.ModelSerializer):
    cross_button=serializers.SerializerMethodField()
    alert_title=serializers.CharField(default='')
    body_text=serializers.CharField(source='body_for_client')

    def get_cross_button(self, obj):
        if obj.auto_close:
            return obj.allow_manual_close
        else:
            return True
    class Meta:
        model = TickerAlert
        fields = [
            'html',
            'high_priority',
            'auto_close',
            'cross_button',
            'scroll_direction',
            'allow_manual_close',
            'alert_title',
            'body_text',
            'auto_close_time',
            'alert_type',
            'position',
            ]


class RsvpAlertForClientSerializer(serializers.ModelSerializer):
    cross_button=serializers.SerializerMethodField()
    allow_manual_close=serializers.SerializerMethodField()

    def get_allow_manual_close(self, obj):
        return False

    def get_cross_button(self, obj):
        return True
    class Meta:
        model = RsvpAlert
        fields = [
            'html',
            'high_priority',
            'auto_close',
            'auto_close_time',
            'cross_button',
            'allow_manual_close',
            'alert_type',
            'height',
            'width',
            'position',
            'resizable',
            'fullscreen',
            ]

class SurveyAlertForClientSerializer(serializers.ModelSerializer):
    cross_button=serializers.SerializerMethodField()
    fullscreen=serializers.CharField(source='fullscreen_or_size')
    auto_close=serializers.SerializerMethodField()
    allow_manual_close=serializers.SerializerMethodField()
    high_priority=serializers.BooleanField(default=True)


    def get_auto_close(self, obj):
        return False
    
    def get_allow_manual_close(self, obj):
        return False

    def get_cross_button(self, obj):
        return obj.allow_to_close

        
    class Meta:
        model = Survey
        fields=[
            'html',
            'alert_type',
            'width',
            'height',
            'auto_close',
            'allow_manual_close',
            'fullscreen',
            'resizable',
            'position',
            'cross_button',
            'high_priority',
        ]
        
        
class VideoAlertForClientSerializer(serializers.ModelSerializer):
    cross_button=serializers.SerializerMethodField()

    def get_cross_button(self, obj):
        if obj.auto_close:
            return obj.allow_manual_close
        else:
            return True
    class Meta:
        model = VideoAlert
        fields=[
                'html',
                'high_priority',
                'auto_close',
                'auto_close_time',
                'fullscreen',
                'allow_manual_close',
                'width',
                'height',
                'position',
                'resizable',
                'alert_type',
                'cross_button',
                ]
        
        


class SubscriptionsListSerializerForClient(serializers.ModelSerializer):
    user_count=serializers.SerializerMethodField()
    
    def get_user_count(self,obj):
        return len(json.loads(obj.users_list))
    class Meta:
        model = Subscriptions
        fields=['id','name','user_count','users_list']
        
        
        
class SettingsSerializer(serializers.ModelSerializer):
    smtp_logs=serializers.SerializerMethodField()

    def get_smtp_logs(self,obj):
        return json.loads(obj.smtp_logs)
    class Meta:
        model = Settings
        fields='__all__'



class ClientEventDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientEventDetails
        fields = '__all__'
