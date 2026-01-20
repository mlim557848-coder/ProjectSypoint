from Utilities.DatabaseConnection import getConnection
from mysql.connector import Error

class LoginModel:
    def __init__(self):
        self.connection = getConnection()

    def validateUser(self, username, password):
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT user_id, first_name, last_name, role, username 
                FROM users
                WHERE username = %s AND password = %s
            """
            cursor.execute(query, (username, password))
            user = cursor.fetchone()
            cursor.close()
            return user
        except Error as e:
            print("Error validating user:", e)
            return None