from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class Estudis(Enum):
    batxillerat = "batxillerat"
    educacio_especial = "educacio_especial"
    curs = "curs"
    art = "art"
    esports = "esports"
    religio = "religio"
    idiomes = "idiomes"
    universitari = "universitari"
    estudisprevists = "estudisprevists"
    transicio_adulta = "transicio_adulta"

    fp_basic = "fp_basic"
    cfp = "cfp"
    cfgb = "cfgb"
    altres_fp = "altres_fp"
    cfg = "cfg"

    noestudisprevists = "noestudisprevists"
    no_curs = "no_curs"


class estudis_propers(Variable):
    value_type = Enum
    possible_values = Estudis
    default_value = Estudis.noestudisprevists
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


class estudis_actuals(Variable):
    value_type = Enum
    possible_values = Estudis
    default_value = Estudis.no_curs
    entity = Persona
    label = "requirements for studies"
    definition_period = MONTH
