from simulated_city.weather_walkers import (
    TRIANGLEN_LAT,
    TRIANGLEN_LON,
    WeatherWalkersConfig,
    WeatherWalkersSimulation,
    distance_m,
    nearest_coffee_shop,
)


def test_people_start_near_trianglen() -> None:
    sim = WeatherWalkersSimulation(seed=123)

    assert len(sim.people) == 5
    for person in sim.people:
        radius = distance_m(person.lat, person.lon, TRIANGLEN_LAT, TRIANGLEN_LON)
        assert radius <= sim.config.start_radius_m + 0.5


def test_weather_toggles_every_interval() -> None:
    config = WeatherWalkersConfig(weather_interval_s=10.0)
    sim = WeatherWalkersSimulation(config=config, seed=1)

    assert sim.weather == "sunny"
    sim.tick(dt_s=9.0)
    assert sim.weather == "sunny"

    sim.tick(dt_s=1.0)
    assert sim.weather == "rain"

    sim.tick(dt_s=10.0)
    assert sim.weather == "sunny"


def test_nearest_shop_logic_picks_min_distance() -> None:
    sim = WeatherWalkersSimulation(seed=1)
    shop = nearest_coffee_shop(TRIANGLEN_LAT, TRIANGLEN_LON, sim.coffee_shops)

    d_selected = distance_m(TRIANGLEN_LAT, TRIANGLEN_LON, shop.lat, shop.lon)
    d_all = [distance_m(TRIANGLEN_LAT, TRIANGLEN_LON, s.lat, s.lon) for s in sim.coffee_shops]
    assert d_selected == min(d_all)


def test_rain_moves_people_closer_to_nearest_shop() -> None:
    config = WeatherWalkersConfig(weather_interval_s=1.0, rain_step_m=12.0)
    sim = WeatherWalkersSimulation(config=config, seed=7)

    person = sim.people[0]
    shop_before = nearest_coffee_shop(person.lat, person.lon, sim.coffee_shops)
    before = distance_m(person.lat, person.lon, shop_before.lat, shop_before.lon)

    sim.tick(dt_s=1.0)
    assert sim.weather == "rain"

    person_after = sim.people[0]
    shop_after = nearest_coffee_shop(person_after.lat, person_after.lon, sim.coffee_shops)
    after = distance_m(person_after.lat, person_after.lon, shop_after.lat, shop_after.lon)

    assert after < before


def test_sunny_walk_stays_within_roam_radius() -> None:
    config = WeatherWalkersConfig(roam_radius_m=180.0, random_step_m=8.0, weather_interval_s=10_000.0)
    sim = WeatherWalkersSimulation(config=config, seed=99)

    for _ in range(250):
        sim.tick(dt_s=1.0)

    for person in sim.people:
        radius = distance_m(person.lat, person.lon, TRIANGLEN_LAT, TRIANGLEN_LON)
        assert radius <= config.roam_radius_m + 12.0
