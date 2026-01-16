from pygame import *
from config import window
click_btn = mixer.Sound('assets/sounds/24 bit PCM_Button Clicks & Beeps_32.wav')
click_btn.set_volume(0.25)
class Button:
    wait = 150
    size = 110, 100

    def __init__(self):
        self.img_pressed = transform.scale(image.load('assets/img/buttons/pressed.png'), self.size)
        self.img_unpressed = transform.scale(image.load('assets/img/buttons/unpressed.png'), self.size)
        self.rect = Rect(550, 435, *self.size)
        self.is_pressed = False
        self.timer = 0

    def click(self, pos):
        if self.rect.collidepoint(pos):
            self.is_pressed = True
            self.timer = time.get_ticks()
            return True
        return False

    def draw(self):
        if self.is_pressed:
            if time.get_ticks() - self.timer > self.wait:
                self.is_pressed = False
                window.blit(self.img_unpressed, (self.rect.x, self.rect.y))
            else:
                window.blit(self.img_pressed, (self.rect.x, self.rect.y))
        else:
            window.blit(self.img_unpressed, (self.rect.x, self.rect.y))


class SecretButtonOne:
    size = 87, 67
    frame_wait = 120

    def __init__(self):
        self.state = 'idle'     # 'idle' | 'anim' | 'pressed' | 'with_main'
        self.frame_started = 0
        self.img_idle = transform.scale(image.load('assets/img/buttons/secret_button/unpressed.png').convert_alpha(), self.size)
        self.img_f1   = transform.scale(image.load('assets/img/buttons/secret_button/preesed_1.png').convert_alpha(), self.size)  # (так, назва з однією "s")
        self.img_f2   = transform.scale(image.load('assets/img/buttons/secret_button/pressed_2.png').convert_alpha(), self.size)
        self.img_with_main = transform.scale(image.load('assets/img/buttons/secret_button/pressed_with_mainbutton.png').convert_alpha(), self.size)

        self.rect = Rect(558, 565, *self.size)

    def click(self, pos):
        """Стартуємо анімацію з 2 кадрів при кліку по самій секретній кнопці."""
        if self.rect.collidepoint(pos):
            self.state = 'anim'
            self.frame_started = time.get_ticks()
            return True
        return False

    def on_main_button_press(self):
        """Якщо секретна вже натиснена — показати комбо-кадр разом з основною."""
        if self.state in ('anim', 'pressed'):
            self.state = 'with_main'

    def draw(self):
        if self.state == 'idle':
            window.blit(self.img_idle, self.rect.topleft)

        elif self.state == 'anim':
            elapsed = time.get_ticks() - self.frame_started
            if elapsed < self.frame_wait:
                window.blit(self.img_f1, self.rect.topleft)
            elif elapsed < 2 * self.frame_wait:
                window.blit(self.img_f2, self.rect.topleft)
            else:
                # після двох кадрів лишаємось у стані "pressed"
                self.state = 'pressed'
                window.blit(self.img_f2, self.rect.topleft)

        elif self.state == 'pressed':
            window.blit(self.img_f2, self.rect.topleft)

        elif self.state == 'with_main':
            window.blit(self.img_with_main, self.rect.topleft)
