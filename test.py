import csv
import mysql.connector
from datetime import datetime
import time

def reconnect_db():
    """Reconnect to database"""
    return mysql.connector.connect(
        host="139.59.34.149",
        user="neemdb", 
        password="(#&pxJ&p7JvhA7<B",
        database="cabh_iaq_db",
        connection_timeout=600,  # 10 minutes
        autocommit=False
    )

conn = reconnect_db()
cursor = conn.cursor()

csv_file_path = "airveda_1212230160_missing_data_formatted.csv"
batch_size = 1000  # Process in batches
batch_data = []

with open(csv_file_path, "r") as csv_file:
    csv_reader = csv.reader(csv_file)
    next(csv_reader)  # Skip header

    for i, row in enumerate(csv_reader, start=1):
        try:
            # Validate row
            if len(row) < 8:
                continue
                
            dt = datetime.strptime(row[0], "%Y-%m-%d %H:%M:%S")
            pm25 = float(row[1])
            pm10 = float(row[2])
            co2 = float(row[3])
            voc = float(row[4])
            temp = float(row[5])
            humidity = float(row[6])
            aqi = int(row[7])

            deviceID = "1212230160"  # Assuming a fixed deviceID for this example
            battery = 100
            viral_index = 0

            # Add to batch
            batch_data.append((deviceID, dt.strftime('%Y-%m-%d %H:%M:%S'), 
                             pm25, pm10, aqi, co2, voc, temp, humidity, battery, viral_index))

            # Process batch when it reaches batch_size
            if len(batch_data) >= batch_size:
                try:
                    insert_query = """
                        INSERT INTO reading_db 
                        (deviceID, datetime, pm25, pm10, aqi, co2, voc, temp, humidity, battery, viral_index) 
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    cursor.executemany(insert_query, batch_data)
                    conn.commit()
                    print(f"Batch inserted: rows {i-batch_size+1} to {i}")
                    batch_data = []  # Clear batch
                    
                except mysql.connector.Error as e:
                    print(f"Database error at row {i}: {e}")
                    # Reconnect and retry
                    try:
                        cursor.close()
                        conn.close()
                        conn = reconnect_db()
                        cursor = conn.cursor()
                        print("Reconnected to database")
                    except Exception as reconnect_error:
                        print(f"Reconnection failed: {reconnect_error}")
                        break

        except Exception as e:
            print(f"Row {i}: Error - {e}")

    # Insert remaining data
    if batch_data:
        try:
            cursor.executemany(insert_query, batch_data)
            conn.commit()
            print(f"Final batch inserted: {len(batch_data)} rows")
        except Exception as e:
            print(f"Final batch error: {e}")

cursor.close()
conn.close()
print("Data upload completed")