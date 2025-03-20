from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class TipusVehicle(Enum):
    zero_emissions = "zero_emissions"
    electric = "electric"
    eco = "eco"
    biogas = "biogas"
    hibrid = "hibrid"
    historic = "historic"
    no_vehicle = "no_vehicle"
    cap = "cap"


class tipus_vehicle(Variable):
    value_type = Enum
    possible_values = TipusVehicle
    entity = Persona
    label = "ID document type"
    definition_period = MONTH
    default_value = TipusVehicle.cap
