from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.demographics import TipusCustodia
from numpy.ma import logical_not


class sols_un_sustentador(Variable):
    value_type = bool
    entity = Familia
    definition_period = MONTH

    def formula(familia, period, parameters):
        tipus_custodia_value = familia("tipus_custodia", period)
        tipus_custodia = tipus_custodia_value == TipusCustodia.total
        valid_sustentadors = (
            familia.nb_persons(Familia.SUSTENTADOR_I_CUSTODIA)
            + familia.nb_persons(Familia.SUSTENTADOR)
            == 1
        )
        menors = familia.nb_persons(Familia.MENOR)
        return tipus_custodia * valid_sustentadors * menors


class NG_02_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Títol de família monoparental"

    def formula(persona, period, parameters):
        # Només un adult
        es_monoparental = persona.familia("sols_un_sustentador", period)
        # Si un fill i no adult, què?
        fills_menors = persona.familia.members(
            "es_dependent_familia_nombrosa_o_monoparental", period
        ).any()
        # es_primer_adult = persona.has_role(Familia.PRIMER_ADULT)

        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_altres = (
            tipus_document_identitat == tipus_document_identitat.possible_values.altres
        )
        has_passport = (
            tipus_document_identitat
            == tipus_document_identitat.possible_values.passaport
        )
        documentacio_valida = logical_not(has_altres + has_passport)

        return documentacio_valida * es_monoparental * fills_menors
