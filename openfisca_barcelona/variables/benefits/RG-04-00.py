from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from numpy.ma import logical_not
from openfisca_barcelona.variables.demographics import (
    SituacionsLaborals,
)


def clauNombreDeMebresRG04(membres):
    return select(
        [
            membres == 1,
            membres == 2,
            membres == 3,
            membres == 4,
            membres == 5,
            membres == 6,
            membres == 7,
            membres >= 8,
        ],
        ["un", "dos", "tres", "quatre", "cinc", "sis", "set", "vuit"],
    )


class RG_04_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Prestació per atendre les necessitats bàsiques"

    def formula(persona, period, parameters):
        discapacitat_superior_al_65_percent = persona("grau_discapacitat", period) >= 65
        edat_valida = (persona("edat", period) > 65) + (
            (persona("edat", period) >= 18) * discapacitat_superior_al_65_percent
        )
        temps_empadronament_valid = persona("anys_empadronat_a_catalunya", period) >= 5
        es_empadronat_a_catalunya = persona("municipi_atm", period) + (
            persona("municipi_empadronament", period) == b"altres"
        )
        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_passaport = (
            tipus_document_identitat
            == tipus_document_identitat.possible_values.passaport
        )
        documentacio_valida = logical_not(has_passaport)
        aturat = persona("situacio_laboral", period) == SituacionsLaborals.aturat
        sovi = persona("situacio_laboral", period) == SituacionsLaborals.sovi
        situacio_laboral_valida = aturat + sovi

        situacio_laboral = persona("situacio_laboral", period)
        situacio_laboral_incompatible = (
            (situacio_laboral == SituacionsLaborals.jubilacio_contributiva)
            + (situacio_laboral == SituacionsLaborals.jubilacio_no_contributiva)
            + (situacio_laboral == SituacionsLaborals.pensio_viudetat)
            + (situacio_laboral == SituacionsLaborals.pensio_orfandat)
            + (situacio_laboral == SituacionsLaborals.incapacitat_permanent_invalidesa)
            + (situacio_laboral == SituacionsLaborals.pensio_no_contributiva_invalidesa)
        )
        incompatibilitats = (
            persona("beneficiari_de_prestacio_residencial", period)
            + persona("gaudeix_de_prestacio_contributiva_o_subsidi_desocupacio", period)
            + situacio_laboral_incompatible
        )

        beneficiaris = (
            edat_valida
            * es_empadronat_a_catalunya
            * documentacio_valida
            * temps_empadronament_valid
            * situacio_laboral_valida
            * logical_not(incompatibilitats)
        )

        nr_membres = persona.familia_fins_a_segon_grau.nb_persons()
        discapacitat_superior_al_33_percent_no_beneficiari = (
            persona("grau_discapacitat", period) >= 33
        ) * (logical_not(beneficiaris))
        nr_membres += discapacitat_superior_al_33_percent_no_beneficiari.sum()
        # llindar_total = llindar + (discapacitat_superior_al_33_percent * llindar)
        ingressos_totals = persona.familia.members(
            "ingressos_bruts", period.last_year
        ).sum()
        current_params = parameters(period).benefits.RG04.llindars_ingressos
        llindar = current_params[clauNombreDeMebresRG04(nr_membres)]
        ingressos_valids = ingressos_totals < llindar

        return beneficiaris * ingressos_valids
