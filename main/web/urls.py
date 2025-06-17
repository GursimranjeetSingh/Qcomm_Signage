from rest_framework.routers import SimpleRouter
from .views import *

router=SimpleRouter()
router.register(r'popupalert',PopupAlertViewSet)
router.register(r'tickeralert',TickerAlertViewSet)
router.register(r'rsvpalert',RsvpAlertViewSet)
router.register(r'screensaveralert',ScreenSaverAlertViewSet)
router.register(r'wallpaperalert',WallpaperAlertViewSet)
router.register(r'lockscreenalert',LockscreenAlertViewSet)
router.register(r'surveyalert',SurveyViewSet)
router.register(r'videoalert',VideoAlertViewSet)
router.register(r'emergency_popup',EmergencyPopupViewSet)
router.register(r'emergency_ticker',EmergencyTickerViewSet)
router.register(r'schedule',ScheduleViewSet)

router.register(r'synchronization',SynchronizationViewSet)
router.register(r'users',AD_Users_View)
router.register(r'groups',AD_Groups_View)
router.register(r'ous',AD_OU_View)
router.register(r'skins',SkinsViewSet)
router.register(r'alerts_database',AlertsDatabaseViewSet)
router.register(r'image_database',ImageDatabaseViewSet)
router.register(r'video_database',VideoDatabaseViewSet)
router.register(r'policies',PoliciesViewSet)
router.register(r'publishers',PublishersViewSet)
router.register(r'settings',SettingsViewSet)
router.register(r'default_settings',DefaultSettingsViewSet)
router.register(r'alert_language_settings',AlertLanguagesViewSet)
router.register(r'color_code',ColorCodeViewSet)
router.register(r'emergency_alerts',EmergencyAlertsViewSet)
router.register(r'subscription',SubscriptionsViewSet)
router.register(r'reports',ReportsViewSet)
router.register(r'templates',TemplatesViewSet)

router.register(r'local_directory',LocalUsersViewSet)
router.register(r'local_import',LocalImportViewSet)

router.register(r'add_users_to_alert_page_list',AddUserToAlertPageListViewSet)
router.register(r'organization',OrganizationViewSet)
router.register(r'dlt_templates',DltTemplatesViewSet)




router.register(r'login',LoginViewSet,'login')
router.register(r'logout',LogoutViewSet,'logout')
router.register(r'ad_ou_list',AD_OU_ViewSet,'ad_ou_list')
router.register(r'ad_group_list',AD_Group_ViewSet,'ad_group_list')
router.register(r'domain',DomainViewSet,'domain')
router.register(r'add_users_to_alert',AddUserToAlertViewSet,'add_users_to_alert')
router.register(r'add_users_to_wallpaper_lockscreen_screensaver',AddUserToWallpaperViewSet,'add_users_to_wallpaper_lockscreen_screensaver')
router.register(r'add_users_to_emergency_alerts',AddUsersToEmergencyAlerts,'add_users_to_emergency_alerts')
router.register(r'info',Info,'info')
router.register(r'update_domain',UpdateDomainViewSet,'info')
router.register(r'dashboardstats',DashboardstatsViewSet,'dashboardstats')


router.register(r'main_logs',MainLogsViewSet,'main_logs')


router.register(r'customalert',CustomAlertsViewSet,'customalert')
router.register(r'prepare_demo',Preparefordemo,'customalert')