from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


def clau_nivell_de_renda_2024(grau_discapacitat):
    return select(
        [grau_discapacitat >= 33, grau_discapacitat < 33],
        ["membre_discapacitat_superior_33", "ordinari"],
    )


class es_escolaritzat_entre_P3_i_4rt_ESO(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "The child goes to school"
    set_input = set_input_dispatch_by_period
    default_value = False



class renda_maxima_familia_EG_233(Variable):
    value_type = float
    entity = Persona
    definition_period = MONTH
    label = "Household total valuation of urban properties"
    set_input = set_input_dispatch_by_period

    def formula(persona, period, parameters):
        """
        Maig de 2025
        Tenim tres taules: una per a quan s'atorga un percentatge de l'ajuda,
        altre per a quan s'atorga tota sencera i una última per a quan hi ha
        una persona amb discapacitat.
        Com no decidim la quantitat de diners a atorgar mirarem la taula amb
        valors més assequibles (quan s'atorga un percentatge de l'ajuda) en
        situacions en les quals no hi ha cap discapacitat.
        Un cop tenim la taula de valors que utilitzarem, trobem el valor de
        renda màxima a partir dels sumatoris segón el nombre de persones
        adultes i de menors. Sempre restant ú, ja que l'escenari base és un
        menor i un adult.
        """
        values = parameters(period).benefits.EG233.llindars_des_de_2024

        # Mirem si hi ha alumne amb discapacitat
        grau_discapacitat = persona(
            "es_escolaritzat_entre_P3_i_4rt_ESO", period
        ) * persona("grau_discapacitat", period)
        es_discapacitat = clau_nivell_de_renda_2024(grau_discapacitat)

        # Agafem el nombre de persones majors i nombre de menors menys u. La raó
        # és que ja partim, en la quantitat base, d'un adult i un menor.
        majors_edat = (persona("edat", period) >= 18).sum() - 1
        menors_edat = (persona("edat", period) < 18).sum() - 1

        quantitat_base = values.base[es_discapacitat]
        suma_adults = majors_edat * values.suma_adult[es_discapacitat]
        suma_menors = menors_edat * values.suma_menors[es_discapacitat]

        valor_maxim = quantitat_base + suma_adults + suma_menors

        # Ens assegurem que retornem un valor sols per persones escolaritzades.
        return valor_maxim * persona(
            "es_escolaritzat_entre_P3_i_4rt_ESO", period
        )


class EG_233_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "EG_233 - AJUTS INDIVIDUALS DE MENJADOR CIUTAT BARCELONA (EA-01-00)"

    def formula(persona, period, parameters):
        patrimoni_familia_no_max = (
            persona.unitat_de_convivencia("min_valor_de_patrimoni", period.last_year)
            < 61664.62
        )
        es_empadronat_a_cat = persona("municipi_atm", period) + (
            persona("municipi_empadronament", period) == b"altres"
        )
        es_escolaritzat_entre_P3_i_4rt_ESO = persona(
            "es_escolaritzat_entre_P3_i_4rt_ESO", period
        )
        tipus_document_identitat = persona(
            "tipus_document_identitat", period
        )
        is_dni = (
                tipus_document_identitat == tipus_document_identitat.possible_values.DNI
        )
        is_nie = (
                tipus_document_identitat == tipus_document_identitat.possible_values.NIE
        )
        is_tie = (
                tipus_document_identitat == tipus_document_identitat.possible_values.tie
        )
        is_passport = (
                tipus_document_identitat
                == tipus_document_identitat.possible_values.passaport
        )
        document_identitat_valid = is_dni + is_nie + is_tie + is_passport
        es_un_menor = persona.has_role(Familia.MENOR)
        tipus_custodia = persona.familia("tipus_custodia", period)
        en_guardia_i_custodia = tipus_custodia != tipus_custodia.possible_values.cap
        compleix_els_requeriments = (
            en_guardia_i_custodia * es_escolaritzat_entre_P3_i_4rt_ESO * es_un_menor
        )
        ingressos_familia = persona.familia.sum(
            persona.familia.members("ingressos_bruts", period.last_year)
        ) - persona.familia.sum(
            persona.familia.members("ingressos_bruts", period.last_year),
            Familia.ALTRES_PERSONES,
        )
        compleix_renda_ajut = ingressos_familia < persona(
            "renda_maxima_familia_EG_233", period
        )

        patrimoni_familia = persona.unitat_de_convivencia(
            "min_valor_de_patrimoni", period.last_year
        )
        patrimoni_valid = patrimoni_familia < 42900

        valor = (
            patrimoni_familia_no_max
            * es_empadronat_a_cat
            * compleix_els_requeriments
            * compleix_renda_ajut
            * document_identitat_valid
            * patrimoni_valid
        )

        return valor * 1
