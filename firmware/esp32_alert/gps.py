"""Leitura da sentença NMEA RMC do módulo GPS NEO-6M (GY-GPS6MV2). Sem dependências: roda no MicroPython e no CPython."""


def checksum_ok(linha):
    """$...*CS: XOR de todos os caracteres entre '$' e '*'."""
    if not linha.startswith("$") or "*" not in linha:
        return False
    corpo, cs = linha[1:].split("*", 1)
    x = 0
    for c in corpo:
        x ^= ord(c)
    try:
        return x == int(cs[:2], 16)
    except ValueError:
        return False


def graus(valor, hemisferio):
    """NMEA ddmm.mmmm / dddmm.mmmm -> graus decimais (negativo no S e no W)."""
    ponto = valor.index(".")
    g = int(valor[:ponto - 2]) + float(valor[ponto - 2:]) / 60
    return -g if hemisferio in ("S", "W") else g


def ler_rmc(linha):
    """Devolve (latitude, longitude) se a linha for um RMC válido com fix (status 'A'); senão None."""
    linha = linha.strip()
    if not checksum_ok(linha):
        return None
    c = linha.split("*")[0].split(",")
    if not c[0].endswith("RMC") or len(c) < 7 or c[2] != "A" or not c[3] or not c[5]:
        return None
    return graus(c[3], c[4]), graus(c[5], c[6])
