document.addEventListener('DOMContentLoaded', () => {
    const apiBaseUrl = 'http://127.0.0.1:5000/api';
    const tabloBody = document.querySelector('#gecmis-tablosu tbody');

    async function fetchAndDisplayHistory() {
        try {
            const response = await fetch(`${apiBaseUrl}/islem_gecmisi`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const data = await response.json();

            tabloBody.innerHTML = ''; // Tabloyu temizle

            if (data.length === 0) {
                tabloBody.innerHTML = '<tr><td colspan="5" style="text-align:center;">Gösterilecek işlem geçmişi bulunamadı.</td></tr>';
                return;
            }

            data.forEach(islem => {
                const tarih = new Date(islem.tarih + ' UTC').toLocaleString(); // Tarihi yerel saate çevir
                const row = `
                    <tr>
                        <td>${tarih}</td>
                        <td>${islem.kaynak_bolge}</td>
                        <td>${islem.hedef_bolge}</td>
                        <td>${islem.ayar}</td>
                        <td>${islem.gram.toFixed(3)}</td>
                    </tr>
                `;
                tabloBody.innerHTML += row;
            });

        } catch (error) {
            console.error('İşlem geçmişi çekme hatası:', error);
            tabloBody.innerHTML = `<tr><td colspan="5" style="text-align:center;">Rapor yüklenemedi. Sunucuyla bağlantı kurulamadı.</td></tr>`;
        }
    }

    fetchAndDisplayHistory();
});
