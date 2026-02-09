from django.db import models

from django.contrib.auth.models import User

# from versatileimagefield.fields import VersatileImageField

import os
from django.conf import settings
from django.core.files.storage import FileSystemStorage

from django.utils import timezone
# Create your models here.

class AlertSkins(models.Model):
    """
    AlertSkins model
    """
    # name = models.CharField(max_length=100, blank=True, null=True, default=None, unique=True)
    # border_thickness = models.IntegerField(default=0,blank=True, null=True)
    # border_color = models.CharField(max_length=50, blank=True, null=True)
    # team_image_boolean = models.BooleanField(default=False,blank=True, null=True)
    # team_image = models.ImageField(upload_to='alerts/', blank=True, null=True, default=None)
    # team_image_align = models.CharField(max_length=50, blank=True, null=True)
    # header_custom_message=models.CharField(max_length=200, blank=True, null=True,default='')
    # header_custom_message_font_color=models.CharField(max_length=50, blank=True, null=True,default='#000000')
    # header_background_color=models.CharField(max_length=50, blank=True, null=True,default='#ffffff')
    # alert_background_color=models.CharField(max_length=50, blank=True, null=True,default='#0E6344')
    # alert_background_image=models.ImageField(upload_to='alerts/', blank=True, null=True, default=None)
    # footer_background_image=models.ImageField(upload_to='alerts/', blank=True, null=True, default=None)
    # show_alert_title = models.BooleanField(default=False,blank=True, null=True)
    # show_alert_footer = models.BooleanField(default=False,blank=True, null=True)
    # footer_align = models.CharField(max_length=50, blank=True, null=True)
    # footer_background_image=models.ImageField(upload_to='alerts/', blank=True, null=True, default=None)
    # alternate_footer_image=models.ImageField(upload_to='alerts/', blank=True, null=True, default=None)
    # footer_font_size = models.IntegerField(default=0,blank=True, null=True)
    # footer_background_color = models.CharField(max_length=50, blank=True, null=True)
    # manual_footer= models.BooleanField(default=False,blank=True, null=True)
    # footer_text_color = models.CharField(max_length=50, blank=True, null=True)
    # footer_text= models.CharField(max_length=100, blank=True, null=True, default='Powered by 2b Innovations')
    # info_logo=models.ImageField(upload_to='alerts/', blank=True, null=True, default=None)
    # new_logo=models.ImageField(upload_to='alerts/', blank=True, null=True, default=None)
    # new_footer_image=models.ImageField(upload_to='alerts/', blank=True, null=True, default=None)
    # created_by= models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    # created_at = models.DateTimeField(auto_now_add=True)
    # updated_at = models.DateTimeField(auto_now=True)


    manual_footer= models.BooleanField(default=False)
    name=models.CharField(max_length=200, blank=True, null=True,default='')
    header_bar_height=models.IntegerField(default=0, blank=True, null=True)
    footer_text=models.CharField(max_length=100, blank=True, null=True,default='')
    show_alert_title=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)
    footer_text_color=models.CharField(max_length=50, blank=True, null=True,default='')
    header_background_color=models.CharField(max_length=50, blank=True, null=True,default='')
    show_header_logo=models.BooleanField(default=False)
    created_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    header_custom_message=models.CharField(max_length=200, blank=True, null=True,default='')
    new_footer_image=models.ImageField(upload_to='alerts/', blank=True, null=True)
    alert_background_image=models.ImageField(upload_to='alerts/', blank=True, null=True)
    footer_background_color=models.CharField(max_length=50, blank=True, null=True,default='')
    header_text_color=models.CharField(max_length=50, blank=True, null=True,default='')
    header_logo_height=models.IntegerField(default=0, blank=True, null=True)
    alternate_footer_image=models.ImageField(upload_to='alerts/', blank=True, null=True)
    footer_logo_height=models.IntegerField(default=0, blank=True, null=True)
    team_image_boolean=models.BooleanField(default=False)
    header_custom_message_font_color=models.CharField(max_length=50, blank=True, null=True,default='')
    border_thickness=models.IntegerField(default=0, blank=True, null=True)
    info_logo=models.ImageField(upload_to='alerts/', blank=True, null=True)
    footer_bar_height=models.IntegerField(default=0, blank=True, null=True)
    alert_background_color=models.CharField(max_length=50, blank=True, null=True,default='')
    show_footer_logo=models.BooleanField(default=False)
    team_image_align=models.CharField(max_length=50, blank=True, null=True,default='')
    new_logo=models.ImageField(upload_to='alerts/', blank=True, null=True)
    border_color=models.CharField(max_length=50, blank=True, null=True,default='')
    footer_background_image=models.ImageField(upload_to='alerts/', blank=True, null=True)
    updated_at=models.DateTimeField(auto_now=True)
    header_logo_width=models.IntegerField(default=0, blank=True, null=True)
    footer_logo_width=models.IntegerField(default=0, blank=True, null=True)
    footer_font_size=models.IntegerField(default=0, blank=True, null=True)
    footer_align=models.CharField(max_length=50, blank=True, null=True,default='')
    team_image=models.ImageField(upload_to='alerts/', blank=True, null=True,default='alerts/qcomm.png')
    show_alert_footer=models.BooleanField(default=False)
    enable_custom_header_width=models.BooleanField(default=False)
    enable_custom_header_height=models.BooleanField(default=False)
    enable_custom_footer_width=models.BooleanField(default=False)
    enable_custom_footer_height=models.BooleanField(default=False)
    enable_ticker_custom_header_width=models.BooleanField(default=False)
    enable_ticker_custom_header_height=models.BooleanField(default=False)
    enable_ticker_custom_width=models.CharField(max_length=50, blank=True, null=True,default='')
    enable_ticker_custom_height=models.CharField(max_length=50, blank=True, null=True)
    body_text_color=models.CharField(max_length=50, blank=True, null=True,default='')

    ticker_border_thickness=models.IntegerField(default=0, blank=True, null=True)
    ticker_border_color=models.CharField(max_length=50, blank=True, null=True,default='')
    ticker_header_logo=models.ImageField(upload_to='alerts/', blank=True, null=True)
    ticker_background_color=models.CharField(max_length=50, blank=True, null=True,default='')
    ticker_body_text_color=models.CharField(max_length=50, blank=True, null=True,default='')

    skin_type=models.CharField(max_length=100, blank=True, null=True, default='PopupAlert')

    footer_image=models.ImageField(upload_to='alerts/', blank=True, null=True)


    




    class Meta:
            ordering = ['created_at']

class Schedule(models.Model):
    enabled=models.BooleanField(default=False)
    schedule_choice=models.CharField(max_length=100,blank=True, null=True, default=None)
    
    once_start_date=models.DateTimeField(blank=True, null=True, default=None)
    once_end_date=models.DateTimeField(blank=True, null=True, default=None)

    daily_day_choice=models.CharField(max_length=100,blank=True, null=True, default=None)
    
    weekly_choice=models.CharField(max_length=100,blank=True, null=True, default=None)
    weekly_day=models.CharField(max_length=500,blank=True, null=True, default=None)
    
    monthly_choice=models.CharField(max_length=100,blank=True, null=True, default=None)
    monthly_date=models.CharField(max_length=10,blank=True, null=True, default=None)
    monthly_day_count=models.CharField(max_length=10,blank=True, null=True, default=None)
    monthly_day_choice=models.CharField(max_length=100,blank=True, null=True, default=None)
    month_count_by_day=models.CharField(max_length=100,blank=True, null=True, default=None)
    month_count_by_date=models.CharField(max_length=100,blank=True, null=True, default=None)

    yearly_choice=models.CharField(max_length=100,blank=True, null=True, default=None)
    yearly_date=models.CharField(max_length=10,blank=True, null=True, default=None)
    yearly_month_by_day=models.CharField(max_length=100,blank=True, null=True, default=None)
    yearly_month_by_date=models.CharField(max_length=100,blank=True, null=True, default=None)
    yearly_day_count=models.CharField(max_length=10,blank=True, null=True, default=None)
    yearly_day=models.CharField(max_length=100,blank=True, null=True, default=None)
    
    schedule_date_start=models.DateField(blank=True, null=True, default=None)
    schedule_end_choice=models.CharField(max_length=100,blank=True, null=True, default=None)
    end_after_occurrence=models.CharField(max_length=100,blank=True, null=True, default=None)
    end_after_date=models.DateField(blank=True, null=True, default=None)

    alert_start_time=models.TimeField(blank=True, null=True, default=None)
    alert_end_time=models.TimeField(blank=True, null=True, default=None)

