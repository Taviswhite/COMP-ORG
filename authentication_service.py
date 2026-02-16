class AuthenticationService:
    """Simple in-memory authentication backend."""

    def __init__(self):
        self._users = {}

    def verify_password(self, username, password):
        return self._users.get(username) == password

    def create_user(self, username, password):
        if username in self._users:
            raise ValueError("User already exists!")
        self._users[username] = password
