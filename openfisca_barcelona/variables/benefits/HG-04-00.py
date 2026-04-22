from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.base.H import (
    demarcacioDeLHabitatge,
    clauNombreDeMebres,
    clauDependencia,
)


class lloguer_inferior_al_maxim_HG_077_02(Variable):
    value_type = bool
    entity = UnitatDeConvivencia
    definition_period = MONTH
    label = "Some person has a familiar relation to the owner"
    default_value = False

    def formula(unitatDeConvivencia, period, legislation):
        import_del_lloguer = unitatDeConvivencia("import_del_lloguer", period)
        demarcacio_de_lhabitatge = unitatDeConvivencia(
            "demarcacio_de_lhabitatge", period
        )
        lloguer_maxim = legislation(period).benefits.HG07704.import_lloguer_maxim[
            demarcacio_de_lhabitatge
        ]
        return import_del_lloguer <= lloguer_maxim * import_del_lloguer > 0


class pot_ser_solicitant_HG_077_02(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Is this person suitable to apply for this benefit"
    default_value = False

    def formula(persona, period, legislation):
        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_DNI = (
            tipus_document_identitat == tipus_document_identitat.possible_values.DNI
        )
        has_tie = (
            tipus_document_identitat == tipus_document_identitat.possible_values.tie
        )
        empadronat_a_catalunya = persona("municipi_atm", period) + (
            persona("municipi_empadronament", period) == b"altres"
        )
        titular_contracte_de_lloguer = persona("titular_contracte_de_lloguer", period)

        return (
            (has_DNI + has_tie) * empadronat_a_catalunya * titular_contracte_de_lloguer
        )


class pot_ser_solicitant_HG_077_02_i_victima_violencia_masclista(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Is this person suitable to apply for this benefit and is victim of sexist violence"
    default_value = False

    def formula(persona, period, legislation):
        es_possible_solicitant = persona("pot_ser_solicitant_HG_077_02", period)
        es_victima_violencia_masclista = persona("victima_violencia_de_genere", period)

        return es_possible_solicitant * es_victima_violencia_masclista


class HG_04_00(Variable):
    value_type = bool
    unit = "currency"
    entity = UnitatDeConvivencia
    definition_period = MONTH
    label = "AJUTS PER PERDUA D HABITATGE PER DESNONAMENT O EXECUCIO HIPOTECARIA (pdf: HG-04-00)"

    def formula(unitatDeConvivencia, period, legislation):
        nr_membres = unitatDeConvivencia.nb_persons()

        resident_a_barcelona_ciutat = (
            unitatDeConvivencia.members("municipi_empadronament", period)
            == b"barcelona"
        ).all()
        poden_solicitar = unitatDeConvivencia.members(
            "pot_ser_solicitant_HG_077_02", period
        )
        existeix_solicitant_viable = unitatDeConvivencia.any(poden_solicitar)
        ingressos_bruts = unitatDeConvivencia.members(
            "ingressos_bruts_ultims_sis_mesos", period
        )
        ingressos_no_familia = (
            unitatDeConvivencia(
                "ingressos_bruts_persones_no_unitat_familiar", period.last_year
            )
            / 2
        )
        ingressos_familia_mensuals = (
            unitatDeConvivencia.sum(ingressos_bruts + ingressos_no_familia) / 6
        )

        discapacitats = unitatDeConvivencia.members("grau_discapacitat", period) > 33
        dependencies = unitatDeConvivencia.members("grau_dependencia", period) == 3
        discapacitat_no_familiar = unitatDeConvivencia(
            "discapacitat_persones_no_unitat_familiar", period
        )
        existeix_discapacitat_o_dependencia = (
            unitatDeConvivencia.any(discapacitats)
            + unitatDeConvivencia.any(dependencies)
            + discapacitat_no_familiar
        )
        nivell_ingressos_maxim = legislation(period).benefits.HG07704.ingressos_maxims[
            clauDependencia(existeix_discapacitat_o_dependencia)
        ][clauNombreDeMebres(nr_membres)]
        ingressos_bruts_dins_barems = (
            ingressos_familia_mensuals <= nivell_ingressos_maxim
        )

        ha_perdut_lhabitatge_en_els_ultims_2_anys = unitatDeConvivencia(
            "ha_perdut_lhabitatge_en_els_ultims_2_anys", period
        )
        es_desnonament = unitatDeConvivencia(
            "ha_rebut_una_notificacio_de_desnonament", period
        )

        # es_solicitant_i_victima_violencia_masclista = unitatDeConvivencia.members(
        #     "pot_ser_solicitant_HG_077_02_i_victima_violencia_masclista", period
        # )
        # existeix_solicitant_i_victima_violencia_masclista = unitatDeConvivencia.any(
        #     es_solicitant_i_victima_violencia_masclista
        # )

        lloguer_inferior_al_maxim = unitatDeConvivencia(
            "lloguer_inferior_al_maxim_HG_077_02", period
        )
        ha_pagat_almenys_3_quotes_del_lloguer = unitatDeConvivencia(
            "ha_pagat_almenys_3_quotes_del_lloguer", period
        )
        no_deute_lloguer = (
            unitatDeConvivencia("existeix_deute_en_el_pagament_del_lloguer", period)
            == False
        )

        no_es_ocupant_dun_habitatge_gestionat_per_lagencia_de_lhabitatge = (
            unitatDeConvivencia(
                "es_ocupant_dun_habitatge_gestionat_per_lagencia_de_lhabitatge", period
            )
            == False
        )
        no_tinc_alguna_propietat_a_part_habitatge_habitual_i_disposo_dusdefruit = (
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

        # Abans es mirava si era víctima de violencia masclista, sembla que això no ha d'afectar
        # a si li donem o no l'ajuda.
        return (
            resident_a_barcelona_ciutat
            * (
                ha_perdut_lhabitatge_en_els_ultims_2_anys
                # + existeix_solicitant_i_victima_violencia_masclista
            )
            * existeix_solicitant_viable
            * ha_pagat_almenys_3_quotes_del_lloguer
            * no_deute_lloguer
            * ingressos_bruts_dins_barems
            * lloguer_inferior_al_maxim
            * no_es_ocupant_dun_habitatge_gestionat_per_lagencia_de_lhabitatge
            * no_tinc_alguna_propietat_a_part_habitatge_habitual_i_disposo_dusdefruit
            * no_relacio_de_parentiu_amb_el_propietari
        )
