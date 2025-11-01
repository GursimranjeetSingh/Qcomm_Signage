import json
import sys
from api.models import CctvAlerts,Integration,AlertSkins,Publishers
from .serializers import CctvAlertsSerializer,IntegrationSerializer,AlertSkinSerializer
from main.web.serializers import ScheduleSerializers,PopupAlertSerializer,AlertsDataBaseSerializer


def send_cctv_alerts(id,request,admin_user_id):
    try:
        cctv_alert = CctvAlerts.objects.get(id=id)
        cctv_alert_data= CctvAlertsSerializer(cctv_alert,context={'request': request}).data
        body=generate_body(cctv_alert_data)
        record_id=cctv_alert_data['record_id']


        if Integration.objects.count() > 0:
            integration_data= Integration.objects.first()
            skin_to_use=integration_data.intozi_skin.id

            intozi_users_list=integration_data.intozi_users_list
            intozi_groups_list=integration_data.intozi_groups_list
            intozi_high_priority_alert=integration_data.intozi_high_priority_alert
            intozi_acknowledgement_required=integration_data.intozi_acknowledgement_required
            intozi_self_distructive=integration_data.intozi_self_distructive
            intozi_auto_close=integration_data.intozi_auto_close
            intozi_auto_close_time=integration_data.intozi_auto_close_time
            intozi_allow_manual_close=integration_data.intozi_allow_manual_close
            intozi_lifetime_given=integration_data.intozi_lifetime_given
            intozi_lifetime=integration_data.intozi_lifetime
            intozi_lifetime_option=integration_data.intozi_lifetime_option
            intozi_allow_feedback=integration_data.intozi_allow_feedback
            intozi_width=integration_data.intozi_width
            intozi_height=integration_data.intozi_height
            intozi_position=integration_data.intozi_position
            intozi_fullscreen=integration_data.intozi_fullscreen

    
        full_html=generate_full_html(body,skin_to_use,request)

        #creating popup_alert

        schedule_sample_data={
            'id' : None
        }
        schedule_sample_data=ScheduleSerializers(schedule_sample_data).data
        schedule_sample_data_id=schedule_sample_data['id']


        data={
            'name': 'Intozi CCTV Alert: '+str(record_id),
            'html': full_html,
            'body': body,
            'body_text': body,
            'high_priority': intozi_high_priority_alert,
            'acknowledgement_required': intozi_acknowledgement_required,
            'self_distructive': intozi_self_distructive,
            'auto_close': intozi_auto_close,
            'auto_close_time': intozi_auto_close_time,
            'allow_manual_close':  intozi_allow_manual_close,
            'lifetime_given': intozi_lifetime_given,
            'lifetime':  intozi_lifetime,
            'lifetime_option':  intozi_lifetime_option,
            'allow_feedback':  intozi_allow_feedback,
            'scheduled_data': schedule_sample_data_id,
            'width':  intozi_width,
            'height':  intozi_height,
            'position':  intozi_position,
            'resizable':  False,
            'fullscreen':  intozi_fullscreen,
            'skin': skin_to_use,
            'draft': False,
            'created_by': admin_user_id,
        }


        if not data['auto_close'] and not data['allow_manual_close']:
            data['auto_close']=True
            data['auto_close_time']=5
            data['allow_manual_close']=True
        

        host=request.get_host()
        uri=request.build_absolute_uri()
        uri=uri.split(host)[0]
        uri=uri+host+'/'
        script_code='''
            <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
            <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
            <script> 
                function IsLike()
                { 
                    document.getElementById("likebtn").src="https://img.icons8.com/external-those-icons-fill-those-icons/50/000000/external-like-feedback-those-icons-fill-those-icons.png";
                    console.log("Like Function Working"); 
                    var data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id
                        };
                    fetch("'''+uri+'''like_alert/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data)
                    });
                }

                function close_alert()
                {
                    console.log("Close Function Working");
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
                
                function print_alert()
                {
                    console.log("Print Function Working");
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.printAlert();
                    });
                }

                function IsPostPone()
                {
                    console.log("PostPone Function Working");
                    var e = document.getElementById("time");
                    var time = e.value;
                    time=parseInt(time);
                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.postpone(time);
                    });
                    }
                    catch(err) {
                    console.log('Error in postponing alert in Qt');
                    }
                    try{
                    require('electron').ipcRenderer.send('postponeAlert',time,alert_id);
                    }
                    catch(err) {
                    console.log('Error in postponing alert in Electron');
                    }
                }

                function url_connect(url)
                {
                    console.log(url);
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.openDefaultBrowser(url);
                    });
                }

                function IsPopupAlertOK()
                {
                    console.log("PopupAlertOK Function Working");
                    var data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id
                        };
                    fetch("'''+uri+'''acknowledge_alert/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data)
                    });
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
            </script>'''
        data['html']=data['html']+script_code
        alert=PopupAlertSerializer(data=data)
        if alert.is_valid():
            alert.save()
            popup_alert_id=alert.data['id']
        else:
            return alert.errors

        

        intozi_users_list=json.loads(intozi_users_list)
        intozi_users_list=[x['username'] for x in intozi_users_list]
        intozi_users_list=['-'+x+'-' for x in intozi_users_list]
        intozi_users_list=','.join(intozi_users_list)

        #creating alertdatabase entry
        alert_database_data={
            'name' : 'Intozi CCTV Alert: '+str(record_id),
            'alert_type' : 'PopupAlert',
            'popup_alert': popup_alert_id,
            'eligible_users_list': intozi_users_list,
            'status': 'Distributing',
            'sent_by' :admin_user_id,
            'approved_status' :'Approved',
        }
        alert_database_data=AlertsDataBaseSerializer(data=alert_database_data)
        if alert_database_data.is_valid():
            alert_database_data.save()
        else:
            return alert_database_data.errors
    
        data={
            'status': True,
            'message': 'Cctv Alert Created Successfully',

        }
        return data
        


    except Exception as e:
        data = {
            'status': False,
            'message': 'Cctv Alert Not Found',
            'line_number': sys.exc_info()[-1].tb_lineno,
            'error': str(e)
        }
        return data
    


