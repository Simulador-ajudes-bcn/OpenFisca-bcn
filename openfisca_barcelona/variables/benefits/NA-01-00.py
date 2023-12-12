from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.housing import RelacioHabitatge


class NA_01_00(Variable):
    value_type = float
    unit = "currency"
    entity = UnitatDeConvivencia
    definition_period = MONTH
    label = "Bonificacions de l'impost sobre béns immobles (IBI) per a famílies nombroses a la ciutat de Barcelona"

    def formula(unitatDeConvivencia, period, parameters):
        empadronats_a_bcn = (
            unitatDeConvivencia.members("municipi_empadronament", period)
            == b"barcelona"
        )
        es_propietari = (
            unitatDeConvivencia("relacio_habitatge", period)
            == RelacioHabitatge.propietari
        ) + (
            unitatDeConvivencia("relacio_habitatge", period)
            == RelacioHabitatge.propietari_hipoteca
        )
        ingressos_familia = unitatDeConvivencia.sum(
            unitatDeConvivencia.members("ingressos_bruts", period.last_year)
        ) - unitatDeConvivencia.sum(
            unitatDeConvivencia.members("ingressos_bruts", period.last_year),
            Familia.ALTRES_PERSONES,
        )
        es_familia_nombrosa = unitatDeConvivencia.members(
            "te_carnet_familia_nombrosa", period
        )
        compleix_renda = ingressos_familia < 90000
        values = (
            empadronats_a_bcn * es_propietari * compleix_renda * es_familia_nombrosa
        )
        return values.all()
