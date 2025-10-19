import sqlite3

DATABASE = 'atolye.db'

def add_initial_stock():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    bolge_id = 1  # Masa
    ayar_id = 3   # 14 Ayar
    gram = 100.0

    try:
        cursor.execute("UPDATE Stok SET gram = ? WHERE bolge_id = ? AND ayar_id = ?", (gram, bolge_id, ayar_id))
        conn.commit()
        print(f"Stok başarıyla güncellendi: Masa'ya {gram} gr 14 Ayar altın eklendi.")
    except sqlite3.Error as e:
        print(f"Bir hata oluştu: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    add_initial_stock()
