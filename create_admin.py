
from database import connect_db
from werkzeug.security import generate_password_hash

# Admin Details
full_name = input("Enter Admin Name: ")
email = input("Enter Admin Email: ")
password = input("Enter Admin Password: ")

# Hash Password
hashed_password = generate_password_hash(password)

# Database Connection
db = connect_db()
cursor = db.cursor()

try:
    cursor.execute("""
        INSERT INTO admins (full_name, email, password)
        VALUES (?, ?, ?)
    """, (full_name, email, hashed_password))

    db.commit()

    print("Admin Account Created Successfully!")

except Exception as e:
    print("Error:", e)

finally:
    db.close()
