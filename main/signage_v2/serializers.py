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


class LayoutSerializer(serializers.ModelSerializer):
    class Meta:
        models=Layout
        fields='__all__'