from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from numpy.ma import logical_not


class EE_01_00(Variable):
    value_type = bool
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Bo cultural jove"

    def formula(persona, period, parameters):
        edat_18 = persona("edat", period) == 18
        edat_17 = persona("edat", period) == 17
        es_empadronat_a_esp = (
            persona("municipi_empadronament", period) != b"no_empadronat_a_esp"
        )
        tipus_document_identitat = persona("tipus_document_identitat", period)
        is_passport = (
            tipus_document_identitat
            == tipus_document_identitat.possible_values.passaport
        )
        is_altres = (
            tipus_document_identitat == tipus_document_identitat.possible_values.altres
        )
        documentacio_valida = logical_not(is_altres + is_passport)
        return (edat_18 + edat_17) * es_empadronat_a_esp * documentacio_valida
