import logging
import sys, math
sys.path.insert(0, '../')
from planet_wars import Fleet, Planet, PlanetWars, issue_order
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
    growth_rate = weakest_avail_planet.growth_rate
    if weakest_avail_planet in state.neutral_planets():
        #issue: figure out how to send just the right size fleet and not too much
        #solution check if my strongest distance - strongest enemy distance is neg or pos
        #if negative that means were closer but if positive that means enemy is closer
        #if enemy closer than multiply by 5
        #if negative then don't multiply
        if closer_to_target > 0:
            conquer_cost =  (closer_to_target)*growth_rate + weakest_avail_planet.num_ships + 1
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


ENEMY_CONQUER_VALUE = 4 # TODO: tune
GROWTH_VALUE = 3

def calculate_planet_score(planet: Planet) -> int:
    pass

def spread_lowest_total_cost(state: PlanetWars):
    """
    The general idea behind my algorithm here is that I can use static scoring to check for where is the most effective planet to send ships to.
    
    The goal is to score planets based on:
        if enemy is targeting it (consider the additional cost of this too)
        target planet growth rate
        total ship cost to capture (based on growth rate and distance)
        recovery time overall
        recovery time for planet sending fleet
        
    An aggressive strategy to try might also include the following:
        attempting to swipe planets out from under the enemy if possible (when enemy sends fleet to planet we can capture and make uncapturable for the enemy, do that unless we can gain a larger total ship count through other means).

    Some things to look into:
        are we allowed to feed forward information, if so can we develop a strategy and modify it as the enemy makes their moves (and does this add anything to our bot's success)?

    Some tricks:
        we can check if a planet will become an enemy planet and calculate the actual cost based on that
    """
    # Calculate the relative costs for each target planet from each of our planets
    
    moves: dict[tuple[int, int], int] = {} # number of ships for move
    costs: dict[tuple[int, int], int] = {}
    capture_values: dict[int, int] = {} # For now, capture value is just growth rate (+ ENEMY_CONQUER_VALUE if owned by an enemy)
    enemy_targets: dict[int, Fleet] = {}
    already_targeted_destinations: set[int] = set()
    pending_ships: dict[int, int] = {}
    
    lowest_cost_cost: int = math.inf
    lowest_cost_move: tuple[int, int] | None = None

    #gets enemy planet with the the most ships
    enemy_planet_ships = {}
    for planet in state.enemy_planets():
        enemy_planet_ships[planet] = planet.num_ships
    if len(enemy_planet_ships) == 0:
        return False
    enemy_strongest_planet = max(enemy_planet_ships, key=enemy_planet_ships.get)
    
    # Prevent us from sending ships to a planet for no reason
    for fleet in state.my_fleets():
        already_targeted_destinations.add(fleet.destination_planet)

    for fleet in state.enemy_fleets():
        fleet: Fleet
        planet: Planet = state.planets[fleet.destination_planet]
        if planet.ID in pending_ships:
            pending_ships[planet.ID] += fleet.num_ships
        else:
            pending_ships[planet.ID] = fleet.num_ships
            
        enemy_targets[fleet.destination_planet] = fleet        
    
    # For now, disallow any planets with only 1 ship since we will never send from them anyways
    allowed_start_points: set[int] = {planet.ID for planet in state.my_planets() if planet.num_ships > (1 + pending_ships.get(planet.ID, 0))}
    
    for other in state.enemy_planets():
        if other.ID in already_targeted_destinations:
            continue
        
        for planet_id in allowed_start_points:
            planet = state.planets[planet_id]
            distance = state.distance(planet_id, other.ID)
            other_growth_rate = other.growth_rate
            total_required_ships_for_capture = other_growth_rate * distance + other.num_ships + 1
            capture_value = other_growth_rate + ENEMY_CONQUER_VALUE
            if total_required_ships_for_capture >= planet.num_ships or planet.num_ships - total_required_ships_for_capture < 1 + pending_ships.get(planet.ID, 0):
                continue # Not enough ships to capture

            costs[(planet_id, other.ID)] = total_required_ships_for_capture - GROWTH_VALUE * other_growth_rate + distance
            capture_values[(planet_id, other.ID)] = capture_value
            moves[(planet_id, other.ID)] = total_required_ships_for_capture
            if costs[(planet_id, other.ID)] < lowest_cost_cost:
                lowest_cost_cost = costs[(planet_id, other.ID)]
                lowest_cost_move = (planet_id, other.ID)
            

    for other in state.neutral_planets():
        if other.ID in already_targeted_destinations:
            continue
        
        turns_until_capture = math.inf
        if other.ID in enemy_targets:
            turns_until_capture = enemy_targets[other.ID].turns_remaining
        
        for planet_id in allowed_start_points:
            planet = state.planets[planet_id]
            distance = state.distance(planet_id, other.ID)
            other_growth_rate = other.growth_rate
            strongest_enemy_distance_target = state.distance(enemy_strongest_planet.ID,other.ID)
            my_strongest_distance_target = state.distance(planet_id,other.ID)
            closer_to_target = my_strongest_distance_target - strongest_enemy_distance_target
            if turns_until_capture > distance:
                if math.isinf(turns_until_capture):
                    # not targeted
                    if closer_to_target > 0:
                        ships_required =  (closer_to_target)*other_growth_rate + other.num_ships + 1
                    else :
                        ships_required = other.num_ships * 2
                    #ships_required = 7
                    capture_value = other_growth_rate
                    if ships_required >= planet.num_ships or planet.num_ships - ships_required < 1 + pending_ships.get(planet.ID, 0):
                        continue
                    
                    costs[(planet_id, other.ID)] = ships_required - GROWTH_VALUE * other_growth_rate + distance
                    capture_values[(planet_id, other.ID)] = capture_value
                    moves[(planet_id, other.ID)] = ships_required
                    if costs[(planet_id, other.ID)] < lowest_cost_cost:
                        lowest_cost_cost = costs[(planet_id, other.ID)]
                        lowest_cost_move = (planet_id, other.ID)
                        
                else:
                    # targeted, calculate number of ships required for hold and cost of holding
                    turns_before_attack_after_capture = turns_until_capture - distance
                    total_growth_before_attack = turns_before_attack_after_capture * other_growth_rate
                    ships_required_after_capture = max(0, enemy_targets[other.ID].num_ships - total_growth_before_attack) + 1
                    ships_required = ships_required_after_capture + other.num_ships # total number of ships required to capture and hold planet
                    capture_value = other_growth_rate + ENEMY_CONQUER_VALUE
                    if ships_required >= planet.num_ships or planet.num_ships - total_required_ships_for_capture < 1 + pending_ships.get(planet.ID, 0):
                        continue # Not enough ships on this planet
                    
                    costs[(planet_id, other.ID)] = ships_required - GROWTH_VALUE * other_growth_rate + distance
                    capture_values[(planet_id, other.ID)] = capture_value
                    moves[(planet_id, other.ID)] = ships_required
                    if costs[(planet_id, other.ID)] < lowest_cost_cost:
                        lowest_cost_cost = costs[(planet_id, other.ID)]
                        lowest_cost_move = (planet_id, other.ID)

    if lowest_cost_move is None:
        return False
    
    lowest_cost_move = min(costs.keys(), key=lambda move: costs[move])
    
    return issue_order(state, lowest_cost_move[0], lowest_cost_move[1], moves[lowest_cost_move])

