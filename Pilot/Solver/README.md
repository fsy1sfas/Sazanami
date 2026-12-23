# Offline lap planning

The game needs none of these dependencies to play. To inspect the exact published run, launch the headless check in the root README. It writes race.json and race.trace to the user data Reports folder. Input rows in Game/Pilot/Input/race.bin are ten little-endian float64 values each. The first five are throttle, brake, steering, handbrake and boost. The remaining five are pre-step distance, lateral position, speed, heading and yaw rate used by the verifier.

The optional planner uses Python 3.12, NumPy, SciPy and CasADi with IPOPT. Run build_sim.cmd from a Windows machine with the Visual Studio 2022 C++ tools. Adapt the vcvars64 path for another edition. Then run these commands from this directory.

```
python optimal.py --tag trial
python model.py trial
python export_input.py trial-control
godot --headless --path ../../Game --script ../Pilot/Solver/verify.gd -- trial-control
```

The planner and the unimpeded C++ simulator are approximations for searching. Different parameters yield different lines. Verify a candidate against the actual GDScript dynamics and AI before use. The sample commands do not promise to regenerate the selected time. No generated library or cached packages are required for the published replay.

To rebuild the shipped ghost, copy the published replay's verified race.trace to Pilot/Work/checkRace.trace. Run project_ghost.py with the original Game/Pilot/Input/race.bin and docs/race.json in place. The script cross-checks the trajectory and overwrites the fixed ghost. Keep a backup of edited inputs. The native 12 Hz copy is written to Pilot/Work.

