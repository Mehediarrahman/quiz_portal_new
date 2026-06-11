from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

class UserModel(AbstractUser):
   
   USER_TYPE = [
         ('Teacher', 'Teacher'),
         ('Participant', 'Participant'),
   ]
   user_type = models.CharField(max_length=20, choices=USER_TYPE, null=True, blank=True)
    
   def __str__(self):
        return self.username
    
class QuizModel(models.Model):
    title = models.CharField(max_length=100,null=True, blank=True)
    description = models.TextField()
  
    
    def __str__(self):
        return self.title

class QuestionModel(models.Model):
    quiz = models.ForeignKey(QuizModel, on_delete=models.CASCADE)
    question = models.CharField(max_length=200,null=True, blank=True)
    
 
    def __str__(self):
        return self.question
    

class OptionModel(models.Model):
    question = models.ForeignKey(QuestionModel, on_delete=models.CASCADE)
    option = models.CharField(max_length=200,null=True, blank=True)
    is_correct = models.BooleanField(null=True)
    
    def __str__(self):
        return self.option
    
class ParticipantModel(models.Model):
    user = models.OneToOneField(UserModel, on_delete=models.CASCADE)
    name = models.CharField(max_length=100,null=True, blank=True)
    class_no = models.CharField(max_length=20,null=True, blank=True)
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10,null=True, choices=[('Male','Male'), ('Female','Female')])
    institution = models.CharField(max_length=100,null=True)
   
    def __str__(self):
        return self.name
    
class QuizAttemptModel(models.Model):
    participant = models.ForeignKey(ParticipantModel, on_delete=models.CASCADE)
    quiz = models.ForeignKey(QuizModel, on_delete=models.CASCADE)
    score = models.IntegerField(default=0)
    total_questions = models.IntegerField(default=0)
    attempted_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.participant.name} - {self.quiz.title} - {self.score}/{self.total_questions}"


class AnswerModel(models.Model):
    attempt = models.ForeignKey(QuizAttemptModel, on_delete=models.CASCADE)
    question = models.ForeignKey(QuestionModel, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(OptionModel, on_delete=models.CASCADE)
    is_correct = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.attempt.participant.name} - {self.question.question}"
    