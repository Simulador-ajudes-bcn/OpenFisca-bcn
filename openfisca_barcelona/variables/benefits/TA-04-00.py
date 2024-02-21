from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class TA_04_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Servei públic de Transport Especial per a persones amb discapacitat"

    def formula(persona, period, parameters):
        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_DNI = (
                tipus_document_identitat == tipus_document_identitat.possible_values.DNI
        )
        has_tie = (
                tipus_document_identitat == tipus_document_identitat.possible_values.tie
        )
        docs_valids = has_tie + has_DNI
        empadronat_valid = persona("municipi_empadronament", period) == b"barcelona"
        mobilitat_reduida = persona("mobilitat_reduida", period)
        return empadronat_valid * docs_valids * mobilitat_reduida