class PopupAlert(models.Model):
    """
    PopupAlert model
    """
    name= models.CharField(max_length=200, blank=True, null=True, default=None)
    html= models.TextField(blank=True, null=True, default=None)
    body = models.TextField(blank=True, null=True)
    body_text= models.TextField(blank=True, null=True)
    body_audio_file= models.FileField(upload_to='alerts/audio/', blank=True, null=True, default=None)
    high_priority = models.BooleanField(default=False,blank=True, null=True)
    acknowledgement_required = models.BooleanField(default=False,blank=True, null=True)
    unobtrusive = models.BooleanField(default=False,blank=True, null=True)
    self_distructive = models.BooleanField(default=False,blank=True, null=True)
    auto_close = models.BooleanField(default=True,blank=True, null=True)
    auto_close_time = models.IntegerField(default=10, blank=True, null=True)
    alert_type=models.CharField(max_length=100, blank=True, null=True, default='PopupAlert')
    allow_manual_close = models.BooleanField(default=False,blank=True, null=True)
    lifetime_given = models.BooleanField(default=False,blank=True, null=True)
    lifetime = models.IntegerField(default=0, blank=True, null=True)
    lifetime_option = models.CharField(max_length=50, blank=True, null=True)
    add_print_button = models.BooleanField(default=False,blank=True, null=True)
    allow_feedback = models.BooleanField(default=False,blank=True, null=True)
    scheduled_data= models.ForeignKey(Schedule, on_delete=models.DO_NOTHING, blank=True, null=True)
    scheduled = models.BooleanField(default=False,blank=True, null=True)
    schedule_option = models.CharField(max_length=50, blank=True, null=True)
    schedule_time_start = models.DateTimeField ( blank=True, null=True, default=None)
    schedule_time_end = models.DateTimeField(blank=True, null=True, default=None)
    reminder = models.BooleanField(default=False,blank=True, null=True)
    reminder_time_list = models.CharField(max_length=50, blank=True, null=True)
    width = models.IntegerField(default=0, blank=True, null=True)
    height = models.IntegerField(default=0, blank=True, null=True)
    position = models.CharField(max_length=50, blank=True, null=True)
    resizable = models.BooleanField(default=False,blank=True, null=True)
    fullscreen = models.CharField(max_length=50, blank=True, null=True)
    whatsapp_alert = models.BooleanField(default=False,blank=True, null=True)
    email_alert = models.BooleanField(default=False,blank=True, null=True)
    sms_alert = models.BooleanField(default=False,blank=True, null=True)
    call_alert= models.BooleanField(default=False,blank=True, null=True)
    teams_alert = models.BooleanField(default=False,blank=True, null=True)
    device_type = models.CharField(max_length=50, blank=True, null=True)
    skin=models.ForeignKey(AlertSkins, on_delete=models.DO_NOTHING, blank=True, null=True)
    draft=models.BooleanField(default=True,blank=True, null=True)
    created_by= models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
            ordering = ['-created_at']


class TickerAlert(models.Model):
    """
    PopupAlert model
    """
    name= models.CharField(max_length=200, blank=True, null=True, default=None)
    body = models.TextField(blank=True, null=True)
    body_for_client = models.TextField(blank=True, null=True)
    body_text= models.TextField(blank=True, null=True)
    html= models.TextField(blank=True, null=True, default=None)
    high_priority = models.BooleanField(default=False)
    acknowledgement_required = models.BooleanField(default=False)
    unobtrusive = models.BooleanField(default=False,blank=True, null=True)
    self_distructive = models.BooleanField(default=False)
    auto_close = models.BooleanField(default=False)
    auto_close_time = models.IntegerField(default=0)
    alert_type=models.CharField(max_length=100, blank=True, null=True, default='TickerAlert')
    allow_manual_close = models.BooleanField(default=False)
    lifetime_given = models.BooleanField(default=False)
    lifetime = models.IntegerField(default=0)
    lifetime_option = models.CharField(max_length=50, blank=True, null=True)
    speed=models.CharField(max_length=50, blank=True, null=True)
    allow_feedback = models.BooleanField(default=False)
    scheduled_data= models.ForeignKey(Schedule, on_delete=models.DO_NOTHING, blank=True, null=True)
    scroll_direction=models.CharField(max_length=50, blank=True, null=True)
    reminder = models.BooleanField(default=False)
    reminder_time_list = models.CharField(max_length=50, blank=True, null=True)
    position = models.CharField(max_length=50, blank=True, null=True)
    device_type = models.CharField(max_length=50, blank=True, null=True)
    email_alert = models.BooleanField(default=False,blank=True, null=True)
    sms_alert = models.BooleanField(default=False,blank=True, null=True)
    call_alert= models.BooleanField(default=False,blank=True, null=True)
    teams_alert = models.BooleanField(default=False,blank=True, null=True)
    skin=models.ForeignKey(AlertSkins, on_delete=models.DO_NOTHING, blank=True, null=True)
    draft=models.BooleanField(default=True,blank=True, null=True)
    created_by= models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class RsvpAlert(models.Model):
    """
    PopupAlert model
    """
    name= models.CharField(max_length=200, blank=True, null=True, default=None)
    body = models.TextField(blank=True, null=True)
    body_text= models.TextField(blank=True, null=True)
    html= models.TextField(blank=True, null=True, default=None)
    high_priority = models.BooleanField(default=False)
    self_distructive = models.BooleanField(default=False)
    auto_close = models.BooleanField(default=False)
    auto_close_time = models.IntegerField(default=0)
    lifetime_given = models.BooleanField(default=False)
    lifetime = models.IntegerField(default=0)
    alert_type=models.CharField(max_length=100, blank=True, null=True, default='RsvpAlert')
    lifetime_option = models.CharField(max_length=50, blank=True, null=True)
    allow_feedback = models.BooleanField(default=False)
    height=models.IntegerField(default=0)
    width=models.IntegerField(default=0)
    position=models.CharField(max_length=50, blank=True, null=True)
    resizable=models.BooleanField(default=False)
    fullscreen=models.CharField(max_length=50, blank=True, null=True)
    question_1=models.CharField(max_length=100, blank=True, null=True)
    question1_option_1=models.CharField(max_length=100, blank=True, null=True)
    question1_option_2=models.CharField(max_length=100, blank=True, null=True)
    question_2_selected=models.BooleanField(default=False)
    question_2=models.CharField(max_length=100, blank=True, null=True)
    scheduled_data= models.ForeignKey(Schedule, on_delete=models.DO_NOTHING, blank=True, null=True)
    # scheduled = models.BooleanField(default=False)
    # schedule_option = models.CharField(max_length=50, blank=True, null=True)
    # schedule_time_start = models.DateTimeField(blank=True, null=True)
    # schedule_time_end = models.DateTimeField(blank=True, null=True)
    skin=models.ForeignKey(AlertSkins, on_delete=models.DO_NOTHING, blank=True, null=True)
    device_type = models.CharField(max_length=50, blank=True, null=True)
    draft=models.BooleanField(default=True,blank=True, null=True)
    created_by= models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    


