import json
from rest_framework import serializers
from api.models import *
from datetime import datetime, timezone


class MediaDatabaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaDatabase
        fields='__all__'



class AppsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Apps
        fields='__all__'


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