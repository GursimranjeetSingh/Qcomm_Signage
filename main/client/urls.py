from rest_framework.routers import SimpleRouter
from .views import *


router=SimpleRouter()
router.register(r'client_history',ClientHistoryViewSet,'client_history')
router.register(r'alert_recieved',ClientAlertRecievedViewSet,'alert_recieved')
router.register(r'alert_displayed',ClientAlertDisplayedViewSet,'alert_displayed')
router.register(r'acknowledge_alert',ClientAlertAcknowledgeViewSet,'acknowledge_alert')
router.register(r'like_alert',ClientAlertLikeViewSet,'like_alert')
router.register(r'rsvp_answer',RsvpAlertAnswerViewSet,'rsvp_answer')
router.register(r'survey_answers',SurveySubmitViewSet,'survey_answers')
router.register(r'client_polling',ClientPollingViewSet,'client_polling')
router.register(r'client_subscriptions',ClientSubscribeViewSet,'client_subscriptions')
router.register(r'client_profile',ClientProfile,'client_profile')
router.register(r'client_update',ClientUpdate,'client_update')
# router.register(r'change_token',ChangeTokenViewSet,'change_token')
router.register(r'download_wallpaper', GetUserAlertURL,'download_wallpaper')
router.register(r'statistic_dashboard',StatisticDashboard,'statistic_dashboard')


router.register(r'client_event',ClientEventDetailsViewSet,'client_event')