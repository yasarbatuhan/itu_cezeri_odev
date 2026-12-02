import sys
import json
import paho.mqtt.client as mqtt
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)



class pencere1:
    def __init__(self, kanal):
        super().__init__(kanal)
        self.kanal = kanal
        self.setWindowTitle("Cezeri Arayüz")
        self.resize(360, 180)
        
        # 2. Arayüz bileşenleri (Widgets)
        self.etiket = QLabel("sa ..?0<3")
        self.etiket.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.buton = QPushButton("take_off")
        # Sinyal-Slot bağlantısı: buton tıklanınca selamla() metodu çalışır
        self.buton.clicked.connect(self.kanal.take_off)

        # 3. Yerleşim düzeni (Layout)
        duzen = QVBoxLayout()
        duzen.addWidget(self.etiket)
        duzen.addWidget(self.buton)
        self.setLayout(duzen)




class mqtthaberlesme():
    def __init__(self):
        BROKER = "test.mosquitto.org"
        PORT = 1883
        self.TOPIC = "cezeri/temp"
        self.client = mqtt.Client()
        self.client.connect(BROKER, PORT, 60)
    def ARM(self):
        pass
    def take_off(self):
            data = "take off"
            self.client.publish(self.TOPIC, json.dumps(data))
    def move(self):
            data = "move"
            self.client.publish(self.TOPIC, json.dumps(data))
    def land(self):
            data = "land"
            self.client.publish(self.TOPIC, json.dumps(data))
    def disarm(self):
        data = "disarm"
        self.client.publish(self.TOPIC, json.dumps(data))




def main():

    kanal = mqtthaberlesme()
    # 4. Uygulama nesnesi (her PyQt6 uygulamasında tek bir tane olmalı)
    
    uygulama = QApplication(sys.argv)

    # 5. Pencereyi oluştur ve göster
    pencere = AnaPencere(kanal)
    pencerebenim = pencere1(kanal)
    pencerebenim.show()

    # 6. Olay döngüsünü başlat ve çıkış kodunu sisteme ilet
    sys.exit(uygulama.exec())


if __name__ == "__main__":
    main()