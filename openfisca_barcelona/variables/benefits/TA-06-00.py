from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class TA_06_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Targeta de transport públic per a menors de 30 anys"

    def formula(persona, period, parameters):
        tipus_monoparental = persona.familia("tipus_familia_monoparental", period)
        es_monoparental = tipus_monoparental != tipus_monoparental.possible_values.nop

        es_familia_nombrosa = persona.unitat_de_convivencia.members(
            "te_carnet_familia_nombrosa", period
        )
        major_16 = persona("edat", period) >= 16
        menor_29 = persona("edat", period) < 16

        return (es_monoparental + es_familia_nombrosa) * major_16 * menor_29
