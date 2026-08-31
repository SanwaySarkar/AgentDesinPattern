# Agent Design Patterns

This project demonstrates three fundamental **multi-agent architecture patterns** for orchestrating autonomous agents in cognitive systems. Each pattern solves different coordination challenges when multiple specialized agents need to collaborate.

## Overview

The project implements practical examples of:
1. **Supervisor (Orchestrator) Architecture** - Centralized workflow orchestration
2. **Swarm (Decentralized Peer-to-Peer) Architecture** - Autonomous peer collaboration
3. **Blackboard Knowledge Hub Pattern** - Asynchronous fact/hypothesis accumulation

---

## Pattern 1: Supervisor (Orchestrator) Architecture

### Logic & Workflow

The Supervisor pattern implements a **hierarchical control structure** where a central coordinator agent manages the entire workflow:

**Key Components:**
- **SupervisorAgent**: The orchestrator that manages the high-level workflow
- **WorkerAgent**: Specialized agents that execute delegated tasks
- **MockLLM**: Simulates AI reasoning with role-based responses

**Three-Phase Execution:**

1. **Decomposition Phase**
   - The supervisor receives a high-level goal (e.g., "Assess grid solar conversion viability")
   - It uses its LLM to decompose the goal into concrete sub-tasks (e.g., "Research trends", "Write recommendations")
   - A structured plan is generated

2. **Delegation Phase**
   - The supervisor assigns specific tasks to workers based on their expertise
   - Each worker executes its task independently with detailed instructions
   - Workers return results back to the supervisor

3. **Synthesis Phase**
   - The supervisor collects all worker results
   - It synthesizes the findings into a coherent final output
   - The workflow completes with an integrated response

**When to Use:**
- Well-defined workflows with clear task dependencies
- Tasks that benefit from centralized quality control
- Projects requiring strict task ordering and validation
- Systems where a single entity should coordinate all efforts

**Example Scenario:** A research project where a supervisor directs a researcher to gather statistics, then directs a writer to create recommendations based on those statistics.

---

## Pattern 2: Swarm (Decentralized Peer-to-Peer) Architecture

### Logic & Workflow

The Swarm pattern implements **autonomous, decentralized collaboration** using passive communication:

**Key Components:**
- **SwarmAgent**: Independent agents with specific state-transition specialties
- **Task**: Stateful work units that flow through the system
- **SharedTaskBoard**: A passive message channel (no active coordination)

**State-Machine-Based Execution:**

1. **Task Posting**
   - A task is created with an initial state (e.g., "PENDING")
   - The task is posted to the shared task board

2. **Autonomous Polling**
   - Each swarm agent periodically polls the task board
   - Agents pull only tasks matching their target state
   - Example: ResearchPeer handles tasks in "PENDING" state

3. **Work & State Transition**
   - When a task is pulled, the agent performs its specialized work
   - The agent updates the task with results and transitions its state
   - Example: ResearchPeer changes task state from "PENDING" → "RESEARCHED"

4. **Cascading Execution**
   - The next agent (WritingPeer) polls and finds tasks in "RESEARCHED" state
   - It performs its work and transitions to "COMPLETED"
   - Process continues until all tasks reach terminal state

**When to Use:**
- Workflows with clear sequential stages
- Scenarios requiring loose coupling between agents
- Systems where new agent types can be easily added
- Environments needing natural parallelism without explicit coordination

**Example Scenario:** A document pipeline where research agents gather data, then different writing agents format it, then review agents check it.

---

## Pattern 3: Blackboard Knowledge Hub

### Logic & Workflow

The Blackboard pattern implements **convergence-based decision making** through asynchronous contribution to shared knowledge:

**Key Components:**
- **Blackboard**: Central repository storing facts and hypotheses with confidence scores
- **BlackboardSpecialist**: Domain experts who read the board and contribute theories
- **BlackboardController**: Monitors convergence and manages the solving session

**Iterative Contribution Cycle:**

1. **Session Initialization**
   - A problem is stated and recorded as a fact on the blackboard
   - Initial system state (e.g., patient vitals) is posted as facts

2. **Specialist Rounds**
   - In each round, each specialist examines current blackboard facts
   - Specialists apply their expertise to generate hypotheses
   - Hypotheses are posted with confidence scores (0.0 to 1.0)
   - Each specialist only contributes once to avoid redundancy

3. **Convergence Monitoring**
   - After each round, the controller evaluates all hypotheses
   - If the highest-confidence hypothesis exceeds a threshold (e.g., 0.80), consensus is achieved
   - Otherwise, rounds continue to allow more specialists to contribute

4. **Resolution**
   - Once confidence threshold is met, the best hypothesis becomes the system's resolved verdict
   - If max rounds complete without threshold, the best guess is returned

**When to Use:**
- Diagnostic/analytical systems where expertise arrives independently
- Situations requiring confidence-weighted consensus
- Problems benefiting from multiple expert perspectives
- Systems where convergence speed matters

**Example Scenario:** A medical diagnosis where multiple specialists (cardiologist, neurologist) independently examine symptoms and post competing theories until one theory reaches high confidence.

---

## Key Differences

| Aspect | Supervisor | Swarm | Blackboard |
|--------|-----------|-------|-----------|
| **Coordination** | Centralized orchestration | Decentralized polling | Passive contribution |
| **Communication** | Direct task assignment | Shared task board | Shared knowledge repository |
| **Task Flow** | Sequential sub-tasks | State-machine transitions | Independent hypotheses |
| **Decision Making** | Supervisor decides | Implicit (state-driven) | Confidence-based consensus |
| **Scalability** | Limited by supervisor | High (agents add easily) | Depends on specialist count |
| **Best For** | Clear hierarchies | Pipeline workflows | Diagnostic/analytical tasks |

---

## Running the Patterns

Execute the main module to see all three patterns in action:

```bash
python agentDesignPattern.py
```

Each pattern section demonstrates:
- Agent initialization and configuration
- Workflow execution with real-time status updates
- Result collection and synthesis
- Clear logging of all intermediate steps

---

## Use Case Combinations

Real-world systems often combine patterns:

- **Supervisor + Swarm**: Supervisor orchestrates multiple swarms for different domains
- **Supervisor + Blackboard**: Supervisor monitors blackboard convergence before acting
- **Swarm + Blackboard**: Swarm agents post intermediate findings to a blackboard for specialists
