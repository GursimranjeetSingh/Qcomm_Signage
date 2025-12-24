from rest_framework import serializers
from api.models import *
from datetime import datetime, timezone
from utility.utility_functions import list_details



class RssSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rss
        fields='__all__'


class PptSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ppt
        fields='__all__'

class DigitialSignageUsersSerializer(serializers.ModelSerializer):
    online=serializers.SerializerMethodField()

    # def get_online(self,obj):
    #     groups=obj.groups
    #     last_active=obj.last_active
    #     for group in groups.all(): 
    #         refresh_time_seconds=group.refresh_time_seconds
    #         current_time=datetime.now(timezone.utc)
    #         if last_active==None:
    #             return False
    #         time_difference = (current_time - last_active).total_seconds()
    #         if time_difference<refresh_time_seconds:
    #             online=True
    #         else:
    #             online=False
    #         return online

    def get_online(self,obj):
        group=obj.group
        last_active=obj.last_active
        if group:
            refresh_time_seconds=group.refresh_time_seconds
        else:
            refresh_time_seconds=60
        current_time=datetime.now(timezone.utc)
        if last_active==None:
            return False
        time_difference = (current_time - last_active).total_seconds()
        if time_difference<refresh_time_seconds*2:
            online=True
        else:
            online=False
        return online
    class Meta:
        model = DigitialSignageUsers
        fields='__all__'
        extra_fields=['online']



class MediaDatabaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaDatabase
        fields='__all__'


class ScrollerMediaCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = ScrollerMedia
        fields='__all__'


class SlidesImagesSerializer(serializers.ModelSerializer):
    class Meta:
        model = SlidesImages
        fields='__all__'


class ScrollerMediaSerializer(serializers.ModelSerializer):
    media=serializers.SerializerMethodField(read_only=True)
    thumbnail=serializers.SerializerMethodField(read_only=True)
    media_file=serializers.SerializerMethodField(read_only=True)
    total_seconds=serializers.SerializerMethodField(read_only=True)
    type=serializers.SerializerMethodField(read_only=True)
    logo=serializers.SerializerMethodField(read_only=True)

    def get_logo(self, obj):
        if obj.app:
         for app in list_details:
                if app['app_type'].lower() == (obj.app.app_type).lower():
                    return app['logo']
        else:
            return None
        

    
    def get_media(self,obj):
        if obj.media:
            data=MediaDatabaseSerializer(obj.media,context=self.context).data
        else:
            data=None
        return data
    
    def get_thumbnail(self,obj):
        if obj.media:
            data=MediaDatabaseSerializer(obj.media,context=self.context).data['media_image_thumbnail']
        else:
            data=None
        return data
    
    def get_media_file(self,obj):

        if obj.type=='pdf' or obj.type=='ppt':
            slides=SlidesImages.objects.filter(media_parent=obj.media)
            slides=SlidesImagesSerializer(slides, many=True,context=self.context).data
            images_urls_list=[slide['image'] for slide in slides]
            return images_urls_list


        if obj.app and obj.app.app_type == 'RSS':
            return RssSerializer(obj.app.rss,context=self.context).data
        if obj.app and obj.app.app_type == 'PPT':
            return PptSerializer(obj.app.ppt , context=self.context).data    
        if obj.media:
            data=MediaDatabaseSerializer(obj.media,context=self.context).data['media_file']
        else:
            data=None
        return data

    def get_type(self,obj):
        if obj.media:
            data=MediaDatabaseSerializer(obj.media,context=self.context).data['media_type']
        elif obj.app:
            data=obj.app.app_type
        else:
            data=None
        return data
    
    def get_total_seconds(self,obj):
        hours=obj.hours*3600
        minutes=obj.minutes*60
        seconds=obj.seconds

        total_seconds=hours+minutes+seconds
        return total_seconds

    class Meta:
        model = ScrollerMedia
        fields='__all__'
        extra_fields=['total_seconds']



# class ScrollerMediaListSerializer(serializers.ModelSerializer):

#     audio=serializers.BooleanField(read_only=True,default=False)
#     total_seconds=serializers.SerializerMethodField(read_only=True)
#     # media_file=serializers.SerializerMethodField(read_only=True)