def generate_body(data):
    def image_html(label, url):
        return f"""
        <tr>
            <td style="padding: 10px 0;"><strong>{label}:</strong></td>
        </tr>
        <tr>
            <td><img src="{url}" alt="{label}" style="max-width: 100%; height: auto; border: 1px solid #ccc;" /></td>
        </tr>
        """ if url else ""

    html = f"""
    <div style="margin: auto; padding: 20px; border: 1px solid #e0e0e0; border-radius: 10px;">
        <h2 style="color: #d9534f;">🚨 Vehicle Alert Notification</h2>
        <p><strong>Vehicle Number:</strong> {data.get("vehicle_number", "N/A")}</p>
        <p><strong>Location:</strong> {data.get("location", "N/A")}</p>
        <p><strong>Site Name:</strong> {data.get("site_name", "N/A")}</p>
        <p><strong>Device:</strong> {data.get("device_name", "N/A")} ({data.get("device_unique_key", "N/A")})</p>
        <p><strong>Timestamp:</strong> {data.get("time_stamp", "N/A")}</p>

        <table width="100%" style="margin-top: 20px;">
            {image_html("ANPR Frame 1", data.get("anpr_frame1"))}
            {image_html("ANPR Frame 2", data.get("anpr_frame2"))}
            {image_html("Reference Image", data.get("reference_img"))}
            {image_html("Plate Crop 1", data.get("plate_crop1"))}
            {image_html("Plate Crop 2", data.get("plate_crop2"))}
        </table>

        <p style="margin-top: 20px;">Please review this alert for any necessary action.</p>
    </div>
    """
    return html




