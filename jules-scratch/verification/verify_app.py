from playwright.sync_api import sync_playwright, expect

def run_verification(playwright):
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()

    # Alert'leri otomatik olarak kabul et
    page.on("dialog", lambda dialog: dialog.accept())

    try:
        # Ana Sayfayı Ziyaret Et
        page.goto("http://127.0.0.1:5000/")
        expect(page.get_by_role("heading", name="Altın Transfer İşlemi")).to_be_visible()
        page.screenshot(path="jules-scratch/verification/01_ana_sayfa.png")
        print("Ekran Görüntüsü 1/3: Ana Sayfa yüklendi.")

        # Formu Doldur ve Transfer Yap
        # Dropdownların dolmasını bekle
        expect(page.locator('#kaynak-bolge > option')).to_have_count(6)

        page.get_by_label("Kaynak Bölge").select_option(label="Masa")
        page.get_by_label("Hedef Bölge").select_option(label="Cila")
        page.get_by_label("Ayar").select_option(label="18 Ayar")
        page.get_by_label("Gram").fill("10.5")

        page.get_by_role("button", name="Transfer Yap").click()

        # Başarı mesajını bekle ve stokların güncellenmesini bekle
        # Cila bölgesinin div'inin içinde "18 Ayar" ve "10.500 gr" metinlerinin görünmesini bekle
        cila_stok_div = page.locator(".bolge-stok", has_text="Cila")
        expect(cila_stok_div.get_by_text("18 Ayar")).to_be_visible()
        expect(cila_stok_div.get_by_text("10.500 gr")).to_be_visible()

        page.screenshot(path="jules-scratch/verification/02_transfer_sonrasi.png")
        print("Ekran Görüntüsü 2/3: Transfer sonrası stoklar güncellendi.")

        # Rapor Sayfasına Git
        page.get_by_role("link", name="İşlem Geçmişi Raporu →").click()
        expect(page.get_by_role("heading", name="İşlem Geçmişi Raporu")).to_be_visible()

        # Tabloda yeni kaydın görünmesini bekle
        expect(page.get_by_role("cell", name="Masa")).to_be_visible()
        expect(page.get_by_role("cell", name="18 Ayar")).to_be_visible()
        expect(page.get_by_role("cell", name="10.500")).to_be_visible()

        page.screenshot(path="jules-scratch/verification/03_rapor_sayfasi.png")
        print("Ekran Görüntüsü 3/3: Rapor sayfası yeni transferi içeriyor.")

    except Exception as e:
        print(f"Doğrulama sırasında bir hata oluştu: {e}")
        page.screenshot(path="jules-scratch/verification/hata.png")
    finally:
        context.close()
        browser.close()

with sync_playwright() as playwright:
    run_verification(playwright)
