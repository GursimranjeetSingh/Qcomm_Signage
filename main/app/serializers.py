
import sys
import json
from rest_framework import serializers

from api.models import *
from django.contrib.auth.models import User


from django.utils import timezone
from datetime import datetime, timedelta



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
    fullscreen=serializers.SerializerMethodField()
    auto_close=serializers.SerializerMethodField()
    allow_manual_close=serializers.SerializerMethodField()


    def get_auto_close(self, obj):
        return False
    
    def get_allow_manual_close(self, obj):
        return False

    def get_cross_button(self, obj):
        return obj.allow_to_close



    def get_fullscreen(self, obj):
        if obj.fullscreen_or_size=='fullscreen':
            return 'fullscreen'
        elif obj.fullscreen_or_size=='sized':
            return 'window'
        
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
        ]

class SkinSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertSkins
        fields = '__all__'


class SurveyAlertFullForClientSerializer(serializers.ModelSerializer):
    skin=SkinSerializer()
    
    class Meta:
        model = Survey
        fields='__all__'
        # exclude=['html']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['skin'].context.update(self.context)
        
        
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
        


class PostponeAlertsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostponeAlerts
        fields = '__all__'


class PopupAlertFullSerializerForClient(serializers.ModelSerializer):
    skin=SkinSerializer()
    class Meta:
        model = PopupAlert
        fields='__all__'
        # exclude=['html']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['skin'].context.update(self.context)



class TickerAlertFullForClientSerializer(serializers.ModelSerializer):
    skin=SkinSerializer()
    class Meta:
        model = TickerAlert
        fields='__all__'
        # exclude=['html']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['skin'].context.update(self.context)



class RsvpAlertFullForClientSerializer(serializers.ModelSerializer):
    skin=SkinSerializer()
    class Meta:
        model = RsvpAlert
        fields='__all__'
        # exclude=['html']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['skin'].context.update(self.context)