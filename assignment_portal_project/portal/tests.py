from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import UserProfile, Department


class RegistrationViewTests(TestCase):
    def setUp(self):
        # Create a department that matches the allowed codes
        self.dept = Department.objects.create(name='Computer Science', code='CS')

    def test_register_page_contains_register_button(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        # Button text and id should be present
        self.assertContains(response, 'id="register-btn"')
        self.assertContains(response, '> Register <')

    def test_successful_registration_creates_user_and_redirects(self):
        data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'first_name': 'Test',
            'last_name': 'User',
            'password1': 'complexpassword123',
            'password2': 'complexpassword123',
            'role': 'student',
            'department': str(self.dept.id),
        }
        response = self.client.post(reverse('register'), data)
        # Should redirect (either to dashboard or login)
        self.assertIn(response.status_code, (302, 303))
        # User should exist
        user = User.objects.filter(username='testuser').first()
        self.assertIsNotNone(user)
        # Associated UserProfile should exist
        profile = UserProfile.objects.filter(user=user).first()
        self.assertIsNotNone(profile)
        self.assertEqual(profile.role, 'student')