class VideoAlert(models.Model):
    
    name= models.CharField(max_length=200, blank=True, null=True, default=None)
    body = models.TextField(blank=True, null=True)
    i_frame= models.TextField(blank=True, null=True)
    body_text= models.TextField(blank=True, null=True)
    html= models.TextField(blank=True, null=True, default=None)
    mute=models.BooleanField(default=False)
    video_url=models.CharField(max_length=300, blank=True, null=True)
    controls=models.BooleanField(default=False)
    loop=models.BooleanField(default=False)
    autoplay=models.BooleanField(default=False)
    high_priority = models.BooleanField(default=False)
    self_distructive = models.BooleanField(default=False)
    acknowledgement_required = models.BooleanField(default=False)
    auto_close = models.BooleanField(default=False)
    auto_close_time = models.IntegerField(default=0,blank=True, null=True)
    allow_manual_close = models.BooleanField(default=False)
    lifetime_given = models.BooleanField(default=False)
    lifetime = models.IntegerField(default=0,blank=True, null=True)
    lifetime_option = models.CharField(max_length=50, blank=True, null=True)
    scheduled_data= models.ForeignKey(Schedule, on_delete=models.DO_NOTHING, blank=True, null=True)
    fullscreen=models.CharField(max_length=50, blank=True, null=True)
    width=models.IntegerField(default=0)
    height=models.IntegerField(default=0)
    position=models.CharField(max_length=50, blank=True, null=True)
    resizable=models.BooleanField(default=False)
    draft=models.BooleanField(default=True,blank=True, null=True)
    skin=models.ForeignKey(AlertSkins, on_delete=models.DO_NOTHING, blank=True, null=True)
    alert_type=models.CharField(max_length=100, blank=True, null=True, default='VideoAlert')
    created_by= models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
            ordering = ['-created_at']


class Synchronization(models.Model):
    """
    Synchronization model
    """
    name = models.CharField(max_length=100, blank=True, null=True)
    domain= models.CharField(max_length=100, blank=True, null=True)
    port= models.IntegerField(default=0)
    username= models.CharField(max_length=100, blank=True, null=True)
    password= models.CharField(max_length=100, blank=True, null=True)
    sync_ou= models.CharField(max_length=100, blank=True, null=True) #all,selected,none
    ou_list=models.TextField(blank=True, null=True, default='[]')
    ou_tree=models.TextField(blank=True, null=True)
    sync_group= models.CharField(max_length=100, blank=True, null=True) #all,selected
    group_list=models.TextField(blank=True, null=True)
    add_new_items_only= models.BooleanField(default=True)
    disabled_account_sync= models.BooleanField(default=False)
    sync_computers= models.BooleanField(default=False)
    auto_sync= models.BooleanField(default=False)
    auto_sync_seconds_gap= models.IntegerField(default=0)
    use_ssl= models.BooleanField(default=False)
    running_time= models.DateTimeField(blank=True, null=True)

    groups_synced= models.IntegerField(default=0, blank=True, null=True)
    computers_synced= models.IntegerField(default=0, blank=True, null=True)
    users_synced= models.IntegerField(default=0, blank=True, null=True)
    ou_synced= models.IntegerField(default=0, blank=True, null=True)

    last_sync_time= models.DateTimeField(blank=True, null=True)
    status= models.TextField(blank=True, null=True, default='Not Synced')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    

class AD_OU(models.Model):
    ou_name= models.TextField(blank=True, null=True) 
    domain= models.TextField(blank=True, null=True) 
    distinguished_name= models.TextField(blank=True, null=True)

class AD_Users(models.Model):
    username= models.TextField(blank=True, null=True) #sAMAccountName
    domain= models.TextField(blank=True, null=True) #princial name split at @ [1]
    display_name= models.TextField(blank=True, null=True) #displayName
    distinguished_name= models.TextField(blank=True, null=True) #distinguishedName
    object_category= models.TextField(blank=True, null=True) #objectCategory
    member_of= models.TextField(blank=True, null=True) #memberOf
    user_account_control= models.IntegerField(default=0, blank=True, null=True) #userAccountControl
    email= models.CharField(max_length=100, blank=True, null=True) #mail
    phone= models.CharField(max_length=50, blank=True, null=True) #telephoneNumber
    online = models.BooleanField(default=False)
    client_version= models.CharField(max_length=50, blank=True, null=True, default='') #clientVersion
    last_online_time= models.DateTimeField(blank=True, null=True ,default=None)
    reg_date= models.DateTimeField(auto_now_add=True)
    history= models.TextField(blank=True, null=True, default='[]') 
    play_sound= models.BooleanField(default=False)
    selected_language_id= models.IntegerField(default=None, blank=True, null=True)
    unobtrusive_mode= models.BooleanField(default=False) 
    


class AD_Groups(models.Model):
    group_name= models.TextField(blank=True,null=True) 
    domain = models.TextField(blank=True, null=True) 
    distinguished_name= models.CharField(max_length=500, blank=True, null=True)
    
    
class Local_Company_Branch(models.Model):
    name=models.CharField(max_length=200, blank=True, null=True)
    
class Local_OU(models.Model):
    name= models.TextField(blank=True, null=True)
    branch= models.ForeignKey(Local_Company_Branch, on_delete=models.DO_NOTHING, blank=True, null=True)
    
class Local_Groups(models.Model):
    name = models.TextField(blank=True, null=True)
    ou = models.ForeignKey(Local_OU, on_delete=models.DO_NOTHING, blank=True, null=True)

class Local_Users(models.Model):
    username= models.CharField(max_length=200)
    ou= models.ForeignKey(Local_OU, on_delete=models.DO_NOTHING, blank=True, null=True)
    groups= models.TextField(blank=True, null=True, default='[]')
    branch= models.ForeignKey(Local_Company_Branch, on_delete=models.DO_NOTHING,default=None, blank=True, null=True)
    client_version= models.CharField(max_length=50, blank=True, null=True, default='') #clientVersion
    unobtrusive_mode= models.BooleanField(default=False, blank=True, null=True)
    play_sound= models.BooleanField(default=False, blank=True, null=True)
    user= models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)
    device_id= models.CharField(max_length=250, blank=True, null=True, default=None)
    history= models.TextField(blank=True, null=True, default='[]')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
class ImportLocalUsers(models.Model):
   file=models.FileField(upload_to='import_local_users',blank=True, null=True)
   branch_id=models.IntegerField(blank=True, null=True)
   
    
class LocalImport(models.Model):
    name = models.CharField(max_length=100, blank=True, null=True)
    file =models.ForeignKey(ImportLocalUsers, on_delete=models.DO_NOTHING, blank=True, null=True)
    branch= models.ForeignKey(Local_Company_Branch, on_delete=models.DO_NOTHING, blank=True, null=True)
    user_data= models.TextField(blank=True, null=True, default='[]')
    data_available= models.BooleanField(default=False, blank=True, null=True)
    running_time= models.DateTimeField(blank=True, null=True)
    last_sync_time= models.DateTimeField(blank=True, null=True)
    status= models.TextField(blank=True, null=True, default='Not Synced')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class WallpaperAlert(models.Model):
    name=models.CharField(max_length=200, blank=True, null=True)
    image=models.CharField(max_length=500, blank=True, null=True,default='')
    position=models.CharField(max_length=100, blank=True, null=True, default='center')
    alert_type=models.CharField(max_length=100, blank=True, null=True, default='WallpaperAlert')
    display_time=models.IntegerField(default=0, blank=True, null=True)
    scheduled = models.BooleanField(default=False)
    start_date_time=models.DateTimeField(blank=True, null=True)
    end_date_time=models.DateTimeField(blank=True, null=True)
    status=models.CharField(max_length=100, blank=True, null=True, default='Active')
    active_users=models.TextField(blank=True, null=True, default='[]')
    broadcast=models.BooleanField(default=False, blank=True, null=True)
    eligible_users_list=models.TextField(blank=True, null=True, default='')
    approved_status=models.CharField(max_length=100, blank=True, null=True, default='Approved')
    approved_message=models.TextField(blank=True, null=True, default='')
    created_date = models.DateTimeField(auto_now_add=True)
    sent_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    updated_date = models.DateTimeField(auto_now=True)


    approval_record=models.BooleanField(default=False, blank=True, null=True)

    class Meta:
            ordering = ['-created_date']


