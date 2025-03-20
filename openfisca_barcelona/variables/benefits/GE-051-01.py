# Import from openfisca-core the common python objects used to code the legislation in OpenFisca
from openfisca_core.model_api import *

# Import the entities specifically defined for this tax and benefit system
from openfisca_barcelona.entities import *


class GE_051_01(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "GE_051_1 - RAI 1 - Ajuda discapacitats 33% o superior"

    def formula(persona, period, parameters):
        requeriments_generals = persona("GE_051", period)
        discapacitat_superior_al_33_percent = persona("grau_discapacitat", period) >= 33
        no_beneficiari_ajuts_per_violencia_de_genere = (
            persona("beneficiari_ajuts_per_violencia_de_genere", period) == False
        )
        ha_esgotat_prestacio_de_desocupacio = persona(
            "ha_esgotat_prestacio_de_desocupacio", period
        )
        inscrit_com_a_demandant_docupacio_mes_de_12_mesos = persona(
            "inscrit_com_a_demandant_docupacio_mes_de_12_mesos", period
        )

        compleix_els_requeriments = (
            requeriments_generals
            * discapacitat_superior_al_33_percent
            * no_beneficiari_ajuts_per_violencia_de_genere
            * ha_esgotat_prestacio_de_desocupacio
            * inscrit_com_a_demandant_docupacio_mes_de_12_mesos
        )

        import_ajuda = parameters(period).benefits.GE051.import_ajuda

        return where(compleix_els_requeriments, import_ajuda, 0)
