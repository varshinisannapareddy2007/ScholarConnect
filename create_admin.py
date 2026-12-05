
from database.db import get_db_connection
from werkzeug.security import generate_password_hash
from getpass import getpass

print("===== ScholarConnect Admin Setup =====")

full_name = input("Enter admin name: ").strip()
email = input("Enter admin email: ").strip().lower()
password = getpass("Create admin password: ")

connection = None
cursor = None

try:
    connection = get_db_connection()
    cursor = connection.cursor()

    hashed_password = generate_password_hash(password)

    cursor.execute(
        """
        INSERT INTO public.admins (full_name, email, password)
        VALUES (%s, %s, %s)
        """,
        (full_name, email, hashed_password)
    )

    connection.commit()

    print("\nAdmin account created successfully!")

except Exception as error:
    if connection:
        connection.rollback()

    print("\nError:", error)

finally:
    if cursor:
        cursor.close()

    if connection and not connection.closed:
        connection.close()
