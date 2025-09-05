# -*- coding: utf-8 -*-
"""
Optimization GUI for Optimization Algorithms
Author: FIZ SYSTEMS CONSULTING NIG LTD
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random
import numpy as np

# -----------------------------
# Optimization functions (simplified)
# -----------------------------
def hill_climb(fitness_fn, length, max_val, iterations=1000):
    current = [random.randint(0, max_val-1) for _ in range(length)]
    best = current[:]
    best_fitness = fitness_fn(best)
    for _ in range(iterations):
        neighbor = current[:]
        idx = random.randint(0, length-1)
        neighbor[idx] = random.randint(0, max_val-1)
        neighbor_fitness = fitness_fn(neighbor)
        if neighbor_fitness > best_fitness:
            best = neighbor[:]
            best_fitness = neighbor_fitness
            current = neighbor[:]
    return best, best_fitness

def simulated_annealing(fitness_fn, length, max_val, max_iters=1000, temp=100, cooling_rate=0.99):
    current = [random.randint(0, max_val-1) for _ in range(length)]
    best = current[:]
    best_fitness = fitness_fn(best)
    for _ in range(max_iters):
        neighbor = current[:]
        idx = random.randint(0, length-1)
        neighbor[idx] = random.randint(0, max_val-1)
        delta = fitness_fn(neighbor) - fitness_fn(current)
        if delta > 0 or random.random() < np.exp(delta / temp):
            current = neighbor[:]
            if fitness_fn(current) > best_fitness:
                best = current[:]
                best_fitness = fitness_fn(best)
        temp *= cooling_rate
    return best, best_fitness

def genetic_algorithm(fitness_fn, length, max_val, pop_size=100, mutation_prob=0.1, generations=200):
    population = [[random.randint(0, max_val-1) for _ in range(length)] for _ in range(pop_size)]
    for _ in range(generations):
        fitness_vals = [fitness_fn(ind) for ind in population]
        sorted_pop = [x for _, x in sorted(zip(fitness_vals, population), key=lambda pair: pair[0], reverse=True)]
        population = sorted_pop[:pop_size//2]
        offspring = []
        while len(offspring) < pop_size//2:
            p1, p2 = random.sample(population, 2)
            idx = random.randint(1, length-1)
            child = p1[:idx] + p2[idx:]
            if random.random() < mutation_prob:
                m_idx = random.randint(0, length-1)
                child[m_idx] = random.randint(0, max_val-1)
            offspring.append(child)
        population += offspring
    fitness_vals = [fitness_fn(ind) for ind in population]
    best_idx = np.argmax(fitness_vals)
    return population[best_idx], fitness_vals[best_idx]

# -----------------------------
# Example Data
# -----------------------------
products = [
    ("Refrigerator A", 0.751, 999.90),
    ("Cell phone", 0.0000899, 2911.12),
    ("TV 55", 0.400, 4346.99),
    ("TV 50", 0.290, 3999.90),
    ("TV 42", 0.200, 2999.00),
]

available_space = 3

weights = [10, 8, 5, 7, 6]
values = [40, 30, 20, 25, 24]
max_weight = 15

coords = [(0, 0), (1, 5), (2, 3), (5, 4), (6, 1)]

jobs = [2, 4, 6, 8, 3, 5]
machines = 2

# -----------------------------
# Fitness Functions
# -----------------------------
def fitness_products(solution):
    cost = 0
    space_used = 0
    for i in range(len(solution)):
        if solution[i] == 1:
            cost += products[i][2]
            space_used += products[i][1]
    if space_used > available_space:
        return 0
    return cost

def fitness_knapsack(solution):
    total_weight = sum([w for w, s in zip(weights, solution) if s == 1])
    total_value = sum([v for v, s in zip(values, solution) if s == 1])
    if total_weight > max_weight:
        return 0
    return total_value

def fitness_tsp(solution):
    dist = 0
    for i in range(len(solution)-1):
        dist += np.linalg.norm(np.array(coords[solution[i]]) - np.array(coords[solution[i+1]]))
    dist += np.linalg.norm(np.array(coords[solution[-1]]) - np.array(coords[solution[0]]))
    return -dist

def fitness_jobs(solution):
    machine_times = [0] * machines
    for job, machine in enumerate(solution):
        machine_times[machine] += jobs[job]
    return -max(machine_times)

# -----------------------------
# GUI
# -----------------------------
def run_optimization():
    example = example_var.get()
    algorithm = algorithm_var.get()
    try:
        iterations = int(iter_entry.get())
    except:
        iterations = 100

    if example == "Transportation":
        fitness_fn = fitness_products
        length = len(products)
        max_val = 2
    elif example == "Knapsack":
        fitness_fn = fitness_knapsack
        length = len(weights)
        max_val = 2
    elif example == "TSP":
        fitness_fn = fitness_tsp
        length = len(coords)
        max_val = len(coords)
    elif example == "Job Scheduling":
        fitness_fn = fitness_jobs
        length = len(jobs)
        max_val = machines
    else:
        messagebox.showerror("Error", "Select a valid example!")
        return

    if algorithm == "Hill Climbing":
        best, cost = hill_climb(fitness_fn, length, max_val, iterations)
    elif algorithm == "Simulated Annealing":
        best, cost = simulated_annealing(fitness_fn, length, max_val, max_iters=iterations)
    elif algorithm == "Genetic Algorithm":
        best, cost = genetic_algorithm(fitness_fn, length, max_val, generations=iterations)
    else:
        messagebox.showerror("Error", "Select a valid algorithm!")
        return

    result_text.set(f"Best Solution: {best}\nFitness/Cost: {round(cost,2)}")

# -----------------------------
# Tkinter GUI Layout
# -----------------------------
root = tk.Tk()
root.title("Optimization Algorithms GUI")

example_var = tk.StringVar(value="Transportation")
algorithm_var = tk.StringVar(value="Hill Climbing")
result_text = tk.StringVar()

ttk.Label(root, text="Select Example:").grid(row=0, column=0, padx=5, pady=5)
ttk.Combobox(root, textvariable=example_var, values=["Transportation", "Knapsack", "TSP", "Job Scheduling"]).grid(row=0, column=1)

ttk.Label(root, text="Select Algorithm:").grid(row=1, column=0, padx=5, pady=5)
ttk.Combobox(root, textvariable=algorithm_var, values=["Hill Climbing", "Simulated Annealing", "Genetic Algorithm"]).grid(row=1, column=1)

ttk.Label(root, text="Iterations / Generations:").grid(row=2, column=0, padx=5, pady=5)
iter_entry = ttk.Entry(root)
iter_entry.insert(0, "100")
iter_entry.grid(row=2, column=1)

ttk.Button(root, text="Run Optimization", command=run_optimization).grid(row=3, column=0, columnspan=2, pady=10)

ttk.Label(root, textvariable=result_text).grid(row=4, column=0, columnspan=2, padx=5, pady=5)

root.mainloop()
