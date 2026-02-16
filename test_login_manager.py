import unittest
from unittest.mock import Mock

from authentication_service import AuthenticationService
from login_manager import LoginManager


class TestLoginManager(unittest.TestCase):
    def setUp(self):
        """
        Set up for test methods.
        """
        self.mock_auth_service = Mock(spec=AuthenticationService)
        self.login_manager = LoginManager(self.mock_auth_service)

    def test_get_logged_in_user_initially_none(self):
        """
        Test that get_logged_in_user returns None initially.
        """
        self.assertIsNone(self.login_manager.get_logged_in_user())

    def test_login_success(self):
        """
        Test successful login.
        """
        self.login_manager.login("testuser", "password")
        self.assertEqual(self.login_manager.get_logged_in_user(), "testuser")

    def test_login_already_logged_in(self):
        """
        Test login when already logged in.
        """
        self.login_manager.login("testuser", "password")
        with self.assertRaises(ValueError) as context:
            self.login_manager.login("testuser", "password")
        self.assertEqual(str(context.exception), "Already logged in!")

    def test_login_verify_password_called(self):
        """
        Test that verify_password is called during login.
        """
        self.login_manager.login("testuser", "password")
        self.mock_auth_service.verify_password.assert_called_once_with(
            "testuser", "password"
        )

    def test_signup_success(self):
        """
        Test successful signup.
        """
        self.login_manager.signup("testuser", "password")

    def test_signup_already_logged_in(self):
        """
        Test signup when already logged in.
        """
        self.login_manager.login("testuser", "password")
        with self.assertRaises(ValueError) as context:
            self.login_manager.signup("testuser", "password")
        self.assertEqual(str(context.exception), "Already logged in!")

    def test_signup_create_user_called(self):
        """
        Test that create_user is called during signup.
        """
        self.login_manager.signup("testuser", "password")
        self.mock_auth_service.create_user.assert_called_once_with(
            "testuser", "password"
        )

    def test_logout_success(self):
        """
        Test successful logout.
        """
        self.login_manager.login("testuser", "password")
        self.login_manager.logout()
        self.assertIsNone(self.login_manager.get_logged_in_user())

    def test_logout_already_logged_out(self):
        """
        Test logout when already logged out.
        """
        with self.assertRaises(ValueError) as context:
            self.login_manager.logout()
        self.assertEqual(str(context.exception), "Already logged out!")
