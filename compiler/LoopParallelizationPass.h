#pragma once
#include "mlir/Pass/Pass.h"
namespace fortran_parallel { std::unique_ptr<mlir::Pass> createLoopParallelizationPass(); }
