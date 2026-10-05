"""
================================================================================
Student Performance Evaluation System Using Fuzzy Logic
Computational Intelligence (CI) College Project
================================================================================

This module implements a complete Mamdani-type Fuzzy Inference System (FIS).
Key Fuzzy Logic stages implemented:
  1. Universe of Discourse Definition (NumPy)
  2. Fuzzification & Membership Functions (Low, Medium, High)
  3. Knowledge Base & Fuzzy IF-THEN Rules (Mamdani Min-Max Inference)
  4. Aggregation of Rule Outputs
  5. Defuzzification via Centroid (Center of Gravity) Method
  6. Performance Categorization (Poor, Average, Good, Excellent)
  7. Personalized Academic Recommendations
  8. Matplotlib Visualizations of Fuzzy Sets & Membership Curves
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import skfuzzy as fuzz
from skfuzzy import control as ctrl


# ==============================================================================
# 1. FUZZY SYSTEM ARCHITECTURE & INITIALIZATION
# ==============================================================================

def initialize_fuzzy_system():
    """
    Initializes the Antecedents (inputs), Consequent (output),
    defines the Universe of Discourse for each variable, and
    sets up the Triangular Membership Functions (trimf).

    Returns:
        tuple: (simulation, antecedents_dict, consequent, universes_dict)
    """

    # --------------------------------------------------------------------------
    # Step 1: Define Universes of Discourse (Discretized via NumPy)
    # --------------------------------------------------------------------------
    # Attendance: 0 to 100%
    universe_attendance = np.arange(0, 101, 1)
    
    # Internal Marks: 0 to 100 marks
    universe_internal = np.arange(0, 101, 1)
    
    # Assignment Marks: 0 to 100 marks
    universe_assignment = np.arange(0, 101, 1)
    
    # Daily Study Hours: 0 to 12 hours
    universe_study_hours = np.arange(0, 13, 1)
    
    # Output Performance Score: 0 to 100
    universe_performance = np.arange(0, 101, 1)

    # --------------------------------------------------------------------------
    # Step 2: Define Antecedents (Inputs) and Consequent (Output)
    # --------------------------------------------------------------------------
    attendance = ctrl.Antecedent(universe_attendance, 'attendance')
    internal = ctrl.Antecedent(universe_internal, 'internal')
    assignment = ctrl.Antecedent(universe_assignment, 'assignment')
    study_hours = ctrl.Antecedent(universe_study_hours, 'study_hours')
    performance = ctrl.Consequent(universe_performance, 'performance')

    # --------------------------------------------------------------------------
    # Step 3: Fuzzification - Assigning Membership Functions (trimf)
    # --------------------------------------------------------------------------
    # Triangular membership functions: trimf(x, [a, b, c])
    #   a = left foot (membership = 0)
    #   b = peak (membership = 1)
    #   c = right foot (membership = 0)
    # Overlapping regions ensure continuous membership values without gaps.

    # --- Attendance Membership Functions ---
    # Low: 0% to 50% (Peak at 0%)
    attendance['low'] = fuzz.trimf(attendance.universe, [0, 0, 50])
    # Medium: 35% to 85% (Peak at 65%)
    attendance['medium'] = fuzz.trimf(attendance.universe, [35, 65, 85])
    # High: 70% to 100% (Peak at 100%)
    attendance['high'] = fuzz.trimf(attendance.universe, [70, 100, 100])

    # --- Internal Marks Membership Functions ---
    internal['low'] = fuzz.trimf(internal.universe, [0, 0, 50])
    internal['medium'] = fuzz.trimf(internal.universe, [35, 65, 85])
    internal['high'] = fuzz.trimf(internal.universe, [70, 100, 100])

    # --- Assignment Marks Membership Functions ---
    assignment['low'] = fuzz.trimf(assignment.universe, [0, 0, 50])
    assignment['medium'] = fuzz.trimf(assignment.universe, [35, 65, 85])
    assignment['high'] = fuzz.trimf(assignment.universe, [70, 100, 100])

    # --- Study Hours Membership Functions ---
    study_hours['low'] = fuzz.trimf(study_hours.universe, [0, 0, 5])
    study_hours['medium'] = fuzz.trimf(study_hours.universe, [3, 6, 9])
    study_hours['high'] = fuzz.trimf(study_hours.universe, [7, 12, 12])

    # --- Performance Output Membership Functions ---
    # Poor: 0 to 40 (Peak at 0)
    performance['poor'] = fuzz.trimf(performance.universe, [0, 0, 40])
    # Average: 25 to 75 (Peak at 50)
    performance['average'] = fuzz.trimf(performance.universe, [25, 50, 75])
    # Good: 60 to 90 (Peak at 75)
    performance['good'] = fuzz.trimf(performance.universe, [60, 75, 90])
    # Excellent: 75 to 100 (Peak at 100)
    performance['excellent'] = fuzz.trimf(performance.universe, [75, 100, 100])

    # --------------------------------------------------------------------------
    # Step 4: Knowledge Base - IF-THEN Fuzzy Rules
    # --------------------------------------------------------------------------
    # In Mamdani inference:
    #   - AND operator corresponds to minimum: min(mu_A, mu_B)
    #   - OR operator corresponds to maximum: max(mu_A, mu_B)
    rules = [
        # --- POOR Performance Rules ---
        # If attendance is low AND internal marks are low -> Poor
        ctrl.Rule(attendance['low'] & internal['low'], performance['poor']),
        # If internal marks are low AND assignment marks are low -> Poor
        ctrl.Rule(internal['low'] & assignment['low'], performance['poor']),
        # If internal marks are low AND study hours are low -> Poor
        ctrl.Rule(internal['low'] & study_hours['low'], performance['poor']),
        # If attendance is low AND assignment marks are low -> Poor
        ctrl.Rule(attendance['low'] & assignment['low'], performance['poor']),
        # If attendance is low AND study hours are low -> Poor
        ctrl.Rule(attendance['low'] & study_hours['low'], performance['poor']),
        # Rule reflecting user requirement: IF attendance is low OR marks are low THEN performance is poor
        ctrl.Rule(attendance['low'] | internal['low'], performance['poor']),

        # --- AVERAGE Performance Rules ---
        # IF attendance is medium AND marks are medium THEN performance is average
        ctrl.Rule(attendance['medium'] & internal['medium'], performance['average']),
        ctrl.Rule(internal['medium'] & assignment['medium'], performance['average']),
        ctrl.Rule(attendance['low'] & internal['high'], performance['average']),
        ctrl.Rule(attendance['high'] & internal['low'], performance['average']),
        ctrl.Rule(internal['medium'] & study_hours['medium'], performance['average']),
        ctrl.Rule(assignment['low'] & internal['medium'], performance['average']),
        ctrl.Rule(attendance['medium'] & study_hours['medium'], performance['average']),
        ctrl.Rule(attendance['medium'] & assignment['medium'], performance['average']),

        # --- GOOD Performance Rules ---
        ctrl.Rule(internal['high'] & assignment['medium'], performance['good']),
        ctrl.Rule(internal['medium'] & assignment['high'], performance['good']),
        ctrl.Rule(attendance['high'] & internal['medium'], performance['good']),
        ctrl.Rule(internal['high'] & study_hours['medium'], performance['good']),
        ctrl.Rule(attendance['medium'] & internal['high'] & assignment['medium'], performance['good']),
        ctrl.Rule(assignment['high'] & study_hours['high'] & internal['medium'], performance['good']),
        ctrl.Rule(attendance['high'] & assignment['high'] & internal['medium'], performance['good']),

        # --- EXCELLENT Performance Rules ---
        # IF attendance is high AND internal marks are high AND assignment marks are high THEN performance is excellent
        ctrl.Rule(attendance['high'] & internal['high'] & assignment['high'], performance['excellent']),
        ctrl.Rule(internal['high'] & assignment['high'] & study_hours['high'], performance['excellent']),
        ctrl.Rule(attendance['high'] & internal['high'] & study_hours['high'], performance['excellent']),
        ctrl.Rule(attendance['medium'] & internal['high'] & assignment['high'] & study_hours['high'], performance['excellent']),
        ctrl.Rule(attendance['high'] & internal['high'] & assignment['high'] & study_hours['high'], performance['excellent'])
    ]

    # --------------------------------------------------------------------------
    # Step 5: Control System & Simulation (Inference Engine)
    # --------------------------------------------------------------------------
    # Defuzzification method defaults to 'centroid' (Center of Gravity)
    performance.defuzzify_method = 'centroid'
    system = ctrl.ControlSystem(rules)
    simulation = ctrl.ControlSystemSimulation(system)

    antecedents_dict = {
        'attendance': attendance,
        'internal': internal,
        'assignment': assignment,
        'study_hours': study_hours
    }

    universes_dict = {
        'attendance': universe_attendance,
        'internal': universe_internal,
        'assignment': universe_assignment,
        'study_hours': universe_study_hours,
        'performance': universe_performance
    }

    return simulation, antecedents_dict, performance, universes_dict, rules


# ==============================================================================
# 2. MEMBERSHIP DEGREE EVALUATION (FUZZIFICATION DETAILS)
# ==============================================================================

def get_membership_degrees(attendance_val, internal_val, assignment_val, study_val):
    """
    Computes exact fuzzy membership degrees mu(x) in [0, 1] for each linguistic set.
    Uses skfuzzy.interp_membership to calculate the degree of belongingness.

    Returns:
        pd.DataFrame: A structured table showing Low, Medium, High memberships.
    """
    # Universe arrays
    u_pct = np.arange(0, 101, 1)
    u_hrs = np.arange(0, 13, 1)

    # Attendance membership curves
    att_low_mf = fuzz.trimf(u_pct, [0, 0, 50])
    att_med_mf = fuzz.trimf(u_pct, [35, 65, 85])
    att_high_mf = fuzz.trimf(u_pct, [70, 100, 100])

    # Internal marks membership curves
    int_low_mf = fuzz.trimf(u_pct, [0, 0, 50])
    int_med_mf = fuzz.trimf(u_pct, [35, 65, 85])
    int_high_mf = fuzz.trimf(u_pct, [70, 100, 100])

    # Assignment marks membership curves
    asg_low_mf = fuzz.trimf(u_pct, [0, 0, 50])
    asg_med_mf = fuzz.trimf(u_pct, [35, 65, 85])
    asg_high_mf = fuzz.trimf(u_pct, [70, 100, 100])

    # Study hours membership curves
    std_low_mf = fuzz.trimf(u_hrs, [0, 0, 5])
    std_med_mf = fuzz.trimf(u_hrs, [3, 6, 9])
    std_high_mf = fuzz.trimf(u_hrs, [7, 12, 12])

    # Calculate mu(x) values via linear interpolation
    data = [
        {
            "Input Parameter": "Attendance (%)",
            "Crisp Input": f"{attendance_val}%",
            "Degree (Low)": round(float(fuzz.interp_membership(u_pct, att_low_mf, attendance_val)), 3),
            "Degree (Medium)": round(float(fuzz.interp_membership(u_pct, att_med_mf, attendance_val)), 3),
            "Degree (High)": round(float(fuzz.interp_membership(u_pct, att_high_mf, attendance_val)), 3),
        },
        {
            "Input Parameter": "Internal Marks (0-100)",
            "Crisp Input": f"{internal_val}",
            "Degree (Low)": round(float(fuzz.interp_membership(u_pct, int_low_mf, internal_val)), 3),
            "Degree (Medium)": round(float(fuzz.interp_membership(u_pct, int_med_mf, internal_val)), 3),
            "Degree (High)": round(float(fuzz.interp_membership(u_pct, int_high_mf, internal_val)), 3),
        },
        {
            "Input Parameter": "Assignment Marks (0-100)",
            "Crisp Input": f"{assignment_val}",
            "Degree (Low)": round(float(fuzz.interp_membership(u_pct, asg_low_mf, assignment_val)), 3),
            "Degree (Medium)": round(float(fuzz.interp_membership(u_pct, asg_med_mf, assignment_val)), 3),
            "Degree (High)": round(float(fuzz.interp_membership(u_pct, asg_high_mf, assignment_val)), 3),
        },
        {
            "Input Parameter": "Daily Study Hours (0-12)",
            "Crisp Input": f"{study_val} hrs",
            "Degree (Low)": round(float(fuzz.interp_membership(u_hrs, std_low_mf, study_val)), 3),
            "Degree (Medium)": round(float(fuzz.interp_membership(u_hrs, std_med_mf, study_val)), 3),
            "Degree (High)": round(float(fuzz.interp_membership(u_hrs, std_high_mf, study_val)), 3),
        },
    ]

    return pd.DataFrame(data)


# ==============================================================================
# 3. PERFORMANCE CATEGORIZATION & RECOMMENDATIONS
# ==============================================================================

def classify_performance(score):
    """
    Classifies defuzzified performance score (0-100) into linguistic categories:
      - Poor:       0 <= score < 40
      - Average:   40 <= score < 65
      - Good:      65 <= score < 85
      - Excellent: 85 <= score <= 100
    """
    if score < 40.0:
        return "Poor", "#E53935", "warning"  # Red
    elif score < 65.0:
        return "Average", "#FB8C00", "info"  # Orange/Amber
    elif score < 85.0:
        return "Good", "#1E88E5", "info"      # Blue
    else:
        return "Excellent", "#43A047", "success"  # Green


def generate_recommendations(score, category, attendance, internal, assignment, study_hours):
    """
    Generates intelligent, actionable academic guidance tailored to the student's profile.
    Analyzes specific bottlenecks (e.g., low attendance vs. low study hours).
    """
    recs = []

    # Overall category message
    if category == "Excellent":
        recs.append("🌟 **Outstanding Performance!** The student demonstrates strong academic discipline across attendance, coursework, and personal study habits.")
    elif category == "Good":
        recs.append("👍 **Commendable Work!** The student is performing solidly, with strong potential to achieve top-tier academic excellence with slight refinements.")
    elif category == "Average":
        recs.append("⚠️ **Satisfactory but Needs Attention.** The student's performance is moderate. Consistent effort in weaker areas will significantly boost overall standing.")
    else:  # Poor
        recs.append("🚨 **Immediate Intervention Recommended.** The student is at serious academic risk. Proactive remedial measures are urgently needed.")

    # Specific diagnostic suggestions
    diagnostics = []
    if attendance < 75:
        diagnostics.append(f"**Attendance ({attendance}%):** Falls below the standard mandatory 75% threshold. Ensure regular classroom participation to avoid academic penalties.")
    else:
        diagnostics.append(f"**Attendance ({attendance}%):** Good classroom consistency.")

    if internal < 50:
        diagnostics.append(f"**Internal Exams ({internal}/100):** Test scores are critical. Review foundational syllabus concepts, attend doubt-clearing sessions, and practice past papers.")
    elif internal < 75:
        diagnostics.append(f"**Internal Exams ({internal}/100):** Moderate test scores. Focus on precision and deep concept mastery.")

    if assignment < 50:
        diagnostics.append(f"**Assignments ({assignment}/100):** Submission quality or timeliness is low. Engage actively in practical exercises and submit well-documented assignments.")
    
    if study_hours < 3:
        diagnostics.append(f"**Self-Study ({study_hours} hrs/day):** Dedicated study time is very low. Aim for at least 3–4 hours of structured self-study daily.")
    elif study_hours >= 6:
        diagnostics.append(f"**Self-Study ({study_hours} hrs/day):** Excellent study dedication. Maintain a healthy study-life balance to avoid burnout.")

    return recs[0], diagnostics


# ==============================================================================
# 4. SIMULATION PIPELINE (MAIN EVALUATION WRAPPER)
# ==============================================================================

# Global cached instance of the fuzzy simulation to maximize Streamlit responsiveness
_simulation, _antecedents, _consequent, _universes, _rules = initialize_fuzzy_system()

def evaluate_student(attendance_val, internal_val, assignment_val, study_val):
    """
    Executes the complete Fuzzy Logic pipeline:
      1. Sets crisp inputs into Antecedents
      2. Computes Mamdani rule firing strengths
      3. Aggregates and defuzzifies via Centroid method
      4. Classifies performance and prepares recommendations

    Returns:
        dict containing crisp score, category, styling, recommendations,
        and membership degree dataframe.
    """
    # Pass crisp inputs to the simulation engine
    _simulation.input['attendance'] = float(attendance_val)
    _simulation.input['internal'] = float(internal_val)
    _simulation.input['assignment'] = float(assignment_val)
    _simulation.input['study_hours'] = float(study_val)

    # Execute fuzzy inference
    _simulation.compute()

    # Extract defuzzified crisp output
    raw_score = _simulation.output['performance']
    final_score = round(float(raw_score), 2)

    # Categorize
    category, color, status = classify_performance(final_score)

    # Detailed recommendations
    overview_rec, diagnostics = generate_recommendations(
        final_score, category, attendance_val, internal_val, assignment_val, study_val
    )

    # Membership breakdown table
    df_memberships = get_membership_degrees(attendance_val, internal_val, assignment_val, study_val)

    return {
        "score": final_score,
        "category": category,
        "color": color,
        "status": status,
        "overview_recommendation": overview_rec,
        "diagnostics": diagnostics,
        "membership_df": df_memberships
    }


# ==============================================================================
# 5. MATPLOTLIB VISUALIZATIONS
# ==============================================================================

def plot_membership_functions(attendance_val=None, internal_val=None, assignment_val=None, study_val=None, defuzz_score=None, dark_mode=False):
    """
    Generates Matplotlib figure displaying:
      - 4 Input Antecedent Membership Curves with vertical lines for student inputs
      - 1 Output Consequent Curve with defuzzified centroid marker
      - Supports both Light Mode and Dark Mode styling

    Returns:
        matplotlib.figure.Figure: Ready for st.pyplot(fig)
    """
    fig, axes = plt.subplots(3, 2, figsize=(12, 10))
    
    # Theme color palette
    fig_bg = '#151D2E' if dark_mode else '#ffffff'
    ax_bg = '#111827' if dark_mode else '#fafafa'
    text_color = '#F8FAFC' if dark_mode else '#1e293b'
    label_color = '#cbd5e1' if dark_mode else '#475569'
    grid_color = '#1e293b' if dark_mode else '#e2e8f0'
    spine_color = '#334155' if dark_mode else '#cbd5e1'
    legend_bg = '#1e293b' if dark_mode else '#ffffff'
    input_line_color = '#38bdf8' if dark_mode else '#0f172a'
    centroid_line_color = '#c084fc' if dark_mode else 'purple'

    fig.patch.set_facecolor(fig_bg)
    plt.subplots_adjust(hspace=0.45, wspace=0.3)

    u_pct = np.arange(0, 101, 1)
    u_hrs = np.arange(0, 13, 1)

    # Helper styling function
    def style_subplot(ax, title, xlabel, x_max=100):
        ax.set_facecolor(ax_bg)
        ax.set_title(title, fontsize=12, fontweight='bold', pad=8, color=text_color)
        ax.set_xlabel(xlabel, fontsize=10, color=label_color)
        ax.set_ylabel(r"Degree of Membership ($\mu$)", fontsize=9, color=label_color)
        ax.set_ylim(-0.05, 1.1)
        ax.set_xlim(0, x_max)
        ax.tick_params(colors=label_color, labelsize=8)
        for spine in ax.spines.values():
            spine.set_color(spine_color)
        ax.grid(True, linestyle='--', alpha=0.6, color=grid_color)
        leg = ax.legend(loc='upper right', fontsize=8, facecolor=legend_bg, edgecolor=spine_color)
        for text in leg.get_texts():
            text.set_color(text_color)

    # 1. Attendance Plot
    ax1 = axes[0, 0]
    ax1.plot(u_pct, fuzz.trimf(u_pct, [0, 0, 50]), '#ef4444', linewidth=2, label='Low')
    ax1.plot(u_pct, fuzz.trimf(u_pct, [35, 65, 85]), '#f59e0b', linewidth=2, label='Medium')
    ax1.plot(u_pct, fuzz.trimf(u_pct, [70, 100, 100]), '#10b981', linewidth=2, label='High')
    if attendance_val is not None:
        ax1.axvline(x=attendance_val, color=input_line_color, linestyle='--', linewidth=2, label=f'Input: {attendance_val}%')
    style_subplot(ax1, "Attendance (%) Membership", "Attendance %")

    # 2. Internal Marks Plot
    ax2 = axes[0, 1]
    ax2.plot(u_pct, fuzz.trimf(u_pct, [0, 0, 50]), '#ef4444', linewidth=2, label='Low')
    ax2.plot(u_pct, fuzz.trimf(u_pct, [35, 65, 85]), '#f59e0b', linewidth=2, label='Medium')
    ax2.plot(u_pct, fuzz.trimf(u_pct, [70, 100, 100]), '#10b981', linewidth=2, label='High')
    if internal_val is not None:
        ax2.axvline(x=internal_val, color=input_line_color, linestyle='--', linewidth=2, label=f'Input: {internal_val}')
    style_subplot(ax2, "Internal Marks Membership", "Marks (0-100)")

    # 3. Assignment Marks Plot
    ax3 = axes[1, 0]
    ax3.plot(u_pct, fuzz.trimf(u_pct, [0, 0, 50]), '#ef4444', linewidth=2, label='Low')
    ax3.plot(u_pct, fuzz.trimf(u_pct, [35, 65, 85]), '#f59e0b', linewidth=2, label='Medium')
    ax3.plot(u_pct, fuzz.trimf(u_pct, [70, 100, 100]), '#10b981', linewidth=2, label='High')
    if assignment_val is not None:
        ax3.axvline(x=assignment_val, color=input_line_color, linestyle='--', linewidth=2, label=f'Input: {assignment_val}')
    style_subplot(ax3, "Assignment Marks Membership", "Marks (0-100)")

    # 4. Study Hours Plot
    ax4 = axes[1, 1]
    ax4.plot(u_hrs, fuzz.trimf(u_hrs, [0, 0, 5]), '#ef4444', linewidth=2, label='Low')
    ax4.plot(u_hrs, fuzz.trimf(u_hrs, [3, 6, 9]), '#f59e0b', linewidth=2, label='Medium')
    ax4.plot(u_hrs, fuzz.trimf(u_hrs, [7, 12, 12]), '#10b981', linewidth=2, label='High')
    if study_val is not None:
        ax4.axvline(x=study_val, color=input_line_color, linestyle='--', linewidth=2, label=f'Input: {study_val} hrs')
    style_subplot(ax4, "Study Hours Membership", "Hours per Day", x_max=12)

    # 5. Output Performance Membership Plot
    ax5 = axes[2, 0]
    ax5.plot(u_pct, fuzz.trimf(u_pct, [0, 0, 40]), '#ef4444', linewidth=2, label='Poor')
    ax5.plot(u_pct, fuzz.trimf(u_pct, [25, 50, 75]), '#f59e0b', linewidth=2, label='Average')
    ax5.plot(u_pct, fuzz.trimf(u_pct, [60, 75, 90]), '#3b82f6', linewidth=2, label='Good')
    ax5.plot(u_pct, fuzz.trimf(u_pct, [75, 100, 100]), '#10b981', linewidth=2, label='Excellent')
    if defuzz_score is not None:
        ax5.axvline(x=defuzz_score, color=centroid_line_color, linestyle='-', linewidth=2.5, label=f'Centroid: {defuzz_score}')
        ax5.plot(defuzz_score, 0.5, 'o', color=centroid_line_color, markersize=8)
    style_subplot(ax5, "Output: Performance Score Membership", "Performance Score (0-100)")

    # 6. Performance Category Summary Bar Chart
    ax6 = axes[2, 1]
    ax6.set_facecolor(ax_bg)
    categories = ['Poor\n(0-39)', 'Average\n(40-64)', 'Good\n(65-84)', 'Excellent\n(85-100)']
    bar_colors = ['#ef4444', '#f59e0b', '#3b82f6', '#10b981']
    bars = ax6.bar(categories, [39, 64, 84, 100], color=bar_colors, alpha=0.4, edgecolor=bar_colors, linewidth=1.5)
    
    border_highlight = '#ffffff' if dark_mode else '#0f172a'
    if defuzz_score is not None:
        # Highlight active category bar
        if defuzz_score < 40:
            bars[0].set_alpha(0.95)
            bars[0].set_edgecolor(border_highlight)
        elif defuzz_score < 65:
            bars[1].set_alpha(0.95)
            bars[1].set_edgecolor(border_highlight)
        elif defuzz_score < 85:
            bars[2].set_alpha(0.95)
            bars[2].set_edgecolor(border_highlight)
        else:
            bars[3].set_alpha(0.95)
            bars[3].set_edgecolor(border_highlight)
            
        ax6.axhline(y=defuzz_score, color=centroid_line_color, linestyle='--', linewidth=2, label=f'Score: {defuzz_score}')
        leg6 = ax6.legend(loc='upper left', fontsize=8, facecolor=legend_bg, edgecolor=spine_color)
        for text in leg6.get_texts():
            text.set_color(text_color)

    ax6.set_title("Performance Score Scale & Active Tier", fontsize=12, fontweight='bold', pad=8, color=text_color)
    ax6.set_ylabel("Score Upper Bound", fontsize=9, color=label_color)
    ax6.tick_params(colors=label_color, labelsize=8)
    for spine in ax6.spines.values():
        spine.set_color(spine_color)
    ax6.set_ylim(0, 115)
    ax6.grid(True, linestyle='--', alpha=0.6, color=grid_color, axis='y')

    return fig
