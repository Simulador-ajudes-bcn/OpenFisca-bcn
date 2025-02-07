# -*- coding: utf-8 -*-
# Import from openfisca-core the common python objects used to code the legislation in OpenFisca
from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class RE_05_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Complement de suport a l’ocupació"

    def formula(persona, period, parameters):
        compleix_base = persona("compleix_RE_0x_00", period)
        return compleix_base
