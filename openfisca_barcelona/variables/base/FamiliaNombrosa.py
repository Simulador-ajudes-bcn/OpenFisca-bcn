from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
import numpy

IPREM_2023 = 8400


class te_carnet_familia_nombrosa(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = ""
    default_value = False


class es_menor_de_25(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH

    def formula(person, period, parameters):
        return (person("edat", period) < 25) * person.has_role(Familia.ALTRES_FAMILIARS)


class es_dependent_familia_nombrosa_o_monoparental(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        menor_21 = persona("edat", period) < 21
        entre_21_i_26 = (persona("edat", period) >= 21) * (persona("edat", period) < 26)
        situacio_laboral = persona("situacio_laboral", period)
        estudiant = situacio_laboral == situacio_laboral.possible_values.estudiant
        estudiant_entre_21_i_26 = entre_21_i_26 * estudiant
        discapacitat_superior_al_33_percent = persona("grau_discapacitat", period) >= 33
        discapacitat_superior_al_65_percent = persona("grau_discapacitat", period) >= 65
        ingressos_menors_iprem = (
            persona("ingressos_bruts", period.last_year) < IPREM_2023
        )

        n_es_sustentador_i_te_la_custodia = persona.has_role(
            Familia.SUSTENTADOR_I_CUSTODIA
        ).sum()
        discapacitat_valida = (
            discapacitat_superior_al_65_percent
            if n_es_sustentador_i_te_la_custodia == 2
            else discapacitat_superior_al_33_percent
        )

        return (
            menor_21 + estudiant_entre_21_i_26 + discapacitat_valida
        ) * ingressos_menors_iprem


class es_menor_familia_nombrosa(Variable):
    value_type = int
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        es_dependent = persona("es_dependent_familia_nombrosa_o_monoparental", period)
        discapacitat_superior_al_33_percent = persona("grau_discapacitat", period) >= 33
        discapacitat_valida = persona("ingressos_bruts", period.last_year) < IPREM_2023
        # I remove the check of MENOR as a person with 21 and studying is not accepted
        # values = es_dependent  # * persona.has_role(Familia.MENOR)
        # I add a new check, the person must be SUSTENTADOR. As the dependency is
        # checked previously. If there was an adult\sustentador who did not have the
        # required disability, the previous check, should not be count as "menor".
        values = es_dependent * persona.has_role(Familia.SUSTENTADOR_I_CUSTODIA)
        return numpy.array(
            [
                2
                if discapacitat_valida[idx] * discapacitat_superior_al_33_percent[idx]
                else int(v)
                for idx, v in enumerate(values)
            ]
        )


class es_familia_nombrosa(Variable):
    value_type = bool
    entity = Familia
    definition_period = MONTH
    label = "Familia nombrosa is a benefit for families with more than 3 child under 25 or more than 2 in case there is a disabled person in the family"

    def formula(familia, period, parameters):
        nb_menors = familia.nb_persons(Familia.MENOR)
        nb_altres_familiars_menors_25 = familia.sum(
            familia.members("es_menor_de_25", period)
        )
        nb_menors_de_25 = nb_menors + nb_altres_familiars_menors_25
        discapacitats = familia.members("grau_discapacitat", period)
        existeix_algun_discapacitat = familia.any(discapacitats)
        return (existeix_algun_discapacitat * (nb_menors_de_25 >= 2)) + (
            nb_menors_de_25 >= 3
        )

    def formula_2023_10(familia, period, parameters):
        nb_menors = familia.members("es_menor_familia_nombrosa", period).sum()
        mes_de_3_fills = nb_menors >= 3
        mes_de_2_fills = nb_menors >= 2

        nb_orfes = familia.sum(familia.members("es_orfe_dels_dos_progenitors", period))
        mes_de_2_orfes = nb_orfes >= 2

        discapacitat_adults_major_33_discapacitat = familia.sum(
            familia.members.has_role(Familia.SUSTENTADOR_I_CUSTODIA)
            * (familia.members("grau_discapacitat", period) >= 33)
        )
        mes_de_2_discapacitat_33 = discapacitat_adults_major_33_discapacitat == 2
        algun_adult_mes_65_discapacitat = familia.any(
            familia.members.has_role(Familia.SUSTENTADOR_I_CUSTODIA)
            * (familia.members("grau_discapacitat", period) >= 65)
        )

        return (
            mes_de_3_fills
            + mes_de_2_orfes
            + (algun_adult_mes_65_discapacitat * mes_de_2_fills)
            + (mes_de_2_discapacitat_33 * mes_de_2_fills)
        )
