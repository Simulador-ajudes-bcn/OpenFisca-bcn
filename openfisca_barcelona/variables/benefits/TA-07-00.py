from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.vehicle import TipusVehicle


class TA_07_00(Variable):
    value_type = bool
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Bonificacions de l'Impost sobre Vehicles de Tracció Mecànica (IVTM) a la ciutat de Barcelona"

    def formula(persona, period, parameters):
        empadronament = persona("municipi_empadronament", period)
        empadronat_barcelona = empadronament == b"barcelona"
        tipus_vehicle = persona("tipus_vehicle", period)
        vehicle_valid = (tipus_vehicle != TipusVehicle.cap) * (
            tipus_vehicle != TipusVehicle.no_vehicle
        )
        return empadronat_barcelona * vehicle_valid
