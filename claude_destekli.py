import sys
import json
import paho.mqtt.client as mqtt
from PyQt6.QtCore import QObject, QThread, pyqtSignal, QTimer
from PyQt6.QtWidgets import QApplication, QPushButton, QVBoxLayout, QWidget
import time

BROKER = "test.mosquitto.org"
PORT = 1883
TOPIC = "cezeri/yasarbatuhan/komut"


class MqttIsci(QObject):
    """MQTT işlerini GUI'den ayrı bir thread'de yapar."""

    def baglan(self):

        
        # Thread başlayınca çalışır, broker'a bağlanır
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client.connect(BROKER, PORT, 60)
        self.client.loop_start()
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.zaman_yolla)    
        self.timer.start(1000)

    def komut_gonder(self, komut):
        # Gelen komutu JSON yapıp broker'a yayınlar
        mesaj = json.dumps({"komut": komut})
        self.client.publish(TOPIC, mesaj)

    def zaman_yolla(self):#şahsi deney
        mesaj = json.dumps({"komut": "TIME", "timestamp": time.time()})
        self.client.publish(TOPIC, mesaj)

class Pencere(QWidget):
    # Butonlardan işçiye komut taşıyan sinyal
    komut_istegi = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Cezeri Arayüz")

        # Butonları oluştur
        self.btn_arm = QPushButton("ARM")
        self.btn_takeoff = QPushButton("TAKEOFF")
        self.btn_move = QPushButton("MOVE")
        self.btn_land = QPushButton("LAND")
        self.btn_disarm = QPushButton("DISARM")

        # Her butonu kendi metoduna bağla
        self.btn_arm.clicked.connect(self.arm_bas)
        self.btn_takeoff.clicked.connect(self.takeoff_bas)
        self.btn_move.clicked.connect(self.move_bas)
        self.btn_land.clicked.connect(self.land_bas)
        self.btn_disarm.clicked.connect(self.disarm_bas)

        # Yerleşim
        duzen = QVBoxLayout()
        duzen.addWidget(self.btn_arm)
        duzen.addWidget(self.btn_takeoff)
        duzen.addWidget(self.btn_move)
        duzen.addWidget(self.btn_land)
        duzen.addWidget(self.btn_disarm)
        self.setLayout(duzen)

        # İşçi thread'ini kur
        self.thread = QThread()
        self.isci = MqttIsci()
        self.isci.moveToThread(self.thread)
        self.thread.started.connect(self.isci.baglan)
        self.komut_istegi.connect(self.isci.komut_gonder)
        self.thread.start()

       

    # Butona basılınca çalışan metotlar: sadece sinyali tetikler
    def arm_bas(self):
        self.komut_istegi.emit("ARM")

    def takeoff_bas(self):
        self.komut_istegi.emit("TAKEOFF")

    def move_bas(self):
        self.komut_istegi.emit("MOVE")

    def land_bas(self):
        self.komut_istegi.emit("LAND")

    def disarm_bas(self):
        self.komut_istegi.emit("DISARM")


app = QApplication(sys.argv)
pencere = Pencere()
pencere.show()
sys.exit(app.exec())