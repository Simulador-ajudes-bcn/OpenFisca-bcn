from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from numpy.ma import logical_not


class NA_03_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Servei de Teleassistència"

    def formula(persona, period, parameters):
        es_empadronat_valid = (
                persona("municipi_empadronament", period) == b"barcelona"
        )
        tipus_document_identitat = persona(
            "tipus_document_identitat", period
        )
        is_dni = (
                tipus_document_identitat
                == tipus_document_identitat.possible_values.DNI
        )
        is_nie = (
                tipus_document_identitat
                == tipus_document_identitat.possible_values.NIE
        )
        is_tie = (
                tipus_document_identitat
                == tipus_document_identitat.possible_values.tie
        )
        is_passport = (
                tipus_document_identitat
                == tipus_document_identitat.possible_values.passaport
        )
        document_identitat_valid = is_dni + is_nie + is_tie + is_passport
        requisits_basics = es_empadronat_valid * document_identitat_valid

        major_74 = persona("edat", period) > 74

        menor_75 = persona("edat", period) < 75
        major_17 = persona("edat", period) > 17
        discapacitat_superior_al_33_percent = persona("grau_discapacitat", period) >= 33
        mobilitat_reduida = persona("mobilitat_reduida", period)
        edat_exepcions = menor_75 * major_17
        discapacitat_req = edat_exepcions * discapacitat_superior_al_33_percent * mobilitat_reduida
        dependencia_nula = (persona.familia.members("grau_dependencia", period) == 0) + (persona.familia.members("grau_dependencia", period) == -1)
        dependencia_req = edat_exepcions * logical_not(dependencia_nula)

        return requisits_basics * (major_74 + discapacitat_req + dependencia_req)

