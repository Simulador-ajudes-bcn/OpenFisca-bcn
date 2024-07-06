from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class EstudisPropers(Enum):
    batxillerat = "batxillerat"
    fp = "fp"
    cfp = "cfp"
    curs = "curs"
    art = "art"
    esports = "esports"
    religio = "religio"
    idiomes = "idiomes"
    universitari = "universitari"
    estudisprevists = "estudisprevists"
    noestudisprevists = "noestudisprevists"


class estudis_propers(Variable):
    value_type = Enum
    possible_values = EstudisPropers
    default_value = EstudisPropers.noestudisprevists
    entity = Persona
    label = "next studies"
    definition_period = MONTH


class EstudisNecessitatEspecifica(Enum):
    no_necessitat = "no_necessitat"
    altes_capacitats = "altes_capacitats"
    transtorns_conducta = "transtorns_conducta"
    transtorns_comunicacio = "transtorns_comunicacio"
    transtorns_autista = "transtorns_autista"


class estudis_necessitat_especifica(Variable):
    value_type = Enum
    possible_values = EstudisNecessitatEspecifica
    default_value = EstudisNecessitatEspecifica.no_necessitat
    entity = Persona
    label = "requirements for studies"
    definition_period = MONTH


class EstudisActuals(Enum):
    batxillerat = "batxillerat"
    cfgb = "cfgb"
    cfg = "cfg"
    art = "art"
    transicio_adulta = "transicio_adulta"
    altres_fp = "altres_fp"
    no_curs = "no_curs"


class estudis_actuals(Variable):
    value_type = Enum
    possible_values = EstudisActuals
    default_value = EstudisActuals.no_curs
    entity = Persona
    label = "requirements for studies"
    definition_period = MONTH
