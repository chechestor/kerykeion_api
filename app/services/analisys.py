from typing import Dict, Any, List


# ==============================================================
# 1. Основная функция анализа натал + транзиты
# ==============================================================

def analyze_dual_chart(chart) -> Dict[str, Any]:
    """
    Анализируем DualChartDataModel и возвращаем
    структурированный словарь:
    {
        "date": "...",
        "top_aspects": [...],
        "lunar": {...},
        "summary": "...",
    }
    """

    # --- ВСПОМОГАТЕЛЬНЫЕ НАСТРОЙКИ -----------------------------

    MAIN_ASPECTS = {
        "conjunction": 0,
        "opposition": 180,
        "square": 90,
        "trine": 120,
        "sextile": 60,
    }

    # веса планет
    BASE_WEIGHTS = {
        "Sun": 8, "Moon": 8, "Mercury": 8, "Venus": 8, "Mars": 8,
        "Jupiter": 6, "Saturn": 6,
        "Uranus": 4, "Neptune": 4, "Pluto": 4,
        "Chiron": 5, "Lilith": 5, "North_Node": 5, "South_Node": 5,
        "Ascendant": 10, "Medium_Coeli": 10, "Descendant": 10, "Imum_Coeli": 10,
    }

    def base_weight(name: str) -> int:
        return BASE_WEIGHTS.get(name, 4)

    # Орбы
    def orb_modifier(diff: float) -> float:
        diff_abs = abs(diff)
        if diff_abs <= 1:
            return 1.6
        elif diff_abs <= 3:
            return 1.3
        elif diff_abs <= 6:
            return 1.0
        else:
            return 0.6

    # applying / separating
    def movement_modifier(movement: str) -> float:
        if movement == "applying":
            return 1.2
        elif movement == "separating":
            return 0.9
        return 1.0

    # -----------------------------------------------------------
    # ФИЛЬТРАЦИЯ АСПЕКТОВ
    # -----------------------------------------------------------

    raw_aspects = getattr(chart, "aspects", [])
    filtered = []

    for asp in raw_aspects:
        # Только основные аспекты
        if asp.aspect not in MAIN_ASPECTS:
            continue

        # Базовые веса планет
        w1 = base_weight(asp.p1_name)
        w2 = base_weight(asp.p2_name)
        base = max(w1, w2)

        # Коэффициенты
        score = (
            base *
            orb_modifier(asp.diff) *
            movement_modifier(asp.aspect_movement)
        )

        filtered.append({
            "p1": asp.p1_name,
            "p1_owner": asp.p1_owner,
            "p2": asp.p2_name,
            "p2_owner": asp.p2_owner,
            "aspect": asp.aspect,
            "diff": asp.diff,
            "movement": asp.aspect_movement,
            "orbit": asp.orbit,
            "score": score,
        })

    # Сортировка по значимости
    filtered.sort(key=lambda x: x["score"], reverse=True)

    # Берём топ-5 влияний
    top_aspects = filtered[:5]

    # -----------------------------------------------------------
    # ЛУННАЯ ФАЗА
    # -----------------------------------------------------------

    lunar = {}
    if hasattr(chart, "lunar_phase"):
        lp = chart.lunar_phase
        lunar = {
            "phase_name": getattr(lp, "moon_phase_name", None),
            "phase_number": getattr(lp, "moon_phase", None),
            "degrees_sun_moon": getattr(lp, "degrees_between_s_m", None)
        }

    # -----------------------------------------------------------
    # СФОРМИРОВАТЬ КРАТКОЕ РЕЗЮМЕ
    # -----------------------------------------------------------

    if top_aspects:
        first = top_aspects[0]
        summary = (
            f"Ключевое влияние дня: {first['p2']} → {first['p1']} "
            f"({first['aspect']}, орб {first['diff']:.2f}°, движение: {first['movement']})."
        )
    else:
        summary = "Значимые транзитные аспекты отсутствуют."

    # Итоговый словарь
    result = {
        "date": getattr(chart, "date", None),
        "top_aspects": top_aspects,
        "lunar": lunar,
        "summary": summary,
    }

    return result


# ==============================================================
# 2. Генератор текста прогноза
# ==============================================================

def render_prediction(data: Dict[str, Any]) -> str:
    """
    Генерирует текстовый прогноз на основе результата
    analyze_dual_chart().
    """

    lines: List[str] = []

    lines.append("🌟 Ежедневный астрологический прогноз")
    if data.get("date"):
        lines.append(f"Дата: {data['date']}")
    lines.append("")

    # Краткое резюме
    lines.append("🔮 Краткая сводка")
    lines.append(data.get("summary", ""))
    lines.append("")

    # Лунный фон
    lunar = data.get("lunar", {})
    if lunar.get("phase_name"):
        lines.append("🌙 Луна")
        lines.append(
            f"Фаза: {lunar['phase_name']}. "
            f"Угол Солнце–Луна: {lunar.get('degrees_sun_moon', '—')}°."
        )
        lines.append("")

    # Подробный разбор аспектов
    aspects = data.get("top_aspects", [])
    if aspects:
        lines.append("✨ Ключевые влияния дня")
        for asp in aspects:
            lines.append(
                f"- {asp['p2']} → {asp['p1']} "
                f"({asp['aspect']}, орб {asp['diff']:.2f}°, движение: {asp['movement']}), "
                f"вес влияния: {asp['score']:.2f}."
            )
        lines.append("")

    # Финальные советы
    lines.append("💡 Рекомендации дня")
    lines.append("• Используйте гармоничные аспекты для инициатив и общения.")
    lines.append("• При напряжённых аспектах избегайте импульсивных действий.")
    lines.append("• Держите эмоциональный фон под контролем — Луна задаёт настроение.")
    lines.append("")

    return "\n".join(lines)