class LockscreenAlert(models.Model):
    name=models.CharField(max_length=100, blank=True, null=True)
    image=models.CharField(max_length=500, blank=True, null=True,default='')
    position=models.CharField(max_length=100, blank=True, null=True, default='center')
    alert_type=models.CharField(max_length=100, blank=True, null=True, default='LockscreenAlert')
    display_time=models.IntegerField(default=0, blank=True, null=True)
    scheduled = models.BooleanField(default=False)
    start_date_time=models.DateTimeField(blank=True, null=True)
    end_date_time=models.DateTimeField(blank=True, null=True)
    status=models.CharField(max_length=100, blank=True, null=True, default='Active')
    active_users=models.TextField(blank=True, null=True, default='[]')
    broadcast=models.BooleanField(default=False, blank=True, null=True)
    eligible_users_list=models.TextField(blank=True, null=True, default='')
    approved_status=models.CharField(max_length=100, blank=True, null=True, default='Approved')
    approved_message=models.TextField(blank=True, null=True, default='')
    created_date = models.DateTimeField(auto_now_add=True)
    sent_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    updated_date = models.DateTimeField(auto_now=True)

    approval_record=models.BooleanField(default=False, blank=True, null=True)

    class Meta:
            ordering = ['-created_date']



class ScreenSaverAlert(models.Model):
    name=models.CharField(max_length=100, blank=True, null=True)
    content_type=models.CharField(max_length=100, blank=True, null=True, default='')
    image=models.CharField(max_length=500, blank=True, null=True, default='')
    video=models.CharField(max_length=500, blank=True, null=True, default='')
    html_image=models.CharField(max_length=500, blank=True, null=True, default='')
    html=models.TextField(blank=True, null=True, default='')
    alert_type=models.CharField(max_length=100, blank=True, null=True, default='ScreensaverAlert')
    display_time=models.IntegerField(default=0, blank=True, null=True)
    scheduled = models.BooleanField(default=False)
    start_date_time=models.DateTimeField(blank=True, null=True)
    end_date_time=models.DateTimeField(blank=True, null=True)
    status=models.CharField(max_length=100, blank=True, null=True, default='Active')
    active_users=models.TextField(blank=True, null=True, default='[]')
    broadcast=models.BooleanField(default=False, blank=True, null=True)
    eligible_users_list=models.TextField(blank=True, null=True, default='')
    approved_status=models.CharField(max_length=100, blank=True, null=True, default='Approved')
    approved_message=models.TextField(blank=True, null=True, default='')
    created_date = models.DateTimeField(auto_now_add=True)
    sent_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    updated_date = models.DateTimeField(auto_now=True)

    approval_record=models.BooleanField(default=False, blank=True, null=True)

    class Meta:
            ordering = ['-created_date']




class Survey(models.Model):
    title=models.CharField(max_length=200, blank=True, null=True)
    type=models.CharField(max_length=100, blank=True, null=True)
    name=models.CharField(max_length=200, blank=True, null=True)
    html=models.TextField(blank=True, null=True, default='')
    allow_to_close=models.BooleanField(default=False, blank=True, null=True)
    anonymous_survey=models.BooleanField(default=False, blank=True, null=True)
    alert_type=models.CharField(max_length=100, blank=True, null=True, default='SurveyAlert')
    questions=models.TextField(blank=True, null=True)
    lifetime_boolean=models.BooleanField(default=False, blank=True, null=True)
    lifetime=models.IntegerField(default=0, blank=True, null=True)
    lifetime_choice=models.CharField(max_length=100, blank=True, null=True)
    scheduled=models.BooleanField(default=False, blank=True, null=True)
    schedule_start_date=models.DateTimeField(blank=True, null=True)
    schedule_end_date=models.DateTimeField(blank=True, null=True)
    skin=models.ForeignKey(AlertSkins, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)
    width=models.IntegerField(default=0, blank=True, null=True)
    height=models.IntegerField(default=0, blank=True, null=True)
    template=models.BooleanField(default=True, blank=True, null=True)  # if true, then it is a template
    fullscreen_or_size=models.CharField(max_length=100, blank=True, null=True, default='size')
    resizable=models.BooleanField(default=False, blank=True, null=True)
    position=models.CharField(max_length=100, blank=True, null=True)

    text_align=models.CharField(max_length=100, blank=True, null=True, default='left')

    created_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)



    class Meta:
            ordering = ['-created_date']


class AlertsDataBase(models.Model):
    name=models.CharField(max_length=200, blank=True, null=True)
    alert_type=models.CharField(max_length=100, blank=True, null=True)
    parent_alert_id=models.IntegerField(blank=True, null=True,default=None)
    popup_alert=models.ForeignKey(PopupAlert, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)
    ticker_alert=models.ForeignKey(TickerAlert, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)
    rsvp_alert=models.ForeignKey(RsvpAlert, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)
    survey_alert=models.ForeignKey(Survey, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)
    video_alert=models.ForeignKey(VideoAlert, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)
    wallpaper_alert=models.ForeignKey(WallpaperAlert, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)
    lockscreen_alert=models.ForeignKey(LockscreenAlert, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)
    screesaver_alert=models.ForeignKey(ScreenSaverAlert, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)
    broadcast=models.BooleanField(default=False, blank=True, null=True)
    eligible_users_list=models.TextField(blank=True, null=True, default='')
    sent_users_list=models.TextField(blank=True, null=True, default='')
    recieved_users_list=models.TextField(blank=True, null=True, default='')
    displayed_users_list=models.TextField(blank=True, null=True, default='')
    acknowledged_users_list=models.TextField(blank=True, null=True, default='')
    liked_users_list=models.TextField(blank=True, null=True, default='')
    like_count=models.IntegerField(default=0, blank=True, null=True)
    rsvp_answers=models.TextField(blank=True, null=True, default='')
    survey_answers=models.TextField(blank=True, null=True, default='')
    archieve=models.BooleanField(default=False, blank=True, null=True)
    once_start_date=models.DateTimeField(blank=True, null=True)
    once_end_date=models.DateTimeField(blank=True, null=True)
    status=models.CharField(max_length=100, blank=True, null=True, default='Status not Updated')
    sent_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)
    approved_status=models.CharField(max_length=100, blank=True, null=True, default='Approved')
    approved_message=models.TextField(blank=True, null=True, default='')
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    approval_record=models.BooleanField(default=False, blank=True, null=True)

    class Meta:
        ordering = ['-created_date']







class ImageDatabase(models.Model):
    name=models.CharField(max_length=500, blank=True, null=True)
    # image=VersatileImageField(upload_to='images_database/', blank=True, null=True)
    image=models.ImageField(upload_to='images_database/', blank=True, null=True)
    uploaded_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_date']

class VideoDatabase(models.Model):
    name=models.CharField(max_length=200, blank=True, null=True)
    video=models.FileField(upload_to='videos_database/', blank=True, null=True)
    uploaded_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)





class Policies(models.Model):
    name=models.CharField(max_length=200, default='')
    role=models.CharField(max_length=200, default='')
    access_control_grant_full_access_boolean=models.BooleanField(default=False, blank=True, null=True)
    access_control_list=models.TextField(default='[]') #json_object
    recipients_list_choice=models.CharField(max_length=100, default='')#all or selected
    users_list=models.TextField(default='[]') #json_object
    groups_list=models.TextField(default='[]') #json_object
    top_groups=models.TextField(default='[]') #json_object
    computers_list=models.TextField(default='[]') #json_object
    ous_list=models.TextField(default='[]') #json_object
    ous_tree=models.TextField(default='[]') #json_object
    alert_skin_choice=models.CharField(max_length=100, default='')#all or selected
    alert_skin_id_list=models.TextField(default='[]') #json_object
    publisher_view_rights_choice=models.CharField(max_length=100, default='')#all or selected
    alerts_template_view_rights_choice=models.CharField(max_length=100, default='all')#all or selected
    alert_setting_choice=models.CharField(max_length=100, default='')#all or selected
    alert_setting_list=models.TextField(default='[]') #json_object

    device_group=models.TextField(default='[]')

    created_date = models.DateTimeField(auto_now_add=True,null=True)
    updated_date = models.DateTimeField(auto_now=True,null=True)


