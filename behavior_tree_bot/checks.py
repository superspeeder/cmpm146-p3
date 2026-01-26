

def if_neutral_planet_available(state):
    return any(state.neutral_planets())

def if_enemy_planet_available(state):
    return any(state.enemy_planets())


def have_largest_fleet(state):
    return sum(planet.num_ships for planet in state.my_planets()) \
             + sum(fleet.num_ships for fleet in state.my_fleets()) \
           > sum(planet.num_ships for planet in state.enemy_planets()) \
             + sum(fleet.num_ships for fleet in state.enemy_fleets())

def if_fleet_pursuing_closest(state):
  if len(state.my_planets())< 1:
        return False
  
  planet_ships = {}
  for planet in state.my_planets():
      planet_ships[planet] = planet.num_ships

  strongest_planet = max(planet_ships, key=planet_ships.get)

  all_planets = state.neutral_planets() + state.enemy_planets()
  planet_distances = {}
  for planet in all_planets:
      distance = state.distance(strongest_planet.ID, planet.ID)
      planet_distances[distance] = planet
  min_distance = min(planet_distances.keys())
  closest_planet = planet_distances[min_distance]

  for fleet in state.my_fleets():
      if fleet.destination_planet == closest_planet.ID:
          return False
      
def if_enroute_fleet_reinforcements(state):

      
  return True
