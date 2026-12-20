# In models/state.py make sure you have these imports at the top:
#     from os import getenv
#     import models
#     from models.city import City
# and this getter INSIDE the State class (the DBStorage "cities" relationship
# stays as it is, only the getter is added for FileStorage):

    if getenv("HBNB_TYPE_STORAGE") != "db":
        @property
        def cities(self):
            """Return the list of City objects linked to this State."""
            return [city for city in models.storage.all(City).values()
                    if city.state_id == self.id]
