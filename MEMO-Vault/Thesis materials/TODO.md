- [ ] recursive self improvement 
- [ ] find ways to make the prompt be muuuuch smaller with techniques that idk yet 


--- 

Planning : 

search: 
- [x] Make prompting paper research to enhance their reasoning 
- [ ] find ways to make the prompt be muuuuch smaller with techniques that idk yet 
- [ ] recursive self improvement 
- [ ] find ways to make the prompt be muuuuch smaller with techniques that idk yet 

code: 
- [x] Use the system prompt 
- [ ] Belief state (zero-shot)
	- [x] with available actions 
	- [x] without available actions
	- [ ] ordre de réponse (action - message to team / message to team - action) : première fontionne mieux 
	- [x] comm / non-comm
- [ ] Run it 
	- [x] Synchrone 
	- [ ] Synchrone - asynchrone (round x : agent A choose -> agent B given agent A choice -> agent C given agent A and agent B choice)
	- [ ] Asynchrone
- [ ] Jouer avec les températures des LLMs 
- [x] Essayer avec différents models de différentes taille 
	- [x] petits (<100B)
	- [x] moyens (~100B)
	- [x] grands (>100B) 
- [x] Prompting methods 
	- [x] Chain of Thoughts 

Thesis writing: 
- [ ] Thesis structure 

Analysis: 
- [ ] Results 
	- [ ] **Compare to SOTA**: Benchmark your prompt-based approach against standard RL methods (e.g., reward-signal-based training).
	- [ ] **Clarify problem statement**: Explicitly explain the difference between your approach and standard RL. Highlight the two sources of bias in your agents:
		  - The prompt defining the game rules
		  - The pre-trained model's prior knowledge from text data
	- [x] **Evaluate chain-of-thought reasoning**: Compare reasoning vs. non-reasoning agents. Critically assess whether reasoning improves performance.
	- [x] **Repeat experiments**: Run multiple trials per condition before drawing conclusions.
	- [ ] **Justify methodology**: For each experiment, explain your methodology and justify it against existing literature/SOTA.
	- [x] **Test robustness**: Vary start positions, exit positions, and other environment parameters to assess agent generalization.
- [ ] BEAUX graphs 
	- [ ] ajouter intervalle de variance 