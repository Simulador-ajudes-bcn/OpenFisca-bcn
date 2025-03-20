from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_core import periods


class NG_03_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    default_value = False
    label = "Prestació d'atenció social a les persones amb discapacitat (PUA)"

    def formula(persona, period, parameters):
        victima_violencia_de_genere = persona("victima_violencia_de_genere", period)
        anys_valids = persona("anys_empadronat_a_catalunya", period) >= 5
        victima_or_anys = victima_violencia_de_genere + anys_valids
        ingressos_valids = persona("ingressos_bruts", period.last_year) < (
            parameters(periods.period("2022")).indicators.irsc * 3.5
        )
        discapacitat = persona("grau_discapacitat", period) >= 33
        situacio_laboral = persona("situacio_laboral", period)
        incapacitat = (
            ingressos_valids * persona("situacio_laboral", period)
            == situacio_laboral.possible_values.incapacitat_permanent_invalidesa
        )
        discapacitat_valida = incapacitat + discapacitat

        return victima_or_anys * discapacitat_valida * ingressos_valids
