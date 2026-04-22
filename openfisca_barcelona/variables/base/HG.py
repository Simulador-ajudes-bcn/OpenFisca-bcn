from openfisca_core.periods import MONTH
from openfisca_core.variables import Variable
from openfisca_barcelona.entities import UnitatDeConvivencia
from openfisca_barcelona.variables.housing import RelacioHabitatge
from numpy import logical_not
from openfisca_barcelona.variables.base.H import demarcacioDeLHabitatge


class pot_solicitar_ajudes_lloguer(Variable):
    value_type = bool
    entity = UnitatDeConvivencia
    definition_period = MONTH
    label = "Is this person suitable to apply for this benefit"
    default_value = False

    def formula(unitatDeConvivencia, period, parameters):
        no_propietat_a_part_habitatge_habitual_i_disposo_dusdefruit = (
            unitatDeConvivencia(
                "tinc_alguna_propietat_a_part_habitatge_habitual_i_disposo_dusdefruit",
                period,
            )
            == False
        )
        no_relacio_de_parentiu_amb_el_propietari = (
            unitatDeConvivencia("relacio_de_parentiu_amb_el_propietari", period)
            == False
        )

        ha_pagat_almenys_3_quotes_del_lloguer = (
            unitatDeConvivencia("ha_pagat_almenys_3_quotes_del_lloguer", period) == True
        )

        demarcacio_de_lhabitatge = unitatDeConvivencia(
            "demarcacio_de_lhabitatge", period
        )
        import_del_lloguer = unitatDeConvivencia("import_del_lloguer", period)

        # He afegit un parche per persones entre 36 i 64 com que l'ajuda HG-06 ho requereix. Però extreure d'aquí
        # i portar-ho allà afectaria a altres ajudes. Després HG-06 filtra per edat.
        edat = unitatDeConvivencia.members("edat", period)
        edat_patch = (edat >= 36) * (edat <= 64)
        empadronament_patch = (
            unitatDeConvivencia.members("municipi_empadronament", period)
            == b"barcelona"
        )
        lloger_inferior_habitatge_a_limit_area = (
            import_del_lloguer
            <= parameters(period).benefits.HE02.import_lloguer_habitatge[
                demarcacio_de_lhabitatge
            ]
        ) + (edat_patch * (import_del_lloguer <= 1000) * empadronament_patch)
        # ---------------------------------------------------------------------------------------------

        lloger_inferior_habitacio_a_limit_area = (
            import_del_lloguer
            <= parameters(period).benefits.HE02.import_lloguer_habitacio[
                demarcacio_de_lhabitatge
            ]
        )

        is_habitacio = (
            unitatDeConvivencia("relacio_habitatge", period)
            == RelacioHabitatge.lloguer_habitacio
        ) + (
            unitatDeConvivencia("relacio_habitatge", period)
            == RelacioHabitatge.cessio_habitacio
        )

        lloger_inferior_a_limit_area = (
            is_habitacio * lloger_inferior_habitacio_a_limit_area
        ) + (logical_not(is_habitacio) * lloger_inferior_habitatge_a_limit_area)

        resident_a_barcelona_ciutat = (
            unitatDeConvivencia("demarcacio_de_lhabitatge", period)
            == demarcacioDeLHabitatge.barcelona_ciutat
        )
        ingressos_no_inferiors_a_lloguer = unitatDeConvivencia(
            "ingressos_no_inferiors_a_lloguer_HG_05_00", period
        )
        ingressos_bruts = unitatDeConvivencia.members(
            "ingressos_bruts", period.last_year
        ) + unitatDeConvivencia(
            "ingressos_bruts_persones_no_unitat_familiar", period.last_year
        )
        ingressos_familia = unitatDeConvivencia.sum(ingressos_bruts)
        nivell_ingressos_maxim = parameters(period).benefits.HE02.renda_anual_maxima_uc

        victima_violencia = unitatDeConvivencia.members(
            "victima_violencia_de_genere", period
        ).any()
        ingressos_compleix_maxim = victima_violencia + (
            ingressos_familia <= nivell_ingressos_maxim
        )

        sense_oferta_publica = logical_not(
            unitatDeConvivencia(
                "ha_rebut_oferta_per_accedir_a_habitatge_i_lha_rebutjada", period
            )
            + unitatDeConvivencia(
                "es_ocupant_dun_habitatge_gestionat_per_lagencia_de_lhabitatge", period
            )
        )

        no_deute_lloguer = logical_not(
            unitatDeConvivencia("existeix_deute_en_el_pagament_del_lloguer", period)
        )

        return (
            lloger_inferior_a_limit_area.all()
            * ha_pagat_almenys_3_quotes_del_lloguer
            * no_relacio_de_parentiu_amb_el_propietari
            * no_propietat_a_part_habitatge_habitual_i_disposo_dusdefruit
            * resident_a_barcelona_ciutat
            * ingressos_no_inferiors_a_lloguer
            * ingressos_compleix_maxim
            * sense_oferta_publica
            * no_deute_lloguer
        )
