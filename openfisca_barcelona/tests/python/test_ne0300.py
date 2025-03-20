import unittest
from openfisca_barcelona.variables.formulas import formula_llindar_NE_03_00_comun
from decimal import Decimal, ROUND_CEILING


class TestLlindarNE_03_00(unittest.TestCase):
    def test_01(self):
        parameters = [
            (1, Decimal(18139.68)),
            (2, Decimal(18139.68)),
            (3, Decimal(20860.68)),
            (4, Decimal(23581.56)),
            (5, Decimal(26302.56)),
            (6, Decimal(29023.44)),
        ]

        for n_persones, result in parameters:
            given_result = formula_llindar_NE_03_00_comun(Decimal(9069.83), n_persones)
            given_result = Decimal(given_result)
            precision = Decimal("0.1")
            rounded_given_result = given_result.quantize(
                precision, rounding=ROUND_CEILING
            )
            rounded_result = result.quantize(precision, rounding=ROUND_CEILING)
            assert rounded_result == rounded_given_result
