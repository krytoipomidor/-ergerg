# animated_counter.py
from pygame import font, time, transform

class FallingCounter:
    """
    Відлік: start_value -> end_value з кроком step.
    Режими:
      - 'fall'  : падіння + відскок (default)
      - 'scale' : плавне збільшення
    """
    def __init__(self, window, font_obj=None, color=(255, 255, 255), mode='fall',
                 target_ratio_above_center=0.30, gravity=1.2, bounce=0.55):
        self.window = window
        self.w, self.h = window.get_size()
        self.font = font.Font("assets/Pixmachina DEMO.ttf", 120)
        self.color = color
        self.mode = mode

        # точка «удару»: на 30% вище центру (можна змінити параметром)
        self.target_y = int(self.h * (0.5 - target_ratio_above_center))
        self.gravity = gravity
        self.bounce = bounce
        self._reset_state()

    def _reset_state(self):
        self.active = False
        self.curr = None
        self.end = None
        self.step = -1
        self.y = -50
        self.vy = 0.0
        self.item_started = 0
        self.bounced = False

    def start(self, start_value, end_value=1, step=-1, mode=None):
        """Запустити відлік зі start_value до end_value включно."""
        self.mode = mode or self.mode
        self.curr = start_value
        self.end = end_value
        self.step = step
        self.active = True
        self.item_started = time.get_ticks()
        self.y = - self.h * 0.15     # старт вище екрана
        self.vy = 0.0
        self.bounced = False

    def _advance(self):
        if self.curr == self.end:
            self.active = False
            return
        self.curr += self.step
        self.item_started = time.get_ticks()
        self.y = - self.h * 0.15
        self.vy = 0.0
        self.bounced = False

    def update(self):
        if not self.active:
            return
        if self.mode == 'fall':
            self.vy += self.gravity
            self.y += self.vy

            # удар об «цільову» висоту й відскок
            if not self.bounced and self.y >= self.target_y:
                self.y = self.target_y
                self.vy = -abs(self.vy) * self.bounce
                self.bounced = True

            # ПЕРЕХІД ДО НАСТУПНОГО ЧИСЛА:
            # коли після відскоку досягнута верхня точка (vy >= 0)
            if self.bounced and self.vy >= 0:
                self._advance()

    def draw(self):
        if not self.active:
            return
        txt = str(self.curr)
        surf = self.font.render(txt, True, self.color)

        if self.mode == 'fall':
            x = self.w // 2 - surf.get_width() // 2
            self.window.blit(surf, (x, int(self.y)))
        else:  # 'scale'
            dur = 700
            t = max(0.0, min(1.0, (time.get_ticks() - self.item_started) / dur))
            # просте ease: 0.6 -> 1.2 -> 1.0
            s = 0.6 + 0.6 * (1 - (1 - t) * (1 - t))
            scaled = transform.smoothscale(surf, (int(surf.get_width()*s), int(surf.get_height()*s)))
            x = self.w // 2 - scaled.get_width() // 2
            y = self.h // 2 - scaled.get_height() // 2 - int(self.h * 0.15)
            self.window.blit(scaled, (x, y))

    def is_active(self):
        return self.active
