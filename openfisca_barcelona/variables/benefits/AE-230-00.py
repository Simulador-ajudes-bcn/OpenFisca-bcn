# -*- coding: utf-8 -*-

# This file defines the variables of our legislation.
# A variable is property of a person, or an entity (e.g. a familia).
# See https://doc.openfisca.fr/variables.html

# Import from openfisca-core the common python objects used to code the legislation in OpenFisca
from openfisca_core.model_api import *
from openfisca_barcelona.entities import *


def varem_irsc_016(nr_members):
    return select(  # Fixme: Find the formula!
        [
            nr_members == 2,
            nr_members == 3,
            nr_members == 4,
            nr_members == 5,
            nr_members == 6,
            nr_members == 7,
            nr_members == 8,
            nr_members == 9,
            nr_members >= 10,
        ],
        [
            # 14341.91,
            # 17329.80,
            # 20317.69,
            # 23305.58,
            # 26293.47,
            # 29281.36,
            # 32269.25,
            # 35257.14,
            # 38242.03,
            15418.71,
            18406.60,
            21394.49,
            24382.38,
            27370.27,
            30358.16,
            33346.05,
            36333.94,
            39321.83,
        ],
    )


class data_alta_padro_valida_AE_230(Variable):
    value_type = bool
    entity = Persona
    definition_period = ETERNITY
    label = "The social services expedient if filed after 2016/12/31"

    def formula(persona, period, parameters):
        return (persona("edat", period) <= 2) + (
            (persona("edat", period) > 2)
            * (persona("anys_empadronat_a_barcelona", period) >= 2)
        )


# class solicitant_AE_230_valid(Variable):
#     value_type = bool
#     entity = Persona
#     definition_period = MONTH
#
#     def formula(persona, period, parameters):
#         return persona("data_alta_padro_valida_AE_230", period) * persona.has_role(
#             Familia.SUSTENTADOR_I_CUSTODIA
#         )


class compleix_criteris_AE230(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Ajuda 0-16"

    def formula(persona, period, parameters):
        te_16_anys_o_menys = persona("edat", period) <= 16
        ingressos_inferiors_varem = persona.familia(
            "familia_ingressos_bruts", period.last_year
        ) <= varem_irsc_016(persona.familia.nb_persons())
        es_empadronat_a_barcelona = (
            persona("municipi_empadronament", period) == b"barcelona"
        )
        anys_empadronament_valid = persona("data_alta_padro_valida_AE_230", period)
        # existeix_algun_solicitant_AE_230 = persona.familia.any(
        #     persona.familia.members("solicitant_AE_230_valid", period)
        # )

        """
        Tenim que filtrem per persona sustentadora. Però llavors a infants mai li donariem.
        Comento la regla existeix_algun_solicitant_AE_230.
        """

        return (
            te_16_anys_o_menys
            * ingressos_inferiors_varem
            * es_empadronat_a_barcelona
            * anys_empadronament_valid
            # * existeix_algun_solicitant_AE_230
        )


class AE_230_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Prestacions econòmiques d'urgència social a les famílies de Barcelona amb infants i/o adolescents menors de 16 anys, en situació de vulnerabilitat"

    def formula(persona, period, parameters):
        return persona("compleix_criteris_AE230", period)
