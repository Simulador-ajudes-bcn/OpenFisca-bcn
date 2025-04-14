from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from numpy import logical_not
from openfisca_barcelona.variables.studies import Estudis


def clauNombreDeMebres(membres):
    return select(
        [membres == i for i in range(9)] + [membres > 8],
        [i for i in range(9)] + [8],
    )


class EA_ingressos_totals_sustentadors(Variable):
    value_type = float
    entity = Familia
    definition_period = MONTH

    def formula(familia, period, parameters):
        sustentadors_principals = familia.members.has_role(
            Familia.SUSTENTADOR_I_CUSTODIA
        )
        ingressos_sustentadors = sum(
            sustentadors_principals
            * familia.members("ingressos_bruts", period.last_year)
        )
        no_sustentadors_principals = logical_not(
            familia.members.has_role(Familia.SUSTENTADOR_I_CUSTODIA)
        )
        ingressos_no_sustentadors = (
            sum(
                no_sustentadors_principals
                * familia.members("ingressos_bruts", period.last_year)
            )
            / 2
        )
        ingressos_totals = ingressos_sustentadors + ingressos_no_sustentadors
        return ingressos_totals


class EA_02_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Beques per a ensenyaments postobligatoris no universitaris"

    def formula(persona, period, parameters):
        empadronament = persona("municipi_empadronament", period)
        tipus_document_identitat_familia = persona.familia.members(
            "tipus_document_identitat", period
        )
        current_params = parameters(period).benefits.EA0200.llindars_ingressos.llindar
        nr_membres = persona.familia_fins_a_segon_grau.nb_persons()
        llindar = current_params[clauNombreDeMebres(nr_membres)]
        patrimoni_familia = persona.unitat_de_convivencia(
            "min_valor_de_patrimoni", period.last_year
        )

        ingressos_totals = persona.familia("EA_ingressos_totals_sustentadors", period)

        tipus_monoparental = persona.familia("tipus_familia_monoparental", period)
        es_monoparental = tipus_monoparental != tipus_monoparental.possible_values.nop
        es_descendent = persona.has_role(Origen.DESCENDENT)
        descents_menors_de_25 = es_descendent * (persona("edat", period) < 25)
        descents_majors_de_25 = es_descendent * (persona("edat", period) >= 25)
        es_discapacitat = persona("grau_discapacitat", period) > 0
        resta_500 = (es_monoparental * descents_menors_de_25) + (
            es_monoparental * descents_majors_de_25 * es_discapacitat
        )
        if any(resta_500):
            ingressos_totals -= 500

        orfe_absolut = persona("es_orfe_dels_dos_progenitors", period) * (
            persona.unitat_de_convivencia.nb_persons() == 1
        )
        es_menor_25 = persona("edat", period) < 25
        orfe_i_menor_25 = orfe_absolut * es_menor_25
        if any(orfe_i_menor_25):
            ingressos_totals -= ingressos_totals * 0.2

        discapacitat_superior_al_33_percent = persona("grau_discapacitat", period) >= 33
        discapacitat_superior_al_65_percent = persona("grau_discapacitat", period) >= 65
        discapacitat_menor_al_65_percent = persona("grau_discapacitat", period) < 65
        ingressos_totals -= 2881 * sum(discapacitat_superior_al_65_percent)
        ingressos_totals -= 1811 * sum(
            discapacitat_superior_al_33_percent * discapacitat_menor_al_65_percent
        )

        es_familia_nombrosa = persona.familia("es_familia_nombrosa", period)
        es_fill_familia_nombrosa = es_familia_nombrosa * es_descendent
        n_germans = sum(es_fill_familia_nombrosa)
        if n_germans >= 5:
            ingressos_totals -= 800 * n_germans
        elif n_germans < 5:
            ingressos_totals -= 525 * n_germans

        is_dni = (
            tipus_document_identitat_familia
            == tipus_document_identitat_familia.possible_values.DNI
        )
        is_nie = (
            tipus_document_identitat_familia
            == tipus_document_identitat_familia.possible_values.NIE
        )
        is_tie = (
            tipus_document_identitat_familia
            == tipus_document_identitat_familia.possible_values.tie
        )
        is_passport = (
            tipus_document_identitat_familia
            == tipus_document_identitat_familia.possible_values.passaport
        )
        document_identitat_valid = is_dni + is_nie + is_tie + is_passport
        empadronament_valid = empadronament != b"no_empadronat_a_esp"
        patrimoni_valid = patrimoni_familia <= 42900
        ingressos_valids = ingressos_totals < llindar

        tipus_estudi = persona("estudis_propers", period)
        estudiants_universitaris = tipus_estudi == Estudis.universitari
        no_universitaris = logical_not(estudiants_universitaris)
        estudis_prevists = (
            persona("estudis_propers", period) != Estudis.noestudisprevists
        )

        return (
            empadronament_valid
            * document_identitat_valid
            * patrimoni_valid
            * ingressos_valids
            * no_universitaris
            * estudis_prevists
        )
