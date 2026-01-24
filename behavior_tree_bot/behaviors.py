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
    enemy_planet_ships = {}
    for planet in state.enemy_planets():
        enemy_planet_ships[planet] = planet.num_ships
    enemy_strongest_planet = max(enemy_planet_ships, key=enemy_planet_ships.get)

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
        conquer_cost = strongest_planet.num_ships / 2
    elif strongest_planet.num_ships > closest_planet.num_ships + 1:
        conquer_cost = closest_planet.num_ships + 1
    else:
        conquer_cost = strongest_planet.num_ships / 2
    #todo: change conquer_cost to increase for enemy planets to compensate for passive fleets
    #consider putting check inside of the behvior instead for now
    if not strongest_planet or not closest_planet:
        # No legal source or destination
        return False
    else:
        # (4) Send half the ships from my strongest planet to the weakest enemy planet.
        return issue_order(state, strongest_planet.ID, closest_planet.ID, conquer_cost)
    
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
    my_strongest_planet = max(planet_ships, key=planet_ships.get)

    enemy_planet_ships = {}
    for planet in state.enemy_planets():
        enemy_planet_ships[planet] = planet.num_ships
    if len(enemy_planet_ships) == 0:
        return False
    enemy_strongest_planet = max(enemy_planet_ships, key=enemy_planet_ships.get)

    not_my_planet_ships = {}
    for planet in state.not_my_planets():
        fleet_pursuing = False
        for fleet in state.my_fleets():
            if fleet.destination_planet == planet.ID:
                fleet_pursuing = True
                break
        if fleet_pursuing == True:
            continue
        not_my_planet_ships[planet] = planet.num_ships + state.distance(planet.ID,my_strongest_planet.ID)
    if len(not_my_planet_ships) <1:
                return False
    weakest_avail_planet = min(not_my_planet_ships,key = not_my_planet_ships.get)
    
    strongest_enemy_distance_target = state.distance(enemy_strongest_planet.ID,weakest_avail_planet.ID)
    my_strongest_distance_target = state.distance(my_strongest_planet.ID,weakest_avail_planet.ID)
    closer_to_target = my_strongest_distance_target - strongest_enemy_distance_target
    #negative = our planet is closer, positive = enemy is closer
    conquer_cost =  69
    if weakest_avail_planet in state.neutral_planets():
        #issue: figure out how to send just the right size fleet and not too much
        #solution check if my strongest distance - strongest enemy distance is neg or pos
        #if negative that means were closer but if positive that means enemy is closer
        #if enemy closer than multiply by 5
        #if negative then don't multiply
        if closer_to_target > 0:
            conquer_cost =  (closer_to_target)*5 + weakest_avail_planet.num_ships + 1
        elif closer_to_target < 0:
            conquer_cost =  weakest_avail_planet.num_ships *2
        for every in state.enemy_fleets():
            if every.destination_planet == weakest_avail_planet and every.turns_remaining < my_strongest_distance_target:
                conquer_cost = (my_strongest_distance_target - every.turns_remaining)*5 + weakest_avail_planet.num_ships + 1
    elif weakest_avail_planet in state.enemy_planets():
        growth = weakest_avail_planet.growth_rate
        conquer_cost = my_strongest_distance_target*growth + weakest_avail_planet.num_ships + 1
    else:
        conquer_cost = 1
    #todo: change conquer_cost to increase for enemy planets to compensate for passive fleets
    #consider putting check inside of the behvior instead for now
    if not my_strongest_planet or not weakest_avail_planet :
        # No legal source or destination
        return False
    else:
        # (4) Send half the ships from my strongest planet to the weakest enemy planet.
        return issue_order(state, my_strongest_planet.ID, weakest_avail_planet.ID, conquer_cost)

