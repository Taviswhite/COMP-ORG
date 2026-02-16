class LoginManager:
    """Handles user login state through an auth service."""

    def __init__(self, authentication_service):
        self._authentication_service = authentication_service
        self._logged_in_user = None

    def get_logged_in_user(self):
        return self._logged_in_user

    @staticmethod
    def _validate_credentials(username, password):
        if not isinstance(username, str) or not username:
            raise ValueError("Username and password must be non-empty strings!")
        if not isinstance(password, str) or not password:
            raise ValueError("Username and password must be non-empty strings!")

    def login(self, username, password):
        if self._logged_in_user is not None:
            raise ValueError("Already logged in!")
        self._validate_credentials(username, password)
        if not self._authentication_service.verify_password(username, password):
            raise ValueError("Invalid username or password!")
        self._logged_in_user = username

    def signup(self, username, password):
        if self._logged_in_user is not None:
            raise ValueError("Already logged in!")
        self._validate_credentials(username, password)
        self._authentication_service.create_user(username, password)

    def logout(self):
        if self._logged_in_user is None:
            raise ValueError("Already logged out!")
        self._logged_in_user = None
