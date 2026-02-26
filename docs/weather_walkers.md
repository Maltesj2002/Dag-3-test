# Weather Walkers (Trianglen)

This page defines a beginner-friendly simulation scenario for the workshop.

## Goal

You simulate five people near Trianglen in Copenhagen.

- In sunny weather, people walk randomly.
- In rain, people go to the nearest coffee shop and wait.
- Weather changes every 10 seconds.
- Sky color changes with weather.

## Behavior rules

1. Start with five people around Trianglen.
2. Assign each person a random name and a unique color.
3. Toggle weather every 10 seconds: `sunny` ↔ `rain`.
4. If weather is `sunny`, each person takes a random movement step.
5. If weather is `rain`, each person moves toward the nearest coffee shop.
6. Show coffee shops as black markers.
7. Show sky color:
   - sunny: blue
   - rain: black

## Defaults

- Trianglen center: `lat=55.6997`, `lon=12.5762`
- Start radius around center: `80 m`
- Random-walk step size: `4 m` per tick
- Tick interval: `1 second`
- Weather interval: `10 seconds`

## Default coffee shops (editable)

- Original Coffee Trianglen: `(55.6999, 12.5758)`
- Lagkagehuset Trianglen: `(55.7002, 12.5766)`
- Joe & The Juice (Østerbro): `(55.6989, 12.5781)`
- Andersen Bakery (Østerbro area): `(55.7010, 12.5749)`
- Kafferiet (Østerbro area): `(55.6978, 12.5790)`

## Run

Install notebooks extra first:

```bash
pip install -e ".[notebooks]"
```

Then run the demo script:

```bash
python scripts/demo/03_weather_walkers.py
```
