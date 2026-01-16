from animated_counter import FallingCounter
from buttons import Button, SecretButtonOne
from config import *
from end_anim import FrameEnd

main_button = Button()
secret_btn  = SecretButtonOne()

lamps = []
MAX_LAMPS = 3
yellow_pos = None
counter = FallingCounter(window)

final_pending = False
is_final_1 = False
animation = FrameEnd.from_template(
    folder="assets/img/final_1/",
    template="frame_{i:02d}_delay-0.1s.png",
    start=0, end=56,
    frame_duration=0.1,
    loop=False,
    scale=(365, 275)
)

running = True
while running:
    dt = clock.tick(60) / 1000.0

    for e in event.get():
        if e.type == QUIT:
            quit()

        if e.type == MOUSEBUTTONDOWN:
            main_clicked = main_button.click(e.pos)
            secret_clicked = secret_btn.click(e.pos)
            click_btn.play()

            if main_clicked:
                if secret_btn.state in ('anim', 'pressed', 'with_main'):
                    secret_btn.on_main_button_press()

                    if lamps:
                        yellow_pos = lamps[-1]
                    else:
                        yellow_pos = (189 + (MAX_LAMPS - 1) * (lamp_size[0] + 2), 686)
                    lamps.clear()
                    counter.start(3, 1, -1, mode='fall')
                    final_pending = True
                else:
                    if yellow_pos is not None:
                        yellow_pos = None
                        lamps.clear()
                    if len(lamps) < MAX_LAMPS:
                        x = 189 + len(lamps) * (lamp_size[0] + 2)
                        y = 686
                        lamps.append((x, y))

    if final_pending and not counter.is_active():
        animation.play(reset=True)   # почати з кадру 0
        final_pending = False
        is_final_1 = True

    window.blit(BG_IMG, (0, 0))

    main_button.draw()
    if len(lamps) >= MAX_LAMPS:
        secret_btn.draw()

    if yellow_pos is not None:
        window.blit(light_yellow_img, yellow_pos)
    else:
        for pos in lamps:
            window.blit(light_green_img, pos)

    counter.update()
    animation.update(dt)
    if is_final_1:
        animation.draw(window, (600, 165), anchor="center")

    counter.draw()

    display.update()
