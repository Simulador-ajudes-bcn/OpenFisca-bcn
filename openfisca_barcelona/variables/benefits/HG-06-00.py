from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class pot_ser_solicitant_HG_06_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Is this person suitable to apply for this benefit"
    default_value = False

    def formula(persona, period, legislation):
        resident_a_barcelona_ciutat = (
            persona("municipi_empadronament", period) == b"barcelona"
        )
        major_de_35 = 35 < persona("edat", period)
        menor_de_65 = persona("edat", period) < 65
        en_rang_edat = major_de_35 * menor_de_65
        empadronada_a_catalunya = persona("es_empadronada_a_catalunya", period)
        temps_empadronat_a_lhabitatge = persona(
            "temps_empadronat_habitatge_actual", period
        )
        empadronat_a_lhabitatge = (
            temps_empadronat_a_lhabitatge
            != temps_empadronat_a_lhabitatge.possible_values.no_empadronat
        )
        titular_contracte_de_lloguer = persona("titular_contracte_de_lloguer", period)

        return (
            resident_a_barcelona_ciutat
            * en_rang_edat
            * empadronada_a_catalunya
            * empadronat_a_lhabitatge
            * titular_contracte_de_lloguer
        )


class HG_06_00(Variable):
    value_type = float
    unit = "currency"
    entity = UnitatDeConvivencia
    definition_period = MONTH
    label = "Subvencions per al pagament del lloguer o preu de cessió d’habitatge o habitació destinades a persones de 36 a 64 anys (pdf: HG_06_00)"

    def formula_2023_07_01(unitatDeConvivencia, period, parameters):  # TODO: Test
        pot_solicitar = unitatDeConvivencia.members(
            "pot_ser_solicitant_HG_06_00", period
        ).any()

        pot_solicitar_ajuda_lloguer = unitatDeConvivencia(
            "pot_solicitar_ajudes_lloguer", period
        )

        return pot_solicitar * pot_solicitar_ajuda_lloguer
