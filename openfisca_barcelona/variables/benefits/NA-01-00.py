from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from openfisca_barcelona.variables.housing import RelacioHabitatge


class NA_01_00(Variable):
    value_type = float
    unit = "currency"
    entity = Persona
    definition_period = MONTH
    label = "Bonificacions de l'impost sobre béns immobles (IBI) per a famílies nombroses a la ciutat de Barcelona"

    def formula(persona, period, parameters):
        empadronats_a_bcn = (
            persona.familia_nombrosa.members("municipi_empadronament", period)
            == b"barcelona"
        )
        es_propietari = (
            persona.unitat_de_convivencia("relacio_habitatge", period)
            == RelacioHabitatge.propietari
        ) + (
            persona.unitat_de_convivencia("relacio_habitatge", period)
            == RelacioHabitatge.propietari_hipoteca
        )
        ingressos_familia = persona.familia.sum(
            persona.familia.members("ingressos_bruts", period.last_year)
        ) - persona.familia.sum(
            persona.familia.members("ingressos_bruts", period.last_year),
            Familia.ALTRES_PERSONES,
        )
        compleix_renda = ingressos_familia < 90000
        return empadronats_a_bcn * es_propietari * compleix_renda
