from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_core import periods


def formula_llindar_NE_01_00(iprem, adults, menors, condicio_especial):
    base = 1.5
    base_adults = adults - 1 if adults > 0 else 0
    value_adults = 0.3 * base_adults
    value_menors = 0.5 * menors
    value_especial = 1 if condicio_especial else 0
    llindar = iprem * (base + value_adults + value_menors + value_especial)
    return llindar


class requisits_comuns_NE_01_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        discapacitat = persona.familia.members("grau_discapacitat", period) >= 33
        victima_violencia = persona.familia.members(
            "victima_violencia_de_genere", period
        )
        dependencia_2 = persona.familia.members("grau_dependencia", period) == 2
        dependencia_3 = persona.familia.members("grau_dependencia", period) == 3
        dependencia = dependencia_2 + dependencia_3
        tipus_monoparental = persona.familia("tipus_familia_monoparental", period)
        es_monoparental = tipus_monoparental != tipus_monoparental.possible_values.nop
        condicio_especial_familia = (
            discapacitat + victima_violencia + dependencia + es_monoparental
        )

        condicio_especial = condicio_especial_familia.any()
        adults = persona.familia.members("edat", period) >= 18
        menors = persona.familia.members("edat", period) < 18
        nr_adults = adults.sum()
        nr_menors = menors.sum()
        period_2024 = periods.period("2024-01-01")
        iprem = parameters(period_2024).indicators.iprem

        llindar = formula_llindar_NE_01_00(
            iprem, nr_adults, nr_menors, condicio_especial
        )
        return persona("ingressos_bruts", period.last_year) <= llindar


class NE_01_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    default_value = False
    label = "Bo Social Elèctric"

    def formula(persona, period, parameters):
        empadronada = persona("es_persona_titular_empadronada_habitatge", period)
        requisits_comuns = persona("requisits_comuns_NE_01_00", period)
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
            requisits_comuns
            + es_familia_nombrosa
            + te_ingres_minim
            + jubilacio_valida
            + incapacitat_valida
        )