def send_offensive_reinforcements(state: PlanetWars):
    targets: dict[int, int] = {}
    time: dict[int, int] = {}
    pending_ships: dict[int, int] = {}
    for fleet in state.my_fleets():
        fleet: Fleet
        planet: Planet = state.planets[fleet.destination_planet]
        if planet.ID in pending_ships:
            pending_ships[planet.ID] += fleet.num_ships
        else:
            pending_ships[planet.ID] = fleet.num_ships
        
    for fleet in state.enemy_fleets():
        fleet: Fleet
        planet: Planet = state.planets[fleet.destination_planet]
        if planet.owner == 0:
            total_when_reached = planet.num_ships + pending_ships.get(planet.ID, 0)
            time[fleet.destination_planet] = fleet.turns_remaining
            if total_when_reached <= fleet.num_ships:
                logging.info(f"Target for reinforce: {planet}")
                targets[fleet.destination_planet] = math.ceil((fleet.num_ships - total_when_reached + 1) * 1.5)
                time[fleet.destination_planet] = fleet.turns_remaining
                
        elif planet.owner == 1:
            total_when_reached = planet.num_ships + pending_ships.get(planet.ID, 0) + planet.growth_rate * fleet.turns_remaining
            time[fleet.destination_planet] = fleet.turns_remaining
            if total_when_reached <= fleet.num_ships:
                logging.info(f"Target for reinforce: {planet}")
                targets[fleet.destination_planet] = math.ceil((fleet.num_ships - total_when_reached + 1) * 1.5)
                time[fleet.destination_planet] = fleet.turns_remaining
    
    if len(targets) == 0:
        return False
    
    desired_target = min(targets.keys(), key=lambda p: targets[p])
    desired_distance = time[desired_target]
    desired_ships = targets[desired_target]
    
    closest_planet = None
    closest_distance = math.inf
        
    for planet in state.my_planets():
        distance = state.distance(planet.ID, desired_target)
        if distance > desired_distance:
            continue
        if planet.num_ships < desired_ships + 1:
            continue
        
        if distance < closest_distance:
            closest_distance = distance
            closest_planet = planet.ID
            
    if math.isinf(closest_distance):
        return False
    
    return issue_order(state, closest_planet, desired_target, desired_ships)

def defensive_reinforcements(state):
    my_planet_ships = {}
    for planet in state.my_planets():
        my_planet_ships[planet] = planet.num_ships

    if len(my_planet_ships) == 0:
        return False

    my_strongest_planet = max(my_planet_ships, key=my_planet_ships.get)
    reinforcement_size = math.ceil((4/10)*(my_strongest_planet.num_ships))
    planet_to_help = None

    pending = {}
    for fleet in state.my_fleets():
        fleet: Fleet
        if fleet.destination_planet in pending:
            pending[fleet.destination_planet] += fleet.num_ships
        else:
            pending[fleet.destination_planet] = fleet.num_ships
            

    for planet in state.my_planets():
        if (planet.num_ships + pending.get(planet.ID, 0)) < math.ceil((4/10)*(my_strongest_planet.num_ships)):
            planet_to_help = planet
    
    if planet_to_help is None or my_strongest_planet is None:
        return False
    
    return issue_order(state, my_strongest_planet.ID, planet_to_help.ID, reinforcement_size)