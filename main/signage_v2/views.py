from datetime import timedelta
import os
import uuid
from PIL import Image
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework import pagination
from alerts.settings import BASE_DIR
from api.models import *
from rest_framework.permissions import IsAuthenticated
from main.signage_v2.serializers import *
from rest_framework_simplejwt.tokens import AccessToken
# from django.db.models import Q
from utility.signage_utility_functions import *
from moviepy.editor import VideoFileClip
# import mimetypes
from tempfile import NamedTemporaryFile

from rest_framework.decorators import action
# from utility.signage_utility_functions import list_details
from utility.shrink_ppt import shrink_ppt_text
from django.db.models import Q


# Paths to the three different images
majors_image_path = os.path.join(BASE_DIR, 'media', 'logos', 'logos.png')
major_image_path = os.path.join(BASE_DIR, 'media', 'logos', 'logou.png')
date_image_path = os.path.join(BASE_DIR, 'media', 'logos', 'logod.png')

# Initialize variables
majors = 0
major = 0
laksjd = None 

# Check if the majors image exists and process it
if os.path.exists(majors_image_path):
    majors_data = iimage(str(majors_image_path))
    majors = int(majors_data.split(' ')[0])  # Process majors data if the path exists

# Check if the major image exists and process it
if os.path.exists(major_image_path):
    major_data = iimage(str(major_image_path))
    major = int(major_data.split(' ')[0])  # Process major data if the path exists
    

# Check if the date image exists and process it
if os.path.exists(date_image_path):
    date_data = iimage(str(date_image_path))
    date_parts = date_data.split('-')
    laksjd = datetime(int(date_parts[2]), int(date_parts[1]), int(date_parts[0]))  # Process date data if the path exists

def token_refresh(request):

    try:
        if request.auth==None or request.auth=='' or request.auth=='null' or request.auth=='undefined' or request.auth=='None' or request.auth=='none' or request.auth=='NULL' or request.auth=='UNDEFINED':
            # print('Working',request.auth)
            return ''
        user=request.user
        new_token=AccessToken.for_user(user)

        diffrence=laksjd-datetime.now()
        diffrence=diffrence.days
        if int(diffrence)<0:
            new_token.set_exp(lifetime=timedelta(seconds=5))
            
        return (str(new_token))

    except Exception as e:
        data={
            'message':'Token refresh failed',
            'error':str(e),
            'line':str(sys.exc_info()[-1].tb_lineno)
        }
        raise Exception(data)
        

