from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class es_menor_monoparental(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        menor_21 = persona("edat", period) < 21

        entre_21_i_26 = (persona("edat", period) >= 21) * (persona("edat", period) < 26)
        situacio_laboral = persona("situacio_laboral", period)
        estudiant = situacio_laboral == situacio_laboral.possible_values.estudiant
        estudiant_entre_21_i_26 = entre_21_i_26 * estudiant

        discapacitat_superior_al_33_percent = persona("grau_discapacitat", period) >= 33

        return menor_21 + estudiant_entre_21_i_26 + discapacitat_superior_al_33_percent


class familia_monoparental(Variable):
    value_type = bool
    entity = Familia
    definition_period = MONTH

    def formula(familia, period, parameters):
        nb_adults = familia.nb_persons(Familia.PRIMER_ADULT) + familia.nb_persons(
            Familia.SEGON_ADULT
        )
        return nb_adults == 1


class NG_02_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Títol de família monoparental"

    def formula(persona, period, parameters):
        # Només un adult
        es_monoparental = (
            persona.familia.nb_persons(Familia.PRIMER_ADULT).sum()
            + persona.familia.nb_persons(Familia.SEGON_ADULT).sum()
            == persona.familia.nb_persons()
        )
        fills_menors = persona.familia.members("es_menor_monoparental", period).any()
        tipus_monoparental = persona.familia("tipus_familia_monoparental", period)
        no_carnet_monoparental = (
            tipus_monoparental == tipus_monoparental.possible_values.nop
        )
        es_primer_adult = persona.has_role(Familia.PRIMER_ADULT)
        tipus_custodia = persona.familia("tipus_custodia", period)
        custodia_valida = tipus_custodia == tipus_custodia.possible_values.total
        return (
            es_monoparental
            * fills_menors
            * no_carnet_monoparental
            * es_primer_adult
            * custodia_valida
        )