def generate_full_html(body,skin_to_use,request):
    try:
        skin=AlertSkins.objects.get(id=skin_to_use)
        skin_data=AlertSkinSerializer(skin,context={'request': request}).data

        manual_footer= skin_data['manual_footer'] 
        name= skin_data['name']
        header_bar_height= skin_data['header_bar_height']
        footer_text= skin_data['footer_text']
        show_alert_title= skin_data['show_alert_title']
        footer_text_color= skin_data['footer_text_color']
        header_background_color= skin_data['header_background_color']
        show_header_logo= skin_data['show_header_logo']
        header_custom_message= skin_data['header_custom_message']
        new_footer_image= skin_data['new_footer_image']
        alert_background_image= skin_data['alert_background_image']
        footer_background_color= skin_data['footer_background_color']
        header_text_color= skin_data['header_text_color']
        header_logo_height= skin_data['header_logo_height']
        alternate_footer_image= skin_data['alternate_footer_image']
        footer_logo_height= skin_data['footer_logo_height']
        team_image_boolean= skin_data['team_image_boolean']
        header_custom_message_font_color= skin_data['header_custom_message_font_color']
        border_thickness= skin_data['border_thickness']
        info_logo= skin_data['info_logo']
        footer_bar_height= skin_data['footer_bar_height']
        alert_background_color= skin_data['alert_background_color']
        show_footer_logo= skin_data['show_footer_logo']
        team_image_align= skin_data['team_image_align']
        new_logo= skin_data['new_logo']
        border_color= skin_data['border_color']
        footer_background_image= skin_data['footer_background_image']
        header_logo_width= skin_data['header_logo_width']
        footer_logo_width= skin_data['footer_logo_width']
        footer_font_size= skin_data['footer_font_size']
        footer_align= skin_data['footer_align']
        team_image= skin_data['team_image']
        show_alert_footer= skin_data['show_alert_footer']
        enable_custom_header_width= skin_data['enable_custom_header_width']
        enable_custom_header_height= skin_data['enable_custom_header_height']
        enable_custom_footer_width= skin_data['enable_custom_footer_width']
        enable_custom_footer_height= skin_data['enable_custom_footer_height']
        footer_image= skin_data['footer_image']


        #open file for reading in integration_html
        with open('main/Integrations/integration_html/alert_html.html', 'r') as file:
            dummy_html = file.read()



        #border_thickness
        dummy_html = dummy_html.replace('replacable_border_thickness', str(border_thickness))

        #border color
        dummy_html = dummy_html.replace('replacable_border_color', border_color)

        #show_header_logo
        if show_header_logo:
            dummy_html = dummy_html.replace('replacable_show_header_logo', 'block')
        else:
            dummy_html = dummy_html.replace('replacable_show_header_logo', 'none')

        #team_image
        if team_image:
            dummy_html = dummy_html.replace('replacable_header_logo_image', team_image)
        else:
            dummy_html = dummy_html.replace('replacable_header_logo_image', 'none')

        #replace replacable_header_background_color to header_background_color
        dummy_html = dummy_html.replace('replacable_header_background_color', header_background_color)
        
        #header_text_color
        dummy_html = dummy_html.replace('replacable_header_text_color', header_text_color)

        #team_image_align
        #handle here

        #header_bar_height
        dummy_html = dummy_html.replace('replacable_header_bar_height', str(header_bar_height))

        #header_custom_message
        dummy_html = dummy_html.replace('replacable_header_custom_message_text', header_custom_message)

        #header_custom_message_font_color
        dummy_html = dummy_html.replace('replacable_header_custom_message_font_size', header_custom_message_font_color)

        #alert_background_color
        dummy_html = dummy_html.replace('replacable_alert_background_color', alert_background_color)

        #header_logo_width
        dummy_html = dummy_html.replace('replacable_header_logo_width', str(header_logo_width))

        #header_logo_height
        dummy_html = dummy_html.replace('replacable_header_logo_height', str(header_logo_height))

        #show_footer_logo
        if show_footer_logo:
            dummy_html = dummy_html.replace('replacable_show_footer_boolean', 'block')
        else:
            dummy_html = dummy_html.replace('replacable_show_footer_boolean', 'none')

        #footer_background_image
        if footer_background_image:
            dummy_html = dummy_html.replace('replacable_footer_logo_image', footer_background_image) # frontend is sending logo in footer_background_image variable
        else:
            dummy_html = dummy_html.replace('replacable_footer_logo_image', 'none')

        #footer_image 
        if footer_image:
            dummy_html = dummy_html.replace('replacable_footer_background_image', footer_image) # frontend is background image footer_image variable
        else:
            dummy_html = dummy_html.replace('replacable_footer_background_image', 'none')

        #footer_background_color
        dummy_html = dummy_html.replace('replacable_footer_background_color', footer_background_color)

        #footer_text_color
        dummy_html = dummy_html.replace('replacable_footer_text_color', footer_text_color)

        #footer_bar_height
        dummy_html = dummy_html.replace('replacable_footer_bar_height', str(footer_bar_height))

        #footer_text
        dummy_html = dummy_html.replace('replacable_footer_text_text', footer_text)

        #footer_font_size
        dummy_html = dummy_html.replace('replacable_footer_font_size', str(footer_font_size))

        #footer_logo_width
        dummy_html = dummy_html.replace('replacable_footer_logo_width', str(footer_logo_width))

        #footer_logo_height
        dummy_html = dummy_html.replace('replacable_footer_logo_height', str(footer_logo_height))

        #replacable_body_html
        dummy_html = dummy_html.replace('replacable_body_html', body)




        return dummy_html
    except Exception as e:
        print(f"Error generating full HTML: {e}")
        # Handle the error as needed, e.g., return a default HTML or raise an exception
        return body

        
    

