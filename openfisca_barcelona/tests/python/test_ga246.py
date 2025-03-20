import unittest
from openfisca_barcelona.variables.formulas import (
    formula_GA246_gratuita,
    formula_GA246_reduida,
)


class TestLlindarGA_246(unittest.TestCase):
    parameters = [
        (
            1,
            9240.00,
            18480.00,
        ),
        (
            2,
            18480.00,
            36960.00,
        ),
        (
            3,
            27720.00,
            55440.00,
        ),
        (
            4,
            36960.00,
            73920.00,
        ),
    ]

    def test_gratuita(self):
        iprem = 8400
        for n_persones, result_gratuita, _ in self.parameters:
            assert formula_GA246_gratuita(iprem, n_persones) == result_gratuita

    def test_reduida(self):
        iprem = 8400
        for n_persones, _, result_reduida in self.parameters:
            assert formula_GA246_reduida(iprem, n_persones) == result_reduida
