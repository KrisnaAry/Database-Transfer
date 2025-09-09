import mysql.connector

# Koneksi ke database sumber
source_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'flightlocaldb_backup'
}

# Koneksi ke database tujuan
target_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'flightlocaldb'
}

def get_data(table_name):
    conn = mysql.connector.connect(**source_config)
    cursor = conn.cursor(dictionary=True)
    cursor.execute(f"SELECT * FROM {table_name}")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return data

def is_target_table_empty():
    conn = mysql.connector.connect(**target_config)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM pesawat_datang_berangkat")
    count = cursor.fetchone()[0]
    cursor.close()
    conn.close()
    return count == 0

def get_existing_combinations():
    conn = mysql.connector.connect(**target_config)
    cursor = conn.cursor()
    cursor.execute("SELECT id_penerbangan_datang, id_penerbangan_berangkat FROM pesawat_datang_berangkat")
    existing = {(row[0], row[1]) for row in cursor.fetchall()}
    cursor.close()
    conn.close()
    return existing

def insert_combined_records(records):
    conn = mysql.connector.connect(**target_config)
    cursor = conn.cursor()

    query = """
        INSERT INTO pesawat_datang_berangkat (
            id_penerbangan_datang,
            id_penerbangan_berangkat,
            nomor_penerbangan_datang,
            tanggal_penerbangan_datang,
            keterangan_datang,
            nomor_penerbangan_berangkat,
            tanggal_penerbangan_berangkat,
            keterangan_berangkat
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    for r in records:
        cursor.execute(query, (
            r['id_penerbangan_datang'],
            r['id_penerbangan_berangkat'],
            r['nomor_penerbangan_datang'],
            r['tanggal_penerbangan_datang'],
            r['keterangan_datang'],
            r['nomor_penerbangan_berangkat'],
            r['tanggal_penerbangan_berangkat'],
            r['keterangan_berangkat']
        ))

    conn.commit()
    cursor.close()
    conn.close()
    print(f"[✅] {len(records)} data gabungan berhasil ditambahkan.")

def main():
    print("🔗 Mengambil data dari pesawat_datang dan pesawat_berangkat...")
    datang = get_data("pesawat_datang")
    berangkat = get_data("pesawat_berangkat")

    print("🔍 Mengecek apakah tabel tujuan kosong...")
    target_empty = is_target_table_empty()
    combined = []

    if target_empty:
        print("[📭] Tabel tujuan kosong, semua data akan digabungkan.")
        for d in datang:
            for b in berangkat:
                if d['id_penerbangan_datang'] == b['id_penerbangan_datang'] and d['id_penerbangan_berangkat'] == b['id_penerbangan_berangkat']:
                    combined.append({
                        'id_penerbangan_datang': d['id_penerbangan_datang'],
                        'id_penerbangan_berangkat': b['id_penerbangan_berangkat'],
                        'nomor_penerbangan_datang': d['nomor_penerbangan_datang'],
                        'tanggal_penerbangan_datang': d['tanggal_penerbangan_datang'],
                        'keterangan_datang': d['keterangan_datang'],
                        'nomor_penerbangan_berangkat': b['nomor_penerbangan_berangkat'],
                        'tanggal_penerbangan_berangkat': b['tanggal_penerbangan_berangkat'],
                        'keterangan_berangkat': b['keterangan_berangkat']
                    })
    else:
        print("🔍 Mengecek kombinasi ID yang sudah ada di tabel tujuan...")
        existing = get_existing_combinations()
        for d in datang:
            for b in berangkat:
                if d['id_penerbangan_datang'] == b['id_penerbangan_datang'] and d['id_penerbangan_berangkat'] == b['id_penerbangan_berangkat']:
                    key = (d['id_penerbangan_datang'], b['id_penerbangan_berangkat'])
                    if key not in existing:
                        combined.append({
                            'id_penerbangan_datang': d['id_penerbangan_datang'],
                            'id_penerbangan_berangkat': b['id_penerbangan_berangkat'],
                            'nomor_penerbangan_datang': d['nomor_penerbangan_datang'],
                            'tanggal_penerbangan_datang': d['tanggal_penerbangan_datang'],
                            'keterangan_datang': d['keterangan_datang'],
                            'nomor_penerbangan_berangkat': b['nomor_penerbangan_berangkat'],
                            'tanggal_penerbangan_berangkat': b['tanggal_penerbangan_berangkat'],
                            'keterangan_berangkat': b['keterangan_berangkat']
                        })

    print(f"🆕 Data gabungan yang akan ditambahkan: {len(combined)}")
    if combined:
        insert_combined_records(combined)
    else:
        print("[ℹ️] Tidak ada data baru untuk ditambahkan.")

if __name__ == "__main__":
    main()
