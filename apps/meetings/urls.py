from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MeetingViewSet, InterviewFeedbackViewSet

router = DefaultRouter()
router.register(r'meetings', MeetingViewSet, basename='meeting')
router.register(r'feedback', InterviewFeedbackViewSet, basename='interview-feedback')

urlpatterns = [
    path('', include(router.urls)),
]
