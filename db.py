class FakeDataBaseUser:
    users: dict = {}

    def add_user(self, username: str, hashed_password: str):
        self.users[username] = hashed_password

    def exists(self, username: str) -> bool:
        return username in self.users

    def find(self, username: str):
        return self.users.get(username)
