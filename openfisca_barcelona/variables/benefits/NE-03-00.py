from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from numpy.ma import logical_not


def clauNombreDeMebres(membres):
    return select(
        [
            membres == 1,
            membres == 2,
            membres == 3,
            membres == 4,
            membres == 5,
            membres > 5,
        ],
        ["una", "dos", "tres", "quatre", "cinc", "sis"],
    )


class NE_03_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    default_value = False
    label = "Tarifa Social del Cànon de l'Aigua"

    def formula(persona, period, parameters):
        major_59 = persona("edat", period) > 59
        situacio_laboral = persona("situacio_laboral", period)
        es_viudetat = (
            persona("situacio_laboral", period)
            == situacio_laboral.possible_values.pensio_viudetat
        )
        es_jubilat = (
            persona("situacio_laboral", period)
            == situacio_laboral.possible_values.jubilacio_contributiva
        )
        es_gran_invalidessa = (
            persona("situacio_laboral", period)
            == situacio_laboral.possible_values.incapacitat_permanent_invalidesa
        )
        es_especial_proteccio = es_jubilat + es_viudetat + es_gran_invalidessa

        edat_valida_viudetat = major_59 * es_especial_proteccio
        edat_valida_comun = logical_not(es_especial_proteccio)

        edat_valida = edat_valida_comun + edat_valida_viudetat

        # ingressos
        nr_membres = persona.familia_fins_a_segon_grau.members.count
        llindar_mensual = parameters(period).benefits.NE03.llindars.ingressos[
            str(clauNombreDeMebres(nr_membres))
        ]
        ingressos_mensuals = persona("ingressos_bruts_ultims_dos_mesos", period) / 2
        ingressos_valids = ingressos_mensuals.sum() < llindar_mensual

        # empadronament
        empadronat_valid = persona("municipi_atm", period) + (
            persona("municipi_empadronament", period) == b"altres"
        )

        # documentació
        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_altres = (
            tipus_document_identitat == tipus_document_identitat.possible_values.altres
        )
        has_passport = (
            tipus_document_identitat
            == tipus_document_identitat.possible_values.passaport
        )
        documentacio_valida = logical_not(has_altres + has_passport)

        # titular
        titular_aigua = persona("titular_contracte_daigua", period)

        #
        en_atur = situacio_laboral == situacio_laboral.possible_values.aturat
        es_sustentador = persona.has_role(
            Familia.SUSTENTADOR_I_CUSTODIA
        ) + persona.has_role(Familia.SUSTENTADOR)
        tots_sustentadors_aturats = (
            (en_atur * es_sustentador)
            + es_especial_proteccio
            + logical_not(es_sustentador)
        ).all()

        return (
            titular_aigua
            * documentacio_valida
            * edat_valida
            * empadronat_valid
            * ingressos_valids
            * tots_sustentadors_aturats
        )
