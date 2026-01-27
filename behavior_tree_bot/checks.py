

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
  return True
      
def if_enroute_fleet_reinforcements(state):
  fleets_enroute_count = {} #key is planet and value is num of fleets enroute
  for my_fleet in state.my_fleets():
      if my_fleet.destination_planet not in fleets_enroute_count:
          fleets_enroute_count[my_fleet.destination_planet] = 1
      else:
          fleets_enroute_count[my_fleet.destination_planet] += 1

      for enemy_fleet in state.enemy_fleets():
          if my_fleet.destination_planet == enemy_fleet.destination_planet and state.planets[my_fleet.destination_planet].owner == 0 and (enemy_fleet.num_ships - state.planets[my_fleet.destination_planet].num_ships) > 0 and fleets_enroute_count[my_fleet.destination_planet] < 2:
          #if statement checks if my_fleet and enemy_fleet have same target, if target is a neutral planet, if enemys fleet have enough to conquer, and if there are already reinforcements enroute
            return True

  def if_enemy_dominating(state):
    all_planets_list = state.not_my_planets() + state.my_planets()
    if len(state.enemy_planets()) > (1/2)(len(all_planets_list)):
        return True

      
  
