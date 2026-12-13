#include "Core/AndroidKernelEmitter.h"
#include "neverc/Foundation/AndroidKernelProfileContract.h"
#include "neverc/Foundation/AndroidKernelRuntimeContract.h"
#include "neverc/Foundation/Builtin/BuiltinNvkKernel.h"
#include "llvm/ADT/SmallVector.h"
#include "llvm/ADT/StringRef.h"
#include "llvm/Bitcode/BitcodeReader.h"
#include "llvm/IR/Attributes.h"
#include "llvm/IR/BasicBlock.h"
#include "llvm/IR/Constants.h"
#include "llvm/IR/Function.h"
#include "llvm/IR/GlobalVariable.h"
#include "llvm/IR/IRBuilder.h"
#include "llvm/IR/InlineAsm.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IR/IntrinsicInst.h"
#include "llvm/IR/Metadata.h"
#include "llvm/IR/Module.h"
#include "llvm/Support/ErrorHandling.h"
#include "llvm/Support/MemoryBufferRef.h"
#include "llvm/TargetParser/Triple.h"
#include "llvm/Transforms/Utils/BasicBlockUtils.h"
#include "llvm/Transforms/Utils/ModuleUtils.h"
#include <cstdint>
#include <string>

using namespace neverc::Emit;

static_assert(neverc::AndroidKernelProfileContract::MaxKCFIMode ==
              static_cast<uint32_t>(AndroidKernel::KCFIMode::Normalized));
static_assert(
    neverc::AndroidKernelProfileContract::MaxShadowCallStackMode ==
    static_cast<uint32_t>(AndroidKernel::ShadowCallStackMode::Dynamic));

