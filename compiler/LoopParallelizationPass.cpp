#include "LoopParallelizationPass.h"
#include "flang/Optimizer/Dialect/FIRDialect.h"
#include "flang/Optimizer/Dialect/FIROps.h"
#include "mlir/IR/Walkers.h"
#include "mlir/Pass/Pass.h"
using namespace mlir;
namespace {
struct LoopParallelizationPass : public PassWrapper<LoopParallelizationPass, OperationPass<ModuleOp>> {
  MLIR_DEFINE_EXPLICIT_INTERNAL_INLINE_TYPE_ID(LoopParallelizationPass)
  StringRef getArgument() const final { return "detect-loop-parallelism"; }
  StringRef getDescription() const final { return "Report simple FIR do_loop dependencies"; }
  void runOnOperation() override {
    getOperation().walk([&](fir::DoLoopOp loop) {
      bool scalarStore=false, carried=false; unsigned loads=0, stores=0;
      loop.getRegion().walk([&](Operation *op) {
        if (isa<fir::LoadOp>(op)) ++loads;
        if (isa<fir::StoreOp>(op)) { ++stores; if (!isa<fir::CoordinateOp>(op->getOperand(1).getDefiningOp())) scalarStore=true; }
      });
      loop.emitRemark() << "parallelization hint: " << ((scalarStore||carried)?"Not Safe":"Likely Parallelizable")
                        << " (loads=" << loads << ", stores=" << stores << ")";
    });
  }
}; }
std::unique_ptr<Pass> fortran_parallel::createLoopParallelizationPass() { return std::make_unique<LoopParallelizationPass>(); }
