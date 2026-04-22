from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.demographics import TipusCustodia
from numpy.ma import logical_not


class sols_una_persona_no_dependent_no_descent(Variable):
    value_type = bool
    entity = Familia
    definition_period = MONTH

    def formula(familia, period, parameters):
        situacio_laboral = familia.members("situacio_laboral", period)
        any_estudiant = familia.any(
            familia.members("situacio_laboral", period)
            == situacio_laboral.possible_values.estudiant
        )
        tipus_custodia_value = familia("tipus_custodia", period)
        tipus_custodia = (tipus_custodia_value == TipusCustodia.total) + (
            any_estudiant * tipus_custodia_value == TipusCustodia.cap
        )
        valid_sustentadors = (
            familia.nb_persons(Familia.SUSTENTADOR_I_CUSTODIA)
            + familia.nb_persons(Familia.SUSTENTADOR)
            == 1
        )

        custodia_valid = tipus_custodia * valid_sustentadors

        # I add this as we think es_dependent_familia_nombrosa_o_monoparental is given
        # good results for people count as "menor". So to find which persons are not
        # dependent in families, we can try to find which are not "menor". This solves
        # a family with an student with less than 21 and a parent;  sols_un_sustentador
        # rule does not take into account the student, as they are not less than 18
        # years old.

        dependent = familia.members(
            "es_dependent_familia_nombrosa_o_monoparental", period
        )
        es_descendent = familia.members.has_role(Origen.DESCENDENT)
        persones_dependents_descendents = dependent * es_descendent

        # La edad máxima general de los hijos para que una familia sea considerada
        # monoparental es menor de 21 años . Sin embargo, este límite se amplía hasta
        # los 25 años inclusive (menores de 26) si los hijos están estudiando,
        # dependen económicamente del progenitor y conviven con él .
        persones_dependents_descendents_menors = persones_dependents_descendents * (
            (familia.members("edat", period) < 21)
            + (familia.members("edat", period) < 26 + any_estudiant)
        )
        num_dependents = persones_dependents_descendents_menors.sum()

        num_no_dependent = logical_not(persones_dependents_descendents).sum()
        return custodia_valid * (num_no_dependent == 1) * num_dependents


class NG_02_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Títol de família monoparental"

    def formula(persona, period, parameters):
        # Només un adult
        es_monoparental = persona.familia(
            "sols_una_persona_no_dependent_no_descent", period
        )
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

        no_empadronat_a_estat_espanyol = (
            persona("municipi_empadronament", period) != b"no_empadronat_a_esp"
        )
        no_empadronat_a_espanya = (
            persona("municipi_empadronament", period) != b"empadronat_a_esp"
        )
        empadronat_a_catalunya = (
            no_empadronat_a_espanya * no_empadronat_a_estat_espanyol
        )

        tipus_custodia_value = persona.familia("tipus_custodia", period)
        tipus_custodia_total = (tipus_custodia_value == TipusCustodia.total) + (
            tipus_custodia_value == TipusCustodia.cap
        )

        return (
            documentacio_valida
            * es_monoparental
            * fills_menors
            * empadronat_a_catalunya
            * tipus_custodia_total
        )
