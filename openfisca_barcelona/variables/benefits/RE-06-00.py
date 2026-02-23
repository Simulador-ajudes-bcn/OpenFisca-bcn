# -*- coding: utf-8 -*-
# Import from openfisca-core the common python objects used to code the legislation in OpenFisca

from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.demographics import (
    SituacionsLaborals,
)
from openfisca_barcelona.variables.housing import RelacioHabitatge


class RE_06_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Complement de pensió no contributiva per a persones que viuen de lloguer"

    def formula(persona, period, parameters):
        is_major_17 = persona("edat", period) > 17
        is_menor_65 = persona("edat", period) < 65
        is_between_17_65 = is_major_17 * is_menor_65
        grau_discapacitat = persona("grau_discapacitat", period)
        discapacitat_valida = grau_discapacitat >= 65

        is_major_64 = persona("edat", period) > 64

        situacio_laboral = persona("situacio_laboral", period)
        situacio_laboral_jubilacio_no_contributiva = (
            situacio_laboral == SituacionsLaborals.jubilacio_no_contributiva
        )
        situacio_laboral_pensio_no_contributiva_invalidesa = (
            situacio_laboral == SituacionsLaborals.pensio_no_contributiva_invalidesa
        )

        situacio_valida = (
            is_between_17_65
            * discapacitat_valida
            * situacio_laboral_pensio_no_contributiva_invalidesa
        ) + (is_major_64 * situacio_laboral_jubilacio_no_contributiva)

        es_titular_lloguer = persona("titular_contracte_de_lloguer", period)

        habitatge = persona.unitat_de_convivencia("relacio_habitatge", period)
        viu_de_lloguer = (
            (habitatge == RelacioHabitatge.llogater)
            + (habitatge == RelacioHabitatge.cessio)
            + (habitatge == RelacioHabitatge.lloguer_habitacio)
            + (habitatge == RelacioHabitatge.cessio_habitacio)
        )

        no_relacio_de_parentiu_amb_el_propietari = (
            persona.unitat_de_convivencia(
                "relacio_de_parentiu_amb_el_propietari", period
            )
            == False
        )
        residencia_legal = persona("resideix_a_espanya", period)

        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_DNI = (
            tipus_document_identitat == tipus_document_identitat.possible_values.DNI
        )
        has_tie = (
            tipus_document_identitat == tipus_document_identitat.possible_values.tie
        )
        documentacio_valida = has_DNI + has_tie

        return (
            situacio_valida
            * es_titular_lloguer
            * viu_de_lloguer
            * no_relacio_de_parentiu_amb_el_propietari
            * residencia_legal
            * documentacio_valida
        )
