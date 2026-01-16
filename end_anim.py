# -*- coding: utf-8 -*-
import os, re, glob
import pygame as pg
from typing import List, Optional, Tuple

def _load_image(path: str, scale: Optional[Tuple[int, int]] = None) -> pg.Surface:
    surf = pg.image.load(path).convert_alpha()
    if scale:
        surf = pg.transform.smoothscale(surf, scale)
    return surf

def _numeric_key(s: str) -> Tuple[int, ...]:
    # витягає всі числа в назві файла, щоб правильно сортувати 00, 01, ..., 56
    nums = re.findall(r"(\d+)", os.path.basename(s))
    return tuple(int(n) for n in nums) if nums else (0,)

class FrameEnd:
    """
    Простий програвач покадрової анімації.
    frame_duration — тривалість одного кадра в секундах (0.1 = 10 кадр/с).
    loop — чи зациклити анімацію.
    scale — (w, h) для масштабування кадрів (опційно).
    """
    def __init__(self, frames: List[pg.Surface], frame_duration: float = 0.1,
                 loop: bool = False, scale: Optional[Tuple[int, int]] = None):
        assert frames, "Список кадрів порожній"
        if scale:
            frames = [pg.transform.smoothscale(f, scale) for f in frames]
        self.frames = frames
        self.frame_duration = float(frame_duration)
        self.loop = bool(loop)

        self._playing = False
        self._finished = False
        self._acc = 0.0
        self._idx = 0

    @classmethod
    def from_template(cls, folder: str, template: str, start: int = 0, end: int = 56,
                      frame_duration: float = 0.1, loop: bool = False,
                      scale: Optional[Tuple[int, int]] = None):
        """
        Завантажує за шаблоном, напр. template="fram_{i:02d}_delay-0.1s.png", start=0, end=56
        Очікує, що у назві є {i} або {i:02d}.
        """
        frames = []
        for i in range(start, end + 1):
            name = template.format(i=i)
            path = os.path.join(folder, name)
            if not os.path.isfile(path):
                raise FileNotFoundError(f"Немає кадру: {path}")
            frames.append(_load_image(path, scale))
        return cls(frames, frame_duration, loop, scale=None)

    @classmethod
    def from_glob(cls, folder: str, pattern: str = "*.png",
                  frame_duration: float = 0.1, loop: bool = False,
                  scale: Optional[Tuple[int, int]] = None):
        """
        Завантажує всі кадри за маскою (glob), напр. pattern="fram_*_delay-0.1s.png"
        і сортує їх за числами в назві.
        """
        paths = glob.glob(os.path.join(folder, pattern))
        if not paths:
            raise FileNotFoundError(f"Не знайдено файлів за маскою {pattern} у {folder}")
        paths.sort(key=_numeric_key)
        frames = [_load_image(p, scale) for p in paths]
        return cls(frames, frame_duration, loop, scale=None)

    def play(self, reset: bool = False):
        if reset:
            self.reset()
        self._playing = True
        self._finished = False

    def stop(self):
        self._playing = False

    def reset(self):
        self._acc = 0.0
        self._idx = 0
        self._finished = False

    @property
    def finished(self) -> bool:
        return self._finished

    def update(self, dt: float):
        """dt — секунди з попереднього кадру (clock.tick(...)/1000)."""
        if not self._playing or self._finished:
            return
        self._acc += dt
        while self._acc >= self.frame_duration:
            self._acc -= self.frame_duration
            self._idx += 1
            if self._idx >= len(self.frames):
                if self.loop:
                    self._idx = 0
                else:
                    self._idx = len(self.frames) - 1
                    self._finished = True
                    self._playing = False
                    break

    def draw(self, surface: pg.Surface, pos: Tuple[int, int], anchor: str = "topleft"):
        frame = self.frames[self._idx]
        rect = frame.get_rect()
        setattr(rect, anchor, pos)
        surface.blit(frame, rect)
