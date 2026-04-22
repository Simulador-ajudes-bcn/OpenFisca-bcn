from numpy import logical_not
from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.housing import RelacioHabitatge


def clauNombreDeMebres(membres):
    return select(
        [membres == 1, membres == 2, membres == 3, membres >= 4],
        ["un", "dos", "tres", "quatreomes"],
    )


class HA_02_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Prestacions per al pagament del lloguer per a col·lectius específics a la ciutat de Barcelona (pdf: HA-02-00)"

    def formula(persona, period, legislation):
        es_empadronat_a_barcelona = (
            persona("municipi_empadronament", period) == b"barcelona"
        )

        tipus_document = persona("tipus_document_identitat", period)
        is_dni = tipus_document == tipus_document.possible_values.DNI
        is_nie = tipus_document == tipus_document.possible_values.NIE
        is_tie = tipus_document == tipus_document.possible_values.tie
        document_identitat_valid = is_dni + is_nie + is_tie

        habitatge = persona.unitat_de_convivencia("relacio_habitatge", period)
        viu_de_lloguer = (
            (habitatge == RelacioHabitatge.llogater)
            + (habitatge == RelacioHabitatge.cessio)
            + (habitatge == RelacioHabitatge.lloguer_habitacio)
            + (habitatge == RelacioHabitatge.cessio_habitacio)
        )

        import_del_lloguer = persona.unitat_de_convivencia("import_del_lloguer", period)
        import_del_lloguer_valid = import_del_lloguer <= 1100
        es_titular_lloguer = persona("titular_contracte_de_lloguer", period)
        tipus_monoparental = persona.familia("tipus_familia_monoparental", period)
        familia_monoparental = (
            tipus_monoparental != tipus_monoparental.possible_values.nop
        )

        major_55 = persona("edat", period) >= 55
        solitari = persona.familia.nb_persons() == 1
        solitari_major_55 = major_55 * solitari

        situacio_valida = solitari_major_55 + familia_monoparental

        is_discapacitat = persona("es_discapacitat", period)
        is_dependencia = persona("grau_dependencia", period) > 0
        amb_discapacitat = (is_discapacitat + is_dependencia).any()

        ingressos = persona("ingressos_bruts", period.last_year)

        nr_membres = persona.familia.nb_persons()
        nivell_ingressos_maxim_sense_discapacitat = legislation(
            period
        ).benefits.HA.ingressos_maxims_HA_02.sense_discapacitat[
            clauNombreDeMebres(nr_membres)
        ]
        nivell_ingressos_maxim_amb_discapacitat = legislation(
            period
        ).benefits.HA.ingressos_maxims_HA_02.amb_discapacitat[
            clauNombreDeMebres(nr_membres)
        ]

        ingressos_valids = (
            (ingressos <= nivell_ingressos_maxim_sense_discapacitat)
            * logical_not(amb_discapacitat)
        ) + ((ingressos <= nivell_ingressos_maxim_amb_discapacitat) * amb_discapacitat)

        return (
            es_empadronat_a_barcelona
            * document_identitat_valid
            * viu_de_lloguer
            * import_del_lloguer_valid
            * es_titular_lloguer
            * situacio_valida
            * ingressos_valids
        )
