# 🛍️ Customer Satisfaction Simulation (Ontology + HMM + Mesa)

This project builds a Multi-Agent System to monitor and predict hidden customer satisfaction. It combines **RDF Ontologies**, **Hidden Markov Models (HMM)**, and **Mesa Agent-Based Simulation**. 

## 🎯 Business Use Case
Customers have hidden moods (Happy, Neutral, Unhappy). They perform visible actions (Purchase, Complaint, Silence). The Service Agents observe these actions, use the HMM to infer the hidden mood, and trigger automated business interventions.

---

## 🚀 New Features Added (Improvements to Original Code)
I upgraded the original assignment code with the following features:

1. **Mesa 3.0 Compatibility:** Fixed the deprecated `mesa.time.RandomActivation` error by updating the model to use Mesa 3's `self.agents.shuffle_do("step")` method.
2. **Dynamic Mood Evolution:** In the original code, a customer's hidden state never changed. I added logic so their hidden mood evolves at every step based on the HMM `transition_matrix`.
3. **Automated Business Interventions:** Upgraded the `ServiceAgent` so it doesn't just guess the mood. It triggers real-world business actions:
   * 🚨 **Unhappy →** Sends an apology coupon & escalates to a human.
   * 💡 **Neutral →** Sends a 10% discount code.
   * ⭐ **Happy →** Sends a 'Thank you' email asking for a review.
4. **Interactive Web UI (Streamlit):** Built a dashboard to visualize the simulation in real-time. It displays live AI accuracy metrics, automated actions, and tracks correct vs. incorrect AI guesses.
5. **Data Visualization:** Added a Matplotlib pie chart in the Jupyter Notebook to show the final distribution of customer satisfaction.

---

## 🧩 Core Concepts Used
* **RDF Ontology (`rdflib`):** Defines the classes, properties, and individuals (Customers, Service Agents, States, Observations).
* **Hidden Markov Model (`hmmlearn`):** Provides the probabilistic reasoning (Transition Matrix and Emission Matrix).
* **Multi-Agent Simulation (`mesa`):** Handles the agent interactions and scheduling.

---

## 📂 Repository Structure
* `05_Customer.ipynb` - The main Jupyter Notebook containing the ontology setup, HMM logic, Mesa simulation, and pie chart.
* `customer_satisfaction.py` - The Streamlit web application for the interactive dashboard.
* `joint_ops.py` - A bonus Streamlit UI for a different multi-agent use case (Joint Operations Center).

---

## 💻 How to Run the Web UI Locally

**1. Install the required packages:**
```bash
pip install mesa==3.3.1 hmmlearn rdflib streamlit pandas matplotlib
