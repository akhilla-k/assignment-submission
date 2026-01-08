from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import UserProfile, Department, Subject, Assignment, Submission

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('teacher', 'Teacher'),
    ]
    
    role = forms.ChoiceField(choices=ROLE_CHOICES)
    # Limit departments to the desired list
    department = forms.ModelChoiceField(queryset=Department.objects.filter(code__in=['CS', 'AI', 'CIV', 'MECH']))
    # Remove phone from registration form (keep it in model if needed)
    
    # For teachers: show subjects from selected departments (filtered in template via JS)
    subjects = forms.ModelMultipleChoiceField(
        queryset=Subject.objects.filter(department__code__in=['CS', 'AI', 'CIV', 'MECH']),
        required=False,
        widget=forms.CheckboxSelectMultiple
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
            # phone was removed from the form; use get to avoid KeyError
            phone_value = self.cleaned_data.get('phone', '')
            profile = UserProfile.objects.create(
                user=user,
                role=self.cleaned_data['role'],
                department=self.cleaned_data['department'],
                phone=phone_value
            )
            if self.cleaned_data.get('role') == 'teacher':
                # Save selected subjects for teachers
                profile.subjects.set(self.cleaned_data.get('subjects', []))
        
        return user

    def clean(self):
        """Additional validation: if role is teacher, ensure at least one subject is selected and
        that all selected subjects belong to the chosen department."""
        cleaned = super().clean()
        role = cleaned.get('role')
        dept = cleaned.get('department')
        subjects = cleaned.get('subjects')

        if role == 'teacher':
            if not subjects or len(subjects) == 0:
                raise forms.ValidationError('Teachers must select at least one subject.')
            if dept:
                invalid = subjects.exclude(department=dept)
                if invalid.exists():
                    raise forms.ValidationError('Selected subjects must belong to the chosen department.')

        return cleaned

class UserLoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Username'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Password'
    }))


class ProfileCompletionForm(forms.Form):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('teacher', 'Teacher'),
    ]

    role = forms.ChoiceField(choices=ROLE_CHOICES)
    department = forms.ModelChoiceField(queryset=Department.objects.filter(code__in=['CS','AI','CIV','MECH']))
    subjects = forms.ModelMultipleChoiceField(
        queryset=Subject.objects.filter(department__code__in=['CS','AI','CIV','MECH']),
        required=False,
        widget=forms.SelectMultiple(attrs={'size':6}),
        help_text='Select one or more subjects if you are a teacher.'
    )

    def clean(self):
        cleaned = super().clean()
        role = cleaned.get('role')
        department = cleaned.get('department')
        subjects = cleaned.get('subjects')

        if role == 'teacher':
            if not subjects or len(subjects) == 0:
                raise forms.ValidationError('Teachers must select at least one subject.')
            if department:
                invalid = subjects.exclude(department=department)
                if invalid.exists():
                    raise forms.ValidationError('Selected subjects must belong to the chosen department.')

        return cleaned

    def save(self, user):
        # Create UserProfile for the given user
        role = self.cleaned_data['role']
        department = self.cleaned_data['department']
        phone = ''
        profile = UserProfile.objects.create(
            user=user,
            role=role,
            department=department,
            phone=phone,
        )
        if role == 'teacher':
            profile.subjects.set(self.cleaned_data.get('subjects', []))
        return profile

class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ['title', 'description', 'subject', 'deadline', 'total_marks']
        widgets = {
            'deadline': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 4}),
        }
    
    def __init__(self, *args, **kwargs):
        teacher = kwargs.pop('teacher', None)
        super().__init__(*args, **kwargs)
        if teacher:
            # Only show subjects that the teacher teaches
            self.fields['subject'].queryset = teacher.subjects.all()

class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['submitted_file', 'remarks']
        widgets = {
            'remarks': forms.Textarea(attrs={'rows': 3}),
        }

class GradingForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['grade', 'feedback']
        widgets = {
            'feedback': forms.Textarea(attrs={'rows': 4}),
            'grade': forms.NumberInput(attrs={'min': 0, 'max': 100, 'step': 1}),
        }