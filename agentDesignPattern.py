import time
import uuid
from typing import List, Dict, Any, Optional

# =====================================================================
# UTILITIES & MOCK COGNITIVE ENGINE
# =====================================================================

class MockLLM:
    """Simulates an LLM response with a small delay to mimic real-world reasoning."""
    def __init__(self, agent_name: str):
        self.agent_name = agent_name.lower()

    def generate(self, prompt: str) -> str:
        print(f"  [{self.agent_name.upper()} LLM] Processing request...")
        time.sleep(0.05)  # Simulate API latency
        
        # Route response based on the agent's identity to prevent keyword collisions
        if "symptomanalyzer" in self.agent_name:
            return "HYPOTHESIS [SymptomAnalyzer]: Acute chest pressure and fatigue point to cardiovascular distress or localized respiratory infection. Confidence: 0.60"
        elif "cardiospecialist" in self.agent_name:
            return "HYPOTHESIS [CardioSpecialist]: Given abnormal ECG findings and chest pressure, patient likely suffers from Myocardial Infarction. Confidence: 0.85"
        elif "neurospecialist" in self.agent_name:
            return "HYPOTHESIS [NeuroSpecialist]: Fatigue present, but no neurological focal deficits. Cranial nerves intact. Neurological cause unlikely. Confidence: 0.15"
        elif "chiefexecutivesupervisor" in self.agent_name:
            p_lower = prompt.lower()
            if "decompose" in p_lower:
                return "TASK_1: Research energy efficiency trends. TASK_2: Write policy recommendations."
            elif "synthesize" in p_lower:
                return "EXECUTIVE SUMMARY: Solar conversion is up 25%, and our core policy recommendation is to subsidize grid storage."
        elif "researcheragent" in self.agent_name or "researchpeer" in self.agent_name:
            return "FACT: Grid solar efficiency has reached 24.1% in Q3, driven by bifacial tracking cells."
        elif "writeragent" in self.agent_name or "writingpeer" in self.agent_name:
            return "POLICY BRIEF: Based on the efficiency jump to 24.1%, governments should transition solar tax credits from generation to localized storage."
        
        return f"Generic response from {self.agent_name.upper()} for prompt: {prompt[:30]}..."

# =====================================================================
# PATTERN 1: SUPERVISOR (ORCHESTRATOR) ARCHITECTURE
# =====================================================================

class WorkerAgent:
    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role
        self.llm = MockLLM(name)

    def execute_task(self, instruction: str) -> str:
        print(f"⚡ [Worker: {self.name}] Received task: '{instruction}'")
        prompt = f"Role: {self.role}. Task: {instruction}. Execute and return findings."
        result = self.llm.generate(prompt)
        print(f"✅ [Worker: {self.name}] Completed task.")
        return result

class SupervisorAgent:
    def __init__(self, name: str, workers: Dict[str, WorkerAgent]):
        self.name = name
        self.workers = workers
        self.llm = MockLLM(name)

    def run_workflow(self, high_level_goal: str) -> str:
        print(f"\n👑 [Supervisor: {self.name}] Initiating workflow for: '{high_level_goal}'")
        
        # Step 1: Decompose
        print(f"👑 [Supervisor: {self.name}] Decomposing goal into specialized sub-tasks...")
        decomposition_prompt = f"Goal: '{high_level_goal}'. Decompose this into sub-tasks for our team."
        plan = self.llm.generate(decomposition_prompt)
        print(f"📋 Plan generated: {plan}")
        
        # Step 2: Delegate
        results = {}
        if "Research" in plan or "TASK_1" in plan:
            results["research"] = self.workers["researcher"].execute_task("Collect primary statistics for solar cell conversion rates.")
            
        if "Write" in plan or "TASK_2" in plan:
            results["writing"] = self.workers["writer"].execute_task(f"Draft policy recommendations using this data: {results.get('research', '')}")
            
        # Step 3: Synthesize
        print(f"👑 [Supervisor: {self.name}] Synthesizing final response...")
        synthesis_prompt = f"Decomposed Plan: {plan}\nWorker Results: {results}\nSynthesize the final answer for the user."
        final_output = self.llm.generate(synthesis_prompt)
        
        print(f"👑 [Supervisor: {self.name}] Workflow finished.")
        return final_output


