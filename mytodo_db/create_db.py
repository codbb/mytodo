import pymysql

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password',
    'charset': 'utf8mb4',
}

def create_database():
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cursor:
            cursor.execute("CREATE DATABASE IF NOT EXISTS mytodo")
            print("Database 'mytodo' checked/created.")
    except Exception as e:
        print(f"Error creating database: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    create_database()
