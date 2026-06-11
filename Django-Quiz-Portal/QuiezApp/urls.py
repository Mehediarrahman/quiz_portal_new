from django.urls import path
from .views import *

urlpatterns = [
    path('register/', registerPage, name='register'),
    path('login/', loginPage, name='login'),
    path('logout/', logoutPage, name='logout'),
    path('quiz/', quizPage, name='quiz'),
    path('question/', questionPage, name='question'),
    path('option/', optionPage, name='option'),
    path('', dashboardPage, name='dashboard'),
    path('participant/', participantPage, name='participant'),
    path('take_quiz/<int:id>/', takeQuizPage, name='take_quiz'),
    path('quiz_result/<int:id>/', quizResultPage, name='quiz_result'),
    path('my_scores/', myScoresPage, name='my_scores'),
    path('leaderboard/', leaderboardPage, name='leaderboard'),
    path('quiz_leaderboard/<int:id>/', quizLeaderboardPage, name='quiz_leaderboard')
]
