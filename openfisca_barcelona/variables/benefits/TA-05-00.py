from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


class TA_05_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Targeta de transport públic per a membres de famílies monoparentals i famílies nombroses"

    def formula(persona, period, parameters):
        te_dret_a_fn = persona("NG_01_00", period)
        te_dret_a_fm = persona("NG_02_00", period)

        tipus_monoparental = persona.familia("tipus_familia_monoparental", period)
        es_monoparental = tipus_monoparental != tipus_monoparental.possible_values.nop

        es_familia_nombrosa = persona.unitat_de_convivencia.members(
            "te_carnet_familia_nombrosa", period
        )
        major_16 = persona("edat", period) >= 16
        menor_29 = persona("edat", period) < 16

        return (te_dret_a_fn + te_dret_a_fm) + ((es_monoparental + es_familia_nombrosa) * major_16 * menor_29)
