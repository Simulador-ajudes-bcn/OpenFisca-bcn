from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


def clauPersonesCarrec_NA_02_00(valor):
    if valor > 3:
        return None
    return select(
        [valor == 0, valor == 1, valor == 2, valor == 3],
        [
            "zero_persones_carrec",
            "una_persona_carrec",
            "dues_persones_carrec",
            "tres_persones_carrec",
        ],
    )


def clauPersonesDiscapacitades_NA_02_00(persones_carrec, valor):
    if persones_carrec > 3 or (persones_carrec == 3 and valor > 1):
        return None
    return select(
        [valor == 0, valor == 1, valor == 2],
        ["zero_discapacitada", "una_discapacitada", "dues_discapacitades"],
    )


class NA_02_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Programa Respir Plus"

    def formula(persona, period, parameters):
        grau_dependencia = persona("grau_dependencia", period)
        edat = persona("edat", period)
        edat_grau_valides = ((edat >= 60) * (grau_dependencia >= 2)) + (
            (edat >= 65) * (grau_dependencia == 1)
        )
        empadronament_valid = persona("municipi_empadronament", period) == b"barcelona"
        temps_valid = persona("anys_empadronat_a_barcelona", period) >= 2

        persones_carrec = persona.familia_fins_a_segon_grau.nb_persons() - 1
        clau_persones_carrec = clauPersonesCarrec_NA_02_00(persones_carrec)
        discapacitats_a_carrec = (
            persona.familia_fins_a_segon_grau.nb_persons(
                persona("es_discapacitat", period)
            )
            - 1
        )
        clau_discapacitats = clauPersonesDiscapacitades_NA_02_00(
            persones_carrec, discapacitats_a_carrec
        )

        if not clau_persones_carrec or not clau_discapacitats:
            return False

        minim = (
            parameters(period)
            .benefits.NA0200.llindars_ingressos.minim_maxim[clau_persones_carrec][
                clau_discapacitats
            ]
            .minim
        )
        maxim = (
            parameters(period)
            .benefits.NA0200.llindars_ingressos.minim_maxim[clau_persones_carrec][
                clau_discapacitats
            ]
            .maxim
        )


        ingressos_valids_per_sobre = (
            persona("ingressos_bruts", period.last_year) >= minim
        )
        ingressos_valids_per_sota = (
            persona("ingressos_bruts", period.last_year) <= maxim
        )
        intressos_valids = ingressos_valids_per_sobre * ingressos_valids_per_sota

        return edat_grau_valides * empadronament_valid * temps_valid * intressos_valids
