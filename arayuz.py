"""
Drone Kontrol Arayüzü - HER SATIRI AÇIKLAMALI sürüm
Amaç: kodu okuyarak PyQt6'yı öğrenmek ve sıfırdan yazabilecek seviyeye gelmek.
"""

# ======================================================================
# 1) İÇE AKTARMALAR (IMPORT)
# ======================================================================

import sys
# sys: Python'un sistem modülü. Aşağıda iki iş için kullanıyoruz:
#   sys.argv -> komut satırı argümanları (Qt'ye vereceğiz)
#   sys.exit -> programı düzgün sonlandırmak

from datetime import datetime
# datetime: tarih/saat modülü. Log satırlarına saat yazmak için kullanıyoruz.

from PyQt6.QtWidgets import (
    QApplication,  # Uygulamanın kendisi. Olay döngüsünü (event loop) yönetir.
    QWidget,       # Tüm arayüz elemanlarının atası. Boş bir pencere olarak da kullanılır.
    QVBoxLayout,   # Elemanları DİKEY (alt alta) dizen yerleşim.
    QHBoxLayout,   # Elemanları YATAY (yan yana) dizen yerleşim.
    QGroupBox,     # Başlıklı çerçeve. İçine layout koyup elemanları gruplarız.
    QLabel,        # Sadece yazı gösteren etiket (kullanıcı düzenleyemez).
    QPushButton,   # Tıklanabilir buton.
    QSpinBox,      # Sayı seçme kutusu (yukarı/aşağı oklarıyla).
    QComboBox,     # Açılır liste (içinden bir seçenek seçilir).
    QTextEdit,     # Çok satırlı yazı alanı. Biz log göstermek için kullanıyoruz.
)


# ======================================================================
# 2) ANA PENCERE SINIFI
# ======================================================================

