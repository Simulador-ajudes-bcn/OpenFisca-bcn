from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


def clauNombreDeMebres(membres):
    return select(
        [membres <= 3] + [membres == i for i in range(4, 10)] + [membres >= 10],
        ["3"] + [str(i) for i in range(4, 10)] + ["10"],
    )


class RG_03_00(Variable):
    value_type = bool
    unit = "currency"
    entity = UnitatDeConvivencia
    definition_period = MONTH
    label = "Prestació per a famílies amb infants"

    def formula(unitatDeConvivencia, period, parameters):
        n_members = unitatDeConvivencia.members.count
        discapacitats = unitatDeConvivencia.members("grau_discapacitat", period) >= 33
        are_dicapacitats = unitatDeConvivencia.any(discapacitats)
        if are_dicapacitats:
            n_members += 1
        tipus_monoparental = unitatDeConvivencia.simulation.persona.familia(
            "tipus_familia_monoparental", period
        )
        es_monoparental = tipus_monoparental != tipus_monoparental.possible_values.nop
        if any(es_monoparental):
            n_members += 1
            n_members = min(n_members, 4)

        tipus_document_identitat = unitatDeConvivencia.members(
            "tipus_document_identitat", period
        )
        has_dni = (
            tipus_document_identitat == tipus_document_identitat.possible_values.DNI
        )
        has_tie = (
            tipus_document_identitat == tipus_document_identitat.possible_values.tie
        )
        valid_documents = unitatDeConvivencia.any(has_dni + has_tie)

        empadronament_valid = unitatDeConvivencia.any(
            unitatDeConvivencia.members("es_empadronada_a_catalunya", period)
        )

        current_params = parameters(period).benefits.RG0300.llindars_ingressos.llindar
        llindar = current_params[str(clauNombreDeMebres(n_members))]
        ingressos_totals = unitatDeConvivencia.members(
            "ingressos_bruts", period.last_year
        ).sum()
        ingressos_valids = ingressos_totals < llindar

        is_pregnant = unitatDeConvivencia("is_pregnant", period)
        return is_pregnant * valid_documents * empadronament_valid * ingressos_valids
