"""
motore DC con driver L298N su Raspberry Pi 4
Libreria: lgpio
Pin: ENA=GPIO13 (PWM), IN1=GPIO17, IN2=GPIO27
"""

import lgpio
import time

class Motore():
    def __init__(self, ENA, IN1, IN2, h=None, PWM_FREQ=1000):
        if h is None:
            self.h = lgpio.gpiochip_open(0)
        else:
            self.h = h
        self.ENA = ENA
        self.IN1 = IN1
        self.IN2 = IN2
        self.PWM_FREQ = PWM_FREQ

        #setup, claim:
        lgpio.gpio_claim_output(self.h, self.ENA)
        lgpio.gpio_claim_output(self.h, self.IN1)
        lgpio.gpio_claim_output(self.h, self.IN2)

    def forward(self, v , t):
        lgpio.gpio_write(self.h, self.IN1, 1)
        lgpio.gpio_write(self.h, self.IN2, 0)

        lgpio.tx_pwm(self.h, self.ENA, self.PWM_FREQ, v)
        time.sleep(t)
    def backward(self, v, t):
        lgpio.gpio_write(self.h, self.IN1, 0)
        lgpio.gpio_write(self.h, self.IN2, 1)

        lgpio.tx_pwm(self.h, self.ENA, self.PWM_FREQ, v)
        time.sleep(t)

    def stop(self):
        lgpio.gpio_write(self.h, self.IN1, 0)
        lgpio.gpio_write(self.h, self.IN2, 0)
        lgpio.tx_pwm(self.h, self.ENA, self.PWM_FREQ, 0)  # duty 0%

    def disconnect(self):
        lgpio.gpiochip_close(self.h)

if __name__ == "__main__":
    pompa = Motore(13,5,6)
    try:
        while True:
            input_utente = input("come deve andare il motore:\n-fw\n-bw\n-st\nctrl+c per uscire")
            match input_utente:
                case "fw":
                    print("Test motore DC - direzione avanti")
                    vel, durata = input("pf scrivi vel,durata").split(",")
                    pompa.forward(int(vel), int(durata))
                    pompa.stop()
                case "bw":
                    print("Test motore DC - direzione indietro")
                    vel, durata = input("pf scrivi vel,durata").split(",")
                    pompa.forward(int(vel), int(durata))
                    pompa.stop()
                case "st":
                    pompa.stop()
                case _:
                    print("non ho capito.")

    except KeyboardInterrupt:
        print("\nInterrotto dall'utente.")

    finally:
        pompa.stop()
        pompa.disconnect()
        print("GPIO rilasciati.")
