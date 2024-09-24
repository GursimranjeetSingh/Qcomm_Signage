from rest_framework.routers import SimpleRouter
from .views import *


router=SimpleRouter()
router.register(r'client_history',ClientHistoryViewSet,'manual_client_history')
router.register(r'alert_recieved',ClientAlertRecievedViewSet,'manual_alert_recieved')
router.register(r'alert_displayed',ClientAlertDisplayedViewSet,'manual_alert_displayed')
router.register(r'acknowledge_alert',ClientAlertAcknowledgeViewSet,'manual_acknowledge_alert')
router.register(r'like_alert',ClientAlertLikeViewSet,'manual_like_alert')
router.register(r'rsvp_answer',RsvpAlertAnswerViewSet,'manual_rsvp_answer')
router.register(r'survey_answers',SurveySubmitViewSet,'manual_survey_answers')
router.register(r'client_polling',ClientPollingViewSet,'manual_client_polling')
router.register(r'client_subscriptions',ClientSubscribeViewSet,'manual_client_subscriptions')
router.register(r'client_profile',ClientProfile,'manual_client_profile')
router.register(r'client_update',ClientUpdate,'manual_client_update')
# router.register(r'change_token',ChangeTokenViewSet,'manual_change_token')
router.register(r'download_wallpaper', GetUserAlertURL,'manual_download_wallpaper')
router.register(r'statistic_dashboard',StatisticDashboard,'manual_statistic_dashboard')

router.register(r'manual_login',LoginViewSet,'manual_login')


