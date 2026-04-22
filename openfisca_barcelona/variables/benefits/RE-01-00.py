# -*- coding: utf-8 -*-
# Import from openfisca-core the common python objects used to code the legislation in OpenFisca
from numpy.ma import logical_not
from openfisca_core.model_api import *

# Import the entities specifically defined for this tax and benefit system
from openfisca_barcelona.entities import *
from decimal import Decimal


def clauNombreDeMebres(membres):
    return select(
        [membres == 1, membres == 2, membres == 3, membres == 4, membres >= 5],
        ["un", "dos", "tres", "quatre", "cincomes"],
    )


def clauNombreDeMenors(menors):
    return select(
        [menors == 0, menors == 1, menors == 2, menors == 3, menors >= 4],
        ["cap", "un", "dos", "tres", "quatreomes"],
    )


class RE_01_00_00_monoparental_grau3_ingressos(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Llindar ingresos per Ingrés Mínim Vital per families monoparentals amb grau 3 dependencia"

    def formula(persona, period, parameters):
        tipus_monoparental = persona.familia("tipus_familia_monoparental", period)
        es_monoparental = tipus_monoparental != tipus_monoparental.possible_values.nop
        grau_discapacitat = persona("grau_discapacitat", period) == 3
        nb_menors = persona.familia.nb_persons(Familia.MENOR)
        return (
            es_monoparental
            * grau_discapacitat
            * parameters(period).benefits.RE01.llindars_ingressos_monoparental_grau3[
                clauNombreDeMenors(nb_menors)
            ]
        )


class RE_01_00_00_monoparental_ingressos(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Llindar ingresos per Ingrés Mínim Vital per families monoparentals"

    def formula(persona, period, parameters):
        tipus_monoparental = persona.familia("tipus_familia_monoparental", period)
        es_monoparental = tipus_monoparental != tipus_monoparental.possible_values.nop
        grau_discapacitat = persona("grau_discapacitat", period) != 3
        nb_menors = persona.familia.nb_persons(Familia.MENOR)
        return (
            es_monoparental
            * grau_discapacitat
            * parameters(period).benefits.RE01.llindars_ingressos_monoparental[
                clauNombreDeMenors(nb_menors)
            ]
        )


class RE_01_00_00_nomonoparental_ingressos(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Llindar ingresos per Ingrés Mínim Vital per families no monoparentals"

    def formula(persona, period, parameters):
        nr_membres = persona.familia_fins_a_segon_grau.nb_persons()
        return parameters(period).benefits.RE01.llindars_ingressos_nomonoparental[
            clauNombreDeMebres(nr_membres)
        ]


class RE_01_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "RE_01_00 - Ingrés Mínim Vital (IMV)"

    def formula_2024_02_01(persona, period, parameters):  # TODO: Test
        major_de_17_anys = persona("edat", period) > 17
        major_de_22_anys = persona("edat", period) > 22
        menor_de_23_anys = persona("edat", period) < 23
        menor_de_30_anys = persona("edat", period) < 30
        major_de_30_anys = persona("edat", period) > 29
        vida_independent = persona("vida_independent", period)
        centre_tutelat = persona("prove_de_centre_tutelat", period)
        nr_membres = persona.familia_fins_a_segon_grau.nb_persons()

        tipus_document_identitat = persona("tipus_document_identitat", period)
        has_altres = (
            tipus_document_identitat == tipus_document_identitat.possible_values.altres
        )
        has_passport = (
            tipus_document_identitat
            == tipus_document_identitat.possible_values.passaport
        )
        documentacio_valida = logical_not(has_altres + has_passport)

        situacio_laboral = persona("situacio_laboral", period)
        no_jubilat = (
            situacio_laboral != situacio_laboral.possible_values.jubilacio_contributiva
        )

        es_victima_violencia_de_genere = persona("victima_violencia_de_genere", period)

        compleix_vida_independent = (
            es_victima_violencia_de_genere
            + menor_de_30_anys
            * (vida_independent > 1)
            * persona("alta_ss_12_mesos", period)
            + major_de_30_anys * (vida_independent >= 1)
        )

        orfe_absolut = persona("es_orfe_dels_dos_progenitors", period) * (
            persona.unitat_de_convivencia.nb_persons() == 1
        )
        empadronat_a_estat_espanyol = (
            persona("municipi_empadronament", period) != b"no_empadronat_a_esp"
        )
        compleix_edat = major_de_22_anys + major_de_17_anys * (
            centre_tutelat + orfe_absolut
        )  # This comparison is a bit strange (major_de_22_anys + major_de_17_anys)

        prioritat_orfe_absolut = (
            major_de_17_anys * menor_de_23_anys * (centre_tutelat + orfe_absolut)
        )

        ingressos_bruts_familia = persona.familia.members(
            "ingressos_bruts", period.last_year
        ).sum()

        compleix_nivell_ingressos = (
            (
                ingressos_bruts_familia
                <= persona("RE_01_00_00_monoparental_grau3_ingressos", period)
            )
            + (
                ingressos_bruts_familia
                <= persona("RE_01_00_00_monoparental_ingressos", period)
            )
            + (
                ingressos_bruts_familia
                <= persona("RE_01_00_00_nomonoparental_ingressos", period)
            )
        )

        patrimoni_familia = persona.unitat_de_convivencia(
            "min_valor_de_patrimoni", period.last_year
        )
        llindar_patrimoni = parameters(period).benefits.RE01.llindars_patrimoni[
            clauNombreDeMebres(nr_membres)
        ]
        sota_llindar_maxim = patrimoni_familia < 61664.62

        # I need to do this conversion as, for some reason (well, yes, floats...) comparing 33204.02 < 33204.02 was True
        decimal_patrimoni_familia = [Decimal(str(x)) for x in patrimoni_familia]
        decimal_llindar_patrimoni = [Decimal(str(x)) for x in llindar_patrimoni]
        compleix_nivell_patrimoni = sota_llindar_maxim * (
            decimal_patrimoni_familia < decimal_llindar_patrimoni
        )

        situacio_laboral = persona("situacio_laboral", period)
        ha_de_demanar_ocupacio = (
            (situacio_laboral == situacio_laboral.possible_values.aturat)
            + (situacio_laboral == situacio_laboral.possible_values.altres)
            + (situacio_laboral == situacio_laboral.possible_values.estudiant)
        )

        inscrit_com_a_demandant_docupacio = persona(
            "inscrit_com_a_demandant_docupacio", period
        )

        requisits_basics = (
            compleix_edat
            * no_jubilat
            * compleix_vida_independent
            * compleix_nivell_ingressos
            * compleix_nivell_patrimoni
            * empadronat_a_estat_espanyol
        )

        compleix_els_requeriments = documentacio_valida * (
            prioritat_orfe_absolut
            + (requisits_basics * logical_not(ha_de_demanar_ocupacio))
            + (
                requisits_basics
                * ha_de_demanar_ocupacio
                * inscrit_com_a_demandant_docupacio
            )
        )

        es_sustentador = persona.has_role(
            Familia.SUSTENTADOR_I_CUSTODIA
        ) + persona.has_role(Familia.SUSTENTADOR)
        # Amb això ens assegurem que li donem la ajuda únicament als sustentador, sols si tots els
        # sustentadors la reben.
        tots_compleixen = (
            (compleix_els_requeriments * es_sustentador) + logical_not(es_sustentador)
        ).all()
        # Sols li atorguem als sustentadors
        return es_sustentador * tots_compleixen
