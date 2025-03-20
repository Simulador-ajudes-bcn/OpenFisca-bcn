# -*- coding: utf-8 -*-

# This file defines the variables of our legislation.
# A variable is property of a person, or an entity (e.g. a familia).
# See https://doc.openfisca.fr/variables.html

# Import from openfisca-core the common python objects used to code the legislation in OpenFisca
from openfisca_core.model_api import *

# Import the entities specifically defined for this tax and benefit system
from openfisca_barcelona.entities import *


class anys_empadronat_a_barcelona(Variable):
    value_type = int
    entity = Persona
    definition_period = MONTH
    label = "how many years have this person been living in barcelona"


class anys_empadronat_a_catalunya(Variable):
    value_type = int
    entity = Persona
    definition_period = MONTH
    label = "how many years have this person been living in catalunya"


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


class titular_habitatge(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "is the user who owns the house"


class titular_contracte_de_llum(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "is the user who owns the energy contract"


class titular_contracte_daigua(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "is the user who owns the water contract"


class titular_contracte_de_gas(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "is the user who owns the gas contract"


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


class ingressos_bruts_persones_no_unitat_familiar(Variable):
    value_type = float
    entity = UnitatDeConvivencia
    definition_period = YEAR


class discapacitat_persones_no_unitat_familiar(Variable):
    value_type = bool
    entity = UnitatDeConvivencia
    definition_period = MONTH


class es_empadronada_a_catalunya(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = ""

    def formula(persona, period):
        es_empadronada_a_barcelona = (
            persona("municipi_empadronament", period) == b"barcelona"
        )
        es_empadronada_a_catalunya = (
            persona("municipi_empadronament", period) == b"altres"
        )
        es_empadronada_a_municipi_integrat_atm = persona("municipi_atm", period)
        return (
            es_empadronada_a_municipi_integrat_atm
            + es_empadronada_a_catalunya
            + es_empadronada_a_barcelona
        )


class is_pregnant(Variable):
    value_type = bool
    entity = UnitatDeConvivencia
    definition_period = MONTH