namespace {

constexpr llvm::StringLiteral KCFITypePairMetadata = "neverc.kcfi.typeids";
constexpr llvm::StringLiteral KCFIModeModuleFlag =
    "neverc.android.kernel.kcfi.mode";
constexpr llvm::StringLiteral ProfileModuleFlag =
    "neverc.android.kernel.profile";
constexpr llvm::StringLiteral SCSModeModuleFlag =
    "neverc.android.kernel.scs.mode";
constexpr llvm::StringLiteral KCFIModeSourceMarker =
    "__neverc_krt_kcfi_mode_marker";
constexpr llvm::StringLiteral ProfileSourceMarker =
    "__neverc_krt_profile_marker";
constexpr llvm::StringLiteral SCSModeSourceMarker =
    "__neverc_krt_scs_mode_marker";
constexpr llvm::StringLiteral PCGOriginalLocalAttr =
    "neverc.pcg.original-local";
constexpr llvm::StringLiteral PCGOriginalAddressTakenAttr =
    "neverc.pcg.original-address-taken";

llvm::MDNode *makeKCFITypeNode(llvm::LLVMContext &Ctx, uint32_t TypeID) {
  auto *Value = llvm::ConstantInt::get(llvm::Type::getInt32Ty(Ctx), TypeID);
  return llvm::MDNode::get(Ctx, llvm::ConstantAsMetadata::get(Value));
}

uint32_t getKCFITypeOperand(const llvm::MDNode &Node, unsigned Index,
                            llvm::StringRef Description) {
  if (Node.getNumOperands() <= Index)
    llvm::report_fatal_error("invalid " + Description);
  const auto *Value =
      llvm::mdconst::dyn_extract<llvm::ConstantInt>(Node.getOperand(Index));
  if (!Value || Value->getBitWidth() != 32)
    llvm::report_fatal_error("invalid " + Description);
  return static_cast<uint32_t>(Value->getZExtValue());
}

bool getKCFITypePair(const llvm::Function &F, uint32_t &Standard,
                     uint32_t &Normalized) {
  llvm::SmallVector<llvm::MDNode *, 2> Pairs;
  F.getMetadata(KCFITypePairMetadata, Pairs);
  if (Pairs.empty())
    return false;

  Standard = getKCFITypeOperand(*Pairs.front(), 0,
                                "Android kernel KCFI standard type ID");
  Normalized = getKCFITypeOperand(*Pairs.front(), 1,
                                  "Android kernel KCFI normalized type ID");
  for (const llvm::MDNode *Pair : Pairs) {
    if (Pair->getNumOperands() != 2 ||
        getKCFITypeOperand(*Pair, 0, "Android kernel KCFI standard type ID") !=
            Standard ||
        getKCFITypeOperand(
            *Pair, 1, "Android kernel KCFI normalized type ID") != Normalized)
      llvm::report_fatal_error(
          "conflicting source-level Android kernel KCFI type IDs on " +
          F.getName());
  }
  return true;
}

std::optional<uint32_t> getSelectedKCFIType(const llvm::Function &F) {
  llvm::SmallVector<llvm::MDNode *, 2> Types;
  F.getMetadata(llvm::LLVMContext::MD_kcfi_type, Types);
  if (Types.empty())
    return std::nullopt;

  const uint32_t TypeID = getKCFITypeOperand(
      *Types.front(), 0, "selected Android kernel KCFI type ID");
  for (const llvm::MDNode *Type : Types) {
    if (Type->getNumOperands() != 1 ||
        getKCFITypeOperand(*Type, 0, "selected Android kernel KCFI type ID") !=
            TypeID)
      llvm::report_fatal_error(
          "conflicting selected Android kernel KCFI type ID on " + F.getName());
  }
  return TypeID;
}

void prepareKCFITypes(llvm::Module &M) {
  const std::optional<AndroidKernel::KCFIMode> ModuleMode =
      AndroidKernel::getKCFIMode(M);
  if (!ModuleMode)
    return;
  const AndroidKernel::KCFIMode Mode = *ModuleMode;
  for (llvm::Function &F : M) {
    // Profiles without KCFI must not validate dormant source carriers. This is
    // deliberately before parsing either attachment: a profile-neutral input
    // may contain IDs (or unsupported types) that only matter to KCFI-enabled
    // consumers.
    if (Mode == AndroidKernel::KCFIMode::Disabled) {
      F.setMetadata(llvm::LLVMContext::MD_kcfi_type, nullptr);
      F.setMetadata(KCFITypePairMetadata, nullptr);
      continue;
    }

    uint32_t Standard = 0;
    uint32_t Normalized = 0;
    const bool HasPair = getKCFITypePair(F, Standard, Normalized);
    const std::optional<uint32_t> Existing = getSelectedKCFIType(F);

    if (HasPair) {
      const uint32_t Selected =
          Mode == AndroidKernel::KCFIMode::Classic ? Standard : Normalized;
      if (Existing && *Existing != Selected)
        llvm::report_fatal_error(
            "conflicting selected Android kernel KCFI type ID on " +
            F.getName());
      // Also coalesce duplicate identical attachments introduced by an
      // in-memory IR link into the one attachment required by the verifier.
      F.setMetadata(llvm::LLVMContext::MD_kcfi_type,
                    makeKCFITypeNode(M.getContext(), Selected));
    } else if (Existing) {
      F.setMetadata(llvm::LLVMContext::MD_kcfi_type,
                    makeKCFITypeNode(M.getContext(), *Existing));
    }
    F.setMetadata(KCFITypePairMetadata, nullptr);

    // Match Clang's finalizeKCFITypes(): direct-only local functions do not
    // need a prefix because no indirect call can legally target them.
    // Parallel codegen promotes local functions to hidden external symbols and
    // partitions their uses.  Its private attributes retain the pre-split
    // facts, so a direct-only local remains exempt while an address-taken local
    // keeps its prefix even when the taking use lives in another partition.
    const bool IsLocal =
        F.hasLocalLinkage() || F.hasFnAttribute(PCGOriginalLocalAttr);
    const bool AddressTaken =
        F.hasAddressTaken() || F.hasFnAttribute(PCGOriginalAddressTakenAttr);
    if (!AddressTaken && IsLocal)
      F.eraseMetadata(llvm::LLVMContext::MD_kcfi_type);

    if (!F.isDeclaration() && !F.hasAvailableExternallyLinkage() &&
        (!IsLocal || AddressTaken) &&
        !F.getMetadata(llvm::LLVMContext::MD_kcfi_type))
      llvm::report_fatal_error(
          "Android kernel function lacks a source-level KCFI type ID: " +
          F.getName());
  }
}

std::optional<uint32_t> consumeSourceMarker(llvm::Module &M,
                                            llvm::StringRef MarkerName,
                                            llvm::StringRef Description) {
  llvm::GlobalVariable *Marker = M.getNamedGlobal(MarkerName);
  if (!Marker)
    return std::nullopt;
  const auto *Value =
      llvm::dyn_cast_or_null<llvm::ConstantInt>(Marker->getInitializer());
  if (!Value || Value->getBitWidth() > 32)
    llvm::report_fatal_error("invalid Android kernel source " + Description);
  if (!Marker->use_empty())
    llvm::report_fatal_error("referenced Android kernel source " + Description);
  const uint32_t Result = static_cast<uint32_t>(Value->getZExtValue());
  Marker->eraseFromParent();
  return Result;
}

void materializeNativeProfileContract(llvm::Module &M, uint32_t Profile,
                                      AndroidKernel::KCFIMode Mode,
                                      AndroidKernel::ShadowCallStackMode
                                          ShadowCallStack) {
  namespace ProfileContract = neverc::AndroidKernelProfileContract;
  const uint64_t Serialized = ProfileContract::encode(
      Profile, static_cast<unsigned>(Mode),
      static_cast<unsigned>(ShadowCallStack));
  llvm::GlobalVariable *Record =
      M.getNamedGlobal(ProfileContract::NativeSymbol);
  if (Record) {
    const auto *Value =
        llvm::dyn_cast_or_null<llvm::ConstantInt>(Record->getInitializer());
    if (!Record->isConstant() || !Value || Value->getBitWidth() != 64 ||
        Value->getZExtValue() != Serialized ||
        Record->getSection() != ProfileContract::NativeSection)
      llvm::report_fatal_error(
          "conflicting native Android kernel profile contract");
  } else {
    llvm::LLVMContext &Ctx = M.getContext();
    llvm::Type *I64 = llvm::Type::getInt64Ty(Ctx);
    Record = new llvm::GlobalVariable(
        M, I64, true, llvm::GlobalValue::InternalLinkage,
        llvm::ConstantInt::get(I64, Serialized), ProfileContract::NativeSymbol);
  }

  // A provider may return a pre-existing record.  Normalize every emission
  // property instead of trusting a same-valued global that could otherwise be
  // available_externally, discarded, or omitted from the object.
  Record->setLinkage(llvm::GlobalValue::InternalLinkage);
  Record->setConstant(true);
  Record->setVisibility(llvm::GlobalValue::DefaultVisibility);
  Record->setUnnamedAddr(llvm::GlobalValue::UnnamedAddr::Global);
  Record->setSection(ProfileContract::NativeSection);
  Record->setAlignment(llvm::Align(8));
  Record->setComdat(nullptr);

  llvm::SmallVector<llvm::GlobalValue *, 8> CompilerUsed;
  llvm::collectUsedGlobalVariables(M, CompilerUsed, true);
  bool IsCompilerUsed = false;
  for (const llvm::GlobalValue *Value : CompilerUsed)
    IsCompilerUsed |= Value == Record;
  if (!IsCompilerUsed)
    llvm::appendToCompilerUsed(M, {Record});
}

bool isStaticEntryAlloca(const llvm::Instruction &I) {
  const auto *Alloca = llvm::dyn_cast<llvm::AllocaInst>(&I);
  return Alloca && Alloca->isStaticAlloca();
}

bool remainsWithEntryAllocas(const llvm::Instruction &I) {
  if (isStaticEntryAlloca(I) || llvm::isa<llvm::DbgInfoIntrinsic>(I))
    return true;
  const auto *Intrinsic = llvm::dyn_cast<llvm::IntrinsicInst>(&I);
  return Intrinsic &&
         (Intrinsic->getIntrinsicID() == llvm::Intrinsic::lifetime_start ||
          Intrinsic->getIntrinsicID() == llvm::Intrinsic::lifetime_end);
}

void hoistStaticAllocasToEntry(llvm::BasicBlock &Entry) {
  llvm::SmallVector<llvm::AllocaInst *, 8> Allocas;
  for (llvm::Instruction &I : Entry)
    if (auto *Alloca = llvm::dyn_cast<llvm::AllocaInst>(&I))
      if (Alloca->isStaticAlloca())
        Allocas.push_back(Alloca);

  llvm::Instruction *Insert = Entry.getFirstNonPHI();
  if (!Insert)
    return;
  for (llvm::AllocaInst *Alloca : Allocas) {
    if (Alloca == Insert) {
      Insert = Alloca->getNextNode();
      continue;
    }
    Alloca->moveBefore(Insert);
  }
}

// Static allocas must remain in the function entry. The current-task guard
// adds failure returns, and a new block inserted in front of the original
// entry would leave those allocas outside it. Xorstr cleanup then cannot
// wipe every exit, and LLVM no longer treats the buffers as static.
llvm::BasicBlock *splitAfterEntryAllocas(llvm::BasicBlock *Entry) {
  hoistStaticAllocasToEntry(*Entry);
  llvm::Instruction *SplitPoint = nullptr;
  for (llvm::Instruction &I : *Entry) {
    if (remainsWithEntryAllocas(I))
      continue;
    SplitPoint = &I;
    break;
  }
  if (!SplitPoint || SplitPoint == &Entry->front())
    return nullptr;
  llvm::DomTreeUpdater *DTU = nullptr;
  return llvm::SplitBlock(Entry, SplitPoint, DTU, nullptr, nullptr,
                          "nvk.current.user");
}

void prepareCurrentAtModuleEntry(llvm::Module &M, uint32_t Profile) {
  if (!neverc::AndroidKernelRuntimeContract::needsCurrentInitialization(Profile))
    return;
  llvm::GlobalValue *Entry = M.getNamedValue("init_module");
  auto *Init = Entry ? llvm::dyn_cast<llvm::Function>(
                          Entry->stripPointerCastsAndAliases())
                    : nullptr;
  if (!Init || Init->isDeclaration())
    return;
  // Stage 1 has no embedded runtime. Keep its loader-only compilation path;
  // runtime consumers already require the stage-2 compiler.
  llvm::StringRef Embedded = neverc::BuiltinNvkKernel::getEmbeddedBitcode();
  if (Embedded.empty())
    return;
  if (!Init->getReturnType()->isIntegerTy(32) || !Init->arg_empty() ||
      Init->isVarArg())
    llvm::report_fatal_error("Android kernel init_module must have type int(void)");

  llvm::LLVMContext &Ctx = M.getContext();
  auto *I32 = llvm::Type::getInt32Ty(Ctx);
  auto *HookType = llvm::FunctionType::get(I32, {I32}, false);
  llvm::FunctionCallee Hook = M.getOrInsertFunction(
      neverc::AndroidKernelRuntimeContract::PrepareCurrentSymbol, HookType);
  auto *HookFunction = llvm::dyn_cast<llvm::Function>(Hook.getCallee());
  if (!HookFunction || HookFunction->getFunctionType() != HookType)
    llvm::report_fatal_error("invalid Android kernel current initialization hook");
  if (!HookFunction->isDeclaration())
    llvm::report_fatal_error("reserved Android kernel current initialization hook");
  // The hook is optional for loader-only modules. Obtain its source-generated
  // type IDs so the guarded indirect call retains the selected KCFI contract.
  auto Runtime = llvm::parseBitcodeFile(
      llvm::MemoryBufferRef(Embedded, "nvk entry hook types"), Ctx);
  if (!Runtime)
    llvm::report_fatal_error("cannot read NVK entry hook types: " +
                            llvm::toString(Runtime.takeError()));
  auto *Prototype = (*Runtime)->getFunction(
      neverc::AndroidKernelRuntimeContract::PrepareCurrentSymbol);
  if (!Prototype || Prototype->getFunctionType() != HookType ||
      !Prototype->getMetadata(KCFITypePairMetadata))
    llvm::report_fatal_error("embedded NVK runtime lacks current entry hook types");
  uint32_t Standard = 0, Normalized = 0;
  if (!getKCFITypePair(*Prototype, Standard, Normalized))
    llvm::report_fatal_error("missing NVK current entry hook type IDs");
  HookFunction->setLinkage(llvm::GlobalValue::ExternalWeakLinkage);

  llvm::BasicBlock *OrigEntry = &Init->getEntryBlock();
  llvm::BasicBlock *UserBody = splitAfterEntryAllocas(OrigEntry);
  llvm::BasicBlock *UserEntry = UserBody ? UserBody : OrigEntry;
  llvm::BasicBlock *Guard =
      UserBody ? OrigEntry
               : llvm::BasicBlock::Create(Ctx, "nvk.current.entry", Init,
                                          UserEntry);
  if (UserBody)
    OrigEntry->getTerminator()->eraseFromParent();
  auto *Prepare =
      llvm::BasicBlock::Create(Ctx, "nvk.current.prepare", Init, UserEntry);
  auto *Failure =
      llvm::BasicBlock::Create(Ctx, "nvk.current.failure", Init, UserEntry);
  llvm::IRBuilder<> Builder(Guard);
  // Undefined weak addresses normally use a GOT load. GKI's module loader
  // rejects those relocations, and a PC-relative address cannot reach NULL.
  // Its MOVW_UABS relocations support both a kernel function and zero, without
  // a GOT, a range-limited branch to NULL, or a dependency on a kernel export.
  auto *Pointer = HookFunction->getType();
  auto *AddressType = llvm::FunctionType::get(Pointer, {Pointer}, false);
  auto *AddressAsm = llvm::InlineAsm::get(
      AddressType,
      "movz $0, #:abs_g3:$1\n\t"
      "movk $0, #:abs_g2_nc:$1\n\t"
      "movk $0, #:abs_g1_nc:$1\n\t"
      "movk $0, #:abs_g0_nc:$1",
      "=r,S", false);
  llvm::Value *Address = Builder.CreateCall(AddressAsm, {HookFunction});
  Builder.CreateCondBr(Builder.CreateIsNotNull(Address), Prepare, UserEntry);
  Builder.SetInsertPoint(Prepare);
  const auto Mode = *AndroidKernel::getKCFIMode(M);
  if (Mode != AndroidKernel::KCFIMode::Disabled) {
    auto *Call = llvm::BasicBlock::Create(Ctx, "nvk.current.call", Init, UserEntry);
    auto *BadType =
        llvm::BasicBlock::Create(Ctx, "nvk.current.bad_type", Init, UserEntry);
    llvm::Value *Prefix = Builder.CreateConstGEP1_64(
        Builder.getInt8Ty(), Address, -4);
    llvm::Value *Type = Builder.CreateAlignedLoad(
        I32, Prefix, llvm::Align(4), "nvk.current.type");
    llvm::Value *Expected = Builder.getInt32(
        Mode == AndroidKernel::KCFIMode::Classic ? Standard : Normalized);
    Builder.CreateCondBr(Builder.CreateICmpEQ(Type, Expected), Call, BadType);
    Builder.SetInsertPoint(BadType);
    // -EINVAL: mismatched runtime entry ABI.
    Builder.CreateRet(Builder.getInt32(-22));
    Builder.SetInsertPoint(Call);
  }
  llvm::Value *Status = Builder.CreateCall(
      HookType, Address, {Builder.getInt32(Profile)});
  Builder.CreateCondBr(Builder.CreateICmpEQ(Status, Builder.getInt32(0)),
                       UserEntry, Failure);
  Builder.SetInsertPoint(Failure);
  Builder.CreateRet(Status);
}

} // namespace

