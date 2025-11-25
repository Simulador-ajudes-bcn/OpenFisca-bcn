from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class pot_ser_solicitant_HG_07_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Is this person suitable to apply for this benefit"
    default_value = False

    def formula(persona, period, legislation):
        en_rang_edat = persona("edat", period) < 36
        es_empadronat_a_catalunya = persona("municipi_atm", period) + (
            persona("municipi_empadronament", period) == b"altres"
        )
        temps_empadronat_a_lhabitatge = persona(
            "temps_empadronat_habitatge_actual", period
        )
        empadronat_a_lhabitatge = (
            temps_empadronat_a_lhabitatge
            != temps_empadronat_a_lhabitatge.possible_values.no_empadronat
        )
        titular_contracte_de_lloguer = persona("titular_contracte_de_lloguer", period)

        import_del_lloguer = persona.unitat_de_convivencia("import_del_lloguer", period)
        ingressos_individuals_valids = (
            persona("ingressos_bruts", period.last_year) < 25200
        ) * (persona("ingressos_bruts", period.last_year) > import_del_lloguer)
        acumulat_ingressos = persona.unitat_de_convivencia.members(
            "ingressos_bruts", period.last_year
        ).sum()
        ingressos_uc_valids = (acumulat_ingressos < 25200) * (
            acumulat_ingressos > import_del_lloguer
        )

        return (
            en_rang_edat
            * es_empadronat_a_catalunya
            * empadronat_a_lhabitatge
            * titular_contracte_de_lloguer
            * ingressos_individuals_valids
            * ingressos_uc_valids
        )


class HG_07_00(Variable):
    value_type = float
    unit = "currency"
    entity = UnitatDeConvivencia
    definition_period = MONTH
    label = "Subvencions per al pagament del lloguer o preu de cessió d'habitatge o habitació destinades a persones de 35 anys o menys (pdf: HG_07_00)"

    def formula_2023_07_01(unitatDeConvivencia, period, parameters):  # TODO: Test
        pot_solicitar = unitatDeConvivencia.members(
            "pot_ser_solicitant_HG_07_00", period
        ).any()

        pot_solicitar_ajuda_lloguer = unitatDeConvivencia(
            "pot_solicitar_ajudes_lloguer", period
        )

        return pot_solicitar * pot_solicitar_ajuda_lloguer
