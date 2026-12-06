"""Alarme sonoro local no notebook (pygame), tocado em loop enquanto o estado de alerta durar.

Arquivo de som em config.ALARM_SOUND. Usado por main.py.
"""
import pygame

import config

class AlertSystem:
    def __init__(self):
        pygame.mixer.init()
        self.sound_path = config.ALARM_SOUND

    def play(self):
        if not pygame.mixer.music.get_busy():
            pygame.mixer.music.load(self.sound_path)
            pygame.mixer.music.play(-1)  # loop

    def stop(self):
        pygame.mixer.music.stop()