std::optional<AndroidKernel::KCFIMode>
AndroidKernel::getKCFIMode(const llvm::Module &M) {
  llvm::Metadata *Flag = M.getModuleFlag(KCFIModeModuleFlag);
  if (!Flag)
    return std::nullopt;
  const auto *Value = llvm::mdconst::dyn_extract<llvm::ConstantInt>(Flag);
  if (!Value || Value->getBitWidth() > 32 ||
      Value->getZExtValue() > static_cast<unsigned>(KCFIMode::Normalized))
    llvm::report_fatal_error("invalid Android kernel KCFI mode module flag");
  return static_cast<KCFIMode>(Value->getZExtValue());
}

std::optional<uint32_t> AndroidKernel::getProfile(const llvm::Module &M) {
  llvm::Metadata *Flag = M.getModuleFlag(ProfileModuleFlag);
  if (!Flag)
    return std::nullopt;
  const auto *Value = llvm::mdconst::dyn_extract<llvm::ConstantInt>(Flag);
  if (!Value || Value->getBitWidth() > 32 || Value->isZero())
    llvm::report_fatal_error("invalid Android kernel profile module flag");
  return static_cast<uint32_t>(Value->getZExtValue());
}

std::optional<AndroidKernel::Contract>
AndroidKernel::getContract(const llvm::Module &M) {
  const std::optional<KCFIMode> Mode = getKCFIMode(M);
  const std::optional<ShadowCallStackMode> ShadowCallStack =
      getShadowCallStackMode(M);
  const std::optional<uint32_t> Profile = getProfile(M);
  if (!Mode || !ShadowCallStack || !Profile)
    return std::nullopt;
  return Contract{*Mode, *ShadowCallStack, *Profile};
}

