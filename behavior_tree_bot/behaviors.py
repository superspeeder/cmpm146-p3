import sys
sys.path.insert(0, '../')
from planet_wars import issue_order
from heapq import heappop, heappush


def attack_weakest_enemy_planet(state):
    # (1) If we currently have a fleet in flight, abort plan.
    if len(state.my_fleets()) >= 1:
        return False

    # (2) Find my strongest planet.
    strongest_planet = max(state.my_planets(), key=lambda t: t.num_ships, default=None)

    # (3) Find the weakest enemy planet.
    weakest_planet = min(state.enemy_planets(), key=lambda t: t.num_ships, default=None)

    if not strongest_planet or not weakest_planet:
        # No legal source or destination
        return False
    else:
        # (4) Send half the ships from my strongest planet to the weakest enemy planet.
        return issue_order(state, strongest_planet.ID, weakest_planet.ID, strongest_planet.num_ships / 2)
    
def attack_strongest_enemy_planet(state):
    # (1) If we currently have a fleet in flight, abort plan.
    if len(state.my_fleets()) >= 1:
        return False

    # (2) Find my strongest planet.
    strongest_planet = max(state.my_planets(), key=lambda t: t.num_ships, default=None)

    # (3) Find the weakest enemy planet.
    enemy_strongest_planet = max(state.enemy_planets(), key=lambda t: t.num_ships, default=None)

    if not strongest_planet or not enemy_strongest_planet:
        # No legal source or destination
        return False
    else:
        # (4) Send half the ships from my strongest planet to the weakest enemy planet.
        return issue_order(state, strongest_planet.ID, enemy_strongest_planet.ID, strongest_planet.num_ships / 2)


def spread_to_weakest_neutral_planet(state):
    # (1) If we currently have a fleet in flight, just do nothing.
    if len(state.my_fleets()) >= 1:
        return False

    # (2) Find my strongest planet.
    strongest_planet = max(state.my_planets(), key=lambda p: p.num_ships, default=None)

    # (3) Find the weakest neutral planet.
    weakest_planet = min(state.neutral_planets(), key=lambda p: p.num_ships, default=None)

    if not strongest_planet or not weakest_planet:
        # No legal source or destination
        return False
    else:
        # (4) Send half the ships from my strongest planet to the weakest enemy planet.
        return issue_order(state, strongest_planet.ID, weakest_planet.ID, strongest_planet.num_ships / 2)
    
def spread_to_closest_planet(state):
    # (1) If we currently have a fleet in flight, just do nothing.
    if len(state.my_fleets()) >= 3:
        return False
    if len(state.my_planets())< 1:
        return False
    # for each planet i own, get the number of ships
    planet_ships = {}
    for planet in state.my_planets():
        planet_ships[planet] = planet.num_ships

    strongest_planet = max(planet_ships, key=planet_ships.get)

    planet_distances = {}
    for planet in state.not_my_planets():
        distance = state.distance(strongest_planet.ID, planet.ID)
        planet_distances[distance] = planet
    min_distance = min(planet_distances.keys())
    
    closest_planet = planet_distances[min_distance]
    
    for fleet in state.my_fleets():
        while fleet.destination_planet == closest_planet.ID:
            planet_distances.pop(min_distance)
            if len(planet_distances) <1:
                return False
            min_distance = min(planet_distances.keys())
    
            closest_planet = planet_distances[min_distance]
      
    if closest_planet in state.enemy_planets():
        planet_cost = strongest_planet.num_ships / 2
    elif strongest_planet.num_ships > closest_planet.num_ships + 1:
        planet_cost = closest_planet.num_ships + 1
    else:
        planet_cost = strongest_planet.num_ships / 2
    #todo: change planet_cost to increase for enemy planets to compensate for passive fleets
    #consider putting check inside of the behvior instead for now
    if not strongest_planet or not closest_planet:
        # No legal source or destination
        return False
    else:
        # (4) Send half the ships from my strongest planet to the weakest enemy planet.
        return issue_order(state, strongest_planet.ID, closest_planet.ID, planet_cost)
    
def spread_to_cheapest_planet(state):
    # (1) If we currently have a fleet in flight, just do nothing.
    if len(state.my_fleets()) >= 3:
        return False
    if len(state.my_planets())< 1:
        return False
    # for each planet i own, get the number of ships
    planet_ships = {}
    for planet in state.my_planets():
        planet_ships[planet] = planet.num_ships
    strongest_planet = max(planet_ships, key=planet_ships.get)

    not_my_planet_ships = {}
    for planet in state.not_my_planets():
        ship_count = planet.num_ships
        not_my_planet_ships[planet] = ship_count
    if len(not_my_planet_ships) <1:
                return False
    weakest_avail_planet = min(not_my_planet_ships,key = not_my_planet_ships.get)
    
    
    for fleet in state.my_fleets():
        while fleet.destination_planet == weakest_avail_planet.ID:
            not_my_planet_ships.pop(weakest_avail_planet)
            if len(not_my_planet_ships) <1:
                return False
            weakest_avail_planet = min(not_my_planet_ships,key = not_my_planet_ships.get)
      
    if weakest_avail_planet in state.enemy_planets():
        planet_cost = strongest_planet.num_ships / 2
    elif strongest_planet.num_ships > weakest_avail_planet.num_ships + 1:
        planet_cost = weakest_avail_planet.num_ships + 1
    else:
        planet_cost = strongest_planet.num_ships / 2
    #todo: change planet_cost to increase for enemy planets to compensate for passive fleets
    #consider putting check inside of the behvior instead for now
    if not strongest_planet or not weakest_avail_planet:
        # No legal source or destination
        return False
    else:
        # (4) Send half the ships from my strongest planet to the weakest enemy planet.
        return issue_order(state, strongest_planet.ID, weakest_avail_planet.ID, planet_cost)

