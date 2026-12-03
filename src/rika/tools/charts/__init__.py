"""Outil « diagramme » : valide les données puis ouvre la fenêtre Qt dans un processus dédié.

Un processus par diagramme (`rika chart`) garde le cœur de Rika sans Qt et isole
d'éventuels plantages graphiques.
"""
import json
import subprocess

from rika import paths
from rika.config import THEME_COLOR
from rika.logs import log
from rika.ui.charts.model import validate_chart_data

CHART_KINDS = ("bandChart", "pieChart", "lineChart", "boxChart")


def createChart( chart: str, title: str, data: dict, x_axis_title: str, y_axis_title: str ):
    if chart not in CHART_KINDS:
        return f"Auncun diagramme disponible sous le nom de {chart}", True
    try:
        validate_chart_data( chart, data )
        payload = {
            "kind": chart, "title": str( title ), "data": data,
            "x_title": str( x_axis_title ), "y_title": str( y_axis_title ), "theme": list( THEME_COLOR ),
        }
        process = subprocess.Popen( paths.self_command( "chart" ), stdin=subprocess.PIPE, text=True, encoding="utf-8" )
        process.stdin.write( json.dumps( payload ) )
        process.stdin.close()  # le processus lit tout le JSON puis ouvre la fenêtre
        return f"Diagramme {chart} créé", False
    except Exception as e:
        log( "Error while creating chart", {"error": str( e ), "data": data, "type": chart}, "error" )
        return f"Erreur lors de la création du diagramme : {str( e )}", True