void AndroidKernel::setKCFITypePair(llvm::Function &F, uint32_t Standard,
                                    uint32_t Normalized) {
  uint32_t ExistingStandard = 0;
  uint32_t ExistingNormalized = 0;
  if (getKCFITypePair(F, ExistingStandard, ExistingNormalized) &&
      (ExistingStandard != Standard || ExistingNormalized != Normalized))
    llvm::report_fatal_error(
        "conflicting source-level Android kernel KCFI type IDs on " +
        F.getName());

  llvm::LLVMContext &Ctx = F.getContext();
  llvm::Metadata *Values[] = {
      llvm::ConstantAsMetadata::get(
          llvm::ConstantInt::get(llvm::Type::getInt32Ty(Ctx), Standard)),
      llvm::ConstantAsMetadata::get(
          llvm::ConstantInt::get(llvm::Type::getInt32Ty(Ctx), Normalized)),
  };
  F.setMetadata(KCFITypePairMetadata, llvm::MDNode::get(Ctx, Values));
}

void AndroidKernel::setKCFIType(llvm::Function &F, uint32_t TypeID) {
  const std::optional<uint32_t> Existing = getSelectedKCFIType(F);
  if (Existing && *Existing != TypeID)
    llvm::report_fatal_error(
        "conflicting source-level Android kernel KCFI type IDs on " +
        F.getName());
  F.setMetadata(llvm::LLVMContext::MD_kcfi_type,
                makeKCFITypeNode(F.getContext(), TypeID));
}

