# -*- coding: utf-8 -*-

# This file defines the variables of our legislation.
# A variable is property of a person, or an entity (e.g. a familia).
# See https://doc.openfisca.fr/variables.html

# Import from openfisca-core the common python objects used to code the legislation in OpenFisca
from openfisca_core.model_api import *

# Import the entities specifically defined for this tax and benefit system
from openfisca_barcelona.entities import *


class ciutat_empadronament(Variable):
    value_type = str
    entity = Persona
    definition_period = MONTH
    label = "City Where the user is censed"
    set_input = set_input_dispatch_by_period


class empadronat_a_la_ciutat_de_barcelona(Variable):
    value_type = str
    entity = Persona
    definition_period = MONTH
    label = "The user is censed in Barcelona city"
    set_input = set_input_dispatch_by_period

    def formula(persona, period, parameters):
        return persona("ciutat_empadronament", period) == b"Barcelona"


class anys_empadronat_a_barcelona(Variable):
    value_type = int
    entity = Persona
    definition_period = MONTH
    label = "how many years have this person been living in barcelona"


class titular_contracte_de_lloguer(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "is the user who rents the house"


class titular_hipoteca(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "is the user who owns the house and has a mortage"


class RelacioHabitatge(Enum):
    llogater = "llogater"
    propietari = "propietari"
    propietari_hipoteca = "propietari_hipoteca"
    no_en_te = "no_en_te"
    cessio = "cessio"
    lloguer_habitacio = "lloguer_habitacio"
    cessio_habitacio = "cessio_habitacio"
    altres = "altres"


class relacio_habitatge(Variable):
    value_type = Enum
    possible_values = RelacioHabitatge
    default_value = RelacioHabitatge.altres
    entity = UnitatDeConvivencia
    label = "housing situation"
    definition_period = MONTH
