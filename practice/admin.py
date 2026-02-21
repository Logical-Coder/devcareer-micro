from django.contrib import admin
from .models import Question, MCQOption, TestCase, Test, TestAttempt, QuestionAttempt


class MCQOptionInline(admin.TabularInline):
    model = MCQOption
    extra = 4


class TestCaseInline(admin.TabularInline):
    model = TestCase
    extra = 2


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['title', 'question_type', 'difficulty', 'points', 'is_published', 'total_attempts', 'success_rate']
    list_filter = ['question_type', 'difficulty', 'is_published']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [MCQOptionInline, TestCaseInline]


@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ['title', 'test_type', 'duration_minutes', 'total_marks', 'is_published']
    list_filter = ['test_type', 'is_published']
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ['questions']


@admin.register(TestAttempt)
class TestAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'test', 'status', 'score', 'percentage', 'time_taken_seconds']
    list_filter = ['status']


@admin.register(QuestionAttempt)
class QuestionAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'question', 'is_correct', 'points_earned']
    list_filter = ['is_correct']
