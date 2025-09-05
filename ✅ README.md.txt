✅ README.md
# Flight Schedule Optimization

This project demonstrates **optimization algorithms** (Hill Climbing, Simulated Annealing, and Genetic Algorithm) applied to a **flight scheduling problem**. It generates random flight data and finds the most cost-effective schedule for multiple travelers.

---

## 📌 Features
- Generates random flight data between multiple cities and a destination.
- Loads flight data into a structured dictionary.
- Defines a **custom fitness function** to calculate total trip cost.
- Uses the following optimization algorithms:
  - **Hill Climbing**
  - **Simulated Annealing**
  - **Genetic Algorithm**
- Displays optimized flight schedules and total costs.

---

## 🛠️ Technologies Used
- **Python 3.14**
- [DEAP](https://github.com/DEAP/deap) (for evolutionary algorithms)
- `random` (for data generation)
- **Optimization Techniques**:
  - Hill Climbing
  - Simulated Annealing
  - Genetic Algorithm

---

## 📂 Project Structure


optimization/
│
├── homework1.py # Main script for optimization
├── flights.txt # Generated flight data file
└── README.md # Project documentation


---

## ⚙️ How It Works
1. Creates a sample `flights.txt` file with random flight schedules.
2. Loads the data into a dictionary for processing.
3. Defines a fitness function to calculate total travel cost for a given schedule.
4. Runs optimization algorithms to minimize the total cost.
5. Displays the best solutions and their costs.

---

## ▶️ Running the Project

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/optimization-project.git
cd optimization-project

2. Create a Virtual Environment
python -m venv venv
venv\Scripts\activate    # On Windows

3. Install Dependencies
pip install deap

4. Run the Script
python homework1.py

✅ Sample Output
Sample flights.txt created with random data.
Flights data loaded successfully! 12 routes available.

--- Hill Climbing ---
Solution: [2, 4, 0, 4, 5, 0, 5, 0, 8, 5, 3, 4] Cost: 1572
Lisbon    LIS      17:00-19:00 110 | 14:00-16:00 113
...
Total price: 1572

🔮 Future Improvements

Add time constraints (minimize waiting time).

Integrate real-world flight data via APIs.

Implement additional optimization algorithms like Particle Swarm Optimization.

👤 Author

Your Name
GitHub Profile


---