void AndroidKernel::finalizeKCFIPrefixes(llvm::Module &M) {
  const std::optional<KCFIMode> Mode = getKCFIMode(M);
  if (!Mode)
    return;
  const std::optional<uint32_t> Profile = getProfile(M);
  if (!Profile)
    llvm::report_fatal_error(
        "Android kernel module is missing its native profile contract");
  const std::optional<ShadowCallStackMode> ShadowCallStack =
      getShadowCallStackMode(M);
  if (!ShadowCallStack)
    llvm::report_fatal_error(
        "Android kernel module is missing its shadow-call-stack contract");
  materializeNativeProfileContract(M, *Profile, *Mode, *ShadowCallStack);

  // This is intentionally also the fail-safe selection point.  The normal
  // builtin pipeline prepares types earlier, but an IR optimization provider
  // may replace or pass through the module while suppressing that pipeline.
  prepareKCFITypes(M);
  if (*Mode == KCFIMode::Disabled)
    return;

  for (llvm::Function &F : M) {
    if (F.isDeclaration() || F.hasAvailableExternallyLinkage())
      continue;
    llvm::MDNode *Type = F.getMetadata(llvm::LLVMContext::MD_kcfi_type);
    if (!Type)
      continue;
    if (Type->getNumOperands() != 1)
      llvm::report_fatal_error(
          "invalid selected Android kernel KCFI type ID on " + F.getName());
    const uint32_t TypeID =
        getKCFITypeOperand(*Type, 0, "selected Android kernel KCFI type ID");
    auto *Prefix =
        llvm::ConstantInt::get(llvm::Type::getInt32Ty(M.getContext()), TypeID);
    if (F.hasPrefixData()) {
      const auto *Existing =
          llvm::dyn_cast<llvm::ConstantInt>(F.getPrefixData());
      if (!Existing || Existing->getBitWidth() != 32 ||
          Existing->getZExtValue() != TypeID)
        llvm::report_fatal_error(
            "conflicting prefix data on Android kernel KCFI function " +
            F.getName());
      continue;
    }
    F.setPrefixData(Prefix);
  }
}

