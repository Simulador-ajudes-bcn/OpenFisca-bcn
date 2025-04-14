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


class valor_en_familia_nombrosa(Variable):
    value_type = int
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        es_dependent = persona("es_dependent_familia_nombrosa_o_monoparental", period)
        discapacitat_superior_al_33_percent = persona("grau_discapacitat", period) >= 33
        conta_ingressos = persona("ingressos_bruts", period.last_year) < IPREM_2023
        existeix_parentiu = persona.has_role(Origen.DESCENDENT).any() + persona.has_role(Origen.ASCENDENT).any()

        """
        Fins aquí és mira els casos de persones dependents. A partir d'aquí mirem quin valor tocaria a cada persona.
        * ️Sempre mirem que existeixi parentiu. 
        Quan li toca valor 1? 
        - Quan és menor o li hem assignat la dependència en el punt anterior.
        - I no li toca el valor 2.
        Quan li toca valor 2?
        - Discapacitat del 33% i menor.
        - Discapacitat del 65% i major.
        - Tots els adults tenen 33%.
        """
        situacio_laboral = persona("situacio_laboral", period)
        es_estudiant = situacio_laboral == situacio_laboral.possible_values.estudiant
        menor_21 = persona("edat", period) < 21
        menor_26 = persona("edat", period) < 26
        es_menor = menor_21 + (menor_26 * es_estudiant)

        values = (es_dependent + es_menor) * existeix_parentiu
        # Convierte en valores 0 o 1
        int_values = [int(v) for v in values]

        discapacitat_superior_al_65_percent = persona("grau_discapacitat", period) >= 65
        es_sustentador = persona.has_role(
            Familia.SUSTENTADOR_I_CUSTODIA
        )
        es_sustentador_i_discapacitat_superior_al_33_percent = discapacitat_superior_al_33_percent * es_sustentador
        tots_sustentadors_discapacitats_supers_al_33_percent = es_sustentador_i_discapacitat_superior_al_33_percent.sum() == es_sustentador.sum()

        conta_doble = (
          (discapacitat_superior_al_33_percent * es_menor)
          + (discapacitat_superior_al_65_percent * es_sustentador)
          + (tots_sustentadors_discapacitats_supers_al_33_percent * es_sustentador)
        ) * existeix_parentiu * conta_ingressos

        return numpy.array(
            [
                2
                if conta_doble[idx]
                else v  # 1 or 0
                for idx, v in enumerate(int_values)
            ]
        )


class es_familia_nombrosa(Variable):
    value_type = bool
    entity = Familia
    definition_period = MONTH
    label = "Familia nombrosa is a benefit for families with more than 3 child under 25 or more than 2 in case there is a disabled person in the family"

    def formula_2023_10(familia, period, parameters):
        valors_dependendents = familia.members("valor_en_familia_nombrosa", period)
        valor_dependendents = valors_dependendents.sum()
        mes_de_3 = valor_dependendents >= 3
        mes_de_2 = valor_dependendents >= 2

        nb_orfes = familia.sum(familia.members("es_orfe_dels_dos_progenitors", period))
        mes_de_2_orfes = nb_orfes >= 2

        discapacitat_adults_major_33_discapacitat = familia.sum(
            familia.members.has_role(Familia.SUSTENTADOR_I_CUSTODIA)
            * (familia.members("grau_discapacitat", period) >= 33)
        )
        mes_de_2_discapacitat_33 = discapacitat_adults_major_33_discapacitat >= 2
        algun_adult_mes_65_discapacitat = familia.any(
            familia.members.has_role(Familia.SUSTENTADOR_I_CUSTODIA)
            * (familia.members("grau_discapacitat", period) >= 65)
        )

        return (
            mes_de_3
            + mes_de_2_orfes
            + (algun_adult_mes_65_discapacitat * mes_de_2)
            + (mes_de_2_discapacitat_33 * mes_de_2)
        )
