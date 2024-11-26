from rest_framework import serializers
from api.models import *
from datetime import datetime, timezone


class MediaDatabaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaDatabase
        fields='__all__'

