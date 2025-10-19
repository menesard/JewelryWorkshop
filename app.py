import sqlite3
import time
import random
from threading import Thread
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from flask_socketio import SocketIO

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, async_mode='gevent')

DATABASE = 'atolye.db'

def get_db_connection():
    """Veritabanına bir bağlantı oluşturur ve satırları sözlük gibi döndürecek şekilde ayarlar."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    """Ana sayfayı (index.html) sunar."""
    return render_template('index.html')

@app.route('/api/bolgeler', methods=['GET'])
def get_bolgeler():
    """Tüm bölgeleri listeler."""
    conn = get_db_connection()
    bolgeler = conn.execute('SELECT * FROM Bolgeler').fetchall()
    conn.close()
    return jsonify([dict(b) for b in bolgeler])

@app.route('/api/ayarlar', methods=['GET'])
def get_ayarlar():
    """Tüm altın ayarlarını listeler."""
    conn = get_db_connection()
    ayarlar = conn.execute('SELECT * FROM Ayarlar').fetchall()
    conn.close()
    return jsonify([dict(a) for a in ayarlar])

@app.route('/api/stok', methods=['GET'])
def get_stok():
    """Tüm bölgelerdeki anlık stok durumunu detaylı bir şekilde listeler."""
    conn = get_db_connection()
    stok_data = conn.execute('''
        SELECT
            b.ad as bolge_ad,
            a.ad as ayar_ad,
            s.gram
        FROM Stok s
        JOIN Bolgeler b ON s.bolge_id = b.id
        JOIN Ayarlar a ON s.ayar_id = a.id
        ORDER BY b.ad, a.id
    ''').fetchall()
    conn.close()

    # Veriyi daha kullanışlı bir formatta gruplayalım
    stok_durumu = {}
    for item in stok_data:
        bolge = item['bolge_ad']
        if bolge not in stok_durumu:
            stok_durumu[bolge] = []
        stok_durumu[bolge].append({
            'ayar': item['ayar_ad'],
            'gram': item['gram']
        })

    return jsonify(stok_durumu)

@app.route('/api/transfer', methods=['POST'])
def transfer_altin():
    """Bölgeler arasında altın transferi gerçekleştirir."""
    data = request.json
    kaynak_bolge_id = data.get('kaynak_bolge_id')
    hedef_bolge_id = data.get('hedef_bolge_id')
    ayar_id = data.get('ayar_id')
    gram = data.get('gram')

    if not all([kaynak_bolge_id, hedef_bolge_id, ayar_id, gram]):
        return jsonify({'hata': 'Eksik parametreler'}), 400

    try:
        gram = float(gram)
        if gram <= 0:
            raise ValueError("Gram pozitif bir değer olmalı")
    except ValueError as e:
        return jsonify({'hata': str(e)}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Kaynak stok kontrolü
        cursor.execute('SELECT gram FROM Stok WHERE bolge_id = ? AND ayar_id = ?', (kaynak_bolge_id, ayar_id))
        kaynak_stok = cursor.fetchone()
        if kaynak_stok is None or kaynak_stok['gram'] < gram:
            return jsonify({'hata': 'Kaynak bölgede yeterli stok yok'}), 400

        # Veritabanı işlemini başlat
        conn.execute('BEGIN')

        # Kaynaktan azalt
        cursor.execute('''
            UPDATE Stok SET gram = gram - ?
            WHERE bolge_id = ? AND ayar_id = ?
        ''', (gram, kaynak_bolge_id, ayar_id))

        # Hedefe ekle
        cursor.execute('''
            UPDATE Stok SET gram = gram + ?
            WHERE bolge_id = ? AND ayar_id = ?
        ''', (gram, hedef_bolge_id, ayar_id))

        # İşlem geçmişine kaydet
        cursor.execute('''
            INSERT INTO IslemGecmisi (kaynak_bolge_id, hedef_bolge_id, ayar_id, gram, islem_tipi)
            VALUES (?, ?, ?, ?, ?)
        ''', (kaynak_bolge_id, hedef_bolge_id, ayar_id, gram, 'transfer'))

        conn.commit()

        return jsonify({'mesaj': 'Transfer başarılı'}), 200

    except sqlite3.Error as e:
        conn.rollback()
        return jsonify({'hata': f'Veritabanı hatası: {e}'}), 500
    finally:
        conn.close()


# --- Terazi Simülasyonu ---
thread = None

def terazi_simulator():
    """Her 2 saniyede bir rastgele bir gram değeri yayınlar."""
    while True:
        # Gerçek bir entegrasyonda burası pyserial ile seri porttan okuma yapacak.
        # Örnek:
        # with serial.Serial('/dev/ttyUSB0', 9600, timeout=1) as ser:
        #     line = ser.readline().decode('utf-8').strip()
        #     gram = float(line)

        # Simülasyon için rastgele değer
        gram = round(random.uniform(5.0, 150.0), 3)
        socketio.emit('terazi_veri', {'gram': gram})
        print(f"Yeni ağırlık yayınlandı: {gram} gr")
        socketio.sleep(2) # socketio.sleep kullanmak önemli

@app.route('/api/islem_gecmisi', methods=['GET'])
def get_islem_gecmisi():
    """Tüm işlem geçmişini listeler."""
    conn = get_db_connection()
    gecmis = conn.execute('''
        SELECT
            ig.tarih,
            kaynak.ad as kaynak_bolge,
            hedef.ad as hedef_bolge,
            a.ad as ayar,
            ig.gram
        FROM IslemGecmisi ig
        JOIN Bolgeler kaynak ON ig.kaynak_bolge_id = kaynak.id
        JOIN Bolgeler hedef ON ig.hedef_bolge_id = hedef.id
        JOIN Ayarlar a ON ig.ayar_id = a.id
        ORDER BY ig.tarih DESC
    ''').fetchall()
    conn.close()
    return jsonify([dict(g) for g in gecmis])

@app.route('/rapor')
def rapor_sayfasi():
    """Raporlama sayfasını sunar."""
    return render_template('rapor.html')


@socketio.on('connect')
def handle_connect():
    """İstemci bağlandığında terazi simülasyonunu başlatır."""
    global thread
    if thread is None:
        thread = socketio.start_background_task(target=terazi_simulator)
    print("İstemci bağlandı.")

if __name__ == '__main__':
    socketio.run(app, debug=True, port=5000)
