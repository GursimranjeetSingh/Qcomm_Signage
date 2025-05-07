from api.models import CctvAlerts,Integration,AlertSkins
from .serializers import CctvAlertsSerializer,IntegrationSerializer,AlertSkinSerializer


def send_cctv_alerts(id,request):
    try:
        cctv_alert = CctvAlerts.objects.get(id=id)
        cctv_alert_data= CctvAlertsSerializer(cctv_alert,context={'request': request}).data
        body=generate_body(cctv_alert_data)


        if Integration.objects.count() > 0:
            integration_data= Integration.objects.first()
            skin_to_use=integration_data.intozi_skin.id

    
        full_html=generate_full_html(body,skin_to_use)

        #creating popup_alert


        

            
        
    except:
        data = {
            'status': False,
            'message': 'Cctv Alert Not Found',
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
    <html>
    <body style="font-family: Arial, sans-serif; color: #333;">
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
    </body>
    </html>
    """
    return html




def generate_full_html(body,skin_to_use):
    try:
        skin=AlertSkins.objects.get(id=skin_to_use)
        skin_data=AlertSkinSerializer(skin).data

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

        
    