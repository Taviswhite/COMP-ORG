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
        self.mock_auth_service.verify_password.return_value = True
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

    def test_login_wrong_password(self):
        """
        Test login fails when password is incorrect.
        """
        self.mock_auth_service.verify_password.return_value = False
        with self.assertRaises(ValueError) as context:
            self.login_manager.login("testuser", "wrongpass")
        self.assertEqual(str(context.exception), "Invalid username or password!")
        self.assertIsNone(self.login_manager.get_logged_in_user())

    def test_login_unknown_username(self):
        """
        Test login fails for unknown username.
        """
        self.mock_auth_service.verify_password.return_value = False
        with self.assertRaises(ValueError) as context:
            self.login_manager.login("ghost", "password")
        self.assertEqual(str(context.exception), "Invalid username or password!")
        self.assertIsNone(self.login_manager.get_logged_in_user())

    def test_signup_existing_username(self):
        """
        Test signup fails when user already exists.
        """
        self.mock_auth_service.create_user.side_effect = ValueError("User already exists!")
        with self.assertRaises(ValueError) as context:
            self.login_manager.signup("testuser", "password")
        self.assertEqual(str(context.exception), "User already exists!")
        self.assertIsNone(self.login_manager.get_logged_in_user())

    def test_failed_login_does_not_partially_authenticate(self):
        """
        Test failed login leaves no active session state.
        """
        self.mock_auth_service.verify_password.return_value = False
        with self.assertRaises(ValueError):
            self.login_manager.login("testuser", "badpass")

        self.assertIsNone(self.login_manager.get_logged_in_user())
        with self.assertRaises(ValueError) as context:
            self.login_manager.logout()
        self.assertEqual(str(context.exception), "Already logged out!")

    def test_login_backend_failure_propagates(self):
        """
        Test backend exceptions during login are propagated.
        """
        self.mock_auth_service.verify_password.side_effect = RuntimeError(
            "Authentication backend unavailable"
        )
        with self.assertRaises(RuntimeError) as context:
            self.login_manager.login("testuser", "password")
        self.assertEqual(str(context.exception), "Authentication backend unavailable")
        self.assertIsNone(self.login_manager.get_logged_in_user())

    def test_invalid_credentials_rejected(self):
        """
        Test login and signup reject empty or None credentials.
        """
        invalid_cases = [
            ("", "password"),
            ("testuser", ""),
            (None, "password"),
            ("testuser", None),
        ]

        for username, password in invalid_cases:
            with self.subTest(method="login", username=username, password=password):
                mock_auth_service = Mock(spec=AuthenticationService)
                mock_auth_service.verify_password.return_value = True
                login_manager = LoginManager(mock_auth_service)

                with self.assertRaises(ValueError) as context:
                    login_manager.login(username, password)
                self.assertEqual(
                    str(context.exception),
                    "Username and password must be non-empty strings!",
                )
                mock_auth_service.verify_password.assert_not_called()
                self.assertIsNone(login_manager.get_logged_in_user())

            with self.subTest(method="signup", username=username, password=password):
                mock_auth_service = Mock(spec=AuthenticationService)
                login_manager = LoginManager(mock_auth_service)

                with self.assertRaises(ValueError) as context:
                    login_manager.signup(username, password)
                self.assertEqual(
                    str(context.exception),
                    "Username and password must be non-empty strings!",
                )
                mock_auth_service.create_user.assert_not_called()
                self.assertIsNone(login_manager.get_logged_in_user())
