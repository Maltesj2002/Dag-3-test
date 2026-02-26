from __future__ import annotations

"""Weather-driven walking simulation near Trianglen.

This module keeps simulation logic beginner-friendly and dependency-light.
It only requires the standard library for movement and weather updates.

Optional map helper functions are included for anymap-ts visualization.
"""

from dataclasses import dataclass
import math
import random
import time
from typing import Literal


TRIANGLEN_LAT = 55.6997
TRIANGLEN_LON = 12.5762

SUNNY_SKY_COLOR = "#87CEEB"
RAIN_SKY_COLOR = "#0F172A"

WeatherState = Literal["sunny", "rain"]


@dataclass(frozen=True)
class CoffeeShop:
    name: str
    lat: float
    lon: float


@dataclass
class Person:
    person_id: str
    name: str
    color: str
    lat: float
    lon: float
    mode: str = "walking"
    target_shop: str | None = None


@dataclass
class WeatherWalkersConfig:
    people_count: int = 5
    start_radius_m: float = 80.0
    roam_radius_m: float = 220.0
    random_step_m: float = 4.0
    rain_step_m: float = 10.0
    rain_arrival_threshold_m: float = 3.0
    weather_interval_s: float = 10.0


DEFAULT_COFFEE_SHOPS: list[CoffeeShop] = [
    CoffeeShop("Original Coffee Trianglen", 55.6999, 12.5758),
    CoffeeShop("Lagkagehuset Trianglen", 55.7002, 12.5766),
    CoffeeShop("Joe & The Juice (Østerbro)", 55.6989, 12.5781),
    CoffeeShop("Andersen Bakery (Østerbro area)", 55.7010, 12.5749),
    CoffeeShop("Kafferiet (Østerbro area)", 55.6978, 12.5790),
]


class WeatherWalkersSimulation:
    """Small simulation engine for the Trianglen weather walkers scenario."""

    def __init__(
        self,
        *,
        config: WeatherWalkersConfig | None = None,
        seed: int | None = None,
        center_lat: float = TRIANGLEN_LAT,
        center_lon: float = TRIANGLEN_LON,
        coffee_shops: list[CoffeeShop] | None = None,
    ) -> None:
        self.config = config or WeatherWalkersConfig()
        self.random = random.Random(seed)
        self.center_lat = center_lat
        self.center_lon = center_lon
        self.coffee_shops = coffee_shops or list(DEFAULT_COFFEE_SHOPS)
        self.weather: WeatherState = "sunny"
        self.elapsed_s = 0.0
        self.people = self._create_people(self.config.people_count)

    @property
    def sky_color(self) -> str:
        return SUNNY_SKY_COLOR if self.weather == "sunny" else RAIN_SKY_COLOR

    def tick(self, dt_s: float = 1.0) -> None:
        """Advance simulation by dt seconds."""
        self.elapsed_s += dt_s
        while self.elapsed_s >= self.config.weather_interval_s:
            self.elapsed_s -= self.config.weather_interval_s
            self.weather = "rain" if self.weather == "sunny" else "sunny"

        for person in self.people:
            if self.weather == "rain":
                shop = nearest_coffee_shop(person.lat, person.lon, self.coffee_shops)
                person.target_shop = shop.name
                distance_to_shop = distance_m(person.lat, person.lon, shop.lat, shop.lon)
                if distance_to_shop <= self.config.rain_arrival_threshold_m:
                    person.mode = "waiting"
                else:
                    person.mode = "to_coffee"
                    person.lat, person.lon = move_towards(
                        person.lat,
                        person.lon,
                        shop.lat,
                        shop.lon,
                        self.config.rain_step_m,
                    )
            else:
                person.mode = "walking"
                person.target_shop = None
                person.lat, person.lon = random_walk_step(
                    person.lat,
                    person.lon,
                    self.random,
                    self.config.random_step_m,
                )
                radius = distance_m(person.lat, person.lon, self.center_lat, self.center_lon)
                if radius > self.config.roam_radius_m:
                    person.lat, person.lon = move_towards(
                        person.lat,
                        person.lon,
                        self.center_lat,
                        self.center_lon,
                        self.config.random_step_m * 2,
                    )

    def _create_people(self, count: int) -> list[Person]:
        first_names = ["Anna", "Mads", "Sofia", "Noah", "Emma", "Lukas", "Freja", "William"]
        last_names = ["Jensen", "Nielsen", "Hansen", "Pedersen", "Andersen", "Christensen"]
        palette = ["#E63946", "#2A9D8F", "#457B9D", "#FF8C00", "#7B2CBF", "#00A6FB", "#F72585", "#06D6A0"]
        colors = self.random.sample(palette, k=min(count, len(palette)))

        people: list[Person] = []
        used_names: set[str] = set()
        for index in range(count):
            while True:
                candidate = f"{self.random.choice(first_names)} {self.random.choice(last_names)}"
                if candidate not in used_names:
                    used_names.add(candidate)
                    break
            lat, lon = random_point_around(
                self.center_lat,
                self.center_lon,
                self.random,
                self.config.start_radius_m,
            )
            color = colors[index] if index < len(colors) else self.random.choice(palette)
            people.append(
                Person(
                    person_id=f"person-{index + 1}",
                    name=candidate,
                    color=color,
                    lat=lat,
                    lon=lon,
                )
            )
        return people


