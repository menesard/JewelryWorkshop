import sqlite3

def init_db():
    conn = sqlite3.connect('atolye.db')
    cursor = conn.cursor()

    # --- Tabloları Oluştur ---
    # Bolgeler Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Bolgeler (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ad TEXT NOT NULL UNIQUE
    )
    ''')

    # Ayarlar Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Ayarlar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ad TEXT NOT NULL UNIQUE,
        saflik_orani REAL NOT NULL
    )
    ''')

    # Stok Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Stok (
        bolge_id INTEGER,
        ayar_id INTEGER,
        gram REAL NOT NULL DEFAULT 0,
        FOREIGN KEY (bolge_id) REFERENCES Bolgeler(id),
        FOREIGN KEY (ayar_id) REFERENCES Ayarlar(id),
        PRIMARY KEY (bolge_id, ayar_id)
    )
    ''')

    # Islem Gecmisi Tablosu
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS IslemGecmisi (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kaynak_bolge_id INTEGER,
        hedef_bolge_id INTEGER,
        ayar_id INTEGER,
        gram REAL NOT NULL,
        islem_tipi TEXT NOT NULL,
        tarih TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (kaynak_bolge_id) REFERENCES Bolgeler(id),
        FOREIGN KEY (hedef_bolge_id) REFERENCES Bolgeler(id),
        FOREIGN KEY (ayar_id) REFERENCES Ayarlar(id)
    )
    ''')

    # --- Başlangıç Verilerini Ekle ---

    # Bölgeler
    bolgeler = ['Masa', 'Cila', 'Eritme', 'Patlatma', 'Testere', 'Lazer']
    cursor.executemany('INSERT OR IGNORE INTO Bolgeler (ad) VALUES (?)', [(b,) for b in bolgeler])

    # Ayarlar
    ayarlar = [
        ('8 Ayar', 333), ('10 Ayar', 416), ('14 Ayar', 585),
        ('18 Ayar', 750), ('21 Ayar', 870), ('22 Ayar', 916),
        ('24 Ayar', 995)
    ]
    cursor.executemany('INSERT OR IGNORE INTO Ayarlar (ad, saflik_orani) VALUES (?, ?)', ayarlar)

    # Her bölge ve ayar için stok tablosuna başlangıç kaydı ekle (eğer yoksa)
    cursor.execute('SELECT id FROM Bolgeler')
    bolge_idler = cursor.fetchall()
    cursor.execute('SELECT id FROM Ayarlar')
    ayar_idler = cursor.fetchall()

    for b_id in bolge_idler:
        for a_id in ayar_idler:
            cursor.execute('INSERT OR IGNORE INTO Stok (bolge_id, ayar_id, gram) VALUES (?, ?, ?)', (b_id[0], a_id[0], 0.0))


    conn.commit()
    conn.close()
    print("Veritabanı ve tablolar başarıyla oluşturuldu ve başlangıç verileri eklendi.")

if __name__ == '__main__':
    init_db()
