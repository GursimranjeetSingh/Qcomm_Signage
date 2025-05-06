import json
from rest_framework import serializers
from api.models import *


class CctvAlertsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CctvAlerts
        fields = '__all__'


class IntegrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Integration
        fields = '__all__'


class AlertSkinSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertSkins
        fields = '__all__'