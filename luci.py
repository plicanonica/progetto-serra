# luci uv gestite con mosfet logic level
import RPi.GPIO as GPIO
GPIO.setmode(GPIO.BCM)
class Luci():
    def __init__(self, PIN, PWM_FREQ=1000):
        self.PIN = PIN
        self.PWM_FREQ = PWM_FREQ

        #setup:
        GPIO.setup(self.PIN, GPIO.OUT)
        self.pin_pwm = GPIO.PWM(self.PIN, self.PWM_FREQ)
        self.pin_pwm.start(0)

    def acceso(self, l):
        self.pin_pwm.ChangeDutyCycle(l)

    def spento(self):
        self.pin_pwm.ChangeDutyCycle(0)

    def disconnect(self):
        self.pin_pwm.stop()
        GPIO.cleanup()

if __name__ == "__main__":
    uv = Luci(19)
    try:
        while True:
            input_utente = int(input("come devono andare le luci:\n-acceso = 1\n-spento = 0\nctrl+c per uscire"))
            match input_utente:
                case 1:
                    print("luce ON")
                    lum = int(input("pf scrivi valore di luminosità compreso tra 0-100"))
                    uv.acceso(lum)
                case 0:
                    print("luce OFF")
                    uv.spento()
                case _:
                    print("non ho capito.")

    except KeyboardInterrupt:
        print("\nInterrotto dall'utente.")

    finally:
        uv.spento()
        uv.disconnect()
        print("GPIO rilasciati.")
