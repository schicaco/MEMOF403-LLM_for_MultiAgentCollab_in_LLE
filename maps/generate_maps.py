import lle
from lle import LLE, World
from pathlib import Path
import time 

# A solvable 5x5 world with 2 agents
env = LLE.level(6).obs_type("layered").build()

output_dir = Path("generated_maps/4A3L4G")
output_dir.mkdir(parents=True, exist_ok=True)
world_path = output_dir / f"level6.txt"
env.world.save(str(world_path))

# for i in range(10): 
#     world = lle.generate(width=7, height=6, n_agents=2).gems(1).lasers(2).interdependent(2).clustered().cap(10).build()
#     world_path = output_dir / f"world{i}.txt"
#     world.save(str(world_path))

#     env = lle.LLE(world)

# for i in range(10):
#     world_path = output_dir / f"world{i}.txt"

#     env = lle.LLE.from_file(str(world_path)).build()
#     terminal = False
#     actions = lle.solve(env.world)
#     for plan in actions:
#         env.render()
#         print(f"Plan: {plan}")
#         step = env.world.step(plan)
#         time.sleep(0.3)


# def find_shortest_plan(world, max_steps):
#     for path_length in range(1, max_steps + 1):
#         plan = lle.solve(world, max_steps, path_length=path_length)
#         if plan is not None:
#             return plan
#     return None

# world_path = output_dir / f"world4.txt"
# world = lle.LLE.from_file(str(world_path)).build()
# # Search exact plan lengths in increasing order; the first solution is shortest.
# plan = find_shortest_plan(env.world, max_steps=15)
# print(f"Shortest plan: {plan}")

# # A world that *requires* cooperation, SAT-verified
# coop = lle.generate(width=6, height=6, n_agents=2).lasers(2).cooperative().build()
# assert lle.is_cooperative(coop, t_max=15)

# # Prove what every short plan requires (e.g. level 6 is mutually cooperative)
# assert lle.is_cooperative(World.level(6), t_max=25)


