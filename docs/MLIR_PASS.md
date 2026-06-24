# MLIR/FIR pass design

`LoopParallelizationPass` walks `fir.do_loop` operations and counts `fir.load` / `fir.store` operations. It marks loops with scalar stores conservatively unsafe and emits an MLIR remark. Production deployments should evolve this into SSA-based alias, induction-variable and reduction recognition, then return structured JSON through a pass driver. The FastAPI path invokes `flang-new -fc1 -emit-fir` when available and exposes that IR to the UI.
