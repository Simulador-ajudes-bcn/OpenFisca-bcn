# -*- coding: utf-8 -*-

# This file defines the variables of our legislation.
# A variable is property of a person, or an entity (e.g. a familia).
# See https://doc.openfisca.fr/variables.html

# Import from openfisca-core the common python objects used to code the legislation in OpenFisca
from openfisca_core.model_api import *

# Import the entities specifically defined for this tax and benefit system
from openfisca_barcelona.entities import *
import numpy as np


class edat(Variable):
    value_type = int
    entity = Persona
    definition_period = MONTH
    label = "Person's age (in years)"


class SituacionsLaborals(Enum):
    estudiant = "estudiant"
    aturat = "Aturat"
    altres = "altres"
    treball_compte_daltri_jornada_complerta = "treball_compte_daltri_jornada_complerta"
    treball_compte_daltri_jornada_parcial = "treball_compte_daltri_jornada_parcial"
    treball_compte_propi = "treball_compte_propi"
    jubilacio_contributiva = "jubilacio_contributiva"
    jubilacio_no_contributiva = "jubilacio_no_contributiva"
    pensio_viudetat = "pensio_viudetat"
    pensio_orfandat = "pensio_orfandat"
    incapacitat_permanent_invalidesa = "incapacitat_permanent_invalidesa"
    pensio_no_contributiva_invalidesa = "pensio_no_contributiva_invalidesa"
    sovi = "sovi"
    # deprecated
    tasques_de_la_llar = "tasques_de_la_llar"
    viudetat = "viudetat"
    jubilat = "jubilat"


class situacio_laboral(Variable):
    value_type = Enum
    possible_values = SituacionsLaborals
    default_value = SituacionsLaborals.altres
    entity = Persona
    label = "labor situation"
    definition_period = MONTH


class TipusDocumentIdentitat(Enum):
    DNI = "DNI"
    NIE = "NIE"
    tie = "tie"
    passaport = "passaport"
    sense_documents = "sense_documents"
    registre_ciutadans = "registre_ciutadans"
    familiar_ue = "familiar_ue"
    altres = "altres"
    especial = "especial"


class tipus_document_identitat(Variable):
    value_type = Enum
    possible_values = TipusDocumentIdentitat
    entity = Persona
    label = "ID document type"
    definition_period = MONTH
    default_value = TipusDocumentIdentitat.altres


class TipusRelacions(Enum):
    parella = "parella"
    fill = "fill"
    fillastre = "fillastre"
    net = "net"
    infant_acollit = "infant_acollit"
    pare = "pare"
    avi = "avi"
    sogre = "sogre"
    germa = "germa"
    cunyat = "cunyat"
    gendre = "gendre"
    altres = "altres"
    cap = "cap"


class relacio_parentiu(Variable):
    value_type = Enum
    possible_values = TipusRelacions
    entity = Persona
    label = "Tipus relacio"
    definition_period = MONTH
    default_value = TipusRelacions.cap


class TipusFamiliaNombrosa(Enum):
    nop = "no"
    general = "general"
    especial = "especial"


class TipusFamiliaMonoparental(Enum):
    __order__ = "nop general especial"
    nop = "no"
    general = "general"
    especial = "especial"


class tipus_familia_monoparental(Variable):
    value_type = Enum
    possible_values = TipusFamiliaMonoparental
    default_value = TipusFamiliaMonoparental.nop
    entity = Familia
    definition_period = MONTH
    set_input = set_input_dispatch_by_period
    label = "Type of monoparental family certification"


class TipusCustodia(Enum):
    cap = "cap"
    total = "total"  # Total a la unitat familiar
    compartida = (
        "compartida"  # Compartida amb "altra unitat familiar d'algun altre lloc"
    )


class tipus_custodia(Variable):
    value_type = Enum
    possible_values = TipusCustodia
    default_value = TipusCustodia.cap
    entity = Familia
    definition_period = MONTH
    label = "The type of relation child between child and it's maintainers"
    set_input = set_input_dispatch_by_period


class Sexe(Enum):
    home = "home"
    dona = "dona"


class sexe(Variable):
    value_type = Enum
    possible_values = Sexe
    default_value = Sexe.dona
    entity = Persona
    definition_period = MONTH
    label = "Gender"
    set_input = set_input_dispatch_by_period


class alta_ss_12_mesos(Variable):
    value_type = bool
    entity = Persona
    label = "Alta a la SS durant 12 mesos"
    definition_period = MONTH


class vida_independent(Variable):
    value_type = int
    entity = Persona
    label = "Anys de vida independent"
    definition_period = MONTH


class prove_de_centre_tutelat(Variable):
    value_type = bool
    entity = Persona
    label = "From minor age center"
    definition_period = MONTH


class tinc_alguna_propietat_a_part_habitatge_habitual(Variable):
    value_type = bool
    entity = UnitatDeConvivencia
    definition_period = MONTH


class codi_postal_empadronament(Variable):
    value_type = str
    max_length = 5
    entity = Persona
    definition_period = MONTH
    label = "Postal code where the person lives"
    set_input = set_input_dispatch_by_period