def send_security_alerts(body,request,admin_user_id,severity):
    try:
    

        if Integration.objects.count() > 0:
            integration_data= Integration.objects.first()
            skin_to_use=integration_data.intozi_skin.id

            if severity in ['High','HIGH','high']:
                skin_to_use=39
            elif severity in ['Medium','MEDIUM','medium']:
                skin_to_use=27
            elif severity in ['Low','LOW','low']:
                skin_to_use=7
            elif severity in ['Critical','CRITICAL','critical']:
                skin_to_use=4
            else:
                skin_to_use=integration_data.intozi_skin.id

            return {'skin_to_use': skin_to_use, 'severity': severity}
                

            intozi_users_list=integration_data.intozi_users_list
            intozi_groups_list=integration_data.intozi_groups_list
            intozi_high_priority_alert=integration_data.intozi_high_priority_alert
            intozi_acknowledgement_required=integration_data.intozi_acknowledgement_required
            intozi_self_distructive=integration_data.intozi_self_distructive
            intozi_auto_close=integration_data.intozi_auto_close
            intozi_auto_close_time=integration_data.intozi_auto_close_time
            intozi_allow_manual_close=integration_data.intozi_allow_manual_close
            intozi_lifetime_given=integration_data.intozi_lifetime_given
            intozi_lifetime=integration_data.intozi_lifetime
            intozi_lifetime_option=integration_data.intozi_lifetime_option
            intozi_allow_feedback=integration_data.intozi_allow_feedback
            intozi_width=integration_data.intozi_width
            intozi_height=integration_data.intozi_height
            intozi_position=integration_data.intozi_position
            intozi_fullscreen=integration_data.intozi_fullscreen

    
        full_html=generate_full_html(body,skin_to_use,request)

        #creating popup_alert

        schedule_sample_data={
            'id' : None
        }
        schedule_sample_data=ScheduleSerializers(schedule_sample_data).data
        schedule_sample_data_id=schedule_sample_data['id']


        data={
            'name': 'Security Alert',
            'html': full_html,
            'body': body,
            'body_text': body,
            'high_priority': intozi_high_priority_alert,
            'acknowledgement_required': intozi_acknowledgement_required,
            'self_distructive': intozi_self_distructive,
            'auto_close': intozi_auto_close,
            'auto_close_time': intozi_auto_close_time,
            'allow_manual_close':  intozi_allow_manual_close,
            'lifetime_given': intozi_lifetime_given,
            'lifetime':  intozi_lifetime,
            'lifetime_option':  intozi_lifetime_option,
            'allow_feedback':  intozi_allow_feedback,
            'scheduled_data': schedule_sample_data_id,
            'width':  intozi_width,
            'height':  intozi_height,
            'position':  intozi_position,
            'resizable':  False,
            'fullscreen':  intozi_fullscreen,
            'skin': skin_to_use,
            'draft': False,
            'created_by': admin_user_id,
        }


        if not data['auto_close'] and not data['allow_manual_close']:
            data['auto_close']=True
            data['auto_close_time']=5
            data['allow_manual_close']=True
        

        host=request.get_host()
        uri=request.build_absolute_uri()
        uri=uri.split(host)[0]
        uri=uri+host+'/'
        script_code='''
            <script src="https://code.jquery.com/jquery-3.2.1.slim.min.js" integrity="sha384-KJ3o2DKtIkvYIK3UENzmM7KCkRr/rE9/Qpg6aAZGJwFDMVNA/GpGFF93hXpG5KkN" crossorigin="anonymous"></script>
            <script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.0.0/js/bootstrap.min.js" integrity="sha384-JZR6Spejh4U02d8jOt6vLEHfe/JQGiRRSQQxSfFWpi1MquVdAyjUar5+76PVCmYl" crossorigin="anonymous"></script>
            <script> 
                function IsLike()
                { 
                    document.getElementById("likebtn").src="https://img.icons8.com/external-those-icons-fill-those-icons/50/000000/external-like-feedback-those-icons-fill-those-icons.png";
                    console.log("Like Function Working"); 
                    var data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id
                        };
                    fetch("'''+uri+'''like_alert/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data)
                    });
                }

                function close_alert()
                {
                    console.log("Close Function Working");
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
                
                function print_alert()
                {
                    console.log("Print Function Working");
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.printAlert();
                    });
                }

                function IsPostPone()
                {
                    console.log("PostPone Function Working");
                    var e = document.getElementById("time");
                    var time = e.value;
                    time=parseInt(time);
                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.postpone(time);
                    });
                    }
                    catch(err) {
                    console.log('Error in postponing alert in Qt');
                    }
                    try{
                    require('electron').ipcRenderer.send('postponeAlert',time,alert_id);
                    }
                    catch(err) {
                    console.log('Error in postponing alert in Electron');
                    }
                }

                function url_connect(url)
                {
                    console.log(url);
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.openDefaultBrowser(url);
                    });
                }

                function IsPopupAlertOK()
                {
                    console.log("PopupAlertOK Function Working");
                    var data={
                        logon_name:logon_name,
                        machine_name:machine_name,
                        alert_id:alert_id
                        };
                    fetch("'''+uri+'''acknowledge_alert/", 
                    {
                        method: "POST",headers: {'Content-Type': 'application/json'}, 
                        body: JSON.stringify(data)
                    });
                    try {
                    require('electron').ipcRenderer.send('closeAlert');
                    }
                    catch(err) {
                    console.log('Error in closing alert in Electron');
                    }

                    try{
                    new QWebChannel(qt.webChannelTransport, function (channel) {
                        var cpp = channel.objects.JsInterface;
                        cpp.closeWindow();
                    });
                    }
                    catch(err) {
                    console.log('Error in closing alert in Qt');
                    }
                }
            </script>'''
        data['html']=data['html']+script_code
        alert=PopupAlertSerializer(data=data)
        if alert.is_valid():
            alert.save()
            popup_alert_id=alert.data['id']
        else:
            return alert.errors

        

        intozi_users_list=json.loads(intozi_users_list)
        intozi_users_list=[x['username'] for x in intozi_users_list]
        intozi_users_list=['-'+x+'-' for x in intozi_users_list]
        intozi_users_list=','.join(intozi_users_list)

        #creating alertdatabase entry
        alert_database_data={
            'name' : 'Security Alert',
            'alert_type' : 'PopupAlert',
            'popup_alert': popup_alert_id,
            'eligible_users_list': intozi_users_list,
            'status': 'Distributing',
            'sent_by' :admin_user_id,
            'approved_status' :'Approved',
        }
        alert_database_data=AlertsDataBaseSerializer(data=alert_database_data)
        if alert_database_data.is_valid():
            alert_database_data.save()
        else:
            return alert_database_data.errors
    
        data={
            'status': True,
            'message': 'Security Alert Created Successfully',

        }
        return data
        


    except Exception as e:
        data = {
            'status': False,
            'message': 'Cctv Alert Not Found',
            'line_number': sys.exc_info()[-1].tb_lineno,
            'error': str(e)
        }
        return data
    