document.addEventListener('DOMContentLoaded', () => {
    const apiBaseUrl = 'http://127.0.0.1:5000/api';

    const kaynakBolgeSelect = document.getElementById('kaynak-bolge');
    const hedefBolgeSelect = document.getElementById('hedef-bolge');
    const ayarSelect = document.getElementById('ayar');
    const gramInput = document.getElementById('gram');
    const transferButton = document.getElementById('transfer-button');
    const stokDurumuDiv = document.getElementById('stok-durumu');

    // API'den veri çekmek için yardımcı fonksiyon
    async function fetchData(endpoint) {
        try {
            const response = await fetch(`${apiBaseUrl}/${endpoint}`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error(`Veri çekme hatası (${endpoint}):`, error);
            stokDurumuDiv.innerHTML = `<p>API bağlantısı kurulamadı. Sunucunun çalıştığından emin olun.</p>`;
        }
    }

    // Dropdownları doldur
    async function populateDropdowns() {
        const [bolgeler, ayarlar] = await Promise.all([fetchData('bolgeler'), fetchData('ayarlar')]);

        if (!bolgeler || !ayarlar) return;

        bolgeler.forEach(bolge => {
            kaynakBolgeSelect.innerHTML += `<option value="${bolge.id}">${bolge.ad}</option>`;
            hedefBolgeSelect.innerHTML += `<option value="${bolge.id}">${bolge.ad}</option>`;
        });

        ayarlar.forEach(ayar => {
            ayarSelect.innerHTML += `<option value="${ayar.id}">${ayar.ad}</option>`;
        });
    }

    // Stok durumunu göster
    async function displayStok() {
        const stok = await fetchData('stok');
        stokDurumuDiv.innerHTML = ''; // Temizle

        if (!stok) return;

        for (const bolge in stok) {
            const bolgeDiv = document.createElement('div');
            bolgeDiv.className = 'bolge-stok';

            let html = `<h2>${bolge}</h2>`;
            stok[bolge].forEach(item => {
                if (item.gram > 0) { // Sadece 0'dan büyük olanları göster
                    html += `<div class="ayar-gram">
                                <span>${item.ayar}</span>
                                <span><strong>${item.gram.toFixed(3)} gr</strong></span>
                             </div>`;
                }
            });

            bolgeDiv.innerHTML = html;
            stokDurumuDiv.appendChild(bolgeDiv);
        }
    }

    // Transfer işlemini gerçekleştir
    async function handleTransfer() {
        const transferData = {
            kaynak_bolge_id: kaynakBolgeSelect.value,
            hedef_bolge_id: hedefBolgeSelect.value,
            ayar_id: ayarSelect.value,
            gram: gramInput.value
        };

        if (transferData.kaynak_bolge_id === transferData.hedef_bolge_id) {
            alert('Kaynak ve hedef bölge aynı olamaz!');
            return;
        }

        if (!transferData.gram || parseFloat(transferData.gram) <= 0) {
            alert('Lütfen geçerli bir gram değeri girin.');
            return;
        }

        try {
            const response = await fetch(`${apiBaseUrl}/transfer`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(transferData)
            });
            const result = await response.json();

            if (response.ok) {
                alert(result.mesaj || 'Transfer başarılı!');
                gramInput.value = ''; // Formu temizle
                await displayStok(); // Stok durumunu yenile
            } else {
                throw new Error(result.hata || 'Bilinmeyen bir hata oluştu.');
            }
        } catch (error) {
            console.error('Transfer hatası:', error);
            alert(`Hata: ${error.message}`);
        }
    }

    // Olay dinleyicileri
    transferButton.addEventListener('click', handleTransfer);

    // --- WebSocket Entegrasyonu ---
    const socket = io.connect('http://' + document.domain + ':' + location.port);

    socket.on('connect', () => {
        console.log('WebSocket sunucusuna bağlandı!');
    });

    socket.on('terazi_veri', (data) => {
        console.log('Teraziden yeni veri:', data.gram);
        // Kullanıcı manuel olarak bir değer girmemişse otomatik güncelle
        if (document.activeElement !== gramInput) {
            gramInput.value = data.gram;
        }
    });


    // İlk yükleme
    async function init() {
        await populateDropdowns();
        await displayStok();
    }

    init();
});
