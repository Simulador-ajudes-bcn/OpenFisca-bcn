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
        es_jubilat_o_viudetat = (
            persona("situacio_laboral", period)
            == situacio_laboral.possible_values.jubilat
        ) + es_viudeatat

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

        edat_valida = menor_60 + es_jubilat_o_viudetat
        empadronat_valid = (
            persona("municipi_empadronament", period) == b"barcelona"
        ) + (persona("municipi_empadronament", period) == b"municipis_atm")
        ingressos_valids = (logical_not(es_viudeatat) * ingressos_valids_comuns) + (
            es_viudeatat * ingressos_valids_viudetat
        )

        return edat_valida * empadronat_valid * ingressos_valids
