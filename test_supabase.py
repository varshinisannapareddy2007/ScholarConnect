from database.db import get_db_connection

connection = None
cursor = None

try:
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, full_name, email
        FROM public.admins
    """)

    admins = cursor.fetchall()

    print("Connected to Supabase successfully!")
    print("Admin records:", admins)

except Exception as error:
    print("Database error:", error)

finally:
    if cursor:
        cursor.close()

    if connection and not connection.closed:
        connection.close()