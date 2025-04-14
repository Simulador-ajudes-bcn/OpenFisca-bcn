from openfisca_core.model_api import *
from openfisca_barcelona.entities import *
from numpy import logical_not
from openfisca_barcelona.variables.studies import Estudis


def clauNombreDeMebres(membres):
    return select(
        [membres == i for i in range(9)] + [membres > 8],
        [i for i in range(9)] + [8],
    )


class EA_04_00(Variable):
    value_type = bool
    entity = Persona
    definition_period = MONTH
    label = "Beques de caràcter general per estudis universitaris"

    def formula(persona, period, parameters):
        edat = persona("edat", period)
        tipus_estudi = persona("estudis_propers", period)
        estudiants_universitaris = tipus_estudi == Estudis.universitari
        es_descendent = persona.has_role(Origen.DESCENDENT)
        solicitant_universitari = (edat >= 16) * estudiants_universitaris

        # Agafem els universataris que son "fills" i que tenen menys de 26
        germans_estudiants_universitaris_menors_26 = (
            (edat < 26) * estudiants_universitaris * es_descendent
        )
        # Obtenim tots els codis postals en una llista
        np_array = persona.get_holder("codi_postal_empadronament").get_array(period)
        # we cannot use 'or' here (var = array or []) if will fail if array is not empty
        array_codis_postals = [] if np_array is None else np_array
        n_absence_cp = persona.count - len(array_codis_postals)
        # Si no hi ha codis postals és perquè o bé viuen fora de catalunya o altres municipis, ho
        # contarem com a diferent codi postal
        codis_postals = list(array_codis_postals) + [
            str(i) for i in range(n_absence_cp)
        ]
        # Filtrem quins son els codis postals dels fills universitaris menors de 26
        codis_postals_germans_universitaris_menors_26 = [
            record[0]
            for record in list(
                filter(
                    lambda x: x[1],
                    zip(codis_postals, germans_estudiants_universitaris_menors_26),
                )
            )
        ]
        # Ja tenim el numero de germans en diferents habitatges i que son universitari
        num_cps_germans_universitari_menors_26 = len(
            set(codis_postals_germans_universitaris_menors_26)
        )
        # Agafem el multiplicador per la deducció
        num_germans_fora_de_casa = max(num_cps_germans_universitari_menors_26 - 1, 0)

        empadronament = persona("municipi_empadronament", period)
        tipus_document_identitat_familia = persona.familia.members(
            "tipus_document_identitat", period
        )
        current_params = parameters(period).benefits.EA0200.llindars_ingressos.llindar
        nr_membres = persona.familia_fins_a_segon_grau.nb_persons()
        llindar = current_params[clauNombreDeMebres(nr_membres)]
        patrimoni_familia = persona.unitat_de_convivencia(
            "min_valor_de_patrimoni", period.last_year
        )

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

        ingressos_totals -= 1176 * num_germans_fora_de_casa

        discapacitat_superior_al_33_percent = persona("grau_discapacitat", period) >= 33
        discapacitat_superior_al_65_percent = persona("grau_discapacitat", period) >= 65
        discapacitat_menor_al_65_percent = persona("grau_discapacitat", period) < 65

        if any(discapacitat_superior_al_65_percent * solicitant_universitari):
            ingressos_totals -= 4000
        ingressos_totals -= 2881 * sum(
            discapacitat_superior_al_65_percent * logical_not(solicitant_universitari)
        )
        ingressos_totals -= 1811 * sum(
            discapacitat_superior_al_33_percent * discapacitat_menor_al_65_percent
        )

        es_familia_nombrosa = persona.familia("es_familia_nombrosa", period)
        es_fill_familia_nombrosa = es_familia_nombrosa * es_descendent
        n_germans = sum(es_fill_familia_nombrosa)
        if n_germans >= 5:
            ingressos_totals -= 800 * n_germans
        elif n_germans < 5:
            ingressos_totals -= 525 * n_germans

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
        empadronament_valid = empadronament != b"no_empadronat_a_esp"
        patrimoni_valid = patrimoni_familia <= 42900
        ingressos_valids = ingressos_totals < llindar

        estudis_prevists = (
            persona("estudis_propers", period) != Estudis.noestudisprevists
        )

        return (
            empadronament_valid
            * document_identitat_valid
            * patrimoni_valid
            * ingressos_valids
            * solicitant_universitari
            * estudis_prevists
        )
