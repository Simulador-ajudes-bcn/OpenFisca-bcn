from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class TempsPrestacioEsgotada(Enum):
    entre_4_i_12m = "entre_4_i_12m"
    m12_o_mes = "m12_o_mes"
    cap_anteriors = "cap_anteriors"


class grau_discapacitat(Variable):
    value_type = int
    entity = Persona
    definition_period = MONTH
    label = "User's grade of disability"
    set_input = set_input_dispatch_by_period
    default_value = 0


class mobilitat_reduida(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Exceed the scale of reduced mobility"
    set_input = set_input_dispatch_by_period
    default_value = False


class ha_esgotat_prestacio_de_desocupacio(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "The user is not receiving any benefit for not having a job"
    set_input = set_input_dispatch_by_period
    default_value = False


class gaudeix_de_prestacio_contributiva_o_subsidi_desocupacio(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "The user is receiving a benefit for not having a job"
    set_input = set_input_dispatch_by_period
    default_value = False


class esgotat_prestacio_contributiva(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    set_input = set_input_dispatch_by_period
    default_value = False


class duracio_prestacio_esgotada(Variable):
    value_type = Enum
    possible_values = TempsPrestacioEsgotada
    default_value = TempsPrestacioEsgotada.cap_anteriors
    entity = Persona
    definition_period = MONTH
    set_input = set_input_dispatch_by_period


class inscrit_com_a_demandant_docupacio_mes_de_12_mesos(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "The user has been searching for a job at least 12 months"
    set_input = set_input_dispatch_by_period
    default_value = False


class inscrit_com_a_demandant_docupacio(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "The user has been searching for a job at least 12 months"
    set_input = set_input_dispatch_by_period
    default_value = False


class percep_prestacions_incompatibles_amb_la_feina(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "The user has some benefit that does not let her work"
    set_input = set_input_dispatch_by_period
    default_value = False


class beneficiari_ajuts_per_violencia_de_genere(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "The user has a violence of genre  benefit"
    set_input = set_input_dispatch_by_period
    default_value = False
