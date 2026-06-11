from django.shortcuts import render,redirect
from .forms import *
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .models import *
from django.contrib import messages


# Create your views here.

def registerPage(req):
    if req.method == 'POST':
        form = RegistrationForm(req.POST)
        if form.is_valid():
            form.save()
            messages.success(req, "Registration successful.")
            return redirect('login')
        
    form = RegistrationForm()
    context = {
        'form': form,
        'title': 'Register Form',
        'btn': 'Register'
    }
        
    return render(req, 'auth/baseAuth.html', context)


def loginPage(req):
    if req.method == 'POST':
        form = LoginForm(req,req.POST)
        if form.is_valid():
            user = form.get_user()
            login(req, user)
            messages.success(req, "Login successful.")
            return redirect('dashboard')
    
    form = LoginForm()
    context = {
        'form': form,
        'title': 'Login Form',
        'btn': 'Login'
    }
    return render(req, 'auth/baseAuth.html', context)

def logoutPage(req):
    logout(req)
    messages.success(req, "Logout successful.")
    return redirect('login')


def quizPage(req):
    if req.method == 'POST':
        form = QuizForm(req.POST)
        if form.is_valid():
            form.save()
            messages.success(req, "Quiz created successfully.")
            return redirect('dashboard')
    form = QuizForm()
    context = {
        'form': form,
        'title': 'Add a Quiz ',
        'btn': ' Add Quiz'
    }
    return render(req, 'base/baseForm.html', context)


def questionPage(req):
    if req.method == 'POST':
        form = QuestionForm(req.POST)
        if form.is_valid():
            form.save()
            messages.success(req, "Question created successfully.")
            return redirect('dashboard')
    form = QuestionForm()
    context = {
        'form': form,
        'title': 'Add a Question ',
        'btn': ' Add '
    }
    return render(req, 'base/baseForm.html', context)


def optionPage(req):
    if req.method == 'POST':
        form = OptionForm(req.POST)
        if form.is_valid():
            form.save()
            messages.success(req, "Option created successfully.")
            return redirect('dashboard')
    form = OptionForm()
    context = {
        'form': form,
        'title': 'Add a Option ',
        'btn': ' Add '
    }
    return render(req, 'base/baseForm.html', context)


def participantPage(req):
    try:
        user = ParticipantModel.objects.get(user=req.user)
    except ParticipantModel.DoesNotExist:
        user = ParticipantModel.objects.create(user=req.user)

    if req.method == 'POST':
        form = ParticipantForm(req.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(req, "Participant updated successfully.")
            return redirect('dashboard')
    form = ParticipantForm(instance=user)
    context = {
        'form': form,
        'title': 'Updated Participant Info',
        'btn': ' Update '
    }
    return render(req, 'base/baseForm.html', context)


def dashboardPage(req):
    quizzes = QuizModel.objects.all()
    context = {
        'quizzes': quizzes
    }
    return render(req, 'pages/dashboard.html', context)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import *
from .forms import *
from django.db.models import Count, Sum
import json

@login_required
def takeQuizPage(request, id):
    quiz = get_object_or_404(QuizModel, id=id)
    questions = QuestionModel.objects.filter(quiz=quiz)
    
    if not questions:
        messages.error(request, "This quiz has no questions yet!")
        return redirect('dashboard')
    
    try:
        participant = ParticipantModel.objects.get(user=request.user)
    except ParticipantModel.DoesNotExist:
        messages.error(request, "Please complete your profile first!")
        return redirect('participant')
    
    if request.method == 'POST':
        # Calculate score
        score = 0
        total = questions.count()
        
        # Create quiz attempt
        attempt = QuizAttemptModel.objects.create(
            participant=participant,
            quiz=quiz,
            score=0,
            total_questions=total
        )
        
        for question in questions:
            selected_option_id = request.POST.get(f'question_{question.id}')
            if selected_option_id:
                selected_option = OptionModel.objects.get(id=selected_option_id)
                is_correct = selected_option.is_correct
                
                if is_correct:
                    score += 1
                
                # Save answer
                AnswerModel.objects.create(
                    attempt=attempt,
                    question=question,
                    selected_option=selected_option,
                    is_correct=is_correct
                )
        
        # Update attempt score
        attempt.score = score
        attempt.save()
        
        messages.success(request, f"Quiz completed! Your score: {score}/{total}")
        return redirect('quiz_result', attempt.id)
    
    # Prepare form
    form = QuizAttemptForm(questions=questions)
    
    context = {
        'quiz': quiz,
        'questions': questions,
        'form': form,
        'total_questions': questions.count(),
    }
    return render(request, 'pages/take_quiz.html', context)


@login_required
def quizResultPage(request, id):
    attempt = get_object_or_404(QuizAttemptModel, id=id)
    
    # Check if the logged-in user owns this attempt
    try:
        participant = ParticipantModel.objects.get(user=request.user)
        if attempt.participant != participant:
            messages.error(request, "Access denied!")
            return redirect('dashboard')
    except ParticipantModel.DoesNotExist:
        messages.error(request, "Profile not found!")
        return redirect('dashboard')
    
    answers = AnswerModel.objects.filter(attempt=attempt).select_related('question', 'selected_option')
    
    percentage = (attempt.score / attempt.total_questions * 100) if attempt.total_questions > 0 else 0
    
    context = {
        'attempt': attempt,
        'answers': answers,
        'percentage': percentage,
    }
    return render(request, 'pages/quiz_result.html', context)


@login_required
def myScoresPage(request):
    try:
        participant = ParticipantModel.objects.get(user=request.user)
        attempts = QuizAttemptModel.objects.filter(participant=participant).order_by('-attempted_at')
    except ParticipantModel.DoesNotExist:
        attempts = []
        messages.warning(request, "Please complete your profile first!")
    
    # Calculate average score
    total_score = sum(a.score for a in attempts)
    total_questions = sum(a.total_questions for a in attempts)
    average_percentage = (total_score / total_questions * 100) if total_questions > 0 else 0
    
    context = {
        'attempts': attempts,
        'average_percentage': round(average_percentage, 1),
        'total_quizzes': attempts.count(),
        'total_score': total_score,
        'total_questions': total_questions,
    }
    return render(request, 'pages/my_scores.html', context)


@login_required
def leaderboardPage(request):
    # Get top participants by average score
    leaderboard_data = []
    participants = ParticipantModel.objects.filter(
        quizattemptmodel__isnull=False
    ).distinct()
    
    for participant in participants:
        attempts = QuizAttemptModel.objects.filter(participant=participant)
        total_score = sum(a.score for a in attempts)
        total_questions = sum(a.total_questions for a in attempts)
        avg_percentage = (total_score / total_questions * 100) if total_questions > 0 else 0
        
        leaderboard_data.append({
            'participant': participant,
            'avg_percentage': round(avg_percentage, 1),
            'total_quizzes': attempts.count(),
            'total_score': total_score,
            'total_questions': total_questions,
        })
    
    # Sort by average percentage (highest first)
    leaderboard_data.sort(key=lambda x: x['avg_percentage'], reverse=True)
    
    context = {
        'leaderboard': leaderboard_data,
    }
    return render(request, 'pages/leaderboard.html', context)


@login_required
def quizLeaderboardPage(request, id):
    quiz = get_object_or_404(QuizModel, id=id)
    attempts = QuizAttemptModel.objects.filter(quiz=quiz).select_related('participant').order_by('-score', 'attempted_at')
    
    context = {
        'quiz': quiz,
        'attempts': attempts,
    }
    return render(request, 'pages/quiz_leaderboard.html', context)