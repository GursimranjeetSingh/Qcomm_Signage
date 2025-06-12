from rest_framework.routers import SimpleRouter
from .views import *

router=SimpleRouter()
router.register(r'login',LoginViewSet,'login')
router.register(r'logout',LogoutViewSet,'logout')
router.register(r'client_polling',ClientPollingViewSet,'polling')
router.register(r'alert_displayed',ClientAlertDisplayedViewSet,'alert_displayed')
router.register(r'client_history',ClientHistoryViewSet,'client_history')
router.register(r'client_profile',ClientProfile,'client_profile')
router.register(r'acknowledge_alert',ClientAlertAcknowledgeViewSet,'acknowledge_alert')
router.register(r'like_alert',ClientAlertLikeViewSet,'like_alert')
router.register(r'survey_answers',SurveySubmitViewSet,'survey_answers')
router.register(r'rsvp_answer',RsvpAlertAnswerViewSet,'rsvp_answer')
router.register(r'postpone_alert',PostponeAlert,'postpone_alert')
router.register(r'StatsDashboard',StatisticDashboard,'StatsDashboard')



# router.register(r'ad_auth',LDAPAuthViewSet,'ad_auth')