class DroneArayuz(QWidget):
    # class: yeni bir sınıf (şablon) tanımlar.
    # (QWidget): "QWidget'tan miras al" demek. Yani DroneArayuz, QWidget'ın
    # tüm özelliklerini (show, setWindowTitle, setLayout...) otomatik alır
    # ve biz üzerine kendi eklemelerimizi yaparız.
    """Drone'a komut göndermek için kullanılan ana pencere."""

    def __init__(self):
        # __init__: bu sınıftan nesne oluşturulduğunda OTOMATİK çalışan metot
        # (yapıcı / constructor). self = oluşturulan nesnenin kendisi.
        self.havada = "havada"
        self.motorpasif = "motorpasif"
        self.motorhazir = "motorhazır"
        self.yerde = "yerde"
        super().__init__()
        # super(): üst sınıfı (QWidget) temsil eder. Onun __init__'ini çalıştırıyoruz.
        # BUNU UNUTMAYIN: yazmazsan Qt'nin iç yapısı kurulmaz, program hata verir.

        self.setWindowTitle("Cezeri - Drone Kontrol Arayüzü")
        # Pencere başlık çubuğundaki yazıyı belirler.

        self.setMinimumSize(420, 520)
        # Pencerenin küçülebileceği en küçük boyut (genişlik, yükseklik).
        # Kullanıcı bundan daha fazla küçültemez; elemanlar sıkışmasın diye.

        self.arayuz_olustur()
        # Arayüzü kuran kendi metodumuzu çağırıyoruz. Hepsini __init__ içine de
        # yazabilirdik ama ayrı metoda koymak kodu düzenli tutar.
        self.anlik_durum("motorpasif")
    # ------------------------------------------------------------------
    # ARAYÜZ KURULUMU
    # ------------------------------------------------------------------
    def arayuz_olustur(self):
        """Tüm widget'ları oluşturur ve yerleşimi kurar."""

        ana_yerlesim = QVBoxLayout()
        # Ana yerleşim: içine eklediğimiz her şey ALT ALTA dizilir.
        # Bunu "self." yapmadık çünkü sadece bu metot içinde lazım.

        baslik = QLabel("Drone Kontrol Paneli")
        # Yazısı "Drone Kontrol Paneli" olan bir etiket oluşturur.

        baslik.setStyleSheet("font-size: 18px; font-weight: bold;")
        # setStyleSheet: web'deki CSS'e çok benzer görünüm ayarı.
        # font-size: yazı boyutu, font-weight: bold -> kalın yazı.

        ana_yerlesim.addWidget(baslik)
        # Etiketi yerleşime ekler. Eklenme sırası = ekrandaki yukarıdan aşağı sıra.

        ana_yerlesim.addWidget(self.motor_grubu_olustur())
        ana_yerlesim.addWidget(self.takeoff_grubu_olustur())
        ana_yerlesim.addWidget(self.move_grubu_olustur())
        # Her satırda önce yandaki metot çalışır ve bir QGroupBox döndürür,
        # sonra o kutu addWidget ile yerleşime eklenir.
        # Bu yönteme "parçalama" denir: büyük işi küçük metotlara böldük.

        ana_yerlesim.addWidget(QLabel("Komut Kaydı:"))
        # Log kutusunun üstünde başlık görevi gören etiket.
        # Değişkene atamadık çünkü sonradan erişmemiz gerekmiyor.

        self.log_kutusu = QTextEdit()
        # Çok satırlı yazı alanı. "self." var çünkü log_yaz metodunda da lazım.

        self.log_kutusu.setReadOnly(True)
        # Sadece okunabilir yapar; kullanıcı içine yazamaz. Biz program ile yazarız.

        ana_yerlesim.addWidget(self.log_kutusu)
        # Log kutusunu yerleşimin en altına ekler.

        self.setLayout(ana_yerlesim)
        # Hazırladığımız yerleşimi pencereye (self) bağlar.
        # BUNU YAZMAZSAN elemanlar ekranda görünmez/düzensiz olur.

    def motor_grubu_olustur(self):
        """ARM ve DISARM butonlarını içeren grup."""

        grup = QGroupBox("Motorlar")
        # Başlığı "Motorlar" olan çerçeve oluşturur.

        yerlesim = QHBoxLayout()
        # Yatay yerleşim: butonlar YAN YANA dizilir.

        self.arm_butonu = QPushButton("ARM")
        self.disarm_butonu = QPushButton("DISARM")
        # İki buton. "self." ile saklıyoruz ki sınıfın başka yerinden de erişebilelim.

        self.arm_butonu.setStyleSheet("""
            QPushButton:enabled {
                background-color: #28a745; /* Aktifken yeşil */
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:disabled {
                background-color: #cccccc; /* Pasifken gri */
                color: #666666;
                padding: 10px;
                border-radius: 5px;
            }
        """)
        self.disarm_butonu.setStyleSheet("""
            QPushButton:enabled {
                background-color: #e53935; /* Aktifken yeşil */
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:disabled {
                background-color: #cccccc; /* Pasifken gri */
                color: #666666;
                padding: 10px;
                border-radius: 5px;
            }
        """)
        # background-color: arka plan rengi (hex kodu), color: yazı rengi.
        # ARM yeşil, DISARM kırmızı: yanlış butona basmayı azaltır.
        self.arm_butonu.clicked.connect(self.arm_tiklandi)
        self.disarm_butonu.clicked.connect(self.disarm_tiklandi)
        # SİNYAL-SLOT: clicked = sinyal ("butona tıklandı").
        # connect(...) = "bu sinyal gelince şu fonksiyonu çalıştır".
        # DİKKAT: self.arm_tiklandi yazdık, self.arm_tiklandi() DEĞİL.
        # Parantez koyarsan fonksiyon hemen çalışır; parantezsiz sadece referans verilir.

        yerlesim.addWidget(self.arm_butonu)
        yerlesim.addWidget(self.disarm_butonu)
        # Butonları yatay yerleşime ekler: soldan sağa ARM, DISARM.

        grup.setLayout(yerlesim)
        # Yerleşimi grup kutusuna bağlar (pencereye bağlamak gibi, ama grup için).

        return grup
        # Hazır grubu çağırana geri verir; arayuz_olustur içinde addWidget'a gider.

    def takeoff_grubu_olustur(self):
        """Yükseklik seçimi ve TAKEOFF butonu."""

        grup = QGroupBox("Kalkış")
        yerlesim = QHBoxLayout()

        self.yukseklik_kutusu = QSpinBox()
        # Sayı giriş kutusu (oklarla artırılıp azaltılır).

        self.yukseklik_kutusu.setRange(1, 50)
        # İzin verilen aralık: en az 1, en çok 50. Güvenlik için sınır koymak önemli.
        self.yukseklik_kutusu.setValue(5)
        print(self.yukseklik_kutusu.value())
        # Başlangıç değeri 5.
        self.yukseklik_kutusu.setSuffix(" m")
        # Sayının yanına " m" ekler. Ekranda "5 m" görünür ama value() hâlâ 5 (int) döner.

        self.takeoff_butonu = QPushButton("TAKEOFF")
        self.takeoff_butonu.clicked.connect(self.takeoff_tiklandi)
        self.land_butonu = QPushButton("LAND")
        self.land_butonu.clicked.connect(self.land_tiklandi)
        "QPushButton:disabled { background-color: #bdbdbd; color: #757575; }"

        yerlesim.addWidget(QLabel("Yükseklik:"))
        yerlesim.addWidget(self.yukseklik_kutusu)
        yerlesim.addWidget(self.takeoff_butonu)
        yerlesim.addWidget(self.land_butonu)
        # Soldan sağa: "Yükseklik:" yazısı, sayı kutusu, buton.

        grup.setLayout(yerlesim)
        return grup

    def move_grubu_olustur(self):
        """Yön ve mesafe seçimi ile MOVE butonu."""

        grup = QGroupBox("Hareket")
        yerlesim = QHBoxLayout()

        self.yon_kutusu = QComboBox()
        # Açılır liste oluşturur.

        self.yon_kutusu.addItems(["İleri", "Geri", "Sağ", "Sol", "Yukarı", "Aşağı"])
        # Listeye seçenekleri ekler. İlk eleman varsayılan olarak seçili gelir.

        self.mesafe_kutusu = QSpinBox()
        self.mesafe_kutusu.setRange(1, 20)
        self.mesafe_kutusu.setValue(2)
        self.mesafe_kutusu.setSuffix(" m")
        # Mesafe kutusu: 1-20 m arası, varsayılan 2 m.

        self.move_butonu = QPushButton("MOVE")
        self.move_butonu.clicked.connect(self.move_tiklandi)

        yerlesim.addWidget(QLabel("Yön:"))
        yerlesim.addWidget(self.yon_kutusu)
        yerlesim.addWidget(QLabel("Mesafe:"))
        yerlesim.addWidget(self.mesafe_kutusu)
        yerlesim.addWidget(self.move_butonu)

        grup.setLayout(yerlesim)
        return grup

    def anlik_durum(self,yeni_durum):
        
        self.arm_butonu.setEnabled(yeni_durum == self.motorpasif)
        self.disarm_butonu.setEnabled(yeni_durum == self.yerde)
        self.takeoff_butonu.setEnabled(yeni_durum == self.motorhazir)
        self.move_butonu.setEnabled(yeni_durum == self.havada)
        self.land_butonu.setEnabled(yeni_durum == self.havada)

    # ------------------------------------------------------------------
    # SLOT METOTLARI (butona tıklanınca çalışan fonksiyonlar)
    # ------------------------------------------------------------------
    def arm_tiklandi(self):
        self.komut_isle("ARM")
        self.anlik_durum("motorhazır")
        # Ortak komut_isle metoduna "ARM" bilgisini gönderir. Parametre yok.

    def disarm_tiklandi(self):
        self.komut_isle("DISARM")
        self.anlik_durum("motorpasif")

    def land_tiklandi(self):
            self.komut_isle("LAND", {"yukseklik": self.yukseklik_kutusu.value()})
            self.anlik_durum("yerde")
    def takeoff_tiklandi(self):
        self.komut_isle("TAKEOFF", {"yukseklik": self.yukseklik_kutusu.value()})
        self.anlik_durum("havada")
        # value(): kutudaki o anki sayıyı verir (int).
        # {"yukseklik": 5} bir sözlük (dict). Komuta ait ekstra bilgiyi taşır.

    def move_tiklandi(self):
        self.komut_isle(
            "MOVE",
            {
                "yon": self.yon_kutusu.currentText(),
                # currentText(): açılır listede seçili olan yazıyı verir (örn. "İleri").
                "mesafe": self.mesafe_kutusu.value(),
                # Mesafe kutusundaki sayı.
            },
        )


    # ------------------------------------------------------------------
    # KOMUT İŞLEME (tek merkez)
    # ------------------------------------------------------------------
    def komut_isle(self, komut, parametreler=None):
        """
        Tüm butonların ortak kullandığı metot.
        Şimdilik sadece log yazar. Hafta 2'de burada MQTT publish yapılacak.
        parametreler=None: verilmezse varsayılan olarak None (yani "yok") olur.
        """
        mesaj = komut
        # Mesajın başı komutun adı: örn. "TAKEOFF".
        if parametreler:
            # None ve boş sözlük "yanlış" sayılır; dolu sözlük "doğru" sayılır.
            mesaj += f" {parametreler}"
            # f-string: süslü parantez içindeki değeri yazıya gömer.
            # Sonuç örn.: "TAKEOFF {'yukseklik': 5}"
        self.log_yaz(mesaj)
        
        # Hazırlanan mesajı log kutusuna yazdırır.
    def log_yaz(self, mesaj):
        """Log kutusuna saat bilgisiyle birlikte satır ekler."""

        saat = datetime.now().strftime("%H:%M:%S")
        # datetime.now(): şu anki zaman. strftime: istediğimiz biçime çevirir.
        # %H saat, %M dakika, %S saniye. Örn.: "14:03:27"

        self.log_kutusu.append(f"[{saat}] {mesaj}")
        # append: kutunun en altına YENİ SATIR olarak ekler.




class mqttconnection:
    def __init__(self):
        pass





















# ======================================================================
# 3) PROGRAMI BAŞLATMA
# ======================================================================

if __name__ == "__main__":
    # Bu dosya doğrudan çalıştırılırsa içeri gir; başka dosyadan import
    # edilirse girme. (Python'da standart bir kalıp.)

    uygulama = QApplication(sys.argv)
    # Uygulama nesnesi. Bir programda TEK OLMALI ve pencerelerden ÖNCE oluşturulmalı.

    pencere = DroneArayuz()
    # Sınıfımızdan nesne üretir -> __init__ çalışır -> arayüz kurulur.

    pencere.show()
    # Pencereyi ekranda gösterir. Yazmazsan hiçbir şey görünmez.

    sys.exit(uygulama.exec())
    # exec(): olay döngüsünü başlatır. Program burada bekler ve tıklama, klavye
    # gibi olayları dinler. Pencere kapanınca döngü biter ve çıkış kodu döner.
    # sys.exit: o kodla programı düzgünce sonlandırır.
