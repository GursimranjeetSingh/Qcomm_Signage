import json
from rest_framework import serializers
from api.models import *
from datetime import datetime, timezone

from utility.signage_utility_functions import list_details


class MediaDatabaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaDatabase
        fields='__all__'



class AppsSerializer(serializers.ModelSerializer):
    description=serializers.SerializerMethodField(read_only=True)
    logo=serializers.SerializerMethodField(read_only=True)
    media_type=serializers.CharField(default='apps',read_only=True)
    def get_description(self,obj):
        if obj.app_type == 'rss':
            return obj.rss.description
        elif obj.app_type == 'ppt':
            return obj.ppt.description
        
        else:
            return ''
        
    def get_logo(self, obj):
        app_type = obj.app_type.lower()
        for app in list_details:
            if app['app_type'].lower() == app_type:
                return app['logo']
        return None  


    
    
    class Meta:
        model = Apps
        # fields='__all__'
        extra_fields = ['description','logo', 'media_type']



class RssSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rss
        fields='__all__'


class PptSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ppt
        fields='__all__'


class LayoutSerializer(serializers.ModelSerializer):
    zones_data=serializers.SerializerMethodField(read_only=True)

    def get_zones_data(self,obj):
        zones_data=obj.zones_data
        zones_data=json.loads(zones_data)
        return zones_data
    class Meta:
        model=Layout
        fields='__all__'
class LayoutCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model=Layout
        fields='__all__'