llvm::PreservedAnalyses
AndroidKernel::FinalizeKCFIPrefixesPass::run(llvm::Module &M,
                                             llvm::ModuleAnalysisManager &) {
  finalizeKCFIPrefixes(M);
  return llvm::PreservedAnalyses::none();
}

static llvm::GlobalVariable *
emitWeakPad(llvm::Module &M, llvm::StringRef Name, llvm::StringRef Section) {
  if (auto *GV = M.getGlobalVariable(Name))
    return GV;
  auto &Ctx = M.getContext();
  auto *I8 = llvm::Type::getInt8Ty(Ctx);
  auto *GV = new llvm::GlobalVariable(
      M, I8, true, llvm::GlobalValue::WeakAnyLinkage,
      llvm::ConstantInt::get(I8, 0), Name);
  GV->setSection(Section);
  GV->setAlignment(llvm::Align(1));
  GV->setDSOLocal(true);
  return GV;
}

static void emitPLTSections(llvm::Module &M) {
  emitWeakPad(M, "__nvk_plt", ".plt");
  emitWeakPad(M, "__nvk_init_plt", ".init.plt");
  emitWeakPad(M, "__nvk_ftrace", ".text.ftrace_trampoline");
}

static void emitCFIStubFn(llvm::Module &M, llvm::StringRef Name,
                          llvm::GlobalValue::VisibilityTypes Vis,
                          unsigned Align) {
  if (M.getFunction(Name))
    return;
  auto &Ctx = M.getContext();
  auto *FTy = llvm::FunctionType::get(llvm::Type::getVoidTy(Ctx), false);
  auto *F = llvm::Function::Create(FTy, llvm::GlobalValue::WeakAnyLinkage,
                                   Name, &M);
  F->setVisibility(Vis);
  F->setDSOLocal(true);
  F->setAlignment(llvm::Align(Align));
  F->setSection(".text");
  F->addFnAttr(llvm::Attribute::Naked);
  F->addFnAttr(llvm::Attribute::NoUnwind);
  // The source-equivalent stub type is void(void). Keep both profile hashes;
  // the runtime-link preparation pass selects the active one.
  AndroidKernel::setKCFITypePair(*F, 0xa540670cU, 0xe5c47d60U);
  auto *BB = llvm::BasicBlock::Create(Ctx, "", F);
  auto *IAsmTy = llvm::FunctionType::get(llvm::Type::getVoidTy(Ctx), false);
  auto *Body = llvm::InlineAsm::get(IAsmTy, "hint #25\nhint #29\nret",
                                    "", true, false);
  auto *CI = llvm::CallInst::Create(IAsmTy, Body, "", BB);
  CI->setDoesNotThrow();
  new llvm::UnreachableInst(Ctx, BB);
}

