from numpy.ma.core import logical_not
from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.housing import RelacioHabitatge


def clauNombreDeMebres(membres):
    return select(
        [membres == 1, membres == 2, membres == 3, membres >= 4],
        ["1", "2", "3", "4_o_mes"],
    )


class lloguer_inferior_al_maxim_per_barcelona_HG_05_00(Variable):
    value_type = bool
    entity = UnitatDeConvivencia
    definition_period = MONTH
    label = "place rental below maximum allowed"
    default_value = False

    def formula(unitatDeConvivencia, period, legislation):
        import_del_lloguer = unitatDeConvivencia("import_del_lloguer", period)
        discapacitats = unitatDeConvivencia.members("grau_discapacitat", period)
        persona_amb_discapacitat = unitatDeConvivencia.any(discapacitats)
        discapacitat_amb_lloguer_inferor_al_maxim = persona_amb_discapacitat * (
            import_del_lloguer <= 1100
        )
        es_habitacio = (
            unitatDeConvivencia("relacio_habitatge", period)
            == RelacioHabitatge.lloguer_habitacio
        ) + (
            unitatDeConvivencia("relacio_habitatge", period)
            == RelacioHabitatge.cessio_habitacio
        )
        lloger_inferior_a_limit_barcelona = (
            es_habitacio * import_del_lloguer <= 450
        ) + (logical_not(es_habitacio) * import_del_lloguer <= 950)
        return (
            discapacitat_amb_lloguer_inferor_al_maxim
            + lloger_inferior_a_limit_barcelona
        )


class ingressos_no_inferiors_a_lloguer_HG_05_00(Variable):
    value_type = bool
    entity = UnitatDeConvivencia
    definition_period = MONTH
    label = "income beyond minimum allowed"
    default_value = False

    def formula(unitatDeConvivencia, period, parameters):
        import_del_lloguer = unitatDeConvivencia("import_del_lloguer", period)
        ingressos_bruts = unitatDeConvivencia.members(
            "ingressos_bruts", period.last_year
        )
        ingressos_familia_mensuals = unitatDeConvivencia.sum(ingressos_bruts) / 12

        return import_del_lloguer <= ingressos_familia_mensuals


class pot_ser_solicitant_HG_05_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Is this person suitable to apply for this benefit"
    default_value = False

    def formula(persona, period, legislation):
        major_65 = persona("edat", period) > 64
        empadronat_a_barcelona = (
            persona("municipi_empadronament", period) == b"barcelona"
        )
        temps_empadronat_a_lhabitatge = persona(
            "temps_empadronat_habitatge_actual", period
        )
        empadronat_a_lhabitatge = (
            temps_empadronat_a_lhabitatge
            != temps_empadronat_a_lhabitatge.possible_values.no_empadronat
        )
        titular_contracte_de_lloguer = persona("titular_contracte_de_lloguer", period)

        return (
            major_65
            * empadronat_a_barcelona
            * empadronat_a_lhabitatge
            * titular_contracte_de_lloguer
        )


class HG_05_00(Variable):
    value_type = float
    unit = "currency"
    entity = UnitatDeConvivencia
    definition_period = MONTH
    label = "SUBVENCIONS PAGAMENT LLOGUER GENT GRAN (pdf: HG-05-00)"

    def formula_2023(unitatDeConvivencia, period, parameters):  # TODO: Test
        pot_solicitar = unitatDeConvivencia.members(
            "pot_ser_solicitant_HG_05_00", period
        ).any()

        pot_solicitar_ajuda_lloguer = unitatDeConvivencia(
            "pot_solicitar_ajudes_lloguer", period
        )

        return pot_solicitar * pot_solicitar_ajuda_lloguer
