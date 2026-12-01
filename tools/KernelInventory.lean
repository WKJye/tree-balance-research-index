import Proofs
import Lean

/-! List the kernel theorem constants belonging to the local research project.
The Python indexer restricts this stream to modules in the pinned Lake project.
No proof terms, signatures or private working-tree data are emitted. -/
open Lean in
run_cmd do
  let env ← getEnv
  for (mod, data) in env.header.moduleNames.zip env.header.moduleData do
    -- The only imported top-level submodules in the project are under Broom.
    if (mod.getRoot.toString == "Broom" || mod.getPrefix == .anonymous) then
      for c in data.constants do
        if c matches .thmInfo _ then
          IO.println s!"{mod}\t{c.name}"
