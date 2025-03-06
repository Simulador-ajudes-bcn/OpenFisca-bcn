from numpy import logical_not
from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


def clauNombreDeMebresIngressos(membres):
    return select(
        [membres == 1, membres == 2, membres == 3, membres == 4, membres >= 5],
        ["un", "dos", "tres", "quatre", "cincomes"],
    )


def clauNombreDeMebresPatrimoni(menors):
    return select(
        [menors == 0, menors == 1, menors == 2, menors == 3, menors >= 4],
        ["cap", "un", "dos", "tres", "quatreomes"],
    )


class RE_03_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Ingrés Mínim Vital (IMV) – Complement d’ajuda per a la infantesa (CAPI)"

    def formula_2023_07_01(persona, period, parameters):  # TODO: Test
        major_23 = persona("edat", period) >= 23

        major_17 = persona("edat", period) > 17
        menor_23 = persona("edat", period) < 23
        menor = persona("edat", period) < 18

        empadronat_a_estat_espanyol = (
            persona("municipi_empadronament", period) != b"no_empadronat_a_esp"
        ).all()

        orfe_absolut = persona("es_orfe_dels_dos_progenitors", period) * (
            persona.unitat_de_convivencia.nb_persons() == 1
        )
        is_exception = major_17 * menor_23 * orfe_absolut * empadronat_a_estat_espanyol

        # tipus_document_identitat = persona("tipus_document_identitat", period)
        # amb_dni = (tipus_document_identitat == tipus_document_identitat.possible_values.DNI)
        # amb_tie = (tipus_document_identitat == tipus_document_identitat.possible_values.tie)
        # amb_passport = (tipus_document_identitat== tipus_document_identitat.possible_values.passaport)
        # valid_document = amb_tie + amb_dni + amb_passport

        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_altres = (
            tipus_document_identitat == tipus_document_identitat.possible_values.altres
        )
        has_passport = (
            tipus_document_identitat
            == tipus_document_identitat.possible_values.passaport
        )
        valid_document = logical_not(has_altres + has_passport)

        ingressos_bruts_familia = persona.familia(
            "familia_ingressos_bruts", period.last_year
        )

        # hi_ha_menors = persona.familia.nb_persons(Familia.MENOR).any()  # Why it does not work?!
        hi_ha_menors = menor.any()
        nr_membres = persona.familia_fins_a_segon_grau.nb_persons()

        llindar_ingressos = parameters(period).benefits.RE03.llindars_ingressos[
            clauNombreDeMebresIngressos(nr_membres)
        ]
        compleix_nivell_ingressos = hi_ha_menors * (
            ingressos_bruts_familia <= llindar_ingressos
        )

        patrimoni_familia = persona.unitat_de_convivencia(
            "valor_de_patrimoni", period.last_year
        )
        llindar_patrimoni = parameters(period).benefits.RE03.llindars_patrimoni[
            clauNombreDeMebresPatrimoni(nr_membres)
        ]
        compleix_nivell_patrimoni = hi_ha_menors * (
            patrimoni_familia <= llindar_patrimoni
        )
        situacio_laboral = persona("situacio_laboral", period)
        en_atur = (situacio_laboral == situacio_laboral.possible_values.aturat) + (
            situacio_laboral == situacio_laboral.possible_values.altres
        )
        inscrit_com_a_demandant_docupacio = persona(
            "inscrit_com_a_demandant_docupacio", period
        )

        basico = (
            empadronat_a_estat_espanyol
            * valid_document
            * compleix_nivell_ingressos
            * compleix_nivell_patrimoni
        )

        compleix_els_requeriments = basico * (
            (logical_not(en_atur) * major_23 * logical_not(is_exception))
            + (major_17 * en_atur * inscrit_com_a_demandant_docupacio)
        )
        return compleix_els_requeriments
