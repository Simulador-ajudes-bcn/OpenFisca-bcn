# -*- coding: utf-8 -*-
# Import from openfisca-core the common python objects used to code the legislation in OpenFisca
from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.demographics import (
    SituacionsLaborals,
    TipusRelacions,
)
from numpy.ma import logical_not
from openfisca_barcelona.variables.environment import TempsPrestacioEsgotada


class RE_05_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Complement de suport a l’ocupació"

    def formula(persona, period, parameters):
        compleix_base = persona("compleix_RE_0x_00", period)
        jornada_parcial = (
            persona("situacio_laboral", period)
            == SituacionsLaborals.treball_compte_daltri_jornada_parcial
        )
        jornada_complerta = (
            persona("situacio_laboral", period)
            == SituacionsLaborals.treball_compte_daltri_jornada_complerta
        )
        inscrit_com_a_demandant_docupacio = persona(
            "inscrit_com_a_demandant_docupacio", period
        )
        gaudeix_prestacio = persona(
            "gaudeix_de_prestacio_contributiva_o_subsidi_desocupacio", period
        )

        edat = persona("edat", period)
        major_44 = edat > 44
        menor_45 = logical_not(major_44)

        durada_prestacio_valida_major_44 = major_44 * logical_not(
            persona("duracio_prestacio_esgotada", period)
            == TempsPrestacioEsgotada.cap_anteriors
        )
        durada_prestacio_valida_menor_45 = menor_45 * (
            persona("duracio_prestacio_esgotada", period)
            == TempsPrestacioEsgotada.m12_o_mes
        )


        valid_parcial = (
            jornada_parcial
            * logical_not(gaudeix_prestacio)
            * (durada_prestacio_valida_menor_45 + durada_prestacio_valida_major_44)
        )
        valid_complerta = (jornada_complerta + jornada_parcial) * gaudeix_prestacio
        return (
            compleix_base
            * inscrit_com_a_demandant_docupacio
            * (valid_parcial + valid_complerta)
        )
