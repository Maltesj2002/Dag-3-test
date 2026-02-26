"""Demo: weather-driven walkers around Trianglen.

This script runs a map-first simulation:
- 5 people start around Trianglen
- weather toggles every 10 seconds (sunny/rain)
- sunny: random walk
- rain: move to nearest coffee shop

Run:
    python scripts/demo/03_weather_walkers.py

Requires:
    pip install -e ".[notebooks]"
"""

from __future__ import annotations

from pathlib import Path

from simulated_city.weather_walkers import WeatherWalkersSimulation, build_live_map, run_realtime_loop


def main() -> None:
    sim = WeatherWalkersSimulation(seed=42)

    try:
        map_obj = build_live_map(sim)
    except ImportError as exc:
        print(str(exc))
        return

    out_dir = Path("./outputs")
    out_dir.mkdir(exist_ok=True)

    initial_html = out_dir / "weather_walkers_start.html"
    map_obj.to_html(str(initial_html), title="Weather Walkers - Start")
    print(f"Saved initial map: {initial_html.resolve()}")

    print("Running 60-second real-time loop...")
    run_realtime_loop(sim, map_obj, duration_s=60, dt_s=1.0, verbose=True)

    final_html = out_dir / "weather_walkers_end.html"
    map_obj.to_html(str(final_html), title="Weather Walkers - End")
    print(f"Saved final map: {final_html.resolve()}")


if __name__ == "__main__":
    main()
