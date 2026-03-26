import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="your_password",
    database="yoga_app"
)

cursor = conn.cursor()

def save_data(name, email, age):
    query = "INSERT INTO users (name, email, age) VALUES (%s, %s, %s)"
    values = (name, email, age)

    cursor.execute(query, values)
    conn.commit()

    print("✅ Data inserted")