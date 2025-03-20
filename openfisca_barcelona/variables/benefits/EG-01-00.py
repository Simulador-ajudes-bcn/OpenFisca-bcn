from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from numpy.ma import logical_not
from openfisca_barcelona.variables.studies import Estudis


class EG_01_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Val escolar"

    def formula(persona, period, parameters):
        edat = persona("edat", period)
        major_4 = edat >= 4
        menor_15 = edat <= 15
        major_15 = logical_not(menor_15)

        menor_18 = edat < 18
        menor_22 = edat < 22

        es_escolaritzat_entre_P3_i_4rt_ESO = persona(
            "es_escolaritzat_entre_P3_i_4rt_ESO", period
        )

        tipus_estudi = persona("estudis_propers", period)
        estudia_ed_especial = tipus_estudi == Estudis.educacio_especial
        educacio_fp = tipus_estudi == Estudis.fp_basic

        en_rang_edat = major_4 * menor_15 * es_escolaritzat_entre_P3_i_4rt_ESO
        estudis = major_15 * (
            (estudia_ed_especial * menor_22) + (educacio_fp * menor_18)
        )

        empadronada = persona("es_empadronada_a_catalunya", period)

        return empadronada * (en_rang_edat + estudis)