#     def get_total_seconds(self,obj):
#         hours=obj.hours*3600
#         minutes=obj.minutes*60
#         seconds=obj.seconds

#         total_seconds=hours+minutes+seconds
#         return total_seconds

#     # def get_media_file(self,obj):
#     #     # if video return custom url
#     #     if (obj.media_file.url).endswith('.mp4'):
#     #         path='/video_stream/?id='+str(obj.id)
#     #         return path
#     #     return obj.media_file.url

#     class Meta:
#         model = ScrollerMedia
#         fields='__all__'
#         extra_fields=['total_seconds','audio']



class ScrollerMediaListSerializer(serializers.ModelSerializer):
    audio = serializers.BooleanField(read_only=True, default=False)
    total_seconds = serializers.SerializerMethodField(read_only=True)
    media = serializers.SerializerMethodField(read_only=True)
    thumbnail = serializers.SerializerMethodField(read_only=True)
    media_file = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ScrollerMedia
        fields = '__all__'
        extra_fields = ['total_seconds', 'audio']

    def get_total_seconds(self, obj):
        return obj.hours * 3600 + obj.minutes * 60 + obj.seconds

    def get_media(self, obj):
        if obj.media:
            return MediaDatabaseSerializer(obj.media, context=self.context).data
        return None

    def get_thumbnail(self, obj):
        if obj.media:
            return MediaDatabaseSerializer(obj.media, context=self.context).data.get('media_image_thumbnail')
        return None

    def get_media_file(self, obj):
        if obj.media:
            return MediaDatabaseSerializer(obj.media, context=self.context).data.get('media_file')
        return None


# class DigitalSignageScrollerSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = DigitalSignageScroller
#         fields='__all__'





class DigitialSignageUsersNamesSerializer(serializers.ModelSerializer):
    class Meta:
        model = DigitialSignageUsers
        fields=['id','name','unique_code']


class DeviceGroupSerializer(serializers.ModelSerializer):
    parent=serializers.SerializerMethodField(read_only=True)
    grid=serializers.SerializerMethodField(read_only=True)

    def get_grid(self,obj):
        if obj.grid==None:
            return 'null'
        return GridSerializer(obj.grid).data

    def get_parent(self,obj):
        if obj.parent==None:
            return None
        return obj.parent.name


    class Meta:
        model = DeviceGroup
        fields='__all__'



class DeviceGroupWithIDSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = DeviceGroup
        fields='__all__'



class DeviceGroupUpdateSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = DeviceGroup                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            
        fields='__all__'

# class DeviceGroupSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = DeviceGroup
#         fields='__all__'

class DeviceGroupTreeSerializer(serializers.ModelSerializer):
    checked=serializers.SerializerMethodField(read_only=True)
    def get_checked(self,obj):
        return False
    class Meta:
        model = DeviceGroup
        fields=['id','name','parent','checked']




class GridContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = GridContent
        fields='__all__'


class GridSerializer(serializers.ModelSerializer):
    class Meta:
        model = Grid
        fields='__all__'



class PublisherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publishers
        fields='__all__'



class PolicySerializer(serializers.ModelSerializer):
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


class DeviceGroupsSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = DeviceGroup
        fields=['id','name','parent']


class ContentPlaylistSerializer(serializers.ModelSerializer):
    grid=serializers.SerializerMethodField(read_only=True)
    updated_by=serializers.CharField(read_only=True,source='grid.updated_by.username')

    def get_grid(self,obj):
        if obj.grid==None:
            return 'null'
        return GridSerializer(obj.grid).data
    class Meta:
        model = ContentPlaylist
        fields='__all__'
        extra_fields=['updated_by']



class ContentPlaylistListSerializer(serializers.ModelSerializer):
   

    class Meta:
        model = ContentPlaylist
        fields=['id','name']


class ContentScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentSchedule
        fields='__all__'



class ScreensInactivityPeriodSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScreensInactivityPeriod
        fields = '__all__'



class ScreenContentHistorySerializer(serializers.ModelSerializer):
    class Meta:
        models=ScreenContentHistory
        fields='__all__'

class ContentApprovalHistorySerializer(serializers.ModelSerializer):
    approved_by=serializers.CharField(read_only=True,source='approved_by.username')
    
    class Meta:
        model = ContentApprovalHistory
        fields='__all__'




