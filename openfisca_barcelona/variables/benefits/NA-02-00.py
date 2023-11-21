from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


def clauPersonesCarrec_NA_02_00(valor):
    return select(
        [valor == 0, valor == 1, valor == 2, valor == 3, valor > 3],
        [
            "zero_persones_carrec",
            "una_persona_carrec",
            "dues_persones_carrec",
            "tres_persones_carrec",
            "no_computa",
        ],
    )


def clauPersonesDiscapacitades_NA_02_00(valor):
    return select(
        [valor == 0, valor == 1, valor == 2, valor > 2],
        [
            "zero_discapacitada",
            "una_discapacitada",
            "dues_discapacitades",
            "no_computa_discapacitades",
        ],
    )


class es_persona_carrec_NG_02_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        es_descendent = persona.has_role(Origen.DESCENDENT)
        # es_ascendent = persona.has_role(Origen.ASCENDENT)
        es_parella = persona.has_role(Origen.PARELLA)

        ingressos = persona("ingressos_bruts", period.last_year)
        edat = persona("edat", period)
        te_discapacitat = persona("grau_discapacitat", period) >= 33

        es_descendent_valid = (es_descendent * (edat < 25)) + (es_descendent * (edat >= 25) * te_discapacitat)

        return (
            (es_parella * (ingressos < 7967.73))
            # + (es_ascendent * (ingressos < 7967.73) * (edat >= 65))
            + (es_descendent_valid * (ingressos < 7967.73))
        )


class NA_02_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Programa Respir Plus"

    def formula(persona, period, parameters):
        grau_dependencia = persona("grau_dependencia", period)
        edat = persona("edat", period)
        edat_grau_valides = ((edat >= 60) * (grau_dependencia >= 2)) + (
            (edat >= 65) * (grau_dependencia >= 0)
        )
        empadronament_valid = persona("municipi_empadronament", period) == b"barcelona"
        temps_valid = persona("anys_empadronat_a_barcelona", period) >= 2

        persones_carrec = persona("es_persona_carrec_NG_02_00", period)
        clau_persones_carrec = clauPersonesCarrec_NA_02_00(persones_carrec.sum())
        discapacitats_a_carrec = persona("es_discapacitat", period) * persones_carrec
        clau_discapacitats = clauPersonesDiscapacitades_NA_02_00(
            discapacitats_a_carrec.sum()
        )

        maxim = (
            parameters(period)
            .benefits.NA0200.llindars_ingressos.minim_maxim[str(clau_persones_carrec)][
                str(clau_discapacitats)
            ]
            .maxim
        )

        intressos_valids = (
            persona("ingressos_bruts", period.last_year) <= maxim
        )

        return edat_grau_valides * empadronament_valid * temps_valid * intressos_valids
