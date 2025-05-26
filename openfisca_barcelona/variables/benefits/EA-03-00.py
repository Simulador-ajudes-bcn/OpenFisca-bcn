from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.studies import Estudis
from numpy import logical_not


def clauNombreDeMebres(membres):
    return select(
        [membres == i for i in range(9)] + [membres > 8],
        [i for i in range(9)] + [8],
    )


class EA_03_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Ajuts per a alumnes amb necessitat específica de suport educatiu"

    def formula(persona, period, parameters):
        edat = persona("edat", period)
        empadronament = persona("municipi_empadronament", period)
        tipus_document_identitat_familia = persona.familia.members(
            "tipus_document_identitat", period
        )
        estudis_necessitat_especifica = persona("estudis_necessitat_especifica", period)
        patrimoni_familia = persona.unitat_de_convivencia(
            "min_valor_de_patrimoni", period.last_year
        )
        current_params = parameters(period).benefits.EA0300.llindars_ingressos.llindar
        nr_membres = persona.familia_fins_a_segon_grau.nb_persons()
        llindar = current_params[clauNombreDeMebres(nr_membres)]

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

        es_familia_nombrosa = persona.familia("es_familia_nombrosa", period)
        if any(es_familia_nombrosa):
            ingressos_totals -= 2000

        discapacitat_superior_al_33_percent = persona("grau_discapacitat", period) >= 33
        es_descendent = persona.has_role(Origen.DESCENDENT)
        multiplicador = sum(discapacitat_superior_al_33_percent * es_descendent)
        ingressos_totals -= 4000 * multiplicador

        empadronament_valid = empadronament != b"no_empadronat_a_esp"
        necessitat_especifica = (edat >= 2) * (
            discapacitat_superior_al_33_percent
            + (
                estudis_necessitat_especifica
                == estudis_necessitat_especifica.possible_values.transtorns_conducta
            )
            + (
                estudis_necessitat_especifica
                == estudis_necessitat_especifica.possible_values.transtorns_comunicacio
            )
            + (
                estudis_necessitat_especifica
                == estudis_necessitat_especifica.possible_values.transtorns_autista
            )
        )
        edat_valida = necessitat_especifica + (
            (edat >= 6)
            * (
                estudis_necessitat_especifica
                == estudis_necessitat_especifica.possible_values.altes_capacitats
            )
        )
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
        patrimoni_valid = patrimoni_familia <= 52177.75
        exceptions = es_familia_nombrosa * necessitat_especifica
        ingressos_valids = exceptions + (ingressos_totals < llindar)

        tipus_estudi = persona("estudis_propers", period)
        estudiants_universitaris = tipus_estudi == Estudis.universitari
        no_universitaris = logical_not(estudiants_universitaris)
        estudis_superiors_previstos = (
            persona("estudis_propers", period) != Estudis.noestudisprevists
        )
        es_escolaritzat_entre_P3_i_4rt_ESO = persona(
            "es_escolaritzat_entre_P3_i_4rt_ESO", period
        )
        estudis_valids = (
            estudis_superiors_previstos + es_escolaritzat_entre_P3_i_4rt_ESO
        )

        return (
            empadronament_valid
            * edat_valida
            * document_identitat_valid
            * patrimoni_valid
            * ingressos_valids
            * no_universitaris
            * estudis_valids
        )
