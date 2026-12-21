
# Chain-of-Thoughts 

-  Only works with models with at least **100B** parameters 

# Self consistency with CoT

1. First, a language model is prompted with a set of manually written chain-of-thought exemplars
2. Next, we sample a set of candidate outputs from the language model’s decoder, generating a diverse set of candidate reasoning paths.
3. Finally, we aggregate the answers by marginalizing out the sampled reasoning paths and choosing the answer that is the most consistent among the generated answers.

*nb: it uses a lot of tokens no ?*

# Tree of Thoughts 

ToT frames any problem as a search over a tree, where each node is a state s = $[x, z_1···i]$ representing a partial solution with the input and the sequence of thoughts so far. A specific instantiation of ToT involves answering four questions: 1. How to decompose the intermediate process into thought steps; 2. How to generate potential thoughts from each state; 3. How to heuristically evaluate states; 4. What search algorithm to use.

# Least To Most 

Least-to-most prompting teaches language models how to solve a complex problem by decomposing it to a series of simpler subproblems. It consists of two sequential stages:
1. Decomposition. The prompt in this stage contains constant examples that demonstrate the  decomposition, followed by the specific question to be decomposed.
2. Subproblem solving. The prompt in this stage consists of three parts: (1) constant examples demonstrating how subproblems are solved; (2) a potentially empty list of previously answered subquestions and generated solutions, and (3) the question to be answered next.