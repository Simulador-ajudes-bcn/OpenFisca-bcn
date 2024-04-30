from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class TA_06_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Targeta de transport públic per a menors de 30 anys. T-Jove"

    def formula(persona, period, parameters):
        major_16 = persona("edat", period) >= 16
        menor_30 = persona("edat", period) < 30

        es_atm = persona("municipi_atm", period)

        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_DNI = (
                tipus_document_identitat == tipus_document_identitat.possible_values.DNI
        )
        has_tie = (
                tipus_document_identitat == tipus_document_identitat.possible_values.tie
        )
        has_passaport = (
                tipus_document_identitat == tipus_document_identitat.possible_values.passaport
        )
        documentacio_valida = has_DNI + has_tie + has_passaport

        return documentacio_valida * es_atm * major_16 * menor_30
