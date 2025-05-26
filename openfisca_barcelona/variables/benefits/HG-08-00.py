from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from numpy import logical_not
from openfisca_barcelona.variables.housing import RelacioHabitatge
from openfisca_barcelona.variables.base.H import demarcacioDeLHabitatge


class HG_08_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Bo Lloguer Jove"

    def formula(persona, period, parameters):
        edat_valida = persona("edat", period) <= 35
        titular_contracte = persona("titular_contracte_de_lloguer", period)
        es_empadronat_a_catalunya = persona("municipi_atm", period) + (
            persona("municipi_empadronament", period) == b"altres"
        )
        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_altres = (
            tipus_document_identitat == tipus_document_identitat.possible_values.altres
        )
        has_passport = (
            tipus_document_identitat
            == tipus_document_identitat.possible_values.passaport
        )
        documentacio_valida = logical_not(has_altres + has_passport)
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
        is_habitacio = (
            persona.unitat_de_convivencia("relacio_habitatge", period)
            == RelacioHabitatge.lloguer_habitacio
        ) + (
            persona.unitat_de_convivencia("relacio_habitatge", period)
            == RelacioHabitatge.cessio_habitacio
        )
        ingressos_valids = (ingressos_individuals_valids * is_habitacio) + (
            ingressos_uc_valids * logical_not(is_habitacio)
        )
        no_deute_lloguer = logical_not(
            persona.unitat_de_convivencia(
                "existeix_deute_en_el_pagament_del_lloguer", period
            )
        )
        demarcacio_de_lhabitatge = persona.unitat_de_convivencia(
            "demarcacio_de_lhabitatge", period
        )

        llindar_lloguer_global = parameters(period).benefits.HG0800.taules[
            "HG_08_00_global"
        ][demarcacio_de_lhabitatge]
        per_sota_llindar_global = (
            persona.unitat_de_convivencia("import_del_lloguer", period)
            <= llindar_lloguer_global
        )
        llindar_lloguer_habitacio = parameters(period).benefits.HG0800.taules[
            "HG_08_00_habitacio"
        ][demarcacio_de_lhabitatge]
        per_sota_llindar_habitacio = (
            persona.unitat_de_convivencia("import_del_lloguer", period)
            <= llindar_lloguer_habitacio
        )

        llindar_correcte = (is_habitacio * per_sota_llindar_habitacio) + (
            logical_not(is_habitacio) * per_sota_llindar_global
        )

        return (
            edat_valida
            * titular_contracte
            * es_empadronat_a_catalunya
            * documentacio_valida
            * ingressos_valids
            * no_deute_lloguer
            * llindar_correcte
        )
