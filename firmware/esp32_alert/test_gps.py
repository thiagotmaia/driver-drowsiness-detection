"""Rodar no computador (CPython): python firmware/esp32_alert/test_gps.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gps import checksum_ok, ler_rmc  # noqa: E402


def com_checksum(corpo):
    x = 0
    for c in corpo:
        x ^= ord(c)
    return f"${corpo}*{x:02X}"


# exemplo clássico da especificação NMEA (48°07.038'N, 11°31.000'E), checksum original
assert checksum_ok("$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A")
lat, lon = ler_rmc("$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A")
assert abs(lat - 48.1173) < 1e-4 and abs(lon - 11.516667) < 1e-4

# hemisfério sul/oeste (São Paulo ~ -23.55, -46.63) e prefixo GN (multi-constelação)
lat, lon = ler_rmc(com_checksum("GNRMC,140000.00,A,2333.0000,S,04637.8000,W,0.1,,081026,,,A") + "\r\n")
assert abs(lat + 23.55) < 1e-6 and abs(lon + 46.63) < 1e-6

assert ler_rmc(com_checksum("GPRMC,140000.00,V,,,,,,,081026,,,N")) is None             # sem fix
assert ler_rmc("$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*00") is None  # checksum errado
assert ler_rmc(com_checksum("GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,")) is None  # não é RMC
assert ler_rmc("lixo sem formato") is None and ler_rmc("$GPRMC,1,A*ZZ") is None

# lado do notebook (hardware.py): linhas "GPS,..." do firmware, filtro da latência e validade da posição
import time  # noqa: E402

import serial  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from hardware import AlertHardware, ler_linha_gps, ler_resposta  # noqa: E402

assert ler_linha_gps(b"GPS,-23.550000,-46.630000\r\n") == (-23.55, -46.63)
assert ler_linha_gps(b"GPS,sem_fix\r\n") is None and ler_linha_gps(b"Painel: x\r\n") is None
assert ler_linha_gps(b"GPS,99,0\r\n") is None  # latitude impossível
s = serial.serial_for_url("loop://", timeout=0.2)
s.write(b"2\r\nGPS,1.0,2.0\r\nPainel ALERTA\r\n")
assert ler_resposta(s, "2") == b"Painel ALERTA\r\n"  # latência ignora eco e GPS
h = AlertHardware(port="loop://")
h.connection = serial.serial_for_url("loop://", timeout=0.2)
assert h.localizacao() is None
h.connection.write(b"GPS,sem_fix\r\nGPS,-23.5,-46.6\r\nPainel\r\n")
time.sleep(0.05)
h.poll_gps()
assert h.localizacao() == {"latitude": -23.5, "longitude": -46.6}
h._gps = (-23.5, -46.6, time.time() - 11)
assert h.localizacao() is None  # posição velha não vai no evento
print("OK: NMEA RMC (checksum, N/S/E/W, sem fix, sentença errada) e leitura do GPS no notebook")
