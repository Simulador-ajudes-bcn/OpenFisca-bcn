from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from numpy.ma import logical_not


class NG_01_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Títol de família nombrosa"

    def formula(persona, period, parameters):
        es_familia_nombrosa = persona.familia("es_familia_nombrosa", period)

        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_altres = (
            tipus_document_identitat == tipus_document_identitat.possible_values.altres
        )
        has_passport = (
            tipus_document_identitat
            == tipus_document_identitat.possible_values.passaport
        )
        documentacio_valida = logical_not(has_altres + has_passport)
        es_empadronat_a_catalunya = persona("municipi_atm", period) + (
            persona("municipi_empadronament", period) == b"altres"
        )

        # assigna_nombrosa = documentacio_valida * es_familia_nombrosa * es_empadronat_a_catalunya
        # # per assignar ajuda a tothom
        # return assigna_nombrosa.any()

        return documentacio_valida * es_familia_nombrosa * es_empadronat_a_catalunya
