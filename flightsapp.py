import random
import mlrose_ky as mlrose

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

# --- Generate Sample flights.txt (if you don't have one) ---
flights_file = r"C:\users\USER flights.txt"

# Uncomment this block to create sample data
with open(flights_file, "w") as f:
    for origin in [code for city, code in people]:
        # Create 10 random flights in each direction
        for i in range(10):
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
        row = row.strip()
        if not row:
            continue

        parts = row.split(",")
        if len(parts) != 5:
            print(f"Skipping invalid row: {row}")
            continue

        origin, destination, depart, arrival, price = parts

        if not price.strip().isdigit():
            print(f"Skipping row with invalid price: {row}")
            continue

        flights.setdefault((origin, destination), [])
        flights[(origin, destination)].append((depart, arrival, int(price)))

print(f"Flights data loaded successfully! {len(flights)} routes available.")

# --- Print schedule function ---
def print_schedule(schedule):
    flight_id = -1
    total_price = 0
    for i in range(len(schedule) // 2):
        name = people[i][0]
        origin = people[i][1]
        flight_id += 1

        # Outbound flight
        if (origin, destiny) not in flights:
            print(f"No flight from {origin} to {destiny}")
            return
        go = flights[(origin, destiny)][schedule[flight_id]]
        total_price += go[2]

        flight_id += 1
        # Return flight
        if (destiny, origin) not in flights:
            print(f"No flight from {destiny} to {origin}")
            return
        ret = flights[(destiny, origin)][schedule[flight_id]]
        total_price += ret[2]

        print("%10s%10s %5s-%5s %3s %5s-%5s %3s" %
              (name, origin, go[0], go[1], go[2], ret[0], ret[1], ret[2]))

    print("Total price:", total_price)

# --- Fitness function ---
def fitness_function(schedule):
    flight_id = -1
    total_price = 0
    for i in range(len(schedule) // 2):
        origin = people[i][1]
        flight_id += 1
        go = flights[(origin, destiny)][schedule[flight_id]]
        total_price += go[2]
        flight_id += 1
        ret = flights[(destiny, origin)][schedule[flight_id]]
        total_price += ret[2]
    return total_price

# --- Optimization Problem ---
fitness = mlrose.CustomFitness(fitness_function)
problem = mlrose.DiscreteOpt(length=12, fitness_fn=fitness,
                              maximize=False, max_val=10)  # 0-9 (10 flights per route)

# --- Hill Climbing ---
best_solution, best_price, *_ = mlrose.hill_climb(problem)
print("\n--- Hill Climbing ---")
print("Solution:", best_solution, "Cost:", best_price)
print_schedule(best_solution)

# --- Simulated Annealing ---
best_solution, best_price, *_ = mlrose.simulated_annealing(
    problem,
    schedule=mlrose.GeomDecay(init_temp=1.0),
    max_attempts=100
)
print("\n--- Simulated Annealing ---")
print("Solution:", best_solution, "Cost:", best_price)
print_schedule(best_solution)

# --- Genetic Algorithm ---
best_solution, best_price, *_ = mlrose.genetic_alg(
    problem,
    pop_size=500,
    mutation_prob=0.1,
    max_attempts=100
)
print("\n--- Genetic Algorithm ---")
print("Solution:", best_solution, "Cost:", best_price)
print_schedule(best_solution)
