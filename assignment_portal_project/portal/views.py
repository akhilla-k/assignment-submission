from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from .models import UserProfile, Assignment, Submission, Department, Subject
from .forms import UserRegistrationForm, UserLoginForm, AssignmentForm, SubmissionForm, GradingForm
from django.http import HttpResponseForbidden

# Helper functions for role checks
def is_student(user):
    try:
        return user.userprofile.role == 'student'
    except UserProfile.DoesNotExist:
        return False

def is_teacher(user):
    try:
        return user.userprofile.role == 'teacher'
    except UserProfile.DoesNotExist:
        return False

def student_required(view_func):
    decorated_view = user_passes_test(
        lambda u: is_student(u),
        login_url='login',
        redirect_field_name=None
    )(view_func)
    return decorated_view

def teacher_required(view_func):
    decorated_view = user_passes_test(
        lambda u: is_teacher(u),
        login_url='login',
        redirect_field_name=None
    )(view_func)
    return decorated_view

# Authentication Views
def register_view(request):
    import json
    from .models import Subject, Department

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()

    # Prepare departments and subjects grouped by department for server-side rendering
    departments = Department.objects.filter(code__in=['CS', 'AI', 'CIV', 'MECH']).order_by('name')
    # Prefetch subjects for departments
    dept_subjects = {}
    subjects = Subject.objects.filter(department__code__in=['CS', 'AI', 'CIV', 'MECH']).order_by('department__code', 'name')
    for s in subjects:
        dept_subjects.setdefault(s.department.code, []).append({
            'id': s.id,
            'name': s.name,
        })

    # Preserve selected subjects when the form is bound (e.g., after validation errors)
    selected_subjects = []
    try:
        sel = form['subjects'].value()
        if sel:
            # Ensure values are strings for JSON encoding
            selected_subjects = [str(s) for s in sel]
    except Exception:
        selected_subjects = []

    # Map department ID -> department code for client-side lookups
    dept_id_map = {str(d.id): d.code for d in departments}

    return render(request, 'portal/register.html', {
        'form': form,
        'departments': departments,
        'dept_subjects': json.dumps(dept_subjects),
        'selected_subjects_json': json.dumps(selected_subjects),
        'dept_id_map': json.dumps(dept_id_map),
    })

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        # DEBUG: log csrf cookie and token for troubleshooting (remove after debugging)
        print('DEBUG: Cookie csrftoken:', request.COOKIES.get('csrftoken'))
        print('DEBUG: POST token:', request.POST.get('csrfmiddlewaretoken'))

        form = UserLoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('dashboard')
    else:
        form = UserLoginForm()
    
    return render(request, 'portal/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

def home_view(request):
    """
    Root view: redirect staff/superusers to the Django admin, authenticated users to dashboard, others to login.
    """
    if request.user.is_authenticated:
        # Staff and superusers should use the Django admin only
        if request.user.is_staff or request.user.is_superuser:
            from django.urls import reverse
            return redirect(reverse('admin:index'))
        return redirect('dashboard')
    return redirect('login')

# Dashboard Views
@login_required
def dashboard_view(request):
    # Staff and superusers should go to the Django admin
    if request.user.is_staff or request.user.is_superuser:
        from django.urls import reverse
        return redirect(reverse('admin:index'))

    # Ensure the user has a completed UserProfile. If not, redirect to profile completion.
    try:
        profile = request.user.userprofile
    except Exception:
        return redirect('complete_profile')

    if profile.role == 'student':
        return redirect('student_dashboard')
    elif profile.role == 'teacher':
        return redirect('teacher_dashboard')

    return redirect('login')

@login_required
def complete_profile(request):
    from .forms import ProfileCompletionForm

    # Staff and superusers shouldn't complete a portal profile — send them to admin
    if request.user.is_staff or request.user.is_superuser:
        from django.urls import reverse
        return redirect(reverse('admin:index'))

    # If user already has a profile, send them to dashboard
    try:
        _ = request.user.userprofile
        return redirect('dashboard')
    except Exception:
        pass

    if request.method == 'POST':
        form = ProfileCompletionForm(request.POST)
        if form.is_valid():
            form.save(request.user)
            messages.success(request, 'Profile completed successfully!')
            return redirect('dashboard')
    else:
        form = ProfileCompletionForm()

    return render(request, 'portal/profile_complete.html', {'form': form})

@login_required
@student_required
def student_dashboard(request):
    profile = request.user.userprofile
    department = profile.department
    
    # Get all assignments for student's department
    assignments = Assignment.objects.filter(
        subject__department=department
    ).order_by('-created_at')
    
    # Get submissions by this student
    submissions = Submission.objects.filter(
        student=profile
    ).select_related('assignment')
    
    # Create a dictionary of submissions for quick lookup
    submission_dict = {sub.assignment_id: sub for sub in submissions}
    
    # Prepare assignment data
    assignment_data = []
    for assignment in assignments:
        submission = submission_dict.get(assignment.id)
        assignment_data.append({
            'assignment': assignment,
            'submission': submission,
            'is_submitted': submission is not None,
            'is_late': submission.is_late if submission else False,
            'is_past_deadline': assignment.is_past_deadline,
        })
    
    context = {
        'assignments': assignment_data,
        'pending_count': len([a for a in assignment_data if not a['is_submitted']]),
        'submitted_count': len([a for a in assignment_data if a['is_submitted']]),
        'late_count': len([a for a in assignment_data if a.get('is_late', False)]),
    }
    
    return render(request, 'portal/student_dashboard.html', context)

@login_required
@teacher_required
def teacher_dashboard(request):
    profile = request.user.userprofile
    
    # Get assignments created by this teacher
    assignments = Assignment.objects.filter(teacher=profile).order_by('-created_at')
    
    # Count submissions for each assignment
    assignment_data = []
    for assignment in assignments:
        submissions = Submission.objects.filter(assignment=assignment)
        graded_count = submissions.filter(grade__isnull=False).count()
        pending_grading = submissions.filter(grade__isnull=True).count()
        late_count = submissions.filter(is_late=True).count()
        
        assignment_data.append({
            'assignment': assignment,
            'total_students': UserProfile.objects.filter(
                role='student',
                department=assignment.subject.department
            ).count(),
            'submitted_count': submissions.count(),
            'graded_count': graded_count,
            'pending_grading': pending_grading,
            'late_count': late_count,
        })
    
    context = {
        'assignments': assignment_data,
        'total_assignments': assignments.count(),
        'total_pending_grading': sum(a['pending_grading'] for a in assignment_data),
    }
    
    return render(request, 'portal/teacher_dashboard.html', context)

# Assignment Views
@login_required
@teacher_required
def assignment_create(request):
    profile = request.user.userprofile
    
    if request.method == 'POST':
        form = AssignmentForm(request.POST, teacher=profile)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.teacher = profile
            assignment.save()
            messages.success(request, 'Assignment created successfully!')
            return redirect('teacher_dashboard')
    else:
        form = AssignmentForm(teacher=profile)
    
    return render(request, 'portal/assignment_create.html', {'form': form})

@login_required
def assignment_detail(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    profile = request.user.userprofile
    
    # Check access
    if profile.role == 'student' and assignment.subject.department != profile.department:
        return HttpResponseForbidden("You don't have access to this assignment.")
    
    submission = None
    if profile.role == 'student':
        submission = Submission.objects.filter(
            assignment=assignment,
            student=profile
        ).first()
    
    context = {
        'assignment': assignment,
        'submission': submission,
        'is_past_deadline': assignment.is_past_deadline,
    }
    
    return render(request, 'portal/assignment_detail.html', context)

@login_required
@student_required
def submit_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    profile = request.user.userprofile
    
    # Check if assignment is for student's department
    if assignment.subject.department != profile.department:
        return HttpResponseForbidden("You cannot submit to this assignment.")
    
    # Check if already submitted
    existing_submission = Submission.objects.filter(
        assignment=assignment,
        student=profile
    ).first()
    
    if request.method == 'POST':
        if existing_submission:
            form = SubmissionForm(request.POST, request.FILES, instance=existing_submission)
        else:
            form = SubmissionForm(request.POST, request.FILES)
        
        if form.is_valid():
            submission = form.save(commit=False)
            submission.assignment = assignment
            submission.student = profile
            submission.save()
            
            messages.success(request, 'Assignment submitted successfully!')
            return redirect('assignment_detail', assignment_id=assignment.id)
    else:
        form = SubmissionForm(instance=existing_submission)
    
    context = {
        'form': form,
        'assignment': assignment,
        'existing_submission': existing_submission,
        'is_past_deadline': assignment.is_past_deadline,
    }
    
    return render(request, 'portal/assignment_submit.html', context)

@login_required
@teacher_required
def submission_list(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    profile = request.user.userprofile
    
    # Verify teacher owns this assignment
    if assignment.teacher != profile:
        return HttpResponseForbidden("You don't have access to these submissions.")
    
    # Get all students in the department
    department_students = UserProfile.objects.filter(
        role='student',
        department=assignment.subject.department
    )
    
    # Get submissions for this assignment
    submissions = Submission.objects.filter(assignment=assignment)
    
    # Separate submitted and not submitted students
    submitted_students = []
    not_submitted_students = []
    
    submission_dict = {sub.student: sub for sub in submissions}
    
    for student in department_students:
        submission = submission_dict.get(student)
        if submission:
            submitted_students.append({
                'student': student,
                'submission': submission,
                'is_late': submission.is_late,
            })
        else:
            not_submitted_students.append({
                'student': student,
                'is_late': assignment.is_past_deadline,
            })
    
    context = {
        'assignment': assignment,
        'submitted_students': submitted_students,
        'not_submitted_students': not_submitted_students,
    }
    
    return render(request, 'portal/submission_list.html', context)

@login_required
@teacher_required
def grade_submission(request, submission_id):
    submission = get_object_or_404(Submission, id=submission_id)
    profile = request.user.userprofile
    
    # Verify teacher owns this assignment
    if submission.assignment.teacher != profile:
        return HttpResponseForbidden("You don't have access to grade this submission.")
    
    if request.method == 'POST':
        form = GradingForm(request.POST, instance=submission)
        if form.is_valid():
            graded_submission = form.save(commit=False)
            graded_submission.graded_at = timezone.now()
            graded_submission.save()
            
            messages.success(request, 'Submission graded successfully!')
            return redirect('submission_list', assignment_id=submission.assignment.id)
    else:
        form = GradingForm(instance=submission)
    
    context = {
        'form': form,
        'submission': submission,
        'assignment': submission.assignment,
        'student': submission.student,
    }
    
    return render(request, 'portal/grade_submission.html', context)