static void emitCFICheckStubs(llvm::Module &M) {
  emitCFIStubFn(M, "__cfi_check",
                llvm::GlobalValue::DefaultVisibility, 4096);
  emitCFIStubFn(M, "__cfi_check_fail",
                llvm::GlobalValue::HiddenVisibility, 4);
}

std::optional<AndroidKernel::ShadowCallStackMode>
AndroidKernel::getShadowCallStackMode(const llvm::Module &M) {
  llvm::Metadata *Flag = M.getModuleFlag(SCSModeModuleFlag);
  if (!Flag)
    return std::nullopt;
  const auto *Value = llvm::mdconst::dyn_extract<llvm::ConstantInt>(Flag);
  if (!Value || Value->getBitWidth() > 32)
    llvm::report_fatal_error(
        "missing or invalid Android kernel shadow-call-stack mode");
  switch (Value->getZExtValue()) {
  case static_cast<unsigned>(AndroidKernel::ShadowCallStackMode::Static):
    return AndroidKernel::ShadowCallStackMode::Static;
  case static_cast<unsigned>(AndroidKernel::ShadowCallStackMode::Dynamic):
    return AndroidKernel::ShadowCallStackMode::Dynamic;
  default:
    llvm::report_fatal_error(
        "invalid Android kernel shadow-call-stack mode module flag");
  }
  llvm_unreachable("invalid Android kernel shadow-call-stack mode");
}

static bool isKernelConstrainedTargetFeature(llvm::StringRef Feature) {
  return neverc::AndroidKernelRuntimeContract::isRequiredAArch64FeatureName(
      Feature);
}

static void applyKernelTargetFeatures(llvm::Function &F) {
  std::string Features;
  auto Append = [&](llvm::StringRef Feature) {
    if (!Features.empty())
      Features.push_back(',');
    Features.append(Feature.data(), Feature.size());
  };

  const llvm::Attribute Existing = F.getFnAttribute("target-features");
  if (Existing.isValid()) {
    llvm::SmallVector<llvm::StringRef, 16> ExistingFeatures;
    Existing.getValueAsString().split(ExistingFeatures, ',', /*MaxSplit=*/-1,
                                      /*KeepEmpty=*/false);
    for (llvm::StringRef Feature : ExistingFeatures)
      if (!isKernelConstrainedTargetFeature(Feature))
        Append(Feature);
  }
  neverc::AndroidKernelRuntimeContract::forEachRequiredAArch64Feature(Append);

  F.addFnAttr("target-features", Features);
}

