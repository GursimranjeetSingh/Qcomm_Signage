from api.models import CctvAlerts,Integration
from .serializers import CctvAlertsSerializer


def send_cctv_alerts(id,request):
    try:
        cctv_alert = CctvAlerts.objects.get(id=id)
        cctv_alert_data= CctvAlertsSerializer(cctv_alert,context={'request': request}).data
        body=generate_body(cctv_alert_data)


        if Integration.objects.count() > 0:
            integration_data= Integration.objects.first()
            skin_to_use=integration_data.skin.id
    
        full_html=generate_full_html(body,skin_to_use)
        

            
        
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


