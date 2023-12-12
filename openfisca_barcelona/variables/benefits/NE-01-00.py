from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class NE_01_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    default_value = False
    label = "Bo Social Elèctric"

    def formula(persona, period, parameters):
        empadronada = persona("es_persona_titular_empadronada_habitatge", period)
        # requisits_comuns = False
        es_familia_nombrosa = persona.familia("es_familia_nombrosa", period)
        te_ingres_minim = persona("RE_01_00", period)
        ingressos_valids = persona("ingressos_bruts", period.last_year) <= 500
        situacio_laboral = persona("situacio_laboral", period)
        jubilacio_valida = ingressos_valids * (
            persona("situacio_laboral", period)
            == situacio_laboral.possible_values.jubilat
        )
        incapacitat_valida = (
            ingressos_valids * persona("situacio_laboral", period)
            == situacio_laboral.possible_values.incapacitat_permanent
        )
        return empadronada * (
            es_familia_nombrosa
            + te_ingres_minim
            + jubilacio_valida
            + incapacitat_valida
        )
