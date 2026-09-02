# luci uv gestite con mosfet logic level
import lgpio

class Luci():
    def __init__(self, PIN,  h=None, PWM_FREQ=10):
        if h is None:
            self.h = lgpio.gpiochip_open(0)
        else:
            self.h = h
        self.PIN = PIN
        self.PWM_FREQ = PWM_FREQ

        #setup, claim:
        lgpio.gpio_claim_output(self.h, self.PIN)

    def acceso(self, l):
        lgpio.tx_pwm(self.h, self.PIN, self.PWM_FREQ, l)

    def spento(self):
        lgpio.tx_pwm(self.h, self.PIN, self.PWM_FREQ, 0)  # duty 0%
    def disconnect(self):
        lgpio.gpiochip_close(self.h)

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
