# Student Performance Evaluation System Using Fuzzy Logic

A Computational Intelligence (CI) college project implementing a **Mamdani Fuzzy Inference System (FIS)** to evaluate student academic performance based on multi-criteria assessment: attendance percentage, internal marks, assignment marks, and daily self-study hours.

---

## 📌 Project Overview

Traditional academic grading systems use rigid crisp boundaries (e.g., $Pass \ge 40\%$, $Distinction \ge 75\%$). In reality, student capability and consistency exhibit natural ambiguity. 

This project demonstrates **Fuzzy Logic as a Computational Intelligence technique**:
- Accepts continuous crisp student inputs.
- Fuzzifies them into overlapping linguistic sets: **Low**, **Medium**, and **High**.
- Evaluates a knowledge base of expert **IF-THEN rules** using Mamdani min-max composition.
- Converts the aggregated fuzzy output back into a crisp performance score ($0–100$) using **Centroid Defuzzification**.
- Classifies the score into four performance tiers: **Poor**, **Average**, **Good**, and **Excellent**, accompanied by diagnostic recommendations.

---

## 🛠️ Technologies Used

In strict compliance with project constraints, only the following libraries are used:
1. **Python 3.x** — Core programming language.
2. **Streamlit** — Web application framework for the user interface.
3. **Scikit-Fuzzy (`skfuzzy`)** — Fuzzy logic modeling, antecedents, consequents, rules, and inference.
4. **NumPy** — Universe discretization and numerical vector calculations.
5. **Pandas** — Structured presentation of input metrics and degree-of-membership tables.
6. **Matplotlib** — Visualization of membership functions and defuzzified outputs.
7. **SciPy** — Underlying computational support for `skfuzzy`.

> **Note:** No external databases, Machine Learning models, or complex JavaScript frameworks are used.

---

## 📁 Project Structure

```
student_fuzzy_system/
│
├── app.py              # Main Streamlit web application & interactive dashboard
├── fuzzy_system.py     # Fuzzy Inference System (Fuzzification, Rules, Defuzzification, Plots)
├── requirements.txt    # Python package dependencies
└── README.md           # Project documentation and viva preparation guide
```

---

## 🚀 How to Run the Project

### 1. Open Terminal or PowerShell
Navigate to the project directory:
```bash
cd "C:\Users\Yogesh Patil\.gemini\antigravity\scratch\student_fuzzy_system"
```

### 2. Install Required Dependencies
```bash
pip install -r requirements.txt
```

### 3. Launch the Application
```bash
streamlit run app.py
```
The application will automatically open in your default browser at `http://localhost:8501`.

---

## 🧮 Mathematical & Computational Details

### 1. Universes of Discourse
- $\text{Attendance} \in [0, 100]\%$
- $\text{Internal Marks} \in [0, 100]$
- $\text{Assignment Marks} \in [0, 100]$
- $\text{Daily Study Hours} \in [0, 12]\text{ hrs}$
- $\text{Performance Score (Output)} \in [0, 100]$

### 2. Membership Function
Triangular membership functions (`trimf`) are defined by a triplet $[a, b, c]$:
$$\mu_A(x) = \max\left(0, \min\left(\frac{x - a}{b - a}, \frac{c - x}{c - b}\right)\right)$$

### 3. Defuzzification Formula (Centroid / Center of Gravity)
The crisp performance score $z^*$ is obtained by computing the center of area of the aggregated fuzzy set:
$$z^* = \frac{\int z \cdot \mu_C(z) \, dz}{\int \mu_C(z) \, dz} \approx \frac{\sum_{i=1}^{n} z_i \cdot \mu_C(z_i)}{\sum_{i=1}^{n} \mu_C(z_i)}$$

### 4. Classification Tiers
| Score Range | Category | Action / Academic Standing |
| :--- | :--- | :--- |
| $0 \le \text{Score} < 40$ | **Poor** | Immediate remedial intervention required |
| $40 \le \text{Score} < 65$ | **Average** | Satisfactory, requires consistency in weak areas |
| $65 \le \text{Score} < 85$ | **Good** | Solid performance with strong academic potential |
| $85 \le \text{Score} \le 100$ | **Excellent** | Outstanding academic standing across all criteria |

---

## 🎓 College Viva Voce — Key Questions & Answers

1. **Why use Fuzzy Logic instead of a weighted average or machine learning?**
   - *Weighted average* requires rigid linear weight assignment and fails to model non-linear linguistic criteria (e.g., "even if internal marks are high, very low attendance should severely impact performance").
   - *Machine Learning* requires large labeled training datasets and functions as a black box.
   - *Fuzzy Logic* is a white-box Computational Intelligence technique that models expert human reasoning transparently through interpretable IF-THEN rules.

2. **Why does 0 attendance and 0 marks output ~13 instead of 0?**
   - The output uses **Centroid Defuzzification**. For the "Poor" triangular fuzzy set spanning $[0, 0, 40]$, the center of gravity of the triangle is at $\frac{0 + 0 + 40}{3} \approx 13.33$. Centroid defuzzification naturally measures the center of the active area rather than an extreme endpoint.

3. **What is the difference between Mamdani and Takagi-Sugeno inference?**
   - In **Mamdani**, both the antecedents (inputs) and consequents (outputs) are fuzzy linguistic sets (e.g., `THEN Performance is Good`). This requires defuzzification and mirrors human language.
   - In **Takagi-Sugeno**, the consequent is a mathematical function or constant ($y = ax + b$).

4. **What operators are used for AND and OR in Mamdani inference?**
   - **Fuzzy AND (Intersection):** Min operator $\min(\mu_A(x), \mu_B(y))$
   - **Fuzzy OR (Union):** Max operator $\max(\mu_A(x), \mu_B(y))$

---

## Learning Outcomes

- Understanding fuzzy logic and membership functions.
- Implementing fuzzy inference rules.
- Evaluating student academic performance.
- Developing a user-friendly dashboard using Streamlit.


-This is my first project of collage 
-And 2nd project its fuzzy logit 

