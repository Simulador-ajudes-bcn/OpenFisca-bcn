from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from numpy.ma import logical_not
from openfisca_core.periods import period as Period
from openfisca_barcelona.variables.formulas import formula_llindar_NE_03_00_comun



def clauNombreDeMebres(membres):
    return select(
        [membres == 1, membres == 2, membres == 3, membres == 4, membres > 4],
        ["1", "2", "3", "4", "5_o_mes"],
    )


def irsc_NE03(parameters, period):
    return parameters(period).indicators.irsc


class ingressos_bruts_viudetat_NE_03(Variable):
    value_type = float
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        nr_membres = persona.familia_fins_a_segon_grau.nb_persons()
        percentatge = parameters(period).benefits.NE0300.llindars_percentatge[
            clauNombreDeMebres(nr_membres)
        ]
        irsc = irsc_NE03(parameters, Period("2025"))
        llindar_ingressos = irsc * percentatge
        return llindar_ingressos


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

        nr_membres = persona.familia_fins_a_segon_grau.members.count
        irsc = irsc_NE03(parameters, Period("2025"))
        llindar = formula_llindar_NE_03_00_comun(irsc, nr_membres)
        llindar_mensual = formula_llindar_NE_03_00_comun(irsc, nr_membres) / 12

        ingressos_mensuals = persona("ingressos_bruts_ultims_dos_mesos", period) / 2
        ingressos_valids_comuns = ingressos_mensuals.sum() < llindar_mensual

        # I leave "ingressos_bruts" for "viudetat" as it was. I just changed "ingressos_bruts" to
        # "ingressos_bruts_ultims_dos_mesos" for common cases, now that takes the monthly earnings.
        ingressos_valids_viudetat = persona(
            "ingressos_bruts", period.last_year
        ) < persona("ingressos_bruts_viudetat_NE_03", period)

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
        return (
            titular_aigua
            * documentacio_valida
            * edat_valida
            * empadronat_valid
            * ingressos_valids
        )
