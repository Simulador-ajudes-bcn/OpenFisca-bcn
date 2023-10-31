from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class familia_monoparental(Variable):
    value_type = bool
    entity = Familia
    definition_period = MONTH

    def formula(familia, period, parameters):
        nb_adults = familia.nb_persons(Familia.PRIMER_ADULT) + familia.nb_persons(
            Familia.SEGON_ADULT
        )
        return nb_adults == 1


# class NG_02_00(Variable):
#     value_type = float
#     unit = "currency"
#     entity = Persona
#     definition_period = MONTH
#     label = "Títol de família monoparental"
#
#     def formula(persona, period, parameters):
#         # Només un adult
#         es_monoparental = (
#             persona.familia.nb_persons(Familia.PRIMER_ADULT).sum()
#             + persona.familia.nb_persons(Familia.SEGON_ADULT).sum()
#             == 1
#         )
#         # Si un fill i no adult, què?
#         fills_menors = persona.familia.members("es_menor_familia_nombrosa_o_monoparental", period).any()
#         # es_primer_adult = persona.has_role(Familia.PRIMER_ADULT)
#         tipus_custodia = persona.familia("tipus_custodia", period)
#         custodia_total = tipus_custodia == tipus_custodia.possible_values.total
#
#         return (
#             es_monoparental
#             * fills_menors
#             * custodia_total
#         )