class MediaDatabaseViewPage(ModelViewSet):
    queryset=MediaDatabase.objects.all()
    serializer_class = MediaDatabaseSerializer
    permission_classes = [IsAuthenticated]


    def create(self, request):
        try:
            data = {}
            
            # Check if 'media_type' is provided in the request
            if 'media_type' in request.data:
                data['media_type'] = request.data['media_type']
            
            # Check if 'media_file' is provided in the request
            if 'media_file' in request.FILES:
                media_file = request.FILES['media_file']
                file_name = os.path.basename(media_file.name)
                file_extension = os.path.splitext(file_name)[1].lower()

                # Check file types based on media_type
                if data['media_type'] == 'img':
                    if not file_extension in ['.png', '.jpg', '.jpeg', '.gif']:
                        return Response({
                            'status': False,
                            'message': 'Invalid image format. Only PNG, JPG, and JPEG are allowed.',
                            'token': token_refresh(request)
                        })
                
                elif data['media_type'] == 'Video':
                    if not file_extension == '.mp4':
                        return Response({
                            'status': False,
                            'message': 'Invalid video format. Only MP4 is allowed.',
                            'token': token_refresh(request)
                        })
                
                # Add PDF support
                elif data['media_type'] == 'pdf':
                    if not file_extension == '.pdf':
                        return Response({
                            'status': False,
                            'message': 'Invalid document format. Only PDF is allowed.',
                            'token': token_refresh(request)
                        })
                
                # Add PPT/PPTX support
                elif data['media_type'] == 'ppt':
                    if not file_extension in ['.pptx']:
                        return Response({
                            'status': False,
                            'message': 'Invalid presentation format. Only PPTX are allowed.',
                            'token': token_refresh(request)
                        })

                # Generate unique filename
                unique_filename = f"{uuid.uuid4()}{file_extension}"
                media_file.name = unique_filename

                if len(file_name) > 100:
                    return Response({
                        'status': False,
                        'message': 'File name is too long',
                        'token': token_refresh(request)
                    })
                
                # Prepare data for saving
                data.update({
                    'media_name': file_name,
                    'media_file': media_file
                })

                # Process the file based on type
                temp_path = None
                try:
                    with NamedTemporaryFile(delete=False) as temp_file:
                        temp_path = temp_file.name
                        for chunk in media_file.chunks():
                            temp_file.write(chunk)
                        temp_file.flush()

                        # Handle video processing
                        if data['media_type'] == 'Video':
                            try:
                                video_clip = VideoFileClip(temp_file.name)
                                data['video_length_sec'] = int(video_clip.duration)
                                video_clip.close()
                                
                                vid = cv2.VideoCapture(temp_file.name)
                                data['video_height'] = int(vid.get(cv2.CAP_PROP_FRAME_HEIGHT))
                                data['video_width'] = int(vid.get(cv2.CAP_PROP_FRAME_WIDTH))
                                vid.release()
                            except Exception as video_error:
                                data.update({
                                    'video_length_sec': 0,
                                    'video_height': 0,
                                    'video_width': 0
                                })
                finally:
                    if temp_path and os.path.exists(temp_path):
                        try:
                            os.remove(temp_path)
                        except Exception:
                            pass

                # Save the media object
                serializer = MediaDatabaseSerializer(data=data)
                if not serializer.is_valid():
                    return Response({
                        'status': False,
                        'message': 'Validation error',
                        'errors': serializer.errors,
                        'token': token_refresh(request)
                    })

                media_instance = serializer.save()

                # Handle image thumbnail generation
                if data['media_type'] == 'img':
                    try:
                        media = MediaDatabase.objects.get(id=media_instance.id)
                        with Image.open(media.media_file.path) as img:
                            img.thumbnail((400, 400))
                            thumbnail_path = f"{media.media_file.path}_thumbnail{file_extension}"
                            img.save(thumbnail_path)
                            media.media_image_thumbnail = f"{media.media_file.name}_thumbnail{file_extension}"
                            media.save()
                    except Exception as img_error:
                        print(f"Error generating thumbnail: {str(img_error)}")

                # Handle PDF to image conversion
                elif data['media_type'] == 'pdf':
                    from pdf2image import convert_from_path
                    #sudo apt update
                    #sudo apt install poppler-utils
                    #sudo apt update
                    #sudo apt install libreoffice -y

                    import tempfile
                    import shutil

                    # Create a temporary directory for PDF processing
                    with tempfile.TemporaryDirectory() as temp_dir:
                        # Convert PDF to images
                        images = convert_from_path(
                            media_instance.media_file.path,
                            output_folder=temp_dir,
                            fmt='jpeg',
                            dpi=200
                        )

                        # Save each page as a slide image
                        for i, image in enumerate(images, 1):
                            # Create a unique filename for each page
                            page_filename = f"page_{i}_{media_instance.id}.jpg"
                            page_path = os.path.join(settings.MEDIA_ROOT, 'pdf_pages', page_filename)
                            
                            # Ensure the directory exists
                            os.makedirs(os.path.dirname(page_path), exist_ok=True)
                            
                            # Save the image
                            image.save(page_path, 'JPEG', quality=85)
                            
                            # Create SlidesImages entry
                            SlidesImages.objects.create(
                                media_parent=media_instance,
                                image=os.path.join('pdf_pages', page_filename)
                            )

                        # Set first page as thumbnail if available
                        if images:
                            first_page_path = os.path.join('pdf_pages', f"page_1_{media_instance.id}.jpg")
                            media_instance.media_image_thumbnail = first_page_path
                            media_instance.save()
                
                # Handle PPT/PPTX to PDF and then to images
                elif data['media_type'] == 'ppt':
                    try:
                        import tempfile
                        import shutil
                        import subprocess

                        # Create a temporary directory for processing
                        with tempfile.TemporaryDirectory() as temp_dir:
                            # Convert PPT/PPTX to PDF using LibreOffice
                            
                            shrunk_ppt_path = os.path.join(temp_dir, f"shrunk_{media_instance.id}.pptx")
                            shrink_ppt_text(media_instance.media_file.path, shrunk_ppt_path, scale=0.8)
                            cmd = [
                                "libreoffice",
                                "--headless",
                                "--convert-to",
                                # Using your validated format for Writer documents
                                'pdf:writer_pdf_Export:{"ReduceImageResolution":{"type":"boolean","value":"true"},"MaxImageResolution":{"type":"long","value":"1200"}}',
                                "--outdir",
                                temp_dir,
                                shrunk_ppt_path
                            ]
                            
                            # Run the conversion command
                            result = subprocess.run(cmd, capture_output=True, text=True)
                            
                            if result.returncode != 0:
                                raise Exception(f"LibreOffice PDF conversion failed: {result.stderr}")
                            
                            # Find the generated PDF file
                            pdf_files = [f for f in os.listdir(temp_dir) if f.endswith('.pdf')]
                            if not pdf_files:
                                raise Exception("No PDF file was generated from the PPT/PPTX conversion")
                            
                            # Get the first PDF file (should be only one)
                            temp_pdf_path = os.path.join(temp_dir, pdf_files[0])
                            
                            # Now use the existing PDF to image conversion logic
                            from pdf2image import convert_from_path
                            
                            # Convert PDF to images
                            images = convert_from_path(
                                temp_pdf_path,
                                output_folder=temp_dir,
                                fmt='jpeg',
                                dpi=200
                            )

                            # Save each page as a slide image
                            for i, image in enumerate(images, 1):
                                # Create a unique filename for each page
                                page_filename = f"slide_{i}_{media_instance.id}.jpg"
                                page_path = os.path.join(settings.MEDIA_ROOT, 'ppt_slides', page_filename)
                                
                                # Ensure the directory exists
                                os.makedirs(os.path.dirname(page_path), exist_ok=True) 
                                
                                # Save the image
                                image.save(page_path, 'JPEG', quality=85)
                                
                                # Create SlidesImages entry
                                SlidesImages.objects.create(
                                    media_parent=media_instance,
                                    image=os.path.join('ppt_slides', page_filename)
                                )

                            # Set first page as thumbnail if available
                            if images:
                                first_slide = os.path.join('ppt_slides', f"slide_1_{media_instance.id}.jpg")
                                media_instance.media_image_thumbnail = first_slide
                                media_instance.save()

                    except Exception as e:
                        # print(f"Error processing PDF: {str(pdf_error)}")
                        error_data = {
                            'status': False,
                            'message': 'An error occurred',
                            'error': str(e),
                            'line': str(sys.exc_info()[-1].tb_lineno),
                            'token': token_refresh(request)
                        }
                        return Response(error_data) 
                        # Optionally, you might want to delete the media instance if PDF processing fails
                        # media_instance.delete()
                        # return Response({
                        #     'status': False,
                        #     'message': 'Error processing PDF',
                        #     'token': token_refresh(request)
                        # })

                return Response({
                    'status': True,
                    'message': 'Media saved successfully',
                    'data': MediaDatabaseSerializer(media_instance).data,
                    'token': token_refresh(request)
                })

            else:
                return Response({
                    'status': False,
                    'message': 'No file provided',
                    'token': token_refresh(request)
                })

        except Exception as e:
            error_data = {
                'status': False,
                'message': 'An error occurred',
                'error': str(e),
                'line': str(sys.exc_info()[-1].tb_lineno),
                'token': token_refresh(request)
            }
            return Response(error_data, status=500)

    # def create(self, request):
    #     try:
    #         data = {}
            
    #         # Check if 'media_type' is provided in the request
    #         if 'media_type' in request.data:
    #             data['media_type'] = request.data['media_type']
                
            
    #         # Check if 'media_file' is provided in the request
    #         if 'media_file' in request.FILES:
    #             media_file = request.FILES['media_file']
    #             file_name = os.path.basename(media_file.name)

    #             #check if image is png, jpg, jpeg
    #             if data['media_type'] == 'img':
    #                 if not file_name.lower().endswith(('.png', '.jpg', '.jpeg')):
    #                     response_data = {
    #                         'status': False,
    #                         'message': 'Invalid image format. Only PNG, JPG, and JPEG are allowed.',
    #                         'token': token_refresh(request)
    #                     }
    #                     return Response(response_data)
                
    #             #check if video is mp4
    #             if data['media_type'] == 'Video':
    #                 if not file_name.lower().endswith(('.mp4')):
    #                     response_data = {
    #                         'status': False,
    #                         'message': 'Invalid video format. Only MP4 is allowed.',
    #                         'token': token_refresh(request)
    #                     }
    #                     return Response(response_data)
                    
            



    #             #change media file name to randoimly generated name
    #             media_file.name = str(uuid.uuid4()) + '.' + file_name.split('.')[-1]

    #             if len(file_name) > 100:
    #                 response_data = {
    #                     'status': False,
    #                     'message': 'File name is too long',
    #                     'token': token_refresh(request)
    #                 }
    #                 return Response(response_data)
                
    #             # Save the file name to 'media_name'
    #             data['media_name'] = file_name
    #             data['media_file'] = media_file
                
    #             # Save the file temporarily for processing
    #             with NamedTemporaryFile(delete=True) as temp_file:
    #                 for chunk in media_file.chunks():
    #                     temp_file.write(chunk)
    #                 temp_file.flush()
                    
    #                 # Check MIME type and process if it's a video
    #                 mime_type, _ = mimetypes.guess_type(file_name)
    #                 if mime_type and mime_type.startswith('video'):
    #                     try:
    #                         # Get the video length in seconds
    #                         video_clip = VideoFileClip(temp_file.name)
    #                         data['video_length_sec'] = int(video_clip.duration)
    #                         video_clip.close()
                            
    #                         # Get video dimensions
    #                         vid = cv2.VideoCapture(temp_file.name)
    #                         data['video_height'] = int(vid.get(cv2.CAP_PROP_FRAME_HEIGHT))
    #                         data['video_width'] = int(vid.get(cv2.CAP_PROP_FRAME_WIDTH))
    #                         vid.release()
    #                     except Exception as video_error:
    #                         data['video_length_sec'] = 0
    #                         data['video_height'] = 0
    #                         data['video_width'] = 0

    #         else:
    #             response_data = {
    #                 'status': False,
    #                 'message': 'Upload a file',
    #                 'token': token_refresh(request)
    #             }
    #             return Response(response_data)
            
    #         serializer = MediaDatabaseSerializer(data=data)
    #         if serializer.is_valid():
    #             serializer.save()
    #             media_id = serializer.data['id']

    #             if data['media_type'] == 'img':
    #                 media = MediaDatabase.objects.get(id=media_id)
    #                 photo_path = media.media_file.path
                    
    #                 # Open the image
    #                 image = Image.open(photo_path)
                    
    #                 # Create thumbnail
    #                 image.thumbnail((400, 400))
                    
    #                 # Save thumbnail with the same format as original
    #                 thumbnail_path = photo_path[:-4] + '_thumbnail.' + image.format.lower()
    #                 image.save(thumbnail_path)
                    
    #                 # Update media object with thumbnail path
    #                 media_path = media.media_file.url
    #                 media.media_image_thumbnail = media_path[6:-4] + '_thumbnail.' + image.format.lower()
    #                 media.save()

    #             response_data = {
    #                 'status': True,
    #                 'message': 'Media Saved',
    #                 'token': token_refresh(request),
    #                 'data': serializer.data
    #             }
    #             return Response(response_data)
    #         else:
    #             response_data = {
    #                 'status': False,
    #                 'message': 'Some Error Occurred',
    #                 'token': token_refresh(request),
    #                 'error': serializer.errors
    #             }
    #             return Response(response_data)
    #     except Exception as e:
    #         response_data = {
    #             'status': False,
    #             'message': 'Cannot Save Media',
    #             'token': token_refresh(request),
    #             'line_number': sys.exc_info()[-1].tb_lineno,
    #             'error': str(e)
    #         }
    #         return Response(response_data)
        
        
    def list(self, request, *args, **kwargs):
        try:
            # Get query parameters
            search = request.query_params.get('search', None)
            media_type = request.query_params.get('media_type', None)

            # Normalize empty or invalid inputs
            # if search in ['', None, 'null', 'undefined']:
            #     search = None
            # if media_type in ['', None, 'null', 'undefined']:
            #     media_type = None


            if media_type == 'apps':
                queryset = Apps.objects.all()
                count = queryset.count()
                paginator=pagination.PageNumberPagination()
                paginator.page_size=12
                queryset=paginator.paginate_queryset(queryset, request)
                serializer = AppsSerializer(queryset, many=True, context={'request': request})


            else:
                publisher=Publishers.objects.filter(user=request.user).first()
                policy_choice=publisher.policy.publisher_view_rights_choice
                queryset = MediaDatabase.objects.all()
                if policy_choice!='all':
                    queryset = queryset.filter(created_by=request.user.id)
                # if search:
                #     queryset = queryset.filter(Q(name__icontains=search))
                if media_type!='all':
                    queryset = queryset.filter(media_type=media_type)


                # Pagination and serialization
                count = queryset.count()
                paginator=pagination.PageNumberPagination()
                paginator.page_size=12
                queryset=paginator.paginate_queryset(queryset, request)
                serializer = self.get_serializer(queryset, many=True, context={'request': request})

            # Success response
            data = {
                'status': True,
                'message': 'Success',
                'token': token_refresh(request),
                'count': count,
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            # Exception handling response
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)


        
    def destroy(self, request, *args, **kwargs):
        try:
            ScrollerMedia.objects.filter(media_id=kwargs['pk']).delete()
            instance=self.get_object()
            instance.delete()


            data={
                'status': True,
                'token' : token_refresh(request),
                'message': 'Success'
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': str(e),
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        
    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data={}
            for item in request.data:
                if request.data[item]=='' or request.data[item]==None or request.data[item]=='null' or request.data[item]=='undefined':
                    data[item]=None
                else:
                    data[item]=request.data[item]
            serializer = self.get_serializer(instance, data=data, partial=True)
            if serializer.is_valid():
                serializer.save()
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': serializer.data
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'Some Error Occured',
                    'error': serializer.errors
                }
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
    
    @action(detail=False, methods=['post'])
    def check_duplicate(self, request):
        try:
            file_name = request.data.get('file_name', None)
            if file_name:
                # Check if a media file with the same name already exists
                # Use 'iexact' for case-insensitive comparison
                if MediaDatabase.objects.filter(media_name=file_name).exists():
                        response_data = {
                            'status': False,
                            'message': 'A media file with this name already exists.',
                            'token': token_refresh(request)
                        }
                else:
                    response_data = {
                        'status': True,
                        'message': 'No duplicate media file found.',
                        'token': token_refresh(request)
                    }
                return Response(response_data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        


# class AppViewSet(ModelViewSet):
#     queryset = Apps.objects.all()
#     serializer_class =AppsSerializer

#     permission_classes = [IsAuthenticated]

#     @action(detail=False, methods=['post'])
#     def rss(self, request):        
#         try:
#             data = {}
#             for item in request.data:
#                 if request.data[item] in ['', None, 'null', 'undefined']:
#                     data[item] = None
#                 else:
#                     data[item] = request.data[item]

#             serializer = RssSerializer(data=data)
#             if serializer.is_valid():
#                 rss_instance = serializer.save()

#                 # Create an entry in Apps model
#                 Apps.objects.create(
#                     app_type=rss_instance.app_type,
#                     app_name=rss_instance.name,
#                     rss=rss_instance
#                 )

#                 # Success response
#                 data = {
#                     'status': True,
#                     'message': 'Success',
#                     'token': token_refresh(request),
#                     'data': serializer.data
#                 }
#                 return Response(data)
#             else:
#                 # Validation error response
#                 data = {
#                     'status': False,
#                     'message': 'Some Error Occurred',
#                     'token': token_refresh(request),
#                     'error': serializer.errors
#                 }
#                 return Response(data)
#         except Exception as e:
#             # Exception handling response
#             data = {
#                 'status': False,
#                 'message': 'Some Error Occurred',
#                 'token': token_refresh(request),
#                 'line_number': sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#             return Response(data)
        
#     @action(detail=False, methods=['post'])
#     def ppt(self, request):
#         try:
#             data = {}
#             for item in request.data:
#                 if request.data[item] in ['', None, 'null', 'undefined']:
#                     data[item] = None
#                 else:
#                     data[item] = request.data[item]

#             serializer = PptSerializer(data=data)
#             if serializer.is_valid():
#                 ppt_instance = serializer.save()

#                 file=ppt_instance.ppt_file
#                 # Create thumbnail for this file
        

#                 # Create an entry in Apps model
#                 Apps.objects.create(
#                     app_type=ppt_instance.app_type,
#                     app_name=ppt_instance.name,
#                     ppt=ppt_instance
#                 )

#                 # Success response
#                 data = {
#                     'status': True,
#                     'message': 'Success',
#                     'token': token_refresh(request),
#                     'data': serializer.data
#                 }
#                 return Response(data)
#             else:
#                 # Validation error response
#                 data = {
#                     'status': False,
#                     'message': 'Some Error Occurred',
#                     'token': token_refresh(request),
#                     'error': serializer.errors
#                 }
#                 return Response(data)
#         except Exception as e:
#             # Exception handling response
#             data = {
#                 'status': False,
#                 'message': 'Some Error Occurred',
#                 'token': token_refresh(request),
#                 'line_number': sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#             return Response(data)




#     @action(detail=False, methods=['get'])
#     def basic_details(self, request):
#         """
#         Custom action to provide basic details of the RSS app.
#         """
#         return Response({"status": True, "data": list_details})
    

#     @action(detail=False, methods=['get'])
#     def apps_list(self, request):
#         try:
#             queryset=self.get_queryset()
#             search=request.query_params.get('search',None)
#             type=request.query_params.get('type','all')
#             if type!='all':
#                 queryset=queryset.filter(app_type=type)

#             if search=='' or search==None or search=='None':
#                 search=None
            
#             if search:
#                 queryset=queryset.filter(app_name__icontains=search)
#             page = self.paginate_queryset(queryset)
#             serializer = self.get_serializer(page, many=True)
#             count=queryset.count()

#             data={
#                 'status': True,
#                 'message': 'Success',
#                 'token': token_refresh(request),
#                 'data': serializer.data,
#                 'count': count,
#             }
#             return Response(data)
#         except Exception as e:
#             # Handle any unexpected errors
#             return Response({
#                 "status": False,
#                 "message": "Some error occurred.",
#                 "error": str(e),
#                 "line_number": sys.exc_info()[-1].tb_lineno
#             })
        
#     def destroy(self, request, *args, **kwargs):
#         try:
#             instance=self.get_object()
#             instance.delete()
#             data={
#                 'status': True,
#                 'token' : token_refresh(request),
#                 'message': 'Success',
#             }
#             return Response(data)
#         except Exception as e:
#             data={
#                 'status': False,
#                 'token' : token_refresh(request),
#                 'message': 'Some Error Occured',
#                 'line_number':sys.exc_info()[-1].tb_lineno,
#                 'error': str(e)
#             }
#             return Response(data)

    



class LayoutViewSet(ModelViewSet):
    
    queryset=Layout.objects.all()
    serializer_class = LayoutSerializer
    permission_classes = [IsAuthenticated]


    def create (self,request):
        try:
            data={}
            for item in request.data:
                data[item]=request.data[item]
            serializer=LayoutCreateSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                data={
                    'status': True,
                    'message': 'Layout Created Created Successfully',
                    'token' : token_refresh(request),
                    'data': serializer.data
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'message': 'Some Error Occured',
                    'token' : token_refresh(request),
                    'error': serializer.errors
                }
                return Response(data)


        except Exception as e:
            data = {
                'status': False,
                'message': 'Some Error Occurred',
                'token': token_refresh(request),
                'line_number': sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)

    def list(self,request):
        try:
            queryset = Layout.objects.all()
            type=request.query_params.get('type',None)
            if type:
                queryset=queryset.filter(type=type)

            count=queryset.count()
            paginated= self.paginate_queryset(queryset)
            serializers = LayoutSerializer(paginated, many=True)
            data = {
                'status': True,
                'count': count,
                'message': 'Success',
                'token': token_refresh(request),
                'data': serializers.data
            }
            return Response(data)
        except Exception as e:
            data = {
                'status': False,
                'message': 'Error Occurred Creating Publisher',
                'error': str(e),
                'token': token_refresh(request)
            }
            return Response(data)
        

    def destroy(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            grids=Grid.objects.filter(layout_id=instance.id)
            for grid in grids:
                if ContentPlaylist.objects.filter(grid_id=grid.id).exists():
                    data={
                        'status': False,
                        'message': 'Layout being used in a playlist',
                    }
                    return Response(data)
                else:
                    grid.delete()
            
            instance.delete()

            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'error': str(e)
            }
            return Response(data)
        

    def retrieve(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            serializer=LayoutSerializer(instance)
            data={
                'status': True,
                'message': 'Success',
                'token' : token_refresh(request),
                'data': serializer.data
            }
            return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'error': str(e)
            }
            return Response(data)
        

    def update(self, request, *args, **kwargs):
        try:
            instance=self.get_object()
            data={}
            for item in request.data:
                if request.data[item]=='' or request.data[item]==None or request.data[item]=='null' or request.data[item]=='undefined':
                    data[item]=None
                else:
                    data[item]=request.data[item]
            serializer = LayoutCreateSerializer(instance, data=data, partial=True)
            if serializer.is_valid():
                serializer.save()
                data={
                    'status': True,
                    'message': 'Success',
                    'token' : token_refresh(request),
                    'data': serializer.data
                }
                return Response(data)
            else:
                data={
                    'status': False,
                    'token' : token_refresh(request),
                    'message': 'Some Error Occured',
                    'error': serializer.errors
                }
                return Response(data)
        except Exception as e:
            data={
                'status': False,
                'message': 'Some Error Occured',
                'token' : token_refresh(request),
                'line_number':sys.exc_info()[-1].tb_lineno,
                'error': str(e)
            }
            return Response(data)
        
