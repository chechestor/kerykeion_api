"""Wrapper service for Kerykeion library.
Tries to import Kerykeion and use real calculations. If Kerykeion is not installed,
the module falls back to a lightweight mock so the service can still start and be tested.
"""
import logging
from typing import Dict, Any
from pathlib import Path
from datetime import datetime, timedelta
import pytz

#from kerykeion import AstrologicalSubjectFactory
#from kerykeion.chart_data_factory import ChartDataFactory
#from kerykeion.charts.chart_drawer import ChartDrawer

log = logging.getLogger(__name__)

import kerykeion as ky  # noqa
KY_AVAILABLE = True
log.info("kerykeion imported successfully")

from .analisys import analyze_dual_chart, render_prediction

class AstroService:
    def __init__(self):
        self.kerykeion = ky

    def calc_natal(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate natal chart. If kerykeion not available, return a mocked structure."""

        # Объединяем строку в один datetime
        dt = datetime.strptime(f"{params['date']} {params['time']}", "%Y-%m-%d %H:%M")
        if KY_AVAILABLE:

            timezone_string = self.resolve_timezone( params['tz_str'])

            subject = ky.AstrologicalSubjectFactory.from_birth_data(
                name=params["name"],
                year=dt.year,
                month = dt.month,
                day = dt.day,
                hour = dt.hour,
                minute = dt.minute,
                lng=params["lng"],
                lat=params["lat"],
                tz_str=timezone_string,
                online=False,
            )

            chart_data = self.kerykeion.chart_data_factory.ChartDataFactory.create_natal_chart_data(subject)

            # Преобразуем Pydantic модель в словарь
            if hasattr(chart_data, 'model_dump'):
                # Pydantic v2
                return chart_data.model_dump()
            elif hasattr(chart_data, 'dict'):
                # Pydantic v1
                return chart_data.dict()
            else:
                # Если это уже словарь или другой тип, возвращаем как есть
                return chart_data
        # Mocked response
        return {
            "type": "natal",
            "params": params,
            "planets": {
                "sun": {"lon": 123.45, "sign": "leo"},
                "moon": {"lon": 210.12, "sign": "pisces"},
            },
            "houses": {"asc": 120.0, "mc": 45.0}
        }

    def calc_transits(self, params: Dict[str, Any]) -> Dict[str, Any]:
        ptransit = params["transit"]
        dtt = datetime.strptime(f"{ptransit['date']} {ptransit['time']}", "%Y-%m-%d %H:%M")
        timezone_string_transit = self.resolve_timezone(ptransit['tz_str'])
        psubject = params["subject"]
        dts = datetime.strptime(f"{psubject['date']} {psubject['time']}", "%Y-%m-%d %H:%M")
        timezone_string_subject = self.resolve_timezone(psubject['tz_str'])

        transit = self.kerykeion.AstrologicalSubjectFactory.from_birth_data(
            ptransit["name"],
            year=dtt.year,
            month=dtt.month,
            day=dtt.day,
            hour=dtt.hour,
            minute=dtt.minute,
            lng=ptransit["lng"],
            lat=ptransit["lat"],
            tz_str=timezone_string_transit,
            online=False,
        )
        subject = self.kerykeion.AstrologicalSubjectFactory.from_birth_data(
            psubject["name"],
            year=dts.year,
            month=dts.month,
            day=dts.day,
            hour=dts.hour,
            minute=dts.minute,
            lng=psubject["lng"],
            lat=psubject["lat"],
            tz_str=timezone_string_subject,
            online=False,
        )
        # Step 2: Pre-compute transit chart data
        chart_data = self.kerykeion.chart_data_factory.ChartDataFactory.create_transit_chart_data(subject, transit)
        # Step3: Filter and sort aspects
        main_aspects = analyze_dual_chart(chart_data)
        return main_aspects
        #return chart_data

    def calc_synastry(self, params: Dict[str, Any]) -> Dict[str, Any]:
        if KY_AVAILABLE:
            return {"info": "kerykeion available — implement mapping to API"}
        return {
            "type": "synastry",
            "chart1_summary": {"sun_sign": "taurus"},
            "chart2_summary": {"sun_sign": "scorpio"},
            "aspects": [
                {"from": "sun1", "to": "moon2", "aspect": "trine"}
            ]
        }

    def resolve_timezone(self, value):
        """
        Если value — строка: вернуть её, если она есть в pytz, иначе Europe/Moscow.
        Если value — число: вернуть ближайший pytz timezone по смещению UTC.
        """

        # --- СЛУЧАЙ 1: ПЕРЕДАНА СТРОКА ---
        if isinstance(value, str):
            if value in pytz.all_timezones:
                return value
            return "Europe/Moscow"

        # --- СЛУЧАЙ 2: ПЕРЕДАНО ЧИСЛО (int или float) ---
        if isinstance(value, (int, float)):
            offset_hours = float(value)
            target = timedelta(hours=offset_hours)
            now = datetime.utcnow()

            closest_tz = None
            closest_diff = None

            for tz_name in pytz.all_timezones:
                tz = pytz.timezone(tz_name)
                try:
                    zone_offset = tz.utcoffset(now)
                    if zone_offset is None:
                        continue
                except Exception:
                    continue

                diff = abs(zone_offset - target)

                if closest_diff is None or diff < closest_diff:
                    closest_diff = diff
                    closest_tz = tz_name

            return closest_tz

        # --- НЕВАЛИДНЫЙ ТИП ---
        raise TypeError("Value must be either a string or a number.")


#---------------------------------------------------------------------

#---------------------------------------------------------------------

if __name__ == "__main__":
    astro = AstroService()


    input_data = {
        "name":"Roman",
        "date": "1982-11-24",
        "time": "16:30",
        "lat": 48.83291375839533,
        "lng": 27.267725240808947,
        "tz_str":-2}
    chart_data = astro.calc_natal(input_data)
    print(chart_data)

    chart_drawer = ky.charts.chart_drawer.ChartDrawer(chart_data=chart_data)

    '''output_dir = Path("charts_output")
    output_dir.mkdir(exist_ok=True)

    chart_drawer.save_svg(output_path=output_dir, filename="example-natal")
    print("Chart saved to", (output_dir / "example-natal.svg").resolve())'''

    #==============================================================
    # Step 3: Create visualization
    person_data = {
        "name":"Roman",
        "date": "1982-11-24",
        "time": "16:30",
        "lat": 48.83291375839533,
        "lng": 27.267725240808947,
        "tz_str":-2}
    transit_data = {
        "name": "Recife",
        "date": "2025-12-10",
        "time": "00:30",
        "lat": -8.205523436369385,
        "lng": -34.91833181854734,
        "tz_str": -2}

    data={'subject':person_data, 'transit':transit_data}


    # for hour in range(12,13):
    #     time = f"{hour}:00"
    #     data["transit"]["time"] = time
    #
    #
    #     chart_data = astro.calc_transits(data)
    #
    #     print(f"{chart_data=}")
    #
    #     transit_chart = ky.charts.chart_drawer.ChartDrawer(chart_data=chart_data)
    #     output_dir = Path("charts_output")
    #     output_dir.mkdir(exist_ok=True)
    #     transit_chart.save_svg(output_path=output_dir, filename=f"time_transit_{hour}")

    chart_data = astro.calc_transits(data)
    print(f"{chart_data=}")

    #----------------------------

    horoscope_text = render_prediction(chart_data)

    print(f"{horoscope_text=}")

    pass