class Publishers(models.Model):
    user=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    last_password_change_time=models.DateTimeField(blank=True, null=True)
    number_of_logins=models.IntegerField(default=0, blank=True, null=True)
    number_of_failed_logins=models.IntegerField(default=0, blank=True, null=True)
    last_login_time=models.DateTimeField(blank=True, null=True)
    policy=models.ForeignKey(Policies, on_delete=models.DO_NOTHING, blank=True, null=True)
    enabled=models.BooleanField(default=True, blank=True, null=True)
    interface_language=models.CharField(max_length=100, default='en', blank=True, null=True)
    start_page=models.CharField(max_length=100, default='device', blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    logins= models.TextField(blank=True, null=True, default='[]')
    ip_logins= models.TextField(blank=True, null=True, default='{}')

    #for dahboard_widgets
    isLastAlerts=models.BooleanField(default=False,blank=True,null=True)
    isEmergencyAlert=models.BooleanField(default=False,blank=True,null=True)
    isCreateAlert=models.BooleanField(default=False,blank=True,null=True)
    isUserDetails=models.BooleanField(default=False,blank=True,null=True)
    isUserStatistics=models.BooleanField(default=False,blank=True,null=True)
    isAlertDetails=models.BooleanField(default=False,blank=True,null=True)
    isSurveyDetails=models.BooleanField(default=False,blank=True,null=True)
    isClientVersion=models.BooleanField(default=False,blank=True,null=True)

    class Meta:
            ordering = ['-created_date']


class MyFileStorage(FileSystemStorage):

    # This method is actually defined in Storage
    def get_available_name(self, name, max_length=None):
        if self.exists(name):
            os.remove(os.path.join(settings.MEDIA_ROOT, name))
        return name # simply returns the name passed


class Settings(models.Model):
    get_help=models.BooleanField(default=False, blank=True, null=True)
    default_language=models.CharField(max_length=100, default='en', blank=True, null=True)
    digital_signage_default_time=models.IntegerField(default=0, blank=True, null=True)
    date_format=models.CharField(max_length=100, default='dd/MM/yyyy', blank=True, null=True)
    time_format=models.CharField(max_length=100, default='HH:mm:ss', blank=True, null=True)
    
    #email
    smtp_server=models.CharField(max_length=100, default='', blank=True, null=True)
    smtp_port=models.IntegerField(default=0, blank=True, null=True)
    smtp_use_ssl=models.BooleanField(default=False, blank=True, null=True)
    smtp_use_tls=models.BooleanField(default=False, blank=True, null=True)
    smtp_use_authentication=models.BooleanField(default=False, blank=True, null=True)
    smtp_username=models.CharField(max_length=100, default='', blank=True, null=True)
    smtp_password=models.CharField(max_length=100, default='', blank=True, null=True)
    smtp_from_address=models.CharField(max_length=100, default='', blank=True, null=True)
    smtp_logging=models.BooleanField(default=False, blank=True, null=True)
    smtp_logs=models.TextField(default='[]', blank=True, null=True)

    
    #sms
    sms_username=models.CharField(max_length=100, default='', blank=True, null=True) # sy4vuheq
    sms_password=models.CharField(max_length=100, default='', blank=True, null=True) # SGfjRwFo
    
    #sessions
    maximum_sessions_boolean=models.BooleanField(default=False, blank=True, null=True)
    maximum_sessions_count=models.IntegerField(default=10, blank=True, null=True)

    maximum_sessions_per_user_boolean=models.BooleanField(default=False, blank=True, null=True)
    maximum_sessions_per_user_count=models.IntegerField(default=5, blank=True, null=True)

    expiration_time_minute_boolean=models.BooleanField(default=False, blank=True, null=True)
    expiration_time_minute=models.IntegerField(default=30, blank=True, null=True)

    current_server_sessions=models.TextField(default='[]', blank=True, null=True)
    current_server_ip_sessions=models.TextField(default='{}', blank=True, null=True)

    voice_username=models.CharField(max_length=100, default='', blank=True, null=True) # clicknsend
    voice_api_key=models.CharField(max_length=100, default='', blank=True, null=True) # clicknsend

    #logs settings
    trace_logs = models.BooleanField(default=False, blank=True, null=True)
    info_logs = models.BooleanField(default=False, blank=True, null=True)
    debug_logs = models.BooleanField(default=False, blank=True, null=True)
    error_logs = models.BooleanField(default=False, blank=True, null=True)
    fatal_logs = models.BooleanField(default=False, blank=True, null=True)
    logs_duration = models.IntegerField(default=0, blank=True, null=True)

    #client autoupdate
    client_file = models.FileField(upload_to='client_msi/', blank=True, null=True, storage=MyFileStorage())
    uploaded_version = models.CharField(max_length=100, default='0.0', blank=True, null=True)
    maximum_client_connection = models.IntegerField(default=100, blank=True, null=True)
    client_connection_lifetime_minutes = models.IntegerField(default=30, blank=True, null=True)

    #password policy
    password_policy_enabled = models.BooleanField(default=False, blank=True, null=True)
    password_policy_min_length = models.IntegerField(default=8, blank=True, null=True)
    password_policy_max_length = models.IntegerField(default=20, blank=True, null=True)
    password_policy_min_lower_case = models.IntegerField(default=1, blank=True, null=True)
    password_policy_min_upper_case = models.IntegerField(default=1, blank=True, null=True)
    password_policy_min_digit = models.IntegerField(default=1, blank=True, null=True)
    password_policy_min_symbol = models.IntegerField(default=1, blank=True, null=True)
    password_expiry_enabled = models.BooleanField(default=False, blank=True, null=True)
    password_expiry_days = models.IntegerField(default=30, blank=True, null=True)
    password_expiry_change_password_days = models.IntegerField(default=-1, blank=True, null=True)
    account_lockup_enabled = models.BooleanField(default=False, blank=True, null=True)
    attemps_count_before_lockup = models.IntegerField(default=5, blank=True, null=True)
    time_to_keep_locked_up = models.IntegerField(default=30, blank=True, null=True)
    lockup_message = models.TextField(default='The Account has been locked out. Please contact your system administrator.', blank=True, null=True)
    password_recovery_on_lockscreen = models.BooleanField(default=False, blank=True, null=True)

    client_polling_interval = models.IntegerField(default=180, blank=True, null=True)




class DefaultSettings(models.Model):
    alerts_default_page=models.CharField(max_length=100, default='popup')
    email=models.BooleanField(default=False, blank=True, null=True)
    sms=models.BooleanField(default=False, blank=True, null=True)
    text_to_call=models.BooleanField(default=False, blank=True, null=True)
    windowed_fullscreen=models.CharField(max_length=100, default='window')
    width=models.IntegerField(default=40, blank=True, null=True)
    height=models.IntegerField(default=50, blank=True, null=True)
    alert_position=models.CharField(max_length=100, default='bottom-right')
    ticker_position=models.CharField(max_length=100, default='bottom')
    high_priority_alert=models.BooleanField(default=True, blank=True, null=True)
    acknowledgement_required=models.BooleanField(default=False, blank=True, null=True)
    self_destructing_alert=models.BooleanField(default=False, blank=True, null=True)
    autoclose_boolean=models.BooleanField(default=True, blank=True, null=True)
    autoclose_time_seconds=models.IntegerField(default=10, blank=True, null=True)
    allow_manual_close=models.BooleanField(default=False, blank=True, null=True)
    schedule_alert=models.BooleanField(default=False, blank=True, null=True)
    lifetime_choice=models.CharField(max_length=100, default='day')
    lifetime_count=models.IntegerField(default=2, blank=True, null=True)
    default_email=models.CharField(max_length=100, default='', blank=True, null=True)
    default_sms_number=models.CharField(max_length=100, default='', blank=True, null=True)
    default_teams_address=models.CharField(max_length=200, default='', blank=True, null=True)
    default_text_to_call_number=models.CharField(max_length=100, default='', blank=True, null=True)

    signage_default_background_image=models.ImageField(upload_to='signage_background_image/', blank=True, null=True,default='alerts/code-screen.jpg')


class AlertLanguages(models.Model):
    name=models.CharField(max_length=100, default='')
    code=models.CharField(max_length=100, default='')
    is_default=models.BooleanField(default=False, blank=True, null=True)


class AdminProfile(models.Model):
    interface_language=models.CharField(max_length=100, default='English', blank=True, null=True)
    start_page=models.CharField(max_length=100, default='dashboard', blank=True, null=True)
    logins= models.TextField(blank=True, null=True, default='[]')
    ip_logins= models.TextField(blank=True, null=True, default='{}')

    #for dahboard_widgets
    isLastAlerts=models.BooleanField(default=False,blank=True,null=True)
    isEmergencyAlert=models.BooleanField(default=False,blank=True,null=True)
    isCreateAlert=models.BooleanField(default=False,blank=True,null=True)
    isUserDetails=models.BooleanField(default=False,blank=True,null=True)
    isUserStatistics=models.BooleanField(default=False,blank=True,null=True)
    isAlertDetails=models.BooleanField(default=False,blank=True,null=True)
    isSurveyDetails=models.BooleanField(default=False,blank=True,null=True)
    isClientVersion=models.BooleanField(default=False,blank=True,null=True)




    
class ColorCode(models.Model):
    name=models.CharField(max_length=100, default='')
    code=models.CharField(max_length=100, default='')
    image=models.ImageField(upload_to='alerts/', blank=True, null=True)
    created_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    


class EmergencyPopup(models.Model):

    color_code =models.ForeignKey(ColorCode, on_delete=models.DO_NOTHING, blank=True, null=True)
    # color_code =models.CharField(max_length=200, blank=True, null=True, default=None)
    name= models.CharField(max_length=200, blank=True, null=True, default=None)
    html= models.TextField(blank=True, null=True, default=None)
    body = models.TextField(blank=True, null=True)
    body_text= models.TextField(blank=True, null=True)
    high_priority = models.BooleanField(default=False,blank=True, null=True)
    acknowledgement_required = models.BooleanField(default=False,blank=True, null=True)
    unobtrusive = models.BooleanField(default=False,blank=True, null=True)
    self_distructive = models.BooleanField(default=False,blank=True, null=True)
    auto_close = models.BooleanField(default=False,blank=True, null=True)
    auto_close_time = models.IntegerField(default=0, blank=True, null=True)
    alert_type=models.CharField(max_length=100, blank=True, null=True, default='EmergencyPopupAlert')
    allow_manual_close = models.BooleanField(default=False,blank=True, null=True)
    lifetime_given = models.BooleanField(default=False,blank=True, null=True)
    lifetime = models.IntegerField(default=0, blank=True, null=True)
    lifetime_option = models.CharField(max_length=50, blank=True, null=True)
    add_print_button = models.BooleanField(default=False,blank=True, null=True)
    allow_feedback = models.BooleanField(default=False,blank=True, null=True)
    scheduled_data= models.ForeignKey(Schedule, on_delete=models.DO_NOTHING, blank=True, null=True)
    # scheduled = models.BooleanField(default=False,blank=True, null=True)
    # schedule_option = models.CharField(max_length=50, blank=True, null=True)
    # schedule_time_start = models.DateTimeField ( blank=True, null=True, default=None)
    # schedule_time_end = models.DateTimeField(blank=True, null=True, default=None)
    reminder = models.BooleanField(default=False,blank=True, null=True)
    reminder_time_list = models.CharField(max_length=50, blank=True, null=True)
    width = models.IntegerField(default=0, blank=True, null=True)
    height = models.IntegerField(default=0, blank=True, null=True)
    position = models.CharField(max_length=50, blank=True, null=True)
    resizable = models.BooleanField(default=False,blank=True, null=True)
    fullscreen = models.CharField(max_length=50, blank=True, null=True)
    device_type = models.CharField(max_length=50, blank=True, null=True)
    skin=models.ForeignKey(AlertSkins, on_delete=models.DO_NOTHING, blank=True, null=True)
    broadcast=models.BooleanField(default=False,blank=True, null=True)
    eligible_users_list=models.TextField(blank=True, null=True, default='')
    whatsapp_alert = models.BooleanField(default=False,blank=True, null=True)
    call_alert= models.BooleanField(default=False,blank=True, null=True)
    sms_alert= models.BooleanField(default=False,blank=True, null=True)
    email_alert= models.BooleanField(default=False,blank=True, null=True)
    teams_alert = models.BooleanField(default=False,blank=True, null=True)
    created_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']


class EmergencyTicker(models.Model):

    color_code =models.ForeignKey(ColorCode, on_delete=models.DO_NOTHING, blank=True, null=True)
    name= models.CharField(max_length=200, blank=True, null=True, default=None)
    body = models.TextField(blank=True, null=True)
    body_text= models.TextField(blank=True, null=True)
    body_for_client = models.TextField(blank=True, null=True)
    html= models.TextField(blank=True, null=True, default=None)
    high_priority = models.BooleanField(default=False)
    acknowledgement_required = models.BooleanField(default=False)
    unobtrusive = models.BooleanField(default=False,blank=True, null=True)
    self_distructive = models.BooleanField(default=False)
    auto_close = models.BooleanField(default=False)
    auto_close_time = models.IntegerField(default=0)
    alert_type=models.CharField(max_length=100, blank=True, null=True, default='EmergencyTickerAlert')
    allow_manual_close = models.BooleanField(default=False)
    lifetime_given = models.BooleanField(default=False)
    lifetime = models.IntegerField(default=0)
    lifetime_option = models.CharField(max_length=50, blank=True, null=True)
    speed=models.CharField(max_length=50, blank=True, null=True)
    allow_feedback = models.BooleanField(default=False)
    scheduled_data= models.ForeignKey(Schedule, on_delete=models.DO_NOTHING, blank=True, null=True)
    scroll_direction=models.CharField(max_length=50, blank=True, null=True)
    reminder = models.BooleanField(default=False)
    reminder_time_list = models.CharField(max_length=50, blank=True, null=True)
    position = models.CharField(max_length=50, blank=True, null=True)
    device_type = models.CharField(max_length=50, blank=True, null=True)
    skin=models.ForeignKey(AlertSkins, on_delete=models.DO_NOTHING, blank=True, null=True)
    broadcast=models.BooleanField(default=False,blank=True, null=True)
    eligible_users_list=models.TextField(blank=True, null=True, default='')
    created_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        ordering = ['-created_at']


class DummyModel(models.Model):
    name=models.CharField(max_length=100, blank=True, null=True, default=None)


class Subscriptions(models.Model):
    name=models.CharField(max_length=200,unique=True)
    users_list=models.TextField(blank=True, null=True, default='[]')
    created_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)



