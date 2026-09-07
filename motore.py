"""
motore DC con driver L298N su Raspberry Pi 4
Libreria: lgpio
Pin: ENA=GPIO13 (PWM), IN1=GPIO17, IN2=GPIO27
"""

import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)

class Motore():
    def __init__(self, ENA, IN1, IN2,  PWM_FREQ=1000):
        self.ENA = ENA
        self.IN1 = IN1
        self.IN2 = IN2
        self.PWM_FREQ = PWM_FREQ

        #setup:
        GPIO.setup(self.ENA, GPIO.OUT)
        GPIO.setup(self.IN1, GPIO.OUT)
        GPIO.setup(self.IN2, GPIO.OUT)

        # Inizializzazione del PWM sul pin ENA
        self.pin_pwm = GPIO.PWM(self.ENA, self.PWM_FREQ)
        self.pin_pwm.start(0)  # Avvia il PWM con Duty Cycle a 0 (motore fermo)

    def avanti(self, v , t):
        GPIO.output(self.IN1, 1)
        GPIO.output(self.IN2, 0)

        self.pin_pwm.ChangeDutyCycle(v)
        time.sleep(t)
    def indietro(self, v, t):
        GPIO.output(self.IN1, 0)
        GPIO.output(self.IN2, 1)

        self.pin_pwm.ChangeDutyCycle(v)
        time.sleep(t)

    def stop(self):
        GPIO.output(self.IN1, 0)
        GPIO.output(self.IN2, 0)
        self.pin_pwm.ChangeDutyCycle(0)

    def disconnetti(self):
        self.pin_pwm.stop()
        GPIO.cleanup()

if __name__ == "__main__":
    pompa = Motore(13,5,6)
    try:
        while True:
            input_utente = input("come deve andare il motore:\n-fw\n-bw\n-st\nctrl+c per uscire")
            match input_utente:
                case "fw":
                    print("Test motore DC - direzione avanti")
                    dati = input("pf scrivi vel,durata").split(",")
                    vel = int(dati[0].strip())
                    durata = int(dati[1].strip())

                    pompa.avanti(vel,durata)
                    pompa.stop()
                case "bw":
                    print("Test motore DC - direzione avanti")
                    dati = input("pf scrivi vel,durata").split(",")
                    vel = int(dati[0].strip())
                    durata = int(dati[1].strip())

                    pompa.indietro(vel, durata)
                    pompa.stop()
                case "st":
                    pompa.stop()
                case _:
                    print("non ho capito.")

    except KeyboardInterrupt:
        print("\nInterrotto dall'utente.")

    finally:
        pompa.stop()
        pompa.disconnetti()
        print("GPIO rilasciati correttamente.")
