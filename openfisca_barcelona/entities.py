# -*- coding: utf-8 -*-

# This file defines the entities needed by our legislation.

from openfisca_core.entities import build_entity

# TODO: Remove it!
#  This is deprecated as leads to confusion and makes difficult to deal with family relations. Use
#  Origen and Custodia instead. This must be removed once we properly deal with Monoparental and
#  Nombrosa family types.
Familia = build_entity(
    key="familia",
    plural="families",
    label="Familia",
    roles=[
        {
            "key": "sustentador_i_custodia",
            "plural": "sustentadors_i_custodia",
            "label": "sustentadors i custodia",
            "max": 2,
            "subroles": ["primer_adult", "segon_adult"],
        },
        {
            "key": "sustentador",
            "plural": "sustentadors",
            "label": "sustentadors",
            # "max": 2,
        },
        {
            "key": "altres_familiars",
            "plural": "altres_familiars",
            "label": "Other familiar",
        },
        {
            "key": "menor",
            "plural": "menors",
            "label": "Menor",
        },
        {
            "key": "altres_persones",
            "plural": "altres_persones",
            "label": "altres persones",
        },
    ],
)

FamiliaFins2onGrau = build_entity(
    key="familia_fins_a_segon_grau",
    plural="families_fins_a_segon_grau",
    label="Familia fins a segon grau",
    roles=[
        {"key": "familiars", "plural": "familiars", "label": "persones familiars"},
        {
            "key": "no_familiars",
            "plural": "no_familiars",
            "label": "persones no familiars",
        },
    ],
)

UnitatDeConvivencia = build_entity(
    key="unitat_de_convivencia",
    plural="unitats_de_convivencia",
    label="Unitat de convivència",
    roles=[
        {
            "key": "persones_que_conviuen",
            "plural": "persones_que_conviuen",
            "label": "persones que conviuen",
        },
        {
            "key": "titular_contracte",
            "plural": "titulars_contracte",
            "label": "titular del contracte",
        },
    ],
)

FamiliaRai = build_entity(
    key="familia_rai",
    plural="families_rai",
    label="Familia criteris rai",
    roles=[{"key": "familiars", "plural": "familiars", "label": "persones familiars"}],
)

FamiliaNombrosa = build_entity(
    key="familia_nombrosa",
    plural="families_nombroses",
    label="Familia nombrosa",
    roles=[{"key": "familiars", "plural": "familiars", "label": "persones familiars"}],
)

Origen = build_entity(
    key="origen",
    plural="origens",
    label="origen",
    roles=[
        {
            "key": "descendent",
            "plural": "descendents",
            "label": "descendent",
        },
        {
            "key": "ascendent",
            "plural": "ascendents",
            "label": "ascendent"
        },
        {
            "key": "parella",
            "plural": "parelles",
            "label": "parella",
            "max": 2
        },
        {
            "key": "altre",
            "plural": "altres",
            "label": "altre"
        }
    ]
)

Custodia = build_entity(
    key="custodia",
    plural="custodies",
    label="Custodia",
    roles=[
        {
            "key": "compartida",
            "plural": "compartides",
            "label": "compartida"
        },
        {
            "key": "total",
            "plural": "totals",
            "label": "total"
        }
    ]
)

Persona = build_entity(
    key="persona",
    plural="persones",
    label="Persona",
    is_person=True,
)


entities = [
    Familia,
    Custodia,
    Persona,
    Origen,
    UnitatDeConvivencia,
    FamiliaFins2onGrau,
    FamiliaRai,
    FamiliaNombrosa,
]
