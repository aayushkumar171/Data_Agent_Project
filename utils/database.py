import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


class DatabaseUtil:

    def __init__(self, db_config):
        self.db_config = db_config

        try:
            self.connection = mysql.connector.connect(**db_config)
        except Exception as e:
            print(f"Error connecting to the database: {e}")
            self.connection = None

    def schema_details(self, schema_name):
        if not self.connection or not self.connection.is_connected():
            self.connection = mysql.connector.connect(**self.db_config)
        
        if not self.connection:
            return "Error: No database connection."

        schema_info_context = f"Database Schema: {schema_name}\n"
        cursor = None

        try:
            cursor = self.connection.cursor()

            # Get all table names in the database
            cursor.execute(
                "SELECT table_name FROM information_schema.tables WHERE table_schema = %s;",
                (schema_name,)
            )
            tables_list = cursor.fetchall()

            for table in tables_list:
                table_name = table[0]
                schema_info_context += f"\nTable: {table_name}\n"

                # Adding Columns & Data Types (filtered by schema_name in MySQL)
                cursor.execute(
                    "SELECT column_name, data_type FROM information_schema.columns "
                    "WHERE table_schema = %s AND table_name = %s;",
                    (schema_name, table_name)
                )
                columns_list = cursor.fetchall()

                for column_name, data_type in columns_list:
                    schema_info_context += f"  Column: {column_name}, Data Type: {data_type}\n"

                # Adding Sample Data
                cursor.execute(f"SELECT * FROM `{schema_name}`.`{table_name}` LIMIT 5;")
                sample_data = cursor.fetchall()
                schema_info_context += "  Sample Data:\n"
                for row in sample_data:
                    schema_info_context += f"    {row}\n"

        except Exception as e:
            print(f"Error fetching schema details: {e}")
            schema_info_context = f"Error fetching schema details: {e}"

        finally:
            if cursor:
                cursor.close()

        return schema_info_context

    def execute_sql(self, query):
        if not self.connection or not self.connection.is_connected():
            self.connection = mysql.connector.connect(**self.db_config)
        
        if not self.connection:
            print("Error: No database connection.")
            return None

        cursor = None
        try:
            cursor = self.connection.cursor()
            cursor.execute(query)
            if cursor.description:  # For SELECT queries
                result = cursor.fetchall()
            else:  # For INSERT / UPDATE / DELETE queries
                self.connection.commit()
                result = f"Success. Rows affected: {cursor.rowcount}"
            return str(result)
        except Exception as e:
            print(f"Error executing query: {e}")
            return None
        finally:
            if cursor:
                cursor.close()

    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()


if __name__ == "__main__":
    db_name = os.getenv("database")

    obj = DatabaseUtil({
        "host": os.getenv("host"),
        "port": int(os.getenv("port", 3306)),
        "user": os.getenv("user"),
        "password": os.getenv("password"),
        "database": db_name
    })

    result = obj.schema_details(db_name)
    obj.close()

    with open("test_schema_details.txt", "w", encoding="utf-8") as f:
        f.write(result)
    result = obj.schema_details(db_name)
    print(result)  # <-- Add this line to see it in the terminal
    obj.close()

    with open("test_schema_details.txt", "w", encoding="utf-8") as f:
        f.write(result)