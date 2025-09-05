import random
import math
from deap import base, creator, tools, algorithms

# --- People and Destination ---
people = [
    ("Lisbon", "LIS"),
    ("Madrid", "MAD"),
    ("Paris", "CDG"),
    ("Dublin", "DUB"),
    ("Brussels", "BRU"),
    ("London", "LHR"),
]

destiny = "FCO"  # Rome
flights = {}

# --- Generate sample flights data ---
flights_file = "flights.txt"

with open(flights_file, "w") as f:
    for origin in [code for city, code in people]:
        for i in range(10):  # 10 random flights each direction
            depart_hour = random.randint(6, 20)
            arrive_hour = depart_hour + random.randint(1, 3)
            price = random.randint(100, 500)
            f.write(f"{origin},{destiny},{depart_hour:02d}:00,{arrive_hour:02d}:00,{price}\n")

            depart_hour = random.randint(6, 20)
            arrive_hour = depart_hour + random.randint(1, 3)
            price = random.randint(100, 500)
            f.write(f"{destiny},{origin},{depart_hour:02d}:00,{arrive_hour:02d}:00,{price}\n")

print("Sample flights.txt created with random data.")

# --- Load flights into dictionary ---
with open(flights_file) as f:
    for row in f:
        parts = row.strip().split(",")
        if len(parts) == 5:
            origin, destination, depart, arrival, price = parts
            flights.setdefault((origin, destination), [])
            flights[(origin, destination)].append((depart, arrival, int(price)))

print(f"Flights data loaded successfully! {len(flights)} routes available.")

# --- Helper: print schedule ---
def print_schedule(schedule):
    total_price = 0
    for i in range(len(schedule)//2):
        name, origin = people[i]
        go = flights[(origin, destiny)][schedule[i*2]]
        ret = flights[(destiny, origin)][schedule[i*2+1]]
        total_price += go[2] + ret[2]
        print(f"{name:10}{origin:8} {go[0]}-{go[1]} {go[2]} | {ret[0]}-{ret[1]} {ret[2]}")
    print("Total price:", total_price)
    return total_price

# --- Fitness function ---
def fitness_function(schedule):
    return sum(
        flights[(people[i][1], destiny)][schedule[i*2]][2] +
        flights[(destiny, people[i][1])][schedule[i*2+1]][2]
        for i in range(len(people))
    )

# --- Hill Climbing ---
def hill_climb():
    current = [random.randint(0, 9) for _ in range(len(people)*2)]
    best = current[:]
    best_cost = fitness_function(best)
    for _ in range(1000):
        neighbor = best[:]
        idx = random.randint(0, len(neighbor)-1)
        neighbor[idx] = random.randint(0, 9)
        cost = fitness_function(neighbor)
        if cost < best_cost:
            best, best_cost = neighbor, cost
    return best, best_cost

print("\n--- Hill Climbing ---")
best_solution, best_price = hill_climb()
print("Solution:", best_solution, "Cost:", best_price)
print_schedule(best_solution)

# --- Simulated Annealing ---
def simulated_annealing():
    current = [random.randint(0, 9) for _ in range(len(people)*2)]
    current_cost = fitness_function(current)
    T = 10000
    cooling = 0.995
    best = current[:]
    best_cost = current_cost
    while T > 1:
        neighbor = current[:]
        idx = random.randint(0, len(neighbor)-1)
        neighbor[idx] = random.randint(0, 9)
        cost = fitness_function(neighbor)
        if cost < best_cost or math.exp((current_cost - cost) / T) > random.random():
            current, current_cost = neighbor, cost
            if cost < best_cost:
                best, best_cost = neighbor[:], cost
        T *= cooling
    return best, best_cost

print("\n--- Simulated Annealing ---")
best_solution, best_price = simulated_annealing()
print("Solution:", best_solution, "Cost:", best_price)
print_schedule(best_solution)

# --- Genetic Algorithm (DEAP) ---
creator.create("FitnessMin", base.Fitness, weights=(-1.0,))
creator.create("Individual", list, fitness=creator.FitnessMin)

toolbox = base.Toolbox()
toolbox.register("attr_int", random.randint, 0, 9)
toolbox.register("individual", tools.initRepeat, creator.Individual, toolbox.attr_int, len(people)*2)
toolbox.register("population", tools.initRepeat, list, toolbox.individual)
toolbox.register("evaluate", lambda ind: (fitness_function(ind),))
toolbox.register("mate", tools.cxTwoPoint)
toolbox.register("mutate", tools.mutUniformInt, low=0, up=9, indpb=0.2)
toolbox.register("select", tools.selTournament, tournsize=3)

def run_ga():
    population = toolbox.population(n=100)
    algorithms.eaSimple(population, toolbox, cxpb=0.7, mutpb=0.2, ngen=50, verbose=False)
    best = tools.selBest(population, 1)[0]
    return best, fitness_function(best)

print("\n--- Genetic Algorithm ---")
best_solution, best_price = run_ga()
print("Solution:", best_solution, "Cost:", best_price)
print_schedule(best_solution)