# =====================================================================
# PATTERN 2: SWARM (DECENTRALIZED PEER-TO-PEER) ARCHITECTURE
# =====================================================================

class Task:
    def __init__(self, task_id: str, description: str, state: str = "PENDING"):
        self.task_id = task_id
        self.description = description
        self.state = state  # PENDING -> RESEARCHED -> COMPLETED
        self.payload: Dict[str, Any] = {}

    def __repr__(self):
        return f"Task({self.task_id}, State={self.state}, Keys={list(self.payload.keys())})"

class SharedTaskBoard:
    """A centralized but passive communication channel for peer agents."""
    def __init__(self):
        self.tasks: Dict[str, Task] = {}

    def post_task(self, task: Task):
        self.tasks[task.task_id] = task
        print(f"📌 [Task Board] Posted: {task}")

    def poll_tasks(self) -> List[Task]:
        return list(self.tasks.values())

    def update_task_state(self, task_id: str, new_state: str, data: Dict[str, Any]):
        task = self.tasks[task_id]
        task.state = new_state
        task.payload.update(data)
        print(f"🔄 [Task Board] Updated: {task}")

class SwarmAgent:
    def __init__(self, name: str, target_state: str, output_state: str, tool_description: str):
        self.name = name
        self.target_state = target_state  # State of task this agent is qualified to pull
        self.output_state = output_state  # State of task after this agent completes its work
        self.tool_description = tool_description
        self.llm = MockLLM(name)

    def work(self, board: SharedTaskBoard) -> bool:
        """Polls the board, performs work if matching task is found, returns True if work was done."""
        for task in board.poll_tasks():
            if task.state == self.target_state:
                print(f"🐝 [Swarm Agent: {self.name}] Pulling task '{task.task_id}' for work.")
                
                # Perform the work
                prompt = f"Using tools ({self.tool_description}), execute task: {task.description}. Input payload: {task.payload}"
                output = self.llm.generate(prompt)
                
                # Write back
                board.update_task_state(
                    task_id=task.task_id,
                    new_state=self.output_state,
                    data={self.name.lower() + "_result": output}
                )
                return True
        return False


# =====================================================================
# PATTERN 3: BLACKBOARD KNOWLEDGE HUB
# =====================================================================

class Blackboard:
    """A centralized facts/hypotheses repository."""
    def __init__(self):
        self.hypotheses: List[Dict[str, Any]] = []
        self.system_state: Dict[str, Any] = {}

    def write_fact(self, key: str, value: Any):
        self.system_state[key] = value
        print(f"📖 [Blackboard] Recorded Fact -> {key}: {value}")

    def write_hypothesis(self, contributor: str, theory: str, confidence: float):
        self.hypotheses.append({
            "id": str(uuid.uuid4())[:8],
            "contributor": contributor,
            "theory": theory,
            "confidence": confidence,
            "timestamp": time.time()
        })
        print(f"📖 [Blackboard] Hypothesis submitted by {contributor} (Confidence: {confidence}):\n     '{theory}'")

    def get_highest_confidence_theory(self) -> Optional[Dict[str, Any]]:
        if not self.hypotheses:
            return None
        return max(self.hypotheses, key=lambda x: x["confidence"])

class BlackboardSpecialist:
    def __init__(self, name: str, expertise: str):
        self.name = name
        self.expertise = expertise
        self.llm = MockLLM(name)

    def contribute(self, blackboard: Blackboard):
        # Examine current board state to see if they can help
        facts = blackboard.system_state
        if not facts:
            return
        
        # Decide if they have already contributed
        for hyp in blackboard.hypotheses:
            if hyp["contributor"] == self.name:
                return  # Already contributed
            
        print(f"🎓 [Specialist: {self.name}] Scanning blackboard facts...")
        prompt = f"Expertise: {self.expertise}. Current Blackboard Facts: {facts}. Generate clinical notes."
        response = self.llm.generate(prompt)
        
        # Parse simulated confidence and theory from mock LLM response
        confidence = 0.50
        if "Confidence:" in response:
            try:
                conf_str = response.split("Confidence:")[-1].strip().split()[0]
                confidence = float(conf_str)
            except ValueError:
                pass
                
        blackboard.write_hypothesis(self.name, response, confidence)