class Templates(models.Model):
    name=models.CharField(max_length=100,unique=True)
    body=models.TextField(blank=True, null=True, default=None)
    created_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)



    
class Client(models.Model):
    clients=models.TextField(blank=True, null=True, default='[]')
    working=models.BooleanField(default=True)



class ClientsList(models.Model):
    logon_name=models.CharField(max_length=255,db_index=True)
    last_online_time=models.DateTimeField(blank=True, null=True)
    has_alert=models.BooleanField(default=True)
    has_alert_mobile=models.BooleanField(default=False)
    machine_name=models.CharField(max_length=255,blank=True, null=True) #not used

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)




class AlertsForUser(models.Model):
    username=models.CharField(max_length=255,db_index=True)
    alert_id_list=models.TextField(blank=True, null=True, default='[]')


class LicenseCount(models.Model):
    machine_name=models.CharField(max_length=255,db_index=True)
    last_online_time=models.DateTimeField(blank=True, null=True, default=None)
    created_at= models.DateTimeField(auto_now_add=True)
    updated_at= models.DateTimeField(auto_now=True)
    
    




class PostponeAlerts(models.Model):
    username=models.CharField(max_length=255,db_index=True)
    alert_id=models.IntegerField(default=0, blank=True, null=True)
    postpone_upto=models.DateTimeField(blank=True, null=True)
    notification_sent=models.BooleanField(default=False, blank=True, null=True)
    
class OTPModel(models.Model):
    user=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True,related_name='qcommotp')
    otp=models.CharField(max_length=6, blank=True, null=True)
    last_sent=models.DateTimeField(blank=True, null=True)




