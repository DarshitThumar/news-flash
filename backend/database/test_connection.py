import psycopg

try:

    connection = psycopg.connect(
        host="localhost",
        port="5432",
        dbname="news_intelligence",
        user="postgres",
        password="nirmal@2002"
    )

    print("PostgreSQL connection successful!")

    cursor = connection.cursor()

    cursor.execute("SELECT version();")

    result = cursor.fetchone()

    print("Database version:")
    print(result[0])

    cursor.close()
    connection.close()

except Exception as error:

    print("Database connection failed:", error)