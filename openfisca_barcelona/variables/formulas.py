from decimal import Decimal


def formula_llindar_NE_01_00(iprem, adults, menors, condicio_especial):
    base = 1.5
    base_adults = adults - 1 if adults > 0 else 0
    value_adults = 0.3 * base_adults
    value_menors = 0.5 * menors
    value_especial = 1 if condicio_especial else 0
    llindar = iprem * (base + value_adults + value_menors + value_especial)
    return llindar


def formula_llindar_NE_03_00_comun(irsc, n_persones):
    irsc = Decimal(irsc)
    llindar = (irsc * 2) + (max(n_persones - 2, 0) * (irsc * Decimal(0.3)))
    return float(llindar)


def formula_GA246_gratuita(iprem, n_persones):
    n_persones = min(n_persones, 4)
    llindar = (iprem + iprem * 0.1) * n_persones
    return llindar


def formula_GA246_reduida(iprem, n_persones):
    return formula_GA246_gratuita(iprem, n_persones) * 2
