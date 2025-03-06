from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class NE_02_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    default_value = False
    label = "Bo social tèrmic"

    def formula(persona, period, parameters):
        es_empadronat_a_barcelona = (
            persona("municipi_empadronament", period) == b"barcelona"
        )
        es_empadronat_a_catalunya = (
            persona("municipi_empadronament", period) == b"altres"
        )
        a_catalunya = es_empadronat_a_catalunya + es_empadronat_a_barcelona
        # te_bo_social_electric = persona.familia.any("NE_01_00", period)
        existeix_bo_social_electric = any(persona("NE_01_00", period))
        titular_gas = persona("titular_contracte_de_gas", period)
        # return a_catalunya * te_bo_social_electric * titular_gas
        return a_catalunya * existeix_bo_social_electric * titular_gas
