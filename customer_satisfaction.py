import streamlit as st
import numpy as np
import pandas as pd
from mesa import Agent, Model
from hmmlearn import hmm
from rdflib import Graph, Namespace, RDF, RDFS, XSD, Literal

# --- 1. SETUP ONTOLOGY & HMM (Behind the scenes) ---
EX = Namespace("http://example.org/ontology#")

@st.cache_resource
def setup_system():
    g = Graph()
    g.add((EX.CustomerAgent, RDF.type, RDFS.Class))
    g.add((EX.ServiceAgent, RDF.type, RDFS.Class))
    g.add((EX.CustomerState, RDF.type, RDFS.Class))
    g.add((EX.Observation, RDF.type, RDFS.Class))
    g.add((EX.Customer_1, RDF.type, EX.CustomerAgent))
    g.add((EX.Customer_1, EX.hasState, EX.Happy))
    g.add((EX.Customer_2, RDF.type, EX.CustomerAgent))
    g.add((EX.Customer_2, EX.hasState, EX.Unhappy))

    states = ["Happy", "Neutral", "Unhappy"]
    observations = ["Purchase", "Complaint", "Silence"]

    transition_matrix = np.array([
        [0.6, 0.3, 0.1],
        [0.2, 0.5, 0.3],
        [0.1, 0.4, 0.5]
    ])
    emission_matrix = np.array([
        [0.7, 0.1, 0.2],
        [0.3, 0.2, 0.5],
        [0.1, 0.6, 0.3]
    ])
    start_probs = np.array([0.5, 0.3, 0.2])

    hmm_model = hmm.CategoricalHMM(n_components=len(states), n_iter=1)
    hmm_model.startprob_ = start_probs
    hmm_model.transmat_ = transition_matrix
    hmm_model.emissionprob_ = emission_matrix
    
    return g, states, observations, transition_matrix, hmm_model

ontology_graph, states, observations, transition_matrix, hmm_model = setup_system()

# --- 2. MESA AGENTS ---
class CustomerAgent(Agent):
    def __init__(self, unique_id, model, true_state):
        super().__init__(model)
        self.unique_id = unique_id
        self.state = true_state
        
    def step(self):
        # Mood Evolution
        current_idx = states.index(self.state)
        self.state = np.random.choice(states, p=transition_matrix[current_idx])
        
        # Emit Observation
        idx = states.index(self.state)
        obs = np.random.choice(observations, p=hmm_model.emissionprob_[idx])
        self.model.observations.append((self.unique_id, self.state, obs))

class ServiceAgent(Agent):
    def __init__(self, unique_id, model):
        super().__init__(model)
        self.unique_id = unique_id

    def step(self):
        if self.model.observations:
            cust_id, true_state, obs = self.model.observations.pop(0)
            obs_idx = observations.index(obs)
            _, hidden_states = hmm_model.decode(np.array([[obs_idx]]), algorithm="viterbi")
            inferred_state = states[hidden_states[0]]
            
            # Automated Business Intervention
            action = ""
            if inferred_state == "Unhappy":
                action = "🚨 Send apology coupon"
            elif inferred_state == "Neutral":
                action = "💡 Send 10% discount"
            else:
                action = "⭐ Ask for review"
            
            self.model.history.append({
                "Step": self.model.step_count,
                "Customer": f"Customer {cust_id}",
                "True Mood": true_state,
                "Action Taken": obs,
                "AI Inferred": inferred_state,
                "Business Action": action,
                "Correct Guess?": "✅" if true_state == inferred_state else "❌"
            })

class CustomerServiceModel(Model):
    def __init__(self, N_customers=2):
        super().__init__()
        self.observations = []
        self.history = []
        self.step_count = 0

        cust_inds = [c for c in ontology_graph.subjects(RDF.type, EX.CustomerAgent)]
        for i, c in enumerate(cust_inds[:N_customers]):
            st = None
            for cs in ontology_graph.objects(c, EX.hasState):
                st = cs.split("#")[-1]
            CustomerAgent(i, self, st)
            
        ServiceAgent(100, self)

    def step(self):
        self.step_count += 1
        self.agents.shuffle_do("step")

# --- 3. STREAMLIT WEB UI ---
st.set_page_config(page_title="Customer Satisfaction AI", page_icon="🛍️", layout="wide")

st.title("🛍️ Customer Satisfaction Monitor")
st.markdown("""
This dashboard uses **Ontology**, **Hidden Markov Models (HMM)**, and **Multi-Agent Simulation** 
to predict the hidden moods of customers and trigger automated business interventions.
""")

# Sidebar controls
st.sidebar.header("Simulation Controls")
steps = st.sidebar.slider("Number of Steps to Simulate:", min_value=5, max_value=30, value=10)

if st.sidebar.button("▶️ Run Simulation", type="primary"):
    sim = CustomerServiceModel(N_customers=2)
    
    for t in range(steps):
        sim.step()
        
    df = pd.DataFrame(sim.history)
    
    col1, col2, col3 = st.columns(3)
    total_guesses = len(df)
    correct_guesses = len(df[df["Correct Guess?"] == "✅"])
    accuracy = (correct_guesses / total_guesses) * 100 if total_guesses > 0 else 0
    
    col1.metric("Total Interactions", total_guesses)
    col2.metric("Correct AI Guesses", correct_guesses)
    col3.metric("AI Accuracy", f"{accuracy:.1f}%")
    
    st.divider()
    
    st.subheader("📊 Simulation Results & Interventions")
    st.dataframe(df, use_container_width=True)

else:
    st.info("👈 Click 'Run Simulation' in the sidebar to start!")