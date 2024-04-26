from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from numpy.ma import logical_not


def clauNombreDeMebresIngressos(membres):
    return select(
        [
            membres == 1,
            membres == 2,
            membres == 3,
            membres == 4,
            membres == 5,
            membres >= 6,
        ],
        ["un", "dos", "tres", "quatre", "cinc", "sisomes"],
    )


class NE_03_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    default_value = False
    label = "Tarifa Social del Cànon de l'Aigua"

    def formula(persona, period, parameters):
        menor_60 = persona("edat", period) < 60

        situacio_laboral = persona("situacio_laboral", period)
        es_viudeatat = (
            persona("situacio_laboral", period)
            == situacio_laboral.possible_values.viudetat
        )
        es_jubilat = (
            persona("situacio_laboral", period)
            == situacio_laboral.possible_values.jubilat
        )
        es_jubilat_o_viudetat = es_jubilat + es_viudeatat

        nr_membres = persona.familia_fins_a_segon_grau.nb_persons()
        ingressos_valids_comuns = (
            persona("ingressos_bruts", period.last_year)
            < parameters(period).benefits.NE0300.taula_comuns[
                clauNombreDeMebresIngressos(nr_membres)
            ]
        )
        ingressos_valids_viudetat = (
            persona("ingressos_bruts", period.last_year)
            < parameters(period).benefits.NE0300.taula_viudetat[
                clauNombreDeMebresIngressos(nr_membres)
            ]
        )

        edat_valida = logical_not(menor_60 * es_jubilat_o_viudetat)
        empadronat_valid = persona("municipi_atm", period)
        ingressos_valids = (logical_not(es_viudeatat) * ingressos_valids_comuns) + (
            es_viudeatat * ingressos_valids_viudetat
        )

        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_altres = (
            tipus_document_identitat == tipus_document_identitat.possible_values.altres
        )
        has_passport = (
            tipus_document_identitat
            == tipus_document_identitat.possible_values.passaport
        )
        documentacio_valida = logical_not(has_altres + has_passport)
        titular_aigua = persona("titular_contracte_daigua", period)
        return titular_aigua * documentacio_valida * edat_valida * empadronat_valid * ingressos_valids