// Apply the kernel target and profile-selected control-flow attributes after
// the embedded runtime has been linked.  Legacy GKI profiles use
// compiler-emitted static SCS.  GKI profiles with dynamic SCS must enter the
// kernel with PAC instructions only; emitting both explicit x18 SCS operations
// and PAC corrupts the task's shadow stack when the module returns through
// kernel code.
//   remove UWTable   — kernel modules do not use .eh_frame
static void applyKernelFunctionAttrs(llvm::Module &M) {
  const std::optional<AndroidKernel::ShadowCallStackMode> SCSMode =
      AndroidKernel::getShadowCallStackMode(M);
  if (!SCSMode)
    llvm::report_fatal_error(
        "missing Android kernel shadow-call-stack mode module flag");
  for (llvm::Function &F : M) {
    if (F.isDeclaration())
      continue;
    applyKernelTargetFeatures(F);
    if (*SCSMode == AndroidKernel::ShadowCallStackMode::Static)
      F.addFnAttr(llvm::Attribute::ShadowCallStack);
    else
      F.removeFnAttr(llvm::Attribute::ShadowCallStack);
    F.addFnAttr("branch-target-enforcement", "true");
    F.addFnAttr("sign-return-address", "all");
    F.addFnAttr("sign-return-address-key", "a_key");
    F.removeFnAttr(llvm::Attribute::UWTable);
  }
}

llvm::PreservedAnalyses
AndroidKernel::KernelFunctionAttrsPass::run(llvm::Module &M,
                                            llvm::ModuleAnalysisManager &) {
  prepareKCFITypes(M);
  applyKernelFunctionAttrs(M);
  return llvm::PreservedAnalyses::none();
}

void AndroidKernel::emitFixups(llvm::Module &M, unsigned Arch, KCFIMode Mode) {
  if (Arch != llvm::Triple::aarch64)
    return;
  if (static_cast<unsigned>(Mode) >
      static_cast<unsigned>(KCFIMode::Unspecified))
    llvm::report_fatal_error("invalid Android kernel KCFI profile mode");

  const std::optional<uint32_t> SourceModeValue =
      consumeSourceMarker(M, KCFIModeSourceMarker, "KCFI mode marker");
  if (SourceModeValue) {
    if (*SourceModeValue > static_cast<unsigned>(KCFIMode::Normalized))
      llvm::report_fatal_error(
          "invalid Android kernel source KCFI mode marker");
    const KCFIMode SourceMode = static_cast<KCFIMode>(*SourceModeValue);
    if (isConcrete(Mode) && Mode != SourceMode)
      llvm::report_fatal_error(
          "conflicting command-line and source Android kernel KCFI modes");
    Mode = SourceMode;
  }
  if (!isConcrete(Mode))
    llvm::report_fatal_error(
        "Android kernel source is missing a KCFI mode marker");

  const std::optional<uint32_t> Profile =
      consumeSourceMarker(M, ProfileSourceMarker, "profile marker");
  if (!Profile)
    llvm::report_fatal_error(
        "Android kernel source is missing a profile marker");
  if (*Profile == 0)
    llvm::report_fatal_error("invalid Android kernel source profile marker");

  const std::optional<uint32_t> SCSMode =
      consumeSourceMarker(M, SCSModeSourceMarker,
                          "shadow-call-stack mode marker");
  if (!SCSMode ||
      (*SCSMode != static_cast<unsigned>(ShadowCallStackMode::Static) &&
       *SCSMode != static_cast<unsigned>(ShadowCallStackMode::Dynamic)))
    llvm::report_fatal_error(
        "invalid Android kernel source shadow-call-stack mode marker");

  M.addModuleFlag(llvm::Module::Error, KCFIModeModuleFlag,
                  static_cast<unsigned>(Mode));
  M.addModuleFlag(llvm::Module::Error, ProfileModuleFlag, *Profile);
  M.addModuleFlag(llvm::Module::Error, SCSModeModuleFlag, *SCSMode);

  prepareCurrentAtModuleEntry(M, *Profile);
  emitPLTSections(M);
  emitCFICheckStubs(M);
}
