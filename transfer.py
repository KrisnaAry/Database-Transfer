import mysql.connector

# Konfigurasi koneksi
source_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'flightlocaldb_backup'
}

target_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'flightlocaldb'
}

def fetch_source_data():
    conn = mysql.connector.connect(**source_config)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM backup_foundcabin_arr")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return data

def fetch_existing_ids():
    conn = mysql.connector.connect(**target_config)
    cursor = conn.cursor()
    cursor.execute("SELECT foundcabin_arrival_id FROM foundcabin_arrival")
    existing_ids = {row[0] for row in cursor.fetchall()}
    cursor.close()
    conn.close()
    return existing_ids

def insert_new_records(new_records):
    conn = mysql.connector.connect(**target_config)
    cursor = conn.cursor()

    query = """
        INSERT INTO foundcabin_arrival (
            foundcabin_arrival_id,
            foundcabin_arrival_flight_arr_id,
            foundcabin_arrival_pax_name,
            foundcabin_arrival_seat_number,
            foundcabin_arrival_value,
            foundcabin_arrival_status,
            foundcabin_arrival_description,
            foundcabin_arrival_visible,
            foundcabin_arrival_update_by,
            foundcabin_arrival_update_on,
            foundcabin_arrival_station,
            foundcabin_arrival_photo
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    for record in new_records:
        values = (
            record['found_arr_id'],
            record['found_arr_dsa_id'],
            record['found_arr_pax_name'],
            record['found_arr_seat_number'],
            record['found_arr_value'],
            record['found_arr_status'],
            record['found_arr_keterangan'],
            record['found_arr_visible'],
            record['found_arr_update_by'],
            record['found_arr_update_on'],
            record['found_arr_stn'],
            record['found_arr_foto']
        )
        cursor.execute(query, values)

    conn.commit()
    cursor.close()
    conn.close()
    print(f"[✅] {len(new_records)} data baru berhasil ditambahkan ke foundcabin_arrival.")

def main():
    print("🔗 Mengambil data dari database sumber...")
    source_data = fetch_source_data()
    print(f"📦 Total data dari sumber: {len(source_data)}")

    print("🔍 Mengecek ID yang sudah ada di database tujuan...")
    existing_ids = fetch_existing_ids()

    new_records = [row for row in source_data if row['found_arr_id'] not in existing_ids]
    print(f"🆕 Data baru yang akan ditambahkan: {len(new_records)}")

    if new_records:
        insert_new_records(new_records)
    else:
        print("[ℹ️] Tidak ada data baru untuk ditambahkan.")

if __name__ == "__main__":
    main()