class BlackboardController:
    """Evaluates the blackboard and decides when the process has reached sufficient convergence."""
    def __init__(self, blackboard: Blackboard, specialists: List[BlackboardSpecialist]):
        self.blackboard = blackboard
        self.specialists = specialists

    def run_session(self, initial_problem: str):
        print(f"\n🧠 [Blackboard Controller] Initializing Session: '{initial_problem}'")
        self.blackboard.write_fact("problem_statement", initial_problem)
        self.blackboard.write_fact("patient_vitals", "Heart Rate: 104 bpm, Blood Pressure: 142/90, Fatigue: High")

        # Give specialists turns to evaluate and post
        max_rounds = 3
        for round_num in range(1, max_rounds + 1):
            print(f"\n--- Blackboard Round {round_num} ---")
            for specialist in self.specialists:
                specialist.contribute(self.blackboard)
                
            # Check for convergence (e.g. if we have a hypothesis with >= 0.80 confidence)
            best_theory = self.blackboard.get_highest_confidence_theory()
            if best_theory and best_theory["confidence"] >= 0.80:
                print(f"\n🎯 [Blackboard Controller] Consensus achieved! Confidence threshold met.")
                print(f"🏆 Resolved Verdict:\n   {best_theory['theory']}")
                return
            
        print("\n⚠️ [Blackboard Controller] Session ended without hitting confidence threshold. Best guess:")
        print(self.blackboard.get_highest_confidence_theory())


# =====================================================================
# SYSTEM TESTING & EXECUTION
# =====================================================================

if __name__ == "__main__":
    print("=========================================================")
    print("         DEMONSTRATING COGNITIVE PATTERNS                ")
    print("=========================================================")

    # 1. RUN SUPERVISOR ORCHESTRATOR
    print("\n--- 1. Testing Supervisor Pattern ---")
    research_worker = WorkerAgent("ResearcherAgent", "Primary research gatherer")
    writing_worker = WorkerAgent("WriterAgent", "Technical policy writer")
    
    supervisor = SupervisorAgent(
        name="ChiefExecutiveSupervisor",
        workers={"researcher": research_worker, "writer": writing_worker}
    )
    supervisor.run_workflow("Assess grid solar conversion viability and draft recommendations.")

    # 2. RUN SWARM ARCHITECTURE
    print("\n--- 2. Testing Swarm Pattern ---")
    board = SharedTaskBoard()
    swarm_task = Task(task_id="T-100", description="Draft a green energy transition brief")
    board.post_task(swarm_task)

    research_peer = SwarmAgent("ResearchPeer", "PENDING", "RESEARCHED", "WebSearch API, VectorDB retrieval")
    writing_peer = SwarmAgent("WritingPeer", "RESEARCHED", "COMPLETED", "PolicyDrafting and Markdown tools")

    # Run polling loop to simulate asynchronous work cycles
    swarm_active = True
    loops = 0
    while swarm_active and loops < 5:
        loops += 1
        print(f"\nSwarm Loop Tick {loops}: Checking task board...")
        did_work_1 = research_peer.work(board)
        did_work_2 = writing_peer.work(board)
        
        # Stop if all tasks on the board are marked COMPLETED
        if all(t.state == "COMPLETED" for t in board.poll_tasks()):
            print("\n🎉 Swarm converges! All board tasks are marked COMPLETED.")
            swarm_active = False

    # 3. RUN BLACKBOARD ARCHITECTURE
    print("\n--- 3. Testing Blackboard Pattern ---")
    blackboard_db = Blackboard()
    specialists = [
        BlackboardSpecialist("SymptomAnalyzer", "General diagnosis and symptom mapping"),
        BlackboardSpecialist("CardioSpecialist", "Electrocardiogram and cardiovascular anomalies"),
        BlackboardSpecialist("NeuroSpecialist", "Neurology, reflexes, and cognitive tracking")
    ]
    controller = BlackboardController(blackboard_db, specialists)
    controller.run_session("Investigate symptoms of acute fatigue paired with heavy chest pressure.")
