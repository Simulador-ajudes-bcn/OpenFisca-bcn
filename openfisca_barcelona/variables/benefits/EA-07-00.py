from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class EA_07_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Subvencions per activitats d’estiu durant el període de vacances escolars a la ciutat de Barcelona"

    def formula(persona, period, parameters):
        return persona("EA_05_06", period)
