# web_flask

Flask web applications for the AirBnB clone v2 project (listening on 0.0.0.0:5000).

| File | Routes |
|------|--------|
| 0-hello_route.py | `/` |
| 1-hbnb_route.py | `/`, `/hbnb` |
| 2-c_route.py | + `/c/<text>` |
| 3-python_route.py | + `/python/(<text>)` |
| 4-number_route.py | + `/number/<n>` |
| 5-number_template.py | + `/number_template/<n>` |
| 6-number_odd_or_even.py | + `/number_odd_or_even/<n>` |
| 7-states_list.py | `/states_list` |
| 8-cities_by_states.py | `/cities_by_states` |
| 9-states.py | `/states`, `/states/<id>` |
| 10-hbnb_filters.py | `/hbnb_filters` |

Run from the repository root, e.g. `python3 -m web_flask.0-hello_route`.
Tasks 7-10 need the storage environment variables (`HBNB_TYPE_STORAGE`, ...).
