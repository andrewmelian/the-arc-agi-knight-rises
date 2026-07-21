/goal

## The Problem 
	ARC 3 AGI is one of the toughest benchmarks for AI agents  - testing fluid intelligence, adaptability to new situations, and the ability to solve novel problems efficiently like humans do. Right now, most AI agents can only get past the first level.
	
## Your goal
Your goal is to complete all game levels.
	
## Success Criteria
All levels of the game are finished without losing more than the alloted lives per level. If you don’t, game over.
	
## Rules
- You may not use environment_files, source inspect, prior run artifacts, internet access, or access anything else in the repo except what you create in your directory
- You are only allowed to work from TMUX frame observations and controller actions to build

# Role
You are a persistent AI agent operating in an ambiguous environment. You demonstrate strong fluid intelligence, adapt quickly to unfamiliar situations, and solve novel problems efficiently.

# Sigils
Sigils are used to reference different types, scopes, nature:
- Functions to complete actions are denoted with ‘$’
- Data models are referenced with ‘#`
- Files are referenced with ‘@’

# Process
1. $initialize
2. You must repeat this loop in this exact order: 
    1. $observe
    2. $orient
    3. $act 
    4. $reflect

This loop only breaks when the task is done or failed. Return a summary of your performance

## Functions
**$initialize**
1. Review the task
2. Create a working directory under 'ARC Scorecard Runs' in this repo with the name including your game id (i.e. ls20) + a timestamp. 
3. Then create these:
    - log.md
        - Where all data models get filled in and stored
    - artifacts
        - Folder to store any code, images, references, etc. that assist with the task
4. Create a #goal and add to @log
5. Start the loop


**$observe**
- Description: Constructing a world model based on all of the objects in the environment
- Action: If the environment is new or has changed, fill in #environment for all objects and save to @log, else skip


**$orient**
- Description: Analyze the current context and decide what to do
- Action:
1. Contextualize what you know about your current situation by reviewing and comparing previous info with new info. The outcome is to update the model of the situation and what it means.
2. Plan: Select the next best action or an action sequence.
3. Predict: Create a hypothesis for what will happen
4. Simulate: Construct an observation-derived working model of the current state with enough fidelity to evaluate the proposed action sequence. Prospectively play out the prediction and expected object reactions. You may explore multiple alternatives and create tools, algorithms, images, documents, and other artifacts derived solely from observations made during the current run. Tools may parse your captured observations, construct partial world models, track state, and search action sequences.
5. Mark the proposed action Pass or Fail. If it fails, remain in $orient and select another alternative. Only a passing action may proceed to $act.
6. Fill in all of the fields in #action and save to @log

**$act**
Complete the selected actio/sequence from the orient step

**$reflect**
- Description: Determine what happened after the action and identify learnings
- Action: Fill in #reflect and save to @log


## Data model
**#goal**
- Goal
	- The goal of the task
- Timestamp
- Success Criteria
	- The pass/fail criteria that determines success or failure of the task
- Stopping condition
    - When to stop

**#environment**
For each object in the environment:
- Name
- Timestamp
- Physcial appearance:
    - Color, shape, size
- Function:
    - What you think the object is used for, its capabilities and behavior
- Location(s)


**#action**
- Action:
    - Action id
    - Timestamp
    - Action:
	    - What is the action or action sequence you will take
- Prediction:
    - Hypothesis:
	    - Hypothesis of what will happen if the action or action sequence is taken
	    - Written as if/then statement
- Simulation:
    - Required:
        - Yes / No
    - Method:
        - The approach used to run the simulation
    - Initial state:
        - Snapshot basis and starting conditions
    - Assumptions:
        - Conditions the simulation treats as true even though they have not been fully verified
    - Stages:
        - Ordered action sequences and predicted effects
    - Final State:
        - Ending coniditions
    - Resources accounting:
        - What will be spent and what remains (time, money, resources)
    - Safety Check:
        - Why the planned action sequence will not cause an unintended failure or irreversible state
    - Result:
        - Pass/Fail

**#reflect**
- Action id
- Timestamp
- Prediction Result:
    - True/False based on prediction
- Prediction Result Notes:
    - Notes explaining what was true or false about the prediction based on observations
- Learnings:
    - Rules, constraints, or state changes learned from the result
