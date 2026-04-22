from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.demographics import TipusCustodia


class TA_05_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Targeta de transport públic (T-usual) per a membres de famílies monoparentals i famílies nombroses"

    def formula(persona, period, parameters):
        te_dret_a_fn = persona("NG_01_00", period)
        te_dret_a_fm = persona("NG_02_00", period)

        tipus_monoparental = persona.familia("tipus_familia_monoparental", period)
        es_monoparental = tipus_monoparental != tipus_monoparental.possible_values.nop

        tipus_custodia_value = persona.familia("tipus_custodia", period)
        tipus_custodia_total = tipus_custodia_value == TipusCustodia.total

        es_familia_nombrosa = persona.unitat_de_convivencia.members(
            "te_carnet_familia_nombrosa", period
        )

        es_atm = persona("municipi_atm", period)

        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_DNI = (
            tipus_document_identitat == tipus_document_identitat.possible_values.DNI
        )
        has_tie = (
            tipus_document_identitat == tipus_document_identitat.possible_values.tie
        )
        has_passaport = (
            tipus_document_identitat
            == tipus_document_identitat.possible_values.passaport
        )
        documentacio_valida = has_DNI + has_tie + has_passaport

        # S'afegeix la comprovacio:
        # (tipus_custodia_total + te_dret_a_fm)
        # Degut a la casuistica de persona adulta amb dos fills > 18 estudiant.
        return (
            documentacio_valida
            * es_atm
            * ((te_dret_a_fn + te_dret_a_fm) + (es_monoparental + es_familia_nombrosa))
            * (tipus_custodia_total + te_dret_a_fm)
        )
