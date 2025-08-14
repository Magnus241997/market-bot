def compare_forecast(actual, forecast, label, unit="%"):
    delta = round(actual - forecast, 2)
    direction = "higher" if delta > 0 else "lower" if delta < 0 else "matching"
    emoji = "🔴" if delta > 0 else "🟢" if delta < 0 else "🟡"
    delta_str = f"{'+' if delta > 0 else ''}{delta}{unit}"

    return f"{emoji} {label}: {actual}{unit} ({direction} than expected by {delta_str})"

def get_macro_expanded_snapshot():
    # Static values — replace with live data later
    cpi_actual = 2.7
    cpi_forecast = 2.86
    core_actual = 3.1
    core_forecast = 3.02
    ppi_actual = 3.3
    ppi_forecast = 2.7
    jobs_actual = 94000
    jobs_forecast = 100000
    rate_cut_date = "Sep 17, 2025"
    rate_cut_odds = "99.9%"

    snapshot = [
        compare_forecast(cpi_actual, cpi_forecast, "🇺🇸 CPI (YoY)"),
        compare_forecast(core_actual, core_forecast, "🇺🇸 Core CPI (YoY)"),
        compare_forecast(ppi_actual, ppi_forecast, "🇺🇸 PPI (YoY)"),
        compare_forecast(jobs_actual, jobs_forecast, "🇺🇸 Jobs Added", unit=""),
        "",
        f"📉 Next Rate Cut: {rate_cut_date} — {rate_cut_odds} odds"
    ]

    return "\n".join(snapshot)