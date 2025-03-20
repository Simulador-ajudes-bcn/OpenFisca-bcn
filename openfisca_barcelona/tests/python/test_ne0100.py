import unittest
from openfisca_barcelona.variables.formulas import formula_llindar_NE_01_00


class TestLlindarNE_01_00(unittest.TestCase):
    def test_01(self):
        parameters = [
            (
                (1, False),
                (12600, 16800, 21000),
            ),  # 1 adult, not special condition, children [0=12600, 1=16800, 2=21000]
            ((1, True), (21000, 25200, 29400)),
            ((2, False), (15120, 19320, 23520)),
            ((2, True), (23520, 27720, 31920)),
            ((3, False), (17640, 21840, 26040)),
            ((3, True), (26040, 30240, 34440)),
            ((4, False), (20160, 24360, 28560)),
            ((4, True), (28560, 32760, 36960)),
            ((5, False), (22680, 26880, 31080)),
            ((5, True), (31080, 35280, 39480)),
        ]

        for parameter in parameters:
            adult, special_condition = parameter[0]
            for children, result in enumerate(parameter[1]):
                assert (
                    formula_llindar_NE_01_00(8400, adult, children, special_condition)
                    == result
                )
