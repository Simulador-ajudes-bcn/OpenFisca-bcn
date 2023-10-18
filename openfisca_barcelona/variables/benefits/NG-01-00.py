from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class NG_01_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Títol de família nombrosa"

    def formula(persona, period, parameters):
        es_familia_nombrosa = persona.familia("es_familia_nombrosa", period)
        return es_familia_nombrosa
