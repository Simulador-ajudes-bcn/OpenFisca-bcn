from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from numpy import logical_not
from openfisca_barcelona.variables.studies import Estudis


class EA_06_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Subvencions a infants i joves entre 6 i 17 anys per a les activitats extraescolars esportives de la ciutat de Barcelona"

    def formula(persona, period, parameters):
        return persona("EA_05_06", period)