def random_point_around(center_lat: float, center_lon: float, rng: random.Random, radius_m: float) -> tuple[float, float]:
    angle = rng.uniform(0.0, 2.0 * math.pi)
    distance = radius_m * math.sqrt(rng.random())
    north = distance * math.sin(angle)
    east = distance * math.cos(angle)
    dlat, dlon = meters_to_latlon_delta(center_lat, north, east)
    return center_lat + dlat, center_lon + dlon


def random_walk_step(lat: float, lon: float, rng: random.Random, step_m: float) -> tuple[float, float]:
    angle = rng.uniform(0.0, 2.0 * math.pi)
    north = step_m * math.sin(angle)
    east = step_m * math.cos(angle)
    dlat, dlon = meters_to_latlon_delta(lat, north, east)
    return lat + dlat, lon + dlon


def move_towards(lat: float, lon: float, target_lat: float, target_lon: float, max_step_m: float) -> tuple[float, float]:
    if max_step_m <= 0:
        return lat, lon

    north, east = latlon_delta_to_meters(lat, lon, target_lat, target_lon)
    distance = math.hypot(north, east)
    if distance <= max_step_m:
        return target_lat, target_lon

    scale = max_step_m / distance
    step_north = north * scale
    step_east = east * scale
    dlat, dlon = meters_to_latlon_delta(lat, step_north, step_east)
    return lat + dlat, lon + dlon


def nearest_coffee_shop(lat: float, lon: float, shops: list[CoffeeShop]) -> CoffeeShop:
    return min(shops, key=lambda shop: distance_m(lat, lon, shop.lat, shop.lon))


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Approximate geodesic distance in meters using equirectangular projection."""
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    lon1_rad = math.radians(lon1)
    lon2_rad = math.radians(lon2)

    x = (lon2_rad - lon1_rad) * math.cos((lat1_rad + lat2_rad) / 2.0)
    y = lat2_rad - lat1_rad
    return 6371000.0 * math.hypot(x, y)


def latlon_delta_to_meters(lat: float, lon: float, target_lat: float, target_lon: float) -> tuple[float, float]:
    lat_mean_rad = math.radians((lat + target_lat) / 2.0)
    north = (target_lat - lat) * 111_320.0
    east = (target_lon - lon) * 111_320.0 * math.cos(lat_mean_rad)
    return north, east


def meters_to_latlon_delta(at_lat: float, north_m: float, east_m: float) -> tuple[float, float]:
    dlat = north_m / 111_320.0
    cos_lat = math.cos(math.radians(at_lat))
    if abs(cos_lat) < 1e-8:
        dlon = 0.0
    else:
        dlon = east_m / (111_320.0 * cos_lat)
    return dlat, dlon


def build_live_map(sim: WeatherWalkersSimulation, *, zoom: float = 16.5, height: str = "650px"):
    """Create and initialize an anymap-ts map for the simulation."""
    try:
        from simulated_city.maplibre_live import LiveMapLibreMap
    except Exception as exc:  # pragma: no cover
        raise ImportError(
            "Map support requires anymap-ts. Install with `pip install -e .[notebooks]`."
        ) from exc

    map_obj = LiveMapLibreMap(center=(sim.center_lon, sim.center_lat), zoom=zoom, height=height)
    map_obj.add_basemap("OpenStreetMap.Mapnik")
    map_obj.set_sky(sky_color=sim.sky_color)

    for shop in sim.coffee_shops:
        map_obj.add_marker(
            shop.lon,
            shop.lat,
            name=f"coffee-{shop.name}",
            color="#000000",
            popup=f"Coffee shop: {shop.name}",
        )

    for person in sim.people:
        map_obj.add_marker(
            person.lon,
            person.lat,
            name=person.person_id,
            color=person.color,
            popup=f"{person.name} | {person.mode}",
        )

    return map_obj


def refresh_live_map(map_obj, sim: WeatherWalkersSimulation) -> None:
    """Push current simulation positions/state to the map widget."""
    map_obj.set_sky(sky_color=sim.sky_color)
    for person in sim.people:
        popup = f"{person.name} | {person.mode}"
        if person.target_shop:
            popup += f" | {person.target_shop}"
        map_obj.move_marker(person.person_id, (person.lon, person.lat), color=person.color, popup=popup)


def run_realtime_loop(
    sim: WeatherWalkersSimulation,
    map_obj,
    *,
    duration_s: int = 60,
    dt_s: float = 1.0,
    verbose: bool = True,
) -> None:
    """Run simulation loop and update map in real time.

    This helper is designed for notebooks where `display(map_obj)` is already shown.
    """
    steps = int(duration_s / dt_s)
    for step in range(steps):
        sim.tick(dt_s=dt_s)
        refresh_live_map(map_obj, sim)
        if verbose:
            print(f"t={int((step + 1) * dt_s):>3}s weather={sim.weather}")
        time.sleep(dt_s)