class GridContent(models.Model):
    name=models.CharField(max_length=100, default='', blank=True, null=True)
    media=models.TextField(default='[]')
    ticker_text=models.TextField(default='#ffffff', blank=True, null=True)
    ticker_text_color=models.CharField(max_length=100, default='', blank=True, null=True)
    ticker_visibility=models.CharField(max_length=100, default='over', blank=True, null=True)  #over or under
    ticker_position=models.CharField(max_length=100, default='bottom', blank=True, null=True)  #bottom or top
    ticker_font_size=models.IntegerField(default=10, blank=True, null=True)
    ticker_background_color=models.CharField(max_length=100, default='#000000', blank=True, null=True)
    youtube_video_link=models.CharField(max_length=500, default='', blank=True, null=True)

    iframe_source=models.CharField(max_length=100, default='youtube', blank=True, null=True)
    # canva_iframe_link=models.CharField(max_length=500, default='', blank=True, null=True)
    
    rss_feed_link=models.CharField(max_length=500, default='', blank=True, null=True)
    marquee_content_type=models.CharField(max_length=100, default='ticker', blank=True, null=True)
    template=models.BooleanField(default=False,null=True,blank=True)

    created_date = models.DateTimeField(auto_now_add=True,null=True)
    updated_date = models.DateTimeField(auto_now=True,null=True)



class Grid(models.Model):
    type=models.IntegerField(default=1, blank=True, null=True)  #1=portrait, 2=landscape
    content_1=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='content_1')
    content_2=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='content_2')
    content_3=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='content_3')
    content_4=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='content_4')
    content_5=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='content_5')
    ticker_text=models.TextField(default='', blank=True, null=True)
    ticker_text_color=models.CharField(max_length=100, default='', blank=True, null=True)
    ticker_visibility=models.CharField(max_length=100, default='left', blank=True, null=True)  #left or right
    ticker_position=models.CharField(max_length=100, default='bottom', blank=True, null=True)  #bottom or top
    ticker_font_size=models.IntegerField(default=10, blank=True, null=True)
    ticker_background_color=models.CharField(max_length=100, default='', blank=True, null=True)
    ticker_font=models.CharField(max_length=100, default='Roboto', blank=True, null=True)
    rss_feed_link=models.CharField(max_length=500, default='', blank=True, null=True)
    marquee_content_type=models.CharField(max_length=100, default='ticker', blank=True, null=True)


    unapproved_content_1=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='unapproved_content_1')
    unapproved_content_2=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='unapproved_content_2')
    unapproved_content_3=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='unapproved_content_3')
    unapproved_content_4=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='unapproved_content_4')
    unapproved_content_5=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='unapproved_content_5')
    unapproved_ticker_text=models.TextField(default='', blank=True, null=True)
    unapproved_ticker_text_color=models.CharField(max_length=100, default='', blank=True, null=True)
    unapproved_ticker_visibility=models.CharField(max_length=100, default='over', blank=True, null=True)  #over or under
    unapproved_ticker_position=models.CharField(max_length=100, default='bottom', blank=True, null=True)  #bottom or top
    unapproved_ticker_font_size=models.IntegerField(default=10, blank=True, null=True)
    unapproved_ticker_background_color=models.CharField(max_length=100, default='', blank=True, null=True)
    unapproved_rss_feed_link=models.CharField(max_length=500, default='', blank=True, null=True)
    unapproved_marquee_content_type=models.CharField(max_length=100, default='ticker', blank=True, null=True)


    widget=models.CharField(max_length=50, default='no_widget')  #clock_widget,weather_widget
    city=models.CharField(max_length=50,default='',blank=True, null=True)
    widget_position=models.CharField(max_length=50,default='right')

    layout=models.ForeignKey('Layout', on_delete=models.DO_NOTHING, blank=True, null=True)


    approved_status=models.BooleanField(default=False,null=True,blank=True)


    last_updated=models.DateTimeField(auto_now=True,null=True,blank=True)
    updated_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)



class ContentPlaylist(models.Model):
    name=models.CharField(max_length=200, default='',unique=True)
    grid=models.ForeignKey(Grid, on_delete=models.DO_NOTHING, blank=True, null=True)
    orientation=models.CharField(max_length=100, default='portrait')

    created_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_date']


class DeviceGroup(models.Model):
    name=models.CharField(max_length=200, default='',unique=True)
    parent=models.ForeignKey('self', on_delete=models.DO_NOTHING, blank=True, null=True)
    grid=models.ForeignKey(Grid, on_delete=models.DO_NOTHING, blank=True, null=True)


    orientation=models.CharField(max_length=100, default='portrait')
    refresh_time=models.IntegerField(default=0, blank=True, null=True)
    refresh_time_choice=models.CharField(max_length=100, default='')
    refresh_time_seconds=models.IntegerField(default=0, blank=True, null=True)



    default_playlist=models.ForeignKey(ContentPlaylist, on_delete=models.DO_NOTHING, blank=True, null=True)

    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    created_by = models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)


class DigitialSignageUsers(models.Model):
    name=models.CharField(max_length=200, default='',unique=True)
    unique_code=models.CharField(max_length=200, default='',unique=True)
    last_active=models.DateTimeField(null=True,blank=True)
    reload=models.BooleanField(default=False)


    group = models.ForeignKey(DeviceGroup, related_name='users', blank=True, null=True, on_delete=models.SET_NULL)

    # groups=models.ManyToManyField(DeviceGroup, related_name='users',blank=True)

    latitude=models.CharField(max_length=200, default='')
    longitude=models.CharField(max_length=200, default='')
    
    created_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)


class MediaDatabase(models.Model):
    media_type = models.CharField(max_length=200, blank=True, null=True, default=None)
    media_name = models.CharField(max_length=200, blank=True, null=True, default=None)
    media_file=models.FileField(upload_to='media_database',blank=True, null=True)
    media_image_thumbnail=models.ImageField(upload_to='media_database_thumbnails', blank=True, null=True)
    video_length_sec=models.IntegerField(default=0, blank=True, null=True)
    video_height=models.IntegerField(default=0, blank=True, null=True)
    video_width=models.IntegerField(default=0, blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    created_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True, default=None)

    class Meta:
        ordering = ['-created_date']

class SlidesImages(models.Model):
    media_parent=models.ForeignKey(MediaDatabase,on_delete=models.CASCADE,blank=True, null=True, default=None)
    image=models.FileField(upload_to='slide_images',blank=True, null=True)






class ClientEventDetails(models.Model):
    alert_id=models.ForeignKey(AlertsDataBase, on_delete=models.CASCADE, blank=True, null=True)
    logon_name=models.CharField(max_length=200, default='')
    event_name=models.CharField(max_length=200, default='')

    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)




class ContentSchedule(models.Model):
    # device_group=models.ForeignKey(DeviceGroup, on_delete=models.DO_NOTHING, blank=True, null=True,unique=True)
    device_group=models.OneToOneField(DeviceGroup, on_delete=models.CASCADE, blank=True, null=True)
    schedule_data=models.TextField(blank=True, null=True, default='[]')


class ScreensInactivityPeriod(models.Model):
    user = models.ForeignKey(DigitialSignageUsers, on_delete=models.CASCADE)
    inactivity_start = models.DateTimeField(null=True,blank=True)
    inactivity_end = models.DateTimeField(null=True,blank=True)
    screen_name = models.CharField(max_length=200)
    screen_code = models.CharField(max_length=200)
    
    created_date = models.DateTimeField(auto_now_add=True)

class ScreenContentHistory(models.Model):
    user = models.ForeignKey(DigitialSignageUsers, on_delete=models.CASCADE)
    screen_name = models.CharField(max_length=200)
    screen_code = models.CharField(max_length=200)
    content_name = models.CharField(max_length=200)

    content_start_time = models.DateTimeField(auto_now_add=True)
    content_end_time = models.DateTimeField(auto_now=True)


