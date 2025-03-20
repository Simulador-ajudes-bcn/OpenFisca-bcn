from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class es_persona_titular_empadronada_habitatge(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        temps_empadronat_a_lhabitatge = persona(
            "temps_empadronat_habitatge_actual", period
        )
        empadronat_a_lhabitatge = (
            temps_empadronat_a_lhabitatge
            != temps_empadronat_a_lhabitatge.possible_values.no_empadronat
        )
        es_titular = (
            persona("titular_contracte_de_lloguer", period)
            + persona("titular_hipoteca", period)
            + persona("titular_habitatge", period)
        )
        return empadronat_a_lhabitatge * es_titular
