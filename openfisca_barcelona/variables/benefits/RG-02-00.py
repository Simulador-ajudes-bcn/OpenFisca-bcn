# -*- coding: utf-8 -*-

from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.demographics import SituacionsLaborals
from numpy.ma import logical_not


def clauNombreDeMebres(membres):
    return select(
        [membres == i for i in range(1, 5)] + [membres > 4],
        [i for i in range(1, 5)] + [5],
    )


class RG_02_00_titular_pensions_no_contributives(Variable):
    value_type = bool
    unit = "currency"
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        situacio_laboral = persona("situacio_laboral", period)
        situacio_laboral_valid = (
            situacio_laboral == SituacionsLaborals.pensio_no_contributiva_invalidesa
        ) + (situacio_laboral == SituacionsLaborals.jubilacio_no_contributiva)
        # llindar = 2202.95
        # ingressos_anuals = persona("ingressos_bruts", period.last_year)
        # ingressos_valids = ingressos_anuals <= llindar
        edat_valida = persona("edat", period) >= 18

        # Regla: No haver sol·licitat IMV. No ho sabem.

        tinc_alguna_propietat_a_part_habitatge_habitual = persona.unitat_de_convivencia(
            "tinc_alguna_propietat_a_part_habitatge_habitual", period
        )

        return (
            situacio_laboral_valid
            # * ingressos_valids  # Al 2016 aquest llindar desapareix
            * edat_valida
            * logical_not(tinc_alguna_propietat_a_part_habitatge_habitual)
        )


class RG_02_00_titular_pensions_contributives(Variable):
    value_type = bool
    unit = "currency"
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        situacio_laboral = persona("situacio_laboral", period)
        situacio_laboral_valid = (
            (situacio_laboral == SituacionsLaborals.jubilacio_contributiva)
            + (situacio_laboral == SituacionsLaborals.pensio_viudetat)
            + (situacio_laboral == SituacionsLaborals.pensio_orfandat)
            + (situacio_laboral == SituacionsLaborals.incapacitat_permanent_invalidesa)
            + (situacio_laboral == SituacionsLaborals.sovi)
        )

        return situacio_laboral_valid


class RG_02_00_titular_altres_ajuts(Variable):
    value_type = bool
    unit = "currency"
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        inscrit_com_a_demandant_docupacio = persona(
            "inscrit_com_a_demandant_docupacio", period
        )
        percep_prestacions_incompatibles_amb_la_feina = persona(
            "percep_prestacions_incompatibles_amb_la_feina", period
        )
        return inscrit_com_a_demandant_docupacio + logical_not(
            percep_prestacions_incompatibles_amb_la_feina
        )


class RG_02_00_treballador_temps_parcial(Variable):
    value_type = bool
    unit = "currency"
    entity = Persona
    definition_period = MONTH

    def formula(persona, period, parameters):
        situacio_laboral_valid = (
            persona("situacio_laboral", period)
            == SituacionsLaborals.treball_compte_daltri_jornada_parcial
        )
        tipus_monoparental = persona.familia("tipus_familia_monoparental", period)
        es_monoparental = tipus_monoparental != tipus_monoparental.possible_values.nop
        es_nombrosa = persona.familia("es_familia_nombrosa", period)

        major_de_55 = persona.familia.members("edat", period) >= 55
        inscrit_com_a_demandant_docupacio_mes_de_12_mesos = persona(
            "inscrit_com_a_demandant_docupacio_mes_de_12_mesos", period
        )
        majors_de_55_i_part_llarga_durada = (
            major_de_55 * inscrit_com_a_demandant_docupacio_mes_de_12_mesos
        )
        familiar_major_de_55_aturat = any(majors_de_55_i_part_llarga_durada)

        return situacio_laboral_valid * (
            es_nombrosa + es_monoparental + familiar_major_de_55_aturat
        )


class Requisits_RG_02_00(Variable):
    value_type = bool
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Requisits Complement"

    def formula(persona, period, parameters):
        # Utilitzem la fòrmula de la RGC (IRSC)
        llindar = persona("llindar_ingressos_GG_270", period)
        ingressos_mensuals = persona("ingressos_bruts_ultims_sis_mesos", period) / 6
        ingressos_valids = ingressos_mensuals <= llindar

        rgc = persona("Requisits_GG_270_00", period)

        titular_pensions_no_contributives = persona(
            "RG_02_00_titular_pensions_no_contributives", period
        )
        titular_pensions_contributives = persona(
            "RG_02_00_titular_pensions_contributives", period
        )
        titular_altres_ajuts = persona("RG_02_00_titular_altres_ajuts", period)
        treballador_temps_parcial = persona(
            "RG_02_00_treballador_temps_parcial", period
        )

        titular_pensions_contributives_valid = (
            titular_pensions_contributives * ingressos_valids * rgc
        )
        titular_altres_ajuts_valid = titular_altres_ajuts * ingressos_valids * rgc
        treballador_temps_parcial_valid = (
            treballador_temps_parcial * ingressos_valids * rgc
        )
        imv = persona("RE_01_00", period)
        gaudeix_prestacio = persona(
            "gaudeix_de_prestacio_contributiva_o_subsidi_desocupacio", period
        )

        return gaudeix_prestacio * (
            titular_pensions_no_contributives
            + titular_pensions_contributives_valid
            + titular_altres_ajuts_valid
            + treballador_temps_parcial_valid
            + (imv * rgc)
        )


class RG_02_00(Variable):
    value_type = bool
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Complement de pensions, prestacions i altres ajuts estatals"

    def formula(persona, period, parameters):
        """
        Si li toca la RGC i l'IMV, li donarem el complement tot i que no li toqui però no la RGC. Hi ha un problema que
        ho complica: la RGC depèn del complement. Per desenvolupar-ho definim:
        - GG_270_00 (RGC)
        - Requisits_GG_270_00 (RGC sense comprovar complement)
        - RE_01_00 (IMV)
        - RG_02_00 (complement)
        - Requisits_RG_02_00 (complement sense comprovar RGC ni IMV)
        Calculem:
        1. S'avaluen Requisits_GG_270_00, Requisits_RG_02_00 i RE_01_00 abans.
        2. RE_01_00 és independent de les demès.
        3. RG_02_00 (complement) s'assigna quan (RE_01_00 i Requisits_GG_270_00) son certes.
        4. GG_270_00 (RGC) s'assigna si compleix Requisits_GG_270_00 però no se li assigna complement (RG_02_00).

        """

        rgc = any(persona.familia.members("Requisits_GG_270_00", period))
        imv = any(persona("RE_01_00", period))
        return (rgc * imv) + persona("Requisits_RG_02_00", period)