# class ScheduleContentActivity(models.Model):
#     device_group = models.ForeignKey(DeviceGroup, on_delete=models.CASCADE)
#     # group_name=models.CharField(max_length=200)
#     template_id=models.ForeignKey(ContentPlaylist, on_delete=models.CASCADE)
#     template_name=models.CharField(max_length=200)
#     start_date=models.DateTimeField(blank=True, null=True, default=None)
#     end_date=models.DateTimeField(blank=True, null=True, default=None)



class CustomAlert(models.Model):
    name= models.CharField(max_length=200, blank=True, null=True, default=None)
    html= models.TextField(blank=True, null=True, default=None)

    created_date = models.DateTimeField(auto_now_add=True)


    class Meta:
        ordering = ['-created_date']
    



class Rss(models.Model):
    name=models.CharField(max_length=200, blank=True, null=True, default=None)
    description=models.TextField(max_length=200, blank=True, null=True, default=None)
    feed_url=models.TextField(max_length=200, blank=True, null=True, default=None)
    no_of_posts=models.IntegerField(default=0, blank=True, null=True)
    post_duration_sec=models.IntegerField(default=0, blank=True, null=True)
    refresh_rate_sec=models.IntegerField(default=0, blank=True, null=True)
    orientation=models.CharField(max_length=200, blank=True, null=True, default=None)
    show_time=models.BooleanField(default=True,blank=True, null=True)
    show_qr_code=models.BooleanField(default=True,blank=True, null=True)
    show_progress_bar=models.BooleanField(default=True,blank=True, null=True)
    show_image=models.BooleanField(default=True,blank=True, null=True)
    app_type=models.CharField(max_length=200, blank=True, null=True, default='RSS')

    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)



class Ppt(models.Model):
    name=models.CharField(max_length=200, blank=True, null=True, default=None)
    app_type=models.CharField(max_length=200, blank=True, null=True, default='PPT')
    description=models.TextField(max_length=200, blank=True, null=True, default=None)
    ppt_file=models.FileField(upload_to='ppt/', blank=True, null=True)
    ppt_thumbnail=models.ImageField(upload_to='ppt/thumbnails/', blank=True, null=True)
    slide_duration_sec=models.IntegerField(default=0, blank=True, null=True)

    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)



class Apps(models.Model):
    app_type=models.CharField(max_length=200, blank=True, null=True, default=None)
    app_name=models.CharField(max_length=200, blank=True, null=True, default=None)
    rss= models.ForeignKey(Rss, on_delete=models.CASCADE,default=None, blank=True, null=True)
    ppt= models.ForeignKey(Ppt, on_delete=models.CASCADE,default=None, blank=True, null=True)

    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)



class ScrollerMedia(models.Model):
    name=models.CharField(max_length=200, default='',blank=True, null=True)
    media_file=models.FileField(upload_to='scroller_media/', blank=True, null=True)
    thumbnail=models.ImageField(upload_to='scroller_media/thumbnails/', blank=True, null=True)
    media=models.ForeignKey(MediaDatabase, on_delete=models.DO_NOTHING, blank=True, null=True,default=None)
    type=models.CharField(max_length=100, default='img') #video or img
    hours=models.IntegerField(default=0, blank=True, null=True)
    minutes=models.IntegerField(default=0, blank=True, null=True)
    seconds=models.IntegerField(default=10, blank=True, null=True)
    object_fit=models.CharField(max_length=100, default='cover') #cover or contain

    #FOR APPS 
    app=models.ForeignKey(Apps, on_delete=models.DO_NOTHING, blank=True, null=True,default=None)


class ContentApprovalHistory(models.Model):
    playlist_name=models.CharField(max_length=200,blank=True,null=True,default=None)

    content_1=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='history_content_1')
    content_2=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='history_content_2')
    content_3=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='history_content_3')
    content_4=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='history_content_4')
    content_5=models.ForeignKey(GridContent, on_delete=models.DO_NOTHING, blank=True, null=True, related_name='history_content_5')
    ticker_text=models.TextField(default='', blank=True, null=True)
    ticker_text_color=models.CharField(max_length=100, default='', blank=True, null=True)
    ticker_visibility=models.CharField(max_length=100, default='over', blank=True, null=True)  #over or under
    ticker_position=models.CharField(max_length=100, default='bottom', blank=True, null=True)  #bottom or top
    ticker_font_size=models.IntegerField(default=10, blank=True, null=True)
    ticker_background_color=models.CharField(max_length=100, default='', blank=True, null=True)
    rss_feed_link=models.CharField(max_length=500, default='', blank=True, null=True)
    marquee_content_type=models.CharField(max_length=100, default='ticker', blank=True, null=True)

    approved_by=models.ForeignKey(User, on_delete=models.DO_NOTHING, blank=True, null=True)


    grid_type=models.CharField(max_length=200, blank=True, null=True, default=None)
    orientation=models.CharField(max_length=100, default='portrait')

    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)



class Layout(models.Model):
    name=models.CharField(max_length=200, default='')
    zone_count=models.IntegerField(default=0, blank=True, null=True)
    type=models.CharField(max_length=100, default='landscape', blank=True, null=True) #landscape or portrait
    zones_data=models.TextField(blank=True, null=True, default='[]')

    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_date']




class WeatherData(models.Model):
    city = models.CharField(max_length=100, unique=True)
    temperature = models.IntegerField(default=0, blank=True, null=True)
    wind_speed = models.CharField(max_length=300, blank=True, null=True)
    humidity =models.IntegerField(default=0, blank=True, null=True)
    weather_icon_url = models.CharField(max_length=300, blank=True, null=True)
    last_updated=models.DateTimeField(auto_now=True,null=True,blank=True)


class CctvAlerts(models.Model):
    anpr_frame1 =models.ImageField(upload_to='cctv/', blank=True, null=True)
    anpr_frame2 =models.ImageField(upload_to='cctv/', blank=True, null=True)
    reference_img =models.ImageField(upload_to='cctv/', blank=True, null=True)
    vehicle_number =models.TextField(blank=True, null=True)
    record_id =models.IntegerField(default=0, blank=True, null=True)
    plate_crop1 =models.ImageField(upload_to='cctv/', blank=True, null=True)
    plate_crop2 =models.ImageField(upload_to='cctv/', blank=True, null=True)
    time_stamp =models.TextField(blank=True, null=True)
    device_name =models.TextField(blank=True, null=True)
    location =models.TextField(blank=True, null=True)
    site_name =models.TextField(blank=True, null=True)
    device_unique_key =models.TextField(blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)


class Integration(models.Model):
    #intozi
    intozi_api_key=models.CharField(max_length=100, default='', blank=True, null=True)
    intozi_skin=models.ForeignKey(AlertSkins, on_delete=models.DO_NOTHING, blank=True, null=True)
    intozi_users_list=models.TextField(default='[]', blank=True, null=True)
    intozi_groups_list=models.TextField(default='[]', blank=True, null=True)
    intozi_high_priority_alert=models.BooleanField(default=False, blank=True, null=True)
    intozi_acknowledgement_required=models.BooleanField(default=False, blank=True, null=True)
    intozi_self_distructive=models.BooleanField(default=False, blank=True, null=True)
    intozi_auto_close=models.BooleanField(default=False, blank=True, null=True)
    intozi_auto_close_time=models.IntegerField(default=0, blank=True, null=True)
    intozi_allow_manual_close=models.BooleanField(default=False, blank=True, null=True)
    intozi_lifetime_given=models.BooleanField(default=False, blank=True, null=True)
    intozi_lifetime=models.IntegerField(default=0, blank=True, null=True)
    intozi_lifetime_option=models.CharField(max_length=50, blank=True, null=True)
    intozi_allow_feedback=models.BooleanField(default=False, blank=True, null=True)
    intozi_width = models.IntegerField(default=0, blank=True, null=True)
    intozi_height = models.IntegerField(default=0, blank=True, null=True)
    intozi_position = models.CharField(max_length=50, blank=True, null=True)
    intozi_fullscreen = models.CharField(max_length=50, blank=True, null=True)


    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    
    
    


class DltTemplates(models.Model):
    name= models.CharField(max_length=200, default='', unique=True)
    template= models.TextField(blank=True, null=True, default=None)
    
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)