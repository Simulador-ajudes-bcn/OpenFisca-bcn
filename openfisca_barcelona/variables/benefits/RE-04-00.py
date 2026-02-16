# -*- coding: utf-8 -*-

from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.demographics import (
    SituacionsLaborals,
    TipusRelacions,
)
from numpy.ma import logical_not
from openfisca_barcelona.variables.environment import TempsPrestacioEsgotada


class compleix_RE_0x_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        residencia_legal = persona("resideix_a_espanya", period)
        tipus_document_identitat = persona("tipus_document_identitat", period)
        documentacio_necessaria = (
            (tipus_document_identitat == tipus_document_identitat.possible_values.DNI)
            + (tipus_document_identitat == tipus_document_identitat.possible_values.NIE)
            + (tipus_document_identitat == tipus_document_identitat.possible_values.tie)
            + (
                tipus_document_identitat
                == tipus_document_identitat.possible_values.passaport
            )
        )

        # A la fitxa hi ha una taula. Aquesta taula marca la multiplicació del llindar segons
        # en nombre de persones. Hem decidit fer el contrari, que és dividir el totar d'ingressos
        # entre aquest nombre de persones. Cracks!
        TOPALL_MENSUAL = 915.75
        ingressos_mensuals_totals = (
            persona.familia.sum(
                persona.familia.members("ingressos_bruts_ultims_dos_mesos", period)
            )
            / 2
        )
        ingressos_mensuals = ingressos_mensuals_totals / persona.familia.members.count
        ingressos = ingressos_mensuals < TOPALL_MENSUAL

        existeix_conyugue = (
            len(persona.familia.members.has_role(Familia.SUSTENTADOR_I_CUSTODIA)) == 2
        )
        is_infant_acollit = (
            persona("relacio_parentiu", period) == TipusRelacions.infant_acollit
        )
        existeix_infant_acollit = persona.familia.any(is_infant_acollit)
        discapacitats = persona.familia.members("grau_discapacitat", period)
        existeix_algun_discapacitat = persona.familia.any(discapacitats)
        is_fill = (persona("relacio_parentiu", period) == TipusRelacions.fill) + (
            persona("relacio_parentiu", period) == TipusRelacions.fill
        )
        is_menor_26 = persona("edat", period) < 26
        is_valid_fill = is_fill * is_menor_26
        amb_responsabilitat = (
            existeix_conyugue
            + existeix_infant_acollit
            + existeix_algun_discapacitat
            + is_valid_fill
        )
        sense_responsabilitat = persona.familia.members.count == 1

        return (
            residencia_legal
            * documentacio_necessaria
            * ingressos
            * (sense_responsabilitat + amb_responsabilitat)
        )


class RE_04_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Subsidi de desocupació per esgotament de la prestació contributiva"

    def formula(persona, period, parameters):
        compleix_base = persona("compleix_RE_0x_00", period)

        sense_responsabilitat = persona.familia.members.count == 1

        aturat = persona("situacio_laboral", period) == SituacionsLaborals.aturat
        inscrit_com_a_demandant_docupacio = persona(
            "inscrit_com_a_demandant_docupacio", period
        )
        no_gaudeix_prestacio = logical_not(
            persona("gaudeix_de_prestacio_contributiva_o_subsidi_desocupacio", period)
        )
        ha_esgotat_prestacio_menys_6_mesos = persona(
            "esgotat_prestacio_contributiva", period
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
        sense_responsabilitat_compleix_durada = sense_responsabilitat * (
            durada_prestacio_valida_menor_45 + durada_prestacio_valida_major_44
        )
        amb_responsabilitat = logical_not(sense_responsabilitat)
        compleix_edat = sense_responsabilitat_compleix_durada + amb_responsabilitat

        return (
            compleix_base
            * aturat
            * inscrit_com_a_demandant_docupacio
            * no_gaudeix_prestacio
            * ha_esgotat_prestacio_menys_6_mesos
            * compleix_edat
        )
