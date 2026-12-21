
Do an update of the analysis.py so I can get the following results
# API usage 

recall in api_metrics : 
- `total_duration`: How long the response took to generate
- `prompt_eval_count`: How many input tokens were in the prompt
- `prompt_eval_duration`: How long it took to evaluate the uncached prompt tokens
- `eval_count`: How many output tokens were processes
- `eval_duration`: How long it took to generate the output tokens
- `repetition` : the run number 

note: 
In api_metrics $api\_call\_count$ doesnt correspond to the number of rounds $\times$ number of agents since when I agent reachs the exit there is no more api call 


For the plots : 
- [ ] Api usage (always : configurations type in $y$ and value in $x$) one plot for :
	- [ ] Api duration by configuration . png  : put it in minutes 
	- [ ] mean api call by configuration
	- [ ] mean prompt_eval_count by configuration 
	- [ ] mean eval_count by configuration  

# LLE outcomes 

recall in results_run.csv :
- Configurations : 
- `show_available_actions`
- `chain_of_thoughts`
- `communication` 
- `repetition`: run number 
- `history_rounds`: 5 by default 
- `model`: the llm model used 
-  The elements  in  the maps at first : 
	- `n_agents`,
	- `n_gems` = `gems_total`, 
	- `n_lasers`, 
	- `max_score`: the maximum points possible to get
	- `round_limit` : the maximum round allow before ending the episode
-  The results of the round : 
	- `n_rounds` : how many rounds were done $\rightarrow$  `hit_round_limit`
	- `gems_collected`
	- `n_agents_exited` $\rightarrow$ `exit_rate`
	- `n_agents_dead`
	- `success`: all agents exited 
	- `parse_failure` : answer did not correspond to the answer format asked 
	- `invalid_action_taken
	- `metrics_status` : ells you whether the runner successfully read and calculated the API metrics from that run’s `chat_log.csv`.

for the plots: 
-  by configurations and for each llm model  (for comparison): 
	- `exit_rate`
	- `score` 
	- `n_agents_dead`
	- `gems_collected` 
	- `parse_failure`
	- `invalid_action_taken`
	- `hit_round_limit`


for the `gems_collected` plots put it also in plots given agents_death rate (is there more death if the gems are collected ?)

for the `hit_round_limit`: plot or analysis for the question does it hit the round number: 
- when agents already exited? (so depending on the exit rate)
- when gems_are collected? 

# Overall 

There is several types of world, I want to compare them: 

Types of worlds: 
- 2A1L independent 
- 2A2L1G independent 
- 2A1L cooperative 
- 2A1L1G cooperative 
- 2A2L1G interdependent 
- 4A3L4G interdependent 

Comparison 1 :
- 2A1L cooperative 
- 2A1L1G cooperative 

Plots for 
- Do they reach more easily the maximum score of there is no gem? 
- Is there less agent death if no gem ? 

Comparison 2 : 
- 2A2L1G independent 
- 2A2L1G interdependent 

Plots for 
- Exit_rate comparison 
- gems_collected comparison 
- score comparison 
- hit_round_limit comparison 
- n_agent_dead_comparison 

Comparison 3: 
- 2A1L1G cooperative 
- 2A2L1G interdependent 

Plots for 
- Exit_rate comparison 
- gems_collected comparison 
- score comparison 
- hit_round_limit comparison 
- n_agent_dead_comparison 


Is there anything pertinent that you can see that would be interesting to analyse, if yes say so and ask to do the analysis 
If there is several llm model don' mix their results with other llm model 

i don't want metrics_status analysis 

Don't make assumption if unsure ask 


# history rounds 
