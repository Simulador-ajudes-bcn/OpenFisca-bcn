from openfisca_core.model_api import *

# Import the entities specifically defined for this tax and benefit system
from openfisca_barcelona.entities import *
import numpy as np


class codi_postal_habitatge(Variable):
    value_type = str
    max_length = 5
    entity = UnitatDeConvivencia
    definition_period = MONTH
    label = "Postal code where family lives"
    set_input = set_input_dispatch_by_period


class municipi_empadronament(Variable):
    value_type = str
    max_length = 20
    entity = Persona
    definition_period = MONTH
    label = "City or town where family lives"
    set_input = set_input_dispatch_by_period


class municipi_atm(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Is this person living in an ATM town"
    set_input = set_input_dispatch_by_period
    default_value = False


class porta_dos_anys_o_mes_empadronat_a_catalunya(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Has this person been living in Catalunya for more than 2 years"
    set_input = set_input_dispatch_by_period
    default_value = False


class resideix_a_espanya(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        return persona("municipi_empadronament", period) != b"no_empadronat_a_esp"
