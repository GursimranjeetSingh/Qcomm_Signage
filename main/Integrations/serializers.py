import json
from rest_framework import serializers
from api.models import *


class CctvAlertsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CctvAlerts
        fields = '__all__'