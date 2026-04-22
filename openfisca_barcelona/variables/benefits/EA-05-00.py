from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class EA_05_06(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_dni = (
            tipus_document_identitat == tipus_document_identitat.possible_values.DNI
        )
        has_tie = (
            tipus_document_identitat == tipus_document_identitat.possible_values.tie
        )
        has_passaport = (
            tipus_document_identitat
            == tipus_document_identitat.possible_values.passaport
        )
        documents_valids = has_dni + has_tie + has_passaport

        es_empadronat_a_barcelona = (
            persona("municipi_empadronament", period) == b"barcelona"
        )
        tots_empadronats_a_barcelona = es_empadronat_a_barcelona.all()
        eso_a_barcelona = persona("es_escolaritzat_entre_P3_i_4rt_ESO", period)
        tipus_necessitat_especifica = persona("estudis_necessitat_especifica", period)
        te_necessitat_especial = (
            tipus_necessitat_especifica
            != tipus_necessitat_especifica.possible_values.no_necessitat
        )
        empadronament_valid = tots_empadronats_a_barcelona + (
            eso_a_barcelona * te_necessitat_especial
        )

        edat = persona("edat", period)
        major_6 = edat >= 6
        menor_17 = edat <= 17
        menor_19 = edat <= 19

        tipus_monoparental = persona.familia("tipus_familia_monoparental", period)
        es_monoparental = tipus_monoparental != tipus_monoparental.possible_values.nop
        ingressos_familia = persona.familia("familia_ingressos_bruts", period.last_year)
        discapacitat_superior_al_33_percent = persona("grau_discapacitat", period) >= 33
        n_discapacitats = discapacitat_superior_al_33_percent.sum()
        maxim_ingressos = persona.familia.members.count * 10000
        maxim_ingressos += 10000 if es_monoparental.all() else 0
        maxim_ingressos += 10000 * n_discapacitats
        ingressos_valids = ingressos_familia < maxim_ingressos
        edat_valida = (major_6 * menor_17) + (
            major_6 * menor_19 * discapacitat_superior_al_33_percent
        )

        return documents_valids * empadronament_valid * edat_valida * ingressos_valids


class EA_05_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Subvencions a infants i joves entre 6 i 17 anys per a les activitats extraescolars artístiques, culturals, científiques i tecnològiques de la ciutat de Barcelona"

    def formula(persona, period, parameters):
        return persona("EA_05_06", period)
