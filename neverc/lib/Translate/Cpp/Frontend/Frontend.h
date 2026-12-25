#ifndef NEVERC_CPP_FRONTEND_H
#define NEVERC_CPP_FRONTEND_H

#include "clang/AST/ASTContext.h"
#include "clang/AST/DeclCXX.h"
#include "clang/AST/NestedNameSpecifier.h"
#include "clang/AST/TemplateBase.h"
#include "clang/Basic/FileEntry.h"
#include "llvm/ADT/APSInt.h"
#include "llvm/ADT/SmallVector.h"
#include "llvm/Support/FileSystem.h"
#include "llvm/Support/JSON.h"
#include "llvm/Support/VirtualFileSystem.h"
#include <functional>
#include <map>
#include <memory>
#include <cstddef>
#include <optional>
#include <variant>
#include <set>
#include <string>
#include <vector>

namespace clang {
class APValue;
class CallExpr;
class ArrayTypeTraitExpr;
class ArrayInitLoopExpr;
class ArrayInitIndexExpr;
class CastExpr;
class CXXConstructExpr;
class CXXOperatorCallExpr;
class CXXStaticCastExpr;
class StaticAssertDecl;
class CXXInheritedCtorInitExpr;
class CXXStdInitializerListExpr;
class CXXNewExpr;
class CXXDefaultArgExpr;
class CXXForRangeStmt;
class CXXPseudoDestructorExpr;
class MaterializeTemporaryExpr;
class MemberExpr;
class SubstNonTypeTemplateParmExpr;
class SizeOfPackExpr;
class InitListExpr;
class StringLiteral;
class TypeTraitExpr;
class TypeLoc;
class Expr;
class UnaryExprOrTypeTraitExpr;
struct ASTTemplateArgumentListInfo;
class DeclContext;
class FriendDecl;
class TemplateDecl;
class TemplateArgumentList;
class NonTypeTemplateParmDecl;
class VarTemplateSpecializationDecl;
}

namespace nct {
namespace json = llvm::json;
struct Failure {};
struct ExpandedToken {
  unsigned Offset;
  std::string Bytes;
};
struct SDKFile {
  std::string Root, Path, SHA256;
};
struct ExplicitFunctionInstantiationSource {
  clang::FunctionDecl *Function;
  const clang::ASTTemplateArgumentListInfo *Arguments;
  clang::TypeSourceInfo *Type;
  clang::DeclarationNameInfo Name;
  clang::NestedNameSpecifierLoc Qualifier;
  clang::SourceLocation Location;
  bool HasAttributes;
};

// Exact friend spelling is distinct from the selected substitution source.
struct FriendFunctionSource {
  clang::FunctionDecl *Function, *Incoming, *Selected;
  clang::CXXRecordDecl *GrantingClass;
};
// The copied primary and its original spelling are separate from inner uses.
struct FriendFunctionTemplateSource {
  clang::FunctionTemplateDecl *Template;
  clang::FunctionDecl *Incoming, *Selected;
  clang::CXXRecordDecl *GrantingClass;
};
// A canonical primary can have a different lexical owner from its actual body.
struct FunctionTemplateBodySource {
  clang::FunctionDecl *Function;
  clang::FunctionTemplateDecl *Compatible;
  const clang::FunctionDecl *Pattern;
  clang::DeclContext *LexicalContext;
};

// A class-friend copy joins a semantic target independently of its granting source.
struct FriendClassTemplateSource {
  clang::ClassTemplateDecl *Template, *Written;
  clang::CXXRecordDecl *GrantingClass;
  clang::DeclContext *Context;
  clang::ClassTemplateDecl *Previous;
};

struct FriendDeclarationSource {
  clang::FriendDecl *Declaration, *Written;
};

struct ExplicitStaticDataInstantiationSource {
  clang::VarDecl *Variable;
  clang::TypeSourceInfo *Type;
  clang::NestedNameSpecifierLoc Qualifier;
  clang::SourceLocation Location;
  bool HasAttributes;
};

// Explicit ordinary member-class directives have no separate AST declaration.
// Keep every written occurrence, including a successful no-effect directive.
struct ExplicitMemberClassInstantiationSource {
  clang::CXXRecordDecl *Record, *Origin;
  clang::NestedNameSpecifierLoc Qualifier;
  clang::SourceLocation Location, TemplateLocation, ExternLocation;
  bool HasAttributes;
};

// Each successful template use owns the defaults selected by that deduction.
// Type sugar and written locations remain distinct from canonical identities.
struct TemplateDefaultArgumentSource {
  const clang::NamedDecl *Parameter;
  clang::TemplateArgumentLoc Written, Converted;
};
struct NonTypeParameterSource {
  const clang::NamedDecl *Parameter;
  clang::TypeSourceInfo *Type;
  unsigned PackIndex; // Forward index, or ~0u for a deduced empty pack's type.
};
enum class TemplateSourceKind {
  Type, Function, ClassDeclaration, ClassFullDeclaration, PartialDeclaration, PartialDeduction, PartialPattern,
  VariableUse, VariableDeclaration, VariablePartialDeduction, VariablePartialPattern
};
struct TemplateUseSource {
  TemplateSourceKind Kind;
  clang::NamedDecl *Template; // A primary/alias or a partial parameter owner.
  const clang::Decl *Declaration;
  const clang::Type *Type;
  clang::TypeSourceInfo *Underlying;
  const clang::ASTTemplateArgumentListInfo *Written;
  const clang::TemplateArgumentList *Canonical, *Sugared;
  std::vector<TemplateDefaultArgumentSource> Defaults;
  std::vector<NonTypeParameterSource> ParameterTypes;
  clang::SourceLocation Location;
  bool DefaultsOverflow, Instantiation;
  // Identity of the successful deduction, transferred unchanged by Sema to
  // the selected instance: canonical for classes, sugared for variables.
  // Argument values alone do not identify the successful candidate.
  const clang::TemplateArgumentList *Selection;
  bool WrittenStorageClass;
  const clang::NamedDecl *Origin = nullptr; // Exact copied partial/full class source; null for a written event.
  // Inert SDK evidence for an exact not_fn constraint root. It is never
  // indexed as ordinary owned source or as permission to execute an SDK body.
  bool FunctionalNotFnConstraint = false;
  bool FunctionalBindConstraint = false;
};
// Retain each type substitution already performed by Sema. The final
// VarDecl may keep its first declaration's TypeSourceInfo after completion.
struct VariableTypeSource {
  const clang::VarTemplateSpecializationDecl *Variable, *Previous;
  const clang::VarDecl *Pattern;
  clang::TypeSourceInfo *Type;
  clang::SourceLocation Location;
  bool Completion;
};
// The final semantic call/construction can have a different display location
// from the candidate set that performed its successful template deduction.
struct SelectedTemplateCallSource {
  const clang::Expr *Expression;
  const clang::FunctionDecl *Function;
  clang::SourceLocation Location;
  bool FunctionalNotFnConstraint = false;
  bool FunctionalBindConstraint = false;
};
// Each batch is copied before indexing and then remains immutable. Its AST
// pointers still belong to the same ASTContext; retaining a batch grants no use.
struct TemplateSourceEventBatch {
  std::vector<TemplateUseSource> Uses;
  std::vector<SelectedTemplateCallSource> Calls;
};
struct OperationTraitSource {
  const clang::Expr *Root;
  std::vector<const clang::Expr *> Operands;
  bool Attempted, Complete;
  const clang::CXXDestructorDecl *Destructor;
  const clang::FunctionProtoType *DestructionPrototype;
  bool DestructionLookupAttempted, DestructionExceptionAttempted;
};
struct SpecialMemberSelection {
  const clang::CXXBaseSpecifier *Base;
  const clang::FieldDecl *Field;
  const clang::CXXMethodDecl *Method;
  bool ConstructorDestruction;
};
struct SpecialMemberSource {
  const clang::CXXMethodDecl *Owner;
  std::vector<SpecialMemberSelection> Selections;
  bool Complete = false;
};
struct FunctionSpecializationSource {
  const clang::FunctionDecl *Declaration, *Selected;
  const clang::ASTTemplateArgumentListInfo *Written;
  clang::SourceLocation Location;
};

struct State {
  std::string Root, Source, Relative, Target, SourceText;
  std::string Profile = "cpp-core-v1", ConfigurationID, WorkingDirectory;
  std::map<std::string, std::string> Dependencies;
  std::map<unsigned, std::vector<ExpandedToken>> ExpandedTokens;
  std::map<std::string, std::string> SDKRoots;
  std::set<unsigned> ValarrayForeignMacroLocations;
  std::map<std::pair<std::string, std::string>, std::string> SDKHeaders,
      SDKDependencies;
  std::map<std::string, llvm::sys::fs::UniqueID> SDKVirtualFiles;
  std::string SDKDistribution, SDKCatalogHash;
  clang::FileID NativeHeapPredefines;
  // Exact operator calls indexed from unevaluated operands in this AST. Clang
  // does not mark synthesized operator[] references with NOUR_Unevaluated.
  std::set<const clang::CallExpr *> UnevaluatedArraySubscripts;
  // Signature proofs belong to exact lexical query operands, never to an
  // instantiated declaration or a shared default argument expression.
  std::map<const clang::CallExpr *, clang::QualType> UnevaluatedFunctionalCalls;
  std::map<const clang::CallExpr *, clang::QualType> UnevaluatedMemoryCalls;
  std::map<const clang::CXXDefaultArgExpr *, const clang::CallExpr *>
      UnevaluatedMemoryDefaults;
  mutable std::map<std::string, std::string> PathCache;
  // File-entry names and identities are stable within one isolated request.
  mutable std::map<const void *, std::pair<llvm::sys::fs::UniqueID, SDKFile>>
      SDKFileCache;
  // Completed root proofs are reusable only during one post-Sema Adapter run.
  // They confer no caller operand, forwarding, lifetime or query permission.
  const clang::ASTContext *StringHashSourceContext = nullptr;
  mutable std::set<const clang::FunctionDecl *> CompletedStringHashSourceRoots;
  std::vector<std::string> Arguments;
  json::Array Diagnostics;
  json::Object Module;
  void diagnose(llvm::StringRef Code, llvm::StringRef Construct,
                llvm::StringRef Reason, llvm::StringRef Guidance,
                unsigned Line = 1, unsigned Column = 1,
                llvm::StringRef File = {});
  bool coreV2() const { return Profile == "cpp-core-v2"; }
  bool project() const { return Profile == "cpp-project-v1" || math(); }
  bool math() const { return Profile == "cpp-math-v1"; }
  bool sdk() const { return math() || (coreV2() && !SDKDistribution.empty()); }
  bool configureSDK(const json::Object &SDK);
  llvm::IntrusiveRefCntPtr<llvm::vfs::FileSystem> createFileSystem();
  std::optional<SDKFile> sdkFile(llvm::StringRef Path) const;
  std::optional<SDKFile> sdkFile(clang::FileEntryRef File) const;
  std::optional<SDKFile> sdkFile(const clang::SourceManager &SM,
                                 clang::SourceLocation L) const;
  bool consumeSDKFile(const clang::SourceManager &SM, clang::FileID ID);
  void addSDKMetadata();
  std::string relativePath(llvm::StringRef Path) const;
  std::string sourcePath(const clang::SourceManager &SM,
                         clang::SourceLocation L) const;
  bool owns(const clang::SourceManager &SM, clang::SourceLocation L) const;
};

bool approvedSDKDeclaration(const State &S, const clang::SourceManager &SM,
                            const clang::Decl *D);
bool approvedStandardSDKDeclaration(const State &S,
                                    const clang::SourceManager &SM,
                                    const clang::Decl *D);
std::optional<llvm::APSInt>
approvedSDKIntegerConstant(const State &S, const clang::SourceManager &SM,
                           const clang::VarDecl *D,
                           const clang::ASTContext &Context);
const clang::FunctionDecl *
approvedSDKFunctionConstant(const State &S, const clang::SourceManager &SM,
                            const clang::VarDecl *Variable,
                            const clang::ASTContext &Context);
bool approvedFunctionTraitMetadata(const State &S,
                                   const clang::SourceManager &SM,
                                   const clang::CXXRecordDecl *Record,
                                   const clang::ASTContext &Context);
struct FunctionTraitValueCall {
  const clang::FunctionDecl *Target;
  const clang::Expr *Object;
};
std::optional<FunctionTraitValueCall>
approvedFunctionTraitValueCall(const State &S, const clang::SourceManager &SM,
                               const clang::CallExpr *Call,
                               const clang::ASTContext &Context);
bool approvedNumericLimitsConstant(const State &S,
                                   const clang::SourceManager &SM,
                                   const clang::CallExpr *Call,
                                   clang::ASTContext &Context,
                                   clang::APValue &Value);
enum class CstddefOperation {
  BitOr,
  BitAnd,
  BitXor,
  BitNot,
  BitOrAssign,
  BitAndAssign,
  BitXorAssign,
  ShiftLeft,
  ShiftRight,
  ShiftLeftAssign,
  ShiftRightAssign,
  ToInteger,
};
std::optional<CstddefOperation>
approvedCstddefOperation(const State &S, const clang::SourceManager &SM,
                         const clang::CallExpr *Call,
                         const clang::ASTContext &Context);
enum class FunctionalOperation {
  Plus,
  Minus,
  Multiplies,
  Divides,
  Modulus,
  Negate,
  BitAnd,
  BitOr,
  BitXor,
  BitNot,
  Equal,
  NotEqual,
  Less,
  Greater,
  LessEqual,
  GreaterEqual,
  LogicalAnd,
  LogicalOr,
  LogicalNot,
  Hash,
  ByteHash,
  UniqueHash,
};
struct StringHashObjectInfo {
  const clang::CXXRecordDecl *Record, *Base;
  clang::QualType ValueType;
  bool View;
};
std::optional<StringHashObjectInfo>
approvedStringHashObject(const State &S, const clang::SourceManager &SM,
                         const clang::CXXRecordDecl *Record,
                         const clang::ASTContext &Context);
std::optional<StringHashObjectInfo>
approvedStringHashCall(const State &S, const clang::SourceManager &SM,
                       const clang::CallExpr *Call,
                       const clang::ASTContext &Context, bool Runtime);
// The owning query/adapter must bind this actual selected SDK call.
// This signature API does not consume any runtime algorithm/constructor body.
std::optional<StringHashObjectInfo>
approvedStringHashSignatureQuery(const State &S, const clang::SourceManager &SM,
                                 const clang::CallExpr *Selected,
                                 const clang::ASTContext &Context);
// Authenticate only the exact trivial pinned view copy, returning its argument.
const clang::Expr *approvedStringHashViewCopyArgument(
    const State &S, const clang::SourceManager &SM, const clang::Expr *Argument,
    const clang::ASTContext &Context);
struct FunctionalObjectRecord {
  const clang::CXXRecordDecl *Record;
};
std::optional<FunctionalObjectRecord>
approvedFunctionalObjectRecord(const State &S, const clang::SourceManager &SM,
                               const clang::CXXRecordDecl *Record,
                               const clang::ASTContext &Context);
bool approvedFunctionalObjectBaseCast(
    const State &S, const clang::SourceManager &SM,
    const clang::CastExpr *Cast, const clang::ASTContext &Context);
enum class FunctionalObjectConstruction { Default, CopyOrMove };
std::optional<FunctionalObjectConstruction>
approvedFunctionalObjectConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
bool approvedFunctionalObjectAssignment(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXOperatorCallExpr *Assignment,
    const clang::ASTContext &Context);
struct FunctionalOperationInfo {
  FunctionalOperation Operation;
  clang::QualType LeftType;
  clang::QualType RightType;
  clang::QualType OperationType;
  clang::QualType ResultType;
  std::optional<uint64_t> ConstantResult = std::nullopt;
};
std::optional<FunctionalOperationInfo>
approvedFunctionalOperation(const State &S, const clang::SourceManager &SM,
                            const clang::CallExpr *Call,
                            const clang::ASTContext &Context);
bool approvedFunctionalSignatureQuery(const State &S,
                                      const clang::SourceManager &SM,
                                      const clang::CallExpr *Call,
                                      const clang::ASTContext &Context);
std::optional<FunctionalOperationInfo> approvedDirectAlgorithmComparator(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
const clang::CXXMethodDecl *approvedDirectAlgorithmSourceComparator(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<FunctionalOperationInfo> approvedRangeAlgorithmComparator(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, unsigned ComparatorIndex,
    clang::QualType LeftElement, clang::QualType RightElement,
    const clang::ASTContext &Context);
const clang::CXXMethodDecl *approvedMaxElementSourceComparator(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    clang::QualType Element, const clang::ASTContext &Context);
const clang::CXXMethodDecl *approvedMinElementSourceComparator(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    clang::QualType Element, const clang::ASTContext &Context);
const clang::CXXMethodDecl *approvedSortedSourceComparator(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    clang::QualType Element, const clang::ASTContext &Context);
const clang::CXXMethodDecl *approvedAdjacentFindSourcePredicate(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    clang::QualType Element, const clang::ASTContext &Context);
const clang::CXXMethodDecl *approvedMinmaxElementSourceComparator(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    clang::QualType Element, const clang::ASTContext &Context);
const clang::CXXMethodDecl *approvedHeapQuerySourceComparator(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    clang::QualType Element, const clang::ASTContext &Context);
struct FunctionalInvokeObjectCall {
  FunctionalOperationInfo Operation;
  const clang::CXXMethodDecl *Method;
  const clang::CallExpr *UniqueHashCall = nullptr;
  const clang::CallExpr *StringHashCall = nullptr;
};
std::optional<FunctionalInvokeObjectCall> approvedFunctionalInvokeObjectOperation(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
struct FunctionalReferenceRecord {
  const clang::CXXRecordDecl *Record;
  clang::QualType ReferentType;
  clang::QualType PointerType;
  const clang::FieldDecl *Pointer;
  bool PaddedBase;
};
bool approvedFunctionalReferenceMetadata(const State &S,
                                         const clang::SourceManager &SM,
                                         const clang::CXXRecordDecl *Record);
std::optional<FunctionalReferenceRecord> approvedFunctionalReferenceRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<FunctionalReferenceRecord>
approvedFunctionalReferenceArgumentBinding(const State &S,
                                           const clang::SourceManager &SM,
                                           const clang::ASTContext &Context,
                                           clang::QualType Parameter,
                                           clang::QualType Argument);
std::optional<FunctionalReferenceRecord>
approvedFunctionalReferenceArgumentValue(const State &S,
                                         const clang::SourceManager &SM,
                                         const clang::ASTContext &Context,
                                         clang::QualType Parameter,
                                         clang::QualType Argument);
enum class FunctionalReferenceConstruction { Direct, CopyOrMove };
std::optional<FunctionalReferenceConstruction>
approvedFunctionalReferenceConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
bool approvedFunctionalReferenceAssignment(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXOperatorCallExpr *Assignment,
    const clang::ASTContext &Context);
struct FunctionalReferenceFactoryCall {
  FunctionalReferenceRecord Result;
  std::optional<FunctionalReferenceRecord> Source;
  bool Constant;
};
std::optional<FunctionalReferenceFactoryCall>
approvedFunctionalReferenceFactoryCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
struct FunctionalReferenceAccessCall {
  FunctionalReferenceRecord Wrapper;
  const clang::Expr *Object;
  bool ObjectIsArrow;
};
std::optional<FunctionalReferenceAccessCall>
approvedFunctionalReferenceAccessCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
enum class HashCarrierAccessMode { Runtime, Signature };
struct HashCarrierWrapperArgument {
  FunctionalReferenceAccessCall Access;
  const clang::CallExpr *Conversion;
  clang::QualType ValueType;
  bool View;
};
// The caller must bind the actual selected inner hash call to its owned outer
// operation. This helper gives no generic record conversion or visitor permit.
std::optional<HashCarrierWrapperArgument>
approvedHashCarrierWrapperArgument(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *SelectedHash, const clang::ASTContext &Context,
    HashCarrierAccessMode Mode);

enum class FunctionalReferenceInvokeKind {
  Function,
  FunctionPointer,
  FunctionObject,
  UserFunctionObject,
};
struct FunctionalReferenceInvokeCall {
  FunctionalReferenceRecord Wrapper;
  FunctionalReferenceInvokeKind Kind;
  clang::QualType FunctionPointerType;
  std::optional<FunctionalOperationInfo> Operation;
  const clang::CXXMethodDecl *Method;
  std::vector<const clang::CXXConstructExpr *> SelectedCopies;
  const clang::CallExpr *UniqueHashCall = nullptr;
  const clang::CallExpr *StringHashCall = nullptr;
};
std::optional<FunctionalReferenceInvokeCall>
approvedFunctionalReferenceInvokeCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
struct FunctionalMemberInvokeCall {
  const clang::Expr *Callable;
  const clang::Expr *Object;
  const clang::CXXMethodDecl *Method;
  const clang::FieldDecl *Field;
  const clang::CallExpr *ErasedFactory;
  std::vector<const clang::CallExpr *> ErasedAdapters;
  std::optional<FunctionalReferenceRecord> ObjectWrapper;
  bool ObjectIsPointer;
  std::vector<const clang::CXXConstructExpr *> SelectedCopies;
};
std::optional<FunctionalMemberInvokeCall>
approvedFunctionalUserInvokeCall(const State &S,
                                 const clang::SourceManager &SM,
                                 const clang::CallExpr *Call,
                                 const clang::ASTContext &Context);
std::optional<FunctionalMemberInvokeCall>
approvedUtilityTupleApplyUserCall(const State &S,
                                  const clang::SourceManager &SM,
                                  const clang::CallExpr *Call,
                                  const clang::ASTContext &Context);
// This query proves only source-owned scalar-result invocation with exact
// borrowed tuple parameters; it does not consume a runtime dispatch body.
const clang::CXXMethodDecl *approvedUtilityTupleApplyBorrowedUserSignatureCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
// Bind the authenticated dispatch's completed noexcept call to its retained
// decltype call without consuming the runtime body. The caller authenticates
// each decltype declval argument against the dispatch's template arguments.
struct UtilityTupleApplySignature {
  const clang::CallExpr *Selected;
  const clang::CallExpr *DecltypeCall;
  const clang::FunctionDecl *DispatchFunction;
};
std::optional<UtilityTupleApplySignature>
approvedUtilityTupleApplySignatureCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
const clang::CXXConstructExpr *approvedUtilityTupleApplySelectedCopy(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, unsigned Index, clang::QualType Parameter,
    const clang::ASTContext &Context);
std::optional<std::vector<const clang::CXXConstructExpr *>>
approvedFunctionalInvokeSelectedCopies(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
struct UtilityTupleApplyObjectOperation {
  FunctionalOperationInfo Operation;
  const clang::CXXMethodDecl *Method;
  const clang::CallExpr *UniqueHashCall = nullptr;
  const clang::CallExpr *StringHashCall = nullptr;
};
std::optional<UtilityTupleApplyObjectOperation>
approvedUtilityTupleApplyObjectOperation(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
std::optional<FunctionalReferenceInvokeCall>
approvedUtilityTupleApplyReferenceCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
std::optional<FunctionalMemberInvokeCall>
approvedUtilityTupleApplyMemberCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
struct FunctionalStoredMemberPointer {
  const clang::VarDecl *Variable;
  const clang::Expr *Initializer;
  std::vector<const clang::CallExpr *> Adapters;
  const clang::Expr *Address;
  const clang::ValueDecl *Member;
};
std::optional<FunctionalStoredMemberPointer>
approvedFunctionalStoredMemberPointer(
    const State &S, const clang::SourceManager &SM,
    const clang::VarDecl *Variable, const clang::ASTContext &Context);
struct NativeDataMemberPointerAccess {
  const clang::Expr *Object;
  const clang::Expr *Callable;
  const clang::FieldDecl *Field;
  bool ObjectIsPointer;
};
std::optional<NativeDataMemberPointerAccess>
approvedNativeDataMemberPointerAccess(
    const State &S, const clang::SourceManager &SM,
    const clang::BinaryOperator *Operation,
    const clang::ASTContext &Context);
struct FunctionalStoredMemFn {
  const clang::VarDecl *Variable;
  const clang::Expr *Initializer;
  std::vector<const clang::CallExpr *> Adapters;
  const clang::CallExpr *Factory;
  const clang::VarDecl *FactoryOwner;
  const clang::Expr *Address;
  const clang::ValueDecl *Member;
};
std::optional<FunctionalStoredMemFn> approvedFunctionalStoredMemFn(
    const State &S, const clang::SourceManager &SM,
    const clang::VarDecl *Variable, const clang::ASTContext &Context);
std::optional<FunctionalMemberInvokeCall>
approvedFunctionalMemberInvokeCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
std::optional<FunctionalMemberInvokeCall>
approvedNativeMemberPointerCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
enum class MemoryTemplateMetadata {
  PointerTraits,
  DefaultDelete,
  UniquePtr,
  Allocator,
  AllocatorTraits,
  UsesAllocator,
};
std::optional<MemoryTemplateMetadata>
approvedMemoryTemplateMetadata(const State &S, const clang::SourceManager &SM,
                               const clang::CXXRecordDecl *Record);
struct UtilityDefaultDeleteRecord {
  const clang::CXXRecordDecl *Record;
  clang::QualType ElementType;
  bool Array;
};
std::optional<UtilityDefaultDeleteRecord> approvedUtilityDefaultDeleteRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
enum class UtilityDefaultDeleteConstruction {
  Default,
  CopyOrMove,
  Converting,
};
std::optional<UtilityDefaultDeleteConstruction>
approvedUtilityDefaultDeleteConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, clang::ASTContext &Context);
struct UtilityDefaultDeleteCall {
  UtilityDefaultDeleteRecord Deleter;
  const clang::CXXDeleteExpr *Delete;
  const clang::Expr *Object;
  unsigned PointerIndex;
};
std::optional<UtilityDefaultDeleteCall>
approvedUtilityDefaultDeleteCall(const State &S, const clang::SourceManager &SM,
                                 const clang::CallExpr *Call,
                                 const clang::ASTContext &Context);
struct UtilityUniquePtrRecord {
  const clang::CXXRecordDecl *Record;
  clang::QualType ElementType;
  clang::QualType PointerType;
  UtilityDefaultDeleteRecord Deleter;
  const clang::CXXDeleteExpr *DefaultDeletion = nullptr;
  const clang::CXXMethodDecl *CustomDeleter = nullptr;
};
std::optional<UtilityUniquePtrRecord>
approvedUtilityUniquePtrRecord(const State &S, const clang::SourceManager &SM,
                               const clang::CXXRecordDecl *Record,
                               const clang::ASTContext &Context);
std::optional<UtilityUniquePtrRecord>
approvedUtilityUniquePtrLayout(const State &S, const clang::SourceManager &SM,
                               const clang::CXXRecordDecl *Record,
                               const clang::ASTContext &Context);
bool approvedUtilityMakeUniqueSignatureQuery(const State &S,
                                             const clang::SourceManager &SM,
                                             const clang::CallExpr *Call,
                                             const clang::ASTContext &Context);
bool approvedUtilityPointerExchangeSignatureQuery(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityUniquePtrExchange {
  UtilityUniquePtrRecord Owner;
  bool NullReplacement;
  const clang::CXXConstructExpr *OldConstruction;
  const clang::CXXOperatorCallExpr *Assignment;
  const clang::CXXConstructExpr *ReturnConstruction;
};
std::optional<UtilityUniquePtrExchange>
approvedUtilityUniquePtrExchange(const State &S,
                                 const clang::SourceManager &SM,
                                 const clang::CallExpr *Call,
                                 const clang::ASTContext &Context,
                                 bool Runtime);
struct UniqueHashObjectInfo {
  const clang::CXXRecordDecl *Record;
  UtilityUniquePtrRecord Owner;
  const clang::CXXRecordDecl *PointerHash;
};
std::optional<UniqueHashObjectInfo>
approvedUniqueHashObject(const State &S, const clang::SourceManager &SM,
                         const clang::CXXRecordDecl *Record,
                         const clang::ASTContext &Context);
// The owned outer-query proof must bind this actual retained SDK selected call.
// Signature-only authentication does not admit a runtime SDK call.
std::optional<UniqueHashObjectInfo>
approvedUniqueHashSignatureQuery(const State &S,
                                 const clang::SourceManager &SM,
                                 const clang::CallExpr *Selected,
                                 const clang::ASTContext &Context);
std::optional<UniqueHashObjectInfo>
approvedUniqueHashCall(const State &S, const clang::SourceManager &SM,
                       const clang::CallExpr *Call,
                       const clang::ASTContext &Context, bool Runtime);
enum class UtilityUniquePtrConstruction {
  Default,
  Null,
  Pointer,
  NullDeleter,
  PointerDeleter,
  FactoryArray,
  Move,
  ConvertingMove,
};
std::optional<UtilityUniquePtrConstruction>
approvedUtilityUniquePtrConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
enum class UtilityUniquePtrOperation {
  Get,
  GetDeleter,
  Arrow,
  Dereference,
  Subscript,
  Boolean,
  Release,
  Reset,
  MoveAssign,
  ConvertingMoveAssign,
  NullAssign,
  Swap,
};
struct UtilityUniquePtrCall {
  UtilityUniquePtrRecord Owner;
  UtilityUniquePtrOperation Operation;
  const clang::Expr *Object;
  unsigned ArgumentIndex;
  std::optional<UtilityUniquePtrRecord> SourceOwner = std::nullopt;
  bool ObjectIsArrow = false;
};
std::optional<UtilityUniquePtrCall>
approvedUtilityUniquePtrCall(const State &S, const clang::SourceManager &SM,
                             const clang::CallExpr *Call,
                             const clang::ASTContext &Context);
std::optional<UtilityUniquePtrCall> approvedUtilityUniquePtrSignatureQuery(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityMakeUniqueCall {
  UtilityUniquePtrRecord Owner;
  const clang::CXXNewExpr *Allocation;
  const clang::CXXConstructExpr *OwnerConstruction;
  const clang::CXXConstructExpr *Construction;
  const clang::CXXConstructorDecl *Constructor;
  std::optional<uint64_t> ArrayCount = std::nullopt;
};
std::optional<UtilityMakeUniqueCall>
approvedUtilityMakeUniqueCall(const State &S, const clang::SourceManager &SM,
                              const clang::CallExpr *Call,
                              const clang::ASTContext &Context);
bool approvedUtilityUniquePtrDestructor(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor,
    const clang::ASTContext &Context);
struct UtilityAllocatorRecord {
  const clang::CXXRecordDecl *Record;
  clang::QualType ElementType;
};
std::optional<UtilityAllocatorRecord>
approvedUtilityAllocatorRecord(const State &S, const clang::SourceManager &SM,
                               const clang::CXXRecordDecl *Record,
                               const clang::ASTContext &Context);
struct UtilityAllocatorTraitsRecord {
  const clang::CXXRecordDecl *Record;
  UtilityAllocatorRecord Allocator;
};
std::optional<UtilityAllocatorTraitsRecord>
approvedUtilityAllocatorTraitsRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
struct UtilityAllocatorConstructCall {
  clang::QualType ElementType;
  const clang::CXXConstructExpr *Construction;
  const clang::CXXConstructorDecl *Constructor;
};
std::optional<UtilityAllocatorConstructCall>
approvedUtilityAllocatorConstructCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, bool Traits,
    const clang::ASTContext &Context);
struct UtilityAllocatorHeapCall {
  UtilityAllocatorRecord Allocator;
  bool Allocate;
  bool Traits;
  bool Hint;
};
std::optional<UtilityAllocatorHeapCall>
approvedUtilityAllocatorHeapCall(const State &S, const clang::SourceManager &SM,
                                 const clang::CallExpr *Call, bool Traits,
                                 const clang::ASTContext &Context);
struct SourceAllocatorTraitsCall {
  const clang::CXXMethodDecl *Member = nullptr;
  const clang::CXXConstructorDecl *Copy = nullptr;
  std::optional<uint64_t> Maximum = std::nullopt;
  std::optional<UtilityAllocatorConstructCall> Construct = std::nullopt;
  bool Destroy = false;
  std::optional<unsigned> PointerCopyArgument = std::nullopt;
};
std::optional<SourceAllocatorTraitsCall> approvedSourceAllocatorTraitsCall(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<SourceAllocatorTraitsCall> approvedBoundAllocatorTraitsCall(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::DeclRefExpr *Initializer, const clang::ASTContext &Context);
enum class UtilityAllocatorConstruction {
  Default,
  CopyOrMove,
  Converting,
};
std::optional<UtilityAllocatorConstruction>
approvedUtilityAllocatorConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
bool approvedUtilityAllocatorAssignment(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXOperatorCallExpr *Assignment,
    const clang::ASTContext &Context);
enum class UtilityOperation {
  CStringLength,
  CStringSpan,
  CStringComplementSpan,
  CStringCompare,
  CStringCompareN,
  CStringMemoryCompare,
  CStringMemoryFind,
  CStringCharacterFind,
  CStringCharacterFindLast,
  CStringCharacterSetFind,
  CStringSubstringFind,
  CStringCopy,
  CStringCopyN,
  CStringConcat,
  CStringConcatN,
  CStringMemoryCopy,
  CStringMemoryMove,
  CStringMemorySet,
  Move,
  Forward,
  MoveIfNoexcept,
  AsConst,
  FunctionTraitValue,
  FunctionalInvoke,
  FunctionalInvokeObject,
  FunctionalInvokeUserObject,
  FunctionalInvokeReference,
  FunctionalInvokeMember,
  FunctionalReferenceFactory,
  FunctionalReferenceAccess,
  NewLaunder,
  MemoryDefaultDelete,
  MemoryUniquePtrGet,
  MemoryUniquePtrGetDeleter,
  MemoryUniquePtrArrow,
  MemoryUniquePtrDereference,
  MemoryUniquePtrSubscript,
  MemoryUniquePtrBoolean,
  MemoryUniquePtrRelease,
  MemoryUniquePtrReset,
  MemoryUniquePtrMoveAssign,
  MemoryUniquePtrConvertingMoveAssign,
  MemoryUniquePtrNullAssign,
  MemoryUniquePtrMemberSwap,
  MemoryUniquePtrSwap,
  MemoryUniquePtrEqual,
  MemoryUniquePtrNotEqual,
  MemoryUniquePtrLess,
  MemoryUniquePtrGreater,
  MemoryUniquePtrLessEqual,
  MemoryUniquePtrGreaterEqual,
  MemoryMakeUnique,
  MemoryAllocatorAddress,
  MemoryAllocatorAllocate,
  MemoryAllocatorDeallocate,
  MemoryAllocatorMaxSize,
  MemoryAllocatorConstruct,
  MemoryAllocatorDestroy,
  MemoryAllocatorTraitsConstruct,
  MemoryAllocatorTraitsAllocate,
  MemoryAllocatorTraitsDeallocate,
  MemoryAllocatorTraitsDestroy,
  MemoryAllocatorTraitsMaxSize,
  MemoryAllocatorTraitsSelectOnCopy,
  MemorySourceAllocatorTraits,
  MemoryAllocatorEqual,
  MemoryAllocatorNotEqual,
  MemoryAddressof,
  MemoryPointerTo,
  MemoryDestroyAt,
  MemoryDestroy,
  MemoryDestroyN,
  MemoryUninitializedCopy,
  MemoryUninitializedCopyN,
  MemoryUninitializedFill,
  MemoryUninitializedFillN,
  MemoryUninitializedDefaultConstruct,
  MemoryUninitializedDefaultConstructN,
  MemoryUninitializedValueConstruct,
  MemoryUninitializedValueConstructN,
  MemoryUninitializedMove,
  MemoryUninitializedMoveN,
  Exchange,
  UniquePtrExchange,
  Swap,
  NativeArraySwap,
  NativeOwnedArraySwap,
  OwnedSwap,
  MakePair,
  PairSwap,
  PairMemberSwap,
  PairEqual,
  PairNotEqual,
  PairLess,
  PairGreater,
  PairLessEqual,
  PairGreaterEqual,
  PairGetFirst,
  PairGetSecond,
  MakeTuple,
  Tie,
  ForwardAsTuple,
  TupleApply,
  MakeFromTuple,
  TupleCat,
  TupleSwap,
  TupleMemberSwap,
  TupleEqual,
  TupleNotEqual,
  TupleLess,
  TupleGreater,
  TupleLessEqual,
  TupleGreaterEqual,
  TupleGet,
  ArraySize,
  ArrayMaxSize,
  ArrayEmpty,
  ArrayData,
  ArrayBegin,
  ArrayEnd,
  ArraySubscript,
  ArrayAt,
  ArrayFront,
  ArrayBack,
  ArrayFill,
  ArraySwap,
  ArrayMemberSwap,
  ArrayEqual,
  ArrayNotEqual,
  ArrayLess,
  ArrayGreater,
  ArrayLessEqual,
  ArrayGreaterEqual,
  ArrayGet,
  IteratorBegin,
  IteratorEnd,
  IteratorSize,
  IteratorEmpty,
  IteratorData,
  IteratorAdvance,
  IteratorDistance,
  IteratorNext,
  IteratorPrev,
  IteratorRBegin,
  IteratorREnd,
  MakeReverseIterator,
  ReverseBase,
  ReverseDereference,
  ReverseArrow,
  ReversePreIncrement,
  ReversePostIncrement,
  ReversePreDecrement,
  ReversePostDecrement,
  ReverseAdd,
  ReverseAddAssign,
  ReverseSubtract,
  ReverseSubtractAssign,
  ReverseSubscript,
  ReverseEqual,
  ReverseNotEqual,
  ReverseLess,
  ReverseGreater,
  ReverseLessEqual,
  ReverseGreaterEqual,
  ReverseDifference,
  ReverseAddLeft,
  ArrayRBegin,
  ArrayREnd,
  AlgorithmFind,
  AlgorithmCount,
  AlgorithmEqual,
  AlgorithmCopy,
  AlgorithmMove,
  AlgorithmCopyBackward,
  AlgorithmMoveBackward,
  AlgorithmFill,
  AlgorithmOwnedFill,
  AlgorithmFillN,
  AlgorithmOwnedFillN,
  AlgorithmSwapRanges,
  AlgorithmReverse,
  AlgorithmReverseCopy,
  AlgorithmMinElement,
  AlgorithmMaxElement,
  AlgorithmLowerBound,
  AlgorithmUpperBound,
  AlgorithmBinarySearch,
  AlgorithmIsSorted,
  AlgorithmIsSortedUntil,
  AlgorithmAdjacentFind,
  AlgorithmRemove,
  AlgorithmRemoveCopy,
  AlgorithmReplace,
  AlgorithmReplaceCopy,
  AlgorithmUnique,
  AlgorithmUniqueCopy,
  AlgorithmSearch,
  AlgorithmFindEnd,
  AlgorithmFindFirstOf,
  AlgorithmSearchN,
  AlgorithmMismatch,
  AlgorithmCopyN,
  AlgorithmIterSwap,
  AlgorithmRotate,
  AlgorithmRotateCopy,
  AlgorithmEqualRange,
  AlgorithmLexicographicalCompare,
  AlgorithmIncludes,
  AlgorithmMerge,
  AlgorithmSetUnion,
  AlgorithmSetIntersection,
  AlgorithmSetDifference,
  AlgorithmSetSymmetricDifference,
  AlgorithmMin,
  AlgorithmMax,
  AlgorithmClamp,
  AlgorithmMinmax,
  AlgorithmMinmaxList,
  AlgorithmMinmaxElement,
  AlgorithmIsHeap,
  AlgorithmIsHeapUntil,
  AlgorithmMakeHeap,
  AlgorithmPushHeap,
  AlgorithmPopHeap,
  AlgorithmSortHeap,
  AlgorithmSort,
  AlgorithmStableSort,
  AlgorithmInplaceMerge,
  AlgorithmPartialSort,
  AlgorithmPartialSortCopy,
  AlgorithmNthElement,
  AlgorithmNextPermutation,
  AlgorithmPrevPermutation,
  AlgorithmIsPermutation,
  AlgorithmFindIf,
  AlgorithmFindIfNot,
  AlgorithmCountIf,
  AlgorithmAllOf,
  AlgorithmAnyOf,
  AlgorithmNoneOf,
  AlgorithmCopyIf,
  AlgorithmRemoveIf,
  AlgorithmRemoveCopyIf,
  AlgorithmReplaceIf,
  AlgorithmReplaceCopyIf,
  AlgorithmIsPartitioned,
  AlgorithmPartition,
  AlgorithmStablePartition,
  AlgorithmPartitionCopy,
  AlgorithmPartitionPoint,
  AlgorithmForEach,
  AlgorithmForEachN,
  AlgorithmTransformUnary,
  AlgorithmTransformBinary,
  AlgorithmGenerate,
  AlgorithmGenerateN,
  AlgorithmShuffle,
  AlgorithmSample,
  UnorderedMapSize,
  UnorderedMapBucketCount,
  UnorderedMapEmpty,
  UnorderedMapLoadFactor,
  UnorderedMapMaxLoadFactor,
  UnorderedMapSetMaxLoadFactor,
  UnorderedMapClear,
  UnorderedMapCount,
  UnorderedMapEraseKey,
  UnorderedMapRehash,
  UnorderedMapReserve,
  UnorderedMapBucket,
  UnorderedMapBucketSize,
  UnorderedMapMaxSize,
  UnorderedMapMaxBucketCount,
  UnorderedMapSwap,
  UnorderedMapSubscript,
  UnorderedMapBegin,
  UnorderedMapEnd,
  UnorderedMapFind,
  UnorderedMapEraseIterator,
  UnorderedMapEraseRange,
  UnorderedMapInsertValue,
  UnorderedMapEqualRange,
  UnorderedMapInsertRange,
  UnorderedTableCopyAssign,
  UnorderedTableMoveAssign,
  AssociativeGetAllocator,
  AssociativePolicy,
  UnorderedIteratorDereference,
  UnorderedIteratorArrow,
  UnorderedIteratorPreIncrement,
  UnorderedIteratorPostIncrement,
  UnorderedIteratorEqual,
  UnorderedIteratorNotEqual,
  UnorderedIteratorAssign,
  RandomEngineGenerate,
  RandomEngineSeed,
  RandomEngineDiscard,
  RandomEngineMinimum,
  RandomEngineMaximum,
  RandomEngineEqual,
  RandomEngineNotEqual,
  RandomEngineAssign,
  RandomEngineBase,
  RandomEngineSeedSequence,
  SeedSequenceGenerate,
  SeedSequenceSize,
  SeedSequenceParam,
  UniformGenerate,
  UniformLower,
  UniformUpper,
  UniformParamGet,
  UniformParamSet,
  UniformReset,
  UniformEqual,
  UniformNotEqual,
  UniformAssign,
  GenerateCanonical,
  ScalarRealDistributionGenerate,
  ScalarRealDistributionFirst,
  ScalarRealDistributionSecond,
  ScalarRealDistributionMinimum,
  ScalarRealDistributionMaximum,
  ScalarRealDistributionParamGet,
  ScalarRealDistributionParamSet,
  ScalarRealDistributionReset,
  ScalarRealDistributionEqual,
  ScalarRealDistributionNotEqual,
  ScalarRealDistributionAssign,
  BernoulliGenerate,
  BernoulliProbability,
  BernoulliMinimum,
  BernoulliMaximum,
  BernoulliParamGet,
  BernoulliParamSet,
  BernoulliReset,
  BernoulliEqual,
  BernoulliNotEqual,
  BernoulliAssign,
  DiscreteGenerate,
  DiscreteProbabilities,
  DiscreteMinimum,
  DiscreteMaximum,
  DiscreteParamGet,
  DiscreteParamSet,
  DiscreteReset,
  DiscreteEqual,
  DiscreteNotEqual,
  DiscreteAssign,
  PiecewiseGenerate,
  PiecewiseIntervals,
  PiecewiseDensities,
  PiecewiseMinimum,
  PiecewiseMaximum,
  PiecewiseParamGet,
  PiecewiseParamSet,
  PiecewiseReset,
  PiecewiseEqual,
  PiecewiseNotEqual,
  PiecewiseAssign,
  NumericIota,
  NumericAccumulate,
  NumericInnerProduct,
  NumericPartialSum,
  NumericAdjacentDifference,
  NumericReduce,
  NumericTransformReduce,
  NumericInclusiveScan,
  NumericExclusiveScan,
  NumericTransformInclusiveScan,
  NumericTransformExclusiveScan,
  NumericGcd,
  NumericLcm,
  InitializerListSize,
  InitializerListEmpty,
  InitializerListBegin,
  InitializerListEnd,
  InitializerListRBegin,
  InitializerListREnd,
  StringSize,
  StringGetAllocator,
  StringCapacity,
  StringMaxSize,
  StringEmpty,
  StringData,
  StringToView,
  StringBegin,
  StringEnd,
  StringRBegin,
  StringREnd,
  StringSubscript,
  StringFront,
  StringBack,
  StringClear,
  StringPushBack,
  StringPopBack,
  StringReserve,
  StringShrinkToFit,
  StringResize,
  StringAppendPointer,
  StringAppendCString,
  StringAppendString,
  StringAppendStringSlice,
  StringAppendView,
  StringAppendViewSlice,
  StringAppendList,
  StringAppendRange,
  StringAppendFill,
  StringAppendCharacter,
  StringAssignPointer,
  StringAssignCString,
  StringAssignString,
  StringAssignStringSlice,
  StringAssignView,
  StringAssignViewSlice,
  StringAssignList,
  StringAssignRange,
  StringAssignFill,
  StringAssignOperatorCString,
  StringAssignOperatorCharacter,
  StringAssignOperatorList,
  StringErase,
  StringEraseIterator,
  StringInsertPointer,
  StringInsertCString,
  StringInsertString,
  StringInsertStringSlice,
  StringInsertView,
  StringInsertViewSlice,
  StringInsertFill,
  StringInsertIteratorCharacter,
  StringInsertIteratorFill,
  StringInsertIteratorRange,
  StringInsertIteratorList,
  StringReplacePointer,
  StringReplaceCString,
  StringReplaceString,
  StringReplaceStringSlice,
  StringReplaceView,
  StringReplaceViewSlice,
  StringReplaceFill,
  StringReplaceIteratorPointer,
  StringReplaceIteratorCString,
  StringReplaceIteratorString,
  StringReplaceIteratorView,
  StringReplaceIteratorFill,
  StringReplaceIteratorRange,
  StringReplaceIteratorList,
  StringCopy,
  StringSubstr,
  StringConcat,
  StringMemberSwap,
  StringSwap,
  StringCompare,
  StringCompareCString,
  StringCompareSlice,
  StringCStringRelation,
  StringEqual,
  StringNotEqual,
  StringLess,
  StringGreater,
  StringLessEqual,
  StringGreaterEqual,
  StringFindCharacter,
  StringRFindCharacter,
  StringFindSubstring,
  StringRFindSubstring,
  StringFindFirstOf,
  StringFindLastOf,
  StringFindFirstNotOf,
  StringFindLastNotOf,
  StringViewSize,
  BitsetCount, BitsetAny, BitsetTest, BitsetSet, BitsetReset, BitsetFlip,
  BitsetToUnsigned,
  BitsetSize, BitsetNone, BitsetAll, BitsetSetAll, BitsetResetAll, BitsetFlipAll, BitsetAssign, BitsetToString, BitsetHash,
  BitsetNot, BitsetEqual, BitsetNotEqual, BitsetAnd, BitsetOr, BitsetXor,
  BitsetAndAssign, BitsetOrAssign, BitsetXorAssign,
  BitsetShiftLeft, BitsetShiftRight, BitsetShiftLeftAssign, BitsetShiftRightAssign,
  BitsetProxySubscript, BitsetConstSubscript, BitsetProxyRead, BitsetProxyNot,
  BitsetProxySet, BitsetProxyCopyValue, BitsetProxyFlip, BitsetProxySwap,
  PackedVectorSize, PackedVectorCapacity, PackedVectorEmpty, PackedVectorMaxSize,
  PackedVectorReserve, PackedVectorPushBack, PackedVectorPopBack,
  PackedVectorClear, PackedVectorFlip, PackedVectorResize, PackedVectorAssign,
  PackedVectorSwap, PackedVectorCopyAssignment, PackedVectorMoveAssignment,
  PackedVectorIteratorBegin, PackedVectorIteratorEnd, PackedVectorIteratorRead,
  PackedVectorIteratorIncrement, PackedVectorIteratorDecrement,
  PackedVectorIteratorEqual, PackedVectorIteratorNotEqual, PackedVectorIteratorAssign,
  PackedVectorIteratorOffset, PackedVectorIteratorReverseAdd,
  PackedVectorIteratorOrder, PackedVectorIteratorDistance,
  ForwardList,
  List,
  OrderedContainerObserver,
  OrderedMapValueComparator,
  OrderedMapCompareValues,
  OrderedSetCount,
  OrderedMapSubscript,
  OrderedMapBoundedAt,
  OrderedSetCopyAssign,
  OrderedSetMoveAssign,
  OrderedSetMerge,
  OrderedSetInsert,
  OrderedSetInsertList,
  OrderedSetListAssign,
  OrderedSetInsertRange,
  OrderedSetIterator,
  OrderedSetMutation,
  OrderedSetSwap,
  OrderedSetCompare,
  EmptyHashSetObserver,
  EmptyHashSetSetMaxLoadFactor,
  EmptyHashSetResizeBuckets,
  EmptyHashSetBucketObserver,
  UnorderedSetCount,
  UnorderedSetSwap,
  UnorderedSetClear,
  UnorderedSetEraseKey,
  UnorderedSetInsertList,
  UnorderedSetInsertRange,
  UnorderedSetBegin,
  UnorderedSetEnd,
  UnorderedSetFind,
  UnorderedSetInsertValue,
  UnorderedSetErasePosition,
  UnorderedSetEraseRange,
  UnorderedSetEqualRange,
  PriorityQueue,
  Deque,
  ValarrayScalar,
  VectorSize,
  VectorGetAllocator,
  VectorCapacity,
  VectorMaxSize,
  VectorEmpty,
  VectorData,
  VectorSubscript,
  VectorAt,
  VectorFront,
  VectorBack,
  VectorClear,
  VectorMemberSwap,
  VectorSwap,
  VectorRelation,
  VectorPushBack,
  VectorEmplaceBack,
  VectorPopBack,
  VectorReserve,
  VectorShrinkToFit,
  VectorResize,
  VectorResizeFill,
  VectorBegin,
  VectorEnd,
  VectorRBegin,
  VectorREnd,
  VectorErase,
  VectorInsert,
  VectorInsertRange,
  VectorEmplace,
  VectorAssignFill,
  VectorAssignRange,
  VectorAssignList,
  WrapIteratorDereference,
  WrapIteratorArrow,
  WrapIteratorSubscript,
  WrapIteratorPreIncrement,
  WrapIteratorPreDecrement,
  WrapIteratorPostIncrement,
  WrapIteratorPostDecrement,
  WrapIteratorAddOffset,
  WrapIteratorSubtractOffset,
  WrapIteratorAddAssign,
  WrapIteratorSubtractAssign,
  WrapIteratorOffsetLeft,
  WrapIteratorBase,
  WrapIteratorEqual,
  WrapIteratorNotEqual,
  WrapIteratorDifference,
  StringViewMaxSize,
  StringViewEmpty,
  StringViewData,
  StringViewBegin,
  StringViewEnd,
  StringViewRBegin,
  StringViewREnd,
  StringViewSubscript,
  StringViewFront,
  StringViewBack,
  StringViewRemovePrefix,
  StringViewRemoveSuffix,
  StringViewCopy,
  StringViewSubstr,
  StringViewSwap,
  StringViewCompare,
  StringViewCompareSlice,
  StringViewEqual,
  StringViewNotEqual,
  StringViewLess,
  StringViewGreater,
  StringViewLessEqual,
  StringViewGreaterEqual,
  StringViewFindCharacter,
  StringViewFindView,
  StringViewRFindCharacter,
  StringViewRFindView,
  StringViewFindFirstOf,
  StringViewFindLastOf,
  StringViewFindFirstNotOf,
  StringViewFindLastNotOf,
  OptionalHasValue,
  OptionalDereference,
  OptionalArrow,
  OptionalReset,
  OptionalEmplace,
  OptionalEmplaceDefault,
  OptionalValueOr,
  OptionalMemberSwap,
  OptionalSwap,
  OptionalEqual,
  OptionalNotEqual,
  OptionalLess,
  OptionalGreater,
  OptionalLessEqual,
  OptionalGreaterEqual,
  MakeOptional,
  StringAssignOwnerCopy,
  StringAssignOwnerMove,
};
// A checked function object selected by an exact unary algorithm body. The
// outer algorithm owns a by-value predicate; Invocation uses that same lvalue.
struct UtilityAlgorithmPredicateCall {
  UtilityOperation Operation;
  const clang::FunctionDecl *Algorithm;
  const clang::CXXOperatorCallExpr *Invocation;
  const clang::CXXMethodDecl *Method;
  clang::QualType ObjectType;
  unsigned ParameterIndex;
  std::optional<FunctionalOperationInfo> SDKOperation;
};
std::optional<UtilityAlgorithmPredicateCall>
approvedUtilityAlgorithmPredicateCall(const State &S,
    const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityAlgorithmRandomCall {
  UtilityOperation Operation;
  const clang::CXXMethodDecl *Method;
  const clang::CXXMethodDecl *Minimum, *Maximum;
  clang::QualType ObjectType, ResultType, DistanceType;
  uint64_t MinimumValue, MaximumValue;
  unsigned ParameterIndex;
};
enum class RandomEngineKind {
  LinearCongruential, MersenneTwister, SubtractWithCarry,
  DiscardBlock, IndependentBits, ShuffleOrder
};
struct RandomEngineRecord {
  RandomEngineKind Kind;
  const clang::CXXRecordDecl *Record;
  clang::QualType ResultType;
  const clang::FieldDecl *State, *Index;
  std::vector<uint64_t> Parameters;
  uint64_t Minimum, Maximum, DefaultSeed;
  const clang::FieldDecl *Carry = nullptr, *Base = nullptr, *Value = nullptr;
};
std::optional<RandomEngineRecord> approvedRandomEngineRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
enum class RandomEngineConstruction { Default, Seed, CopyOrMove, FromBase, SeedSequence };
std::optional<RandomEngineConstruction> approvedRandomEngineConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
std::optional<UtilityOperation> approvedRandomEngineOperation(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
bool approvedRandomEngineDefaultArgument(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXDefaultArgExpr *Default,
    const clang::FunctionDecl *Function, unsigned Index,
    const clang::ASTContext &Context);
struct SeedSequenceRecord {
  const clang::CXXRecordDecl *Record;
  const clang::FieldDecl *Storage;
  clang::QualType ResultType;
};
std::optional<SeedSequenceRecord> approvedSeedSequenceRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
enum class SeedSequenceConstruction { Default, InitializerList, Range };
std::optional<SeedSequenceConstruction> approvedSeedSequenceConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
std::optional<UtilityOperation> approvedSeedSequenceOperation(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
struct UniformDistributionRecord {
  const clang::CXXRecordDecl *Record, *Distribution, *Parameter;
  clang::QualType ResultType;
  const clang::FieldDecl *Storage, *Lower, *Upper;
  bool Real = false;
};
std::optional<UniformDistributionRecord> approvedUniformDistributionRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
enum class UniformDistributionConstruction { Default, Bounds, Parameter, CopyOrMove };
std::optional<UniformDistributionConstruction> approvedUniformDistributionConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
std::optional<UtilityOperation> approvedUniformDistributionOperation(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
std::optional<UtilityAlgorithmRandomCall> approvedUniformDistributionRandomCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
struct CanonicalRandomCall {
  UtilityAlgorithmRandomCall Random;
  uint64_t Bits;
};
std::optional<CanonicalRandomCall> approvedCanonicalRandomCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
enum class ScalarRealDistributionKind { Exponential, ExtremeValue, Normal, Lognormal, Weibull, Gamma, ChiSquared, FisherF, StudentT, Cauchy, Poisson, NegativeBinomial, Geometric, Binomial };
struct ScalarRealDistributionRecord {
  const clang::CXXRecordDecl *Record, *Distribution, *Parameter;
  clang::QualType ResultType;
  const clang::FieldDecl *Storage, *First, *Second, *Cached, *CacheValid;
  ScalarRealDistributionKind Kind;
  const clang::FieldDecl *Nested = nullptr, *NestedFirst = nullptr, *NestedSecond = nullptr, *NestedStorage = nullptr;
  llvm::SmallVector<const clang::FieldDecl *, 9> Derived;
};
enum class ScalarRealDistributionConstruction { Default, Values, Parameter, CopyOrMove };
std::optional<ScalarRealDistributionRecord> approvedScalarRealDistributionRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<ScalarRealDistributionConstruction> approvedScalarRealDistributionConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
bool approvedScalarRealDistributionDefaultArgument(
    const State &S, const clang::SourceManager &SM, const clang::CXXDefaultArgExpr *Default,
    const clang::FunctionDecl *Function, unsigned Index, const clang::ASTContext &Context);
std::optional<UtilityAlgorithmRandomCall> approvedScalarRealDistributionRandomCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
std::optional<UtilityOperation> approvedScalarRealDistributionOperation(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
struct BernoulliRecord {
  const clang::CXXRecordDecl *Record, *Distribution, *Parameter;
  const clang::FieldDecl *Storage, *Probability;
};
struct PiecewiseRecord {
  const clang::CXXRecordDecl *Record, *Distribution, *Parameter;
  clang::QualType ResultType;
  const clang::FieldDecl *Storage, *Bounds, *Densities, *Areas;
  bool Linear = false;
};
enum class PiecewiseConstruction { Default, Range, Parameter, Copy, CountWeights, ListWeights };
std::optional<PiecewiseRecord> approvedPiecewiseRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<PiecewiseConstruction> approvedPiecewiseConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
std::optional<UtilityOperation> approvedPiecewiseOperation(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
std::optional<UtilityAlgorithmRandomCall> approvedPiecewiseRandomCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
struct DiscreteDistributionRecord {
  const clang::CXXRecordDecl *Record, *Distribution, *Parameter;
  clang::QualType ResultType;
  const clang::FieldDecl *Storage, *Thresholds;
};
std::optional<DiscreteDistributionRecord> approvedDiscreteDistributionRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
enum class DiscreteDistributionConstruction {
  Default, Range, InitializerList, Parameter, Copy, Move, FunctionWeights,
  ObjectWeights
};
struct RandomWeightObject {
  const clang::CXXRecordDecl *Record;
  const clang::CXXMethodDecl *Method;
  const clang::CXXConstructExpr *NestedConstruction;
  clang::QualType ObjectType;
};
std::optional<RandomWeightObject> approvedRandomWeightObjectConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
std::optional<DiscreteDistributionConstruction>
approvedDiscreteDistributionConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
std::optional<UtilityOperation> approvedDiscreteDistributionOperation(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
std::optional<UtilityAlgorithmRandomCall> approvedDiscreteDistributionRandomCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
std::optional<BernoulliRecord> approvedBernoulliRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
enum class BernoulliConstruction { Default, Probability, Parameter, CopyOrMove };
std::optional<BernoulliConstruction> approvedBernoulliConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
std::optional<UtilityAlgorithmRandomCall> approvedBernoulliRandomCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
std::optional<UtilityOperation> approvedBernoulliOperation(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
bool approvedBernoulliDefaultArgument(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXDefaultArgExpr *Default, const clang::FunctionDecl *Function,
    unsigned Index, const clang::ASTContext &Context);
bool approvedUniformDistributionDefaultArgument(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXDefaultArgExpr *Default, const clang::FunctionDecl *Function,
    unsigned Index, const clang::ASTContext &Context);
std::optional<UtilityAlgorithmRandomCall>
approvedUtilityAlgorithmRandomCall(const State &S,
    const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityPairRecord {
  const clang::CXXRecordDecl *Record;
  const clang::FieldDecl *First, *Second;
};
struct UtilityOwnedSwapOperations {
  const clang::CXXConstructExpr *Construction;
  const clang::CXXMethodDecl *FirstAssignment, *SecondAssignment;
};
std::optional<UtilityOwnedSwapOperations>
approvedUtilityOwnedSwap(const State &S, const clang::SourceManager &SM,
                         const clang::FunctionDecl *Function,
                         clang::QualType Type,
                         const clang::ASTContext &Context);
std::optional<UtilityOwnedSwapOperations> approvedUtilityNativeArrayOwnedSwap(
    const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, clang::QualType Type,
    const clang::ASTContext &Context);
std::optional<UtilityOwnedSwapOperations>
approvedUtilityArrayOwnedSwap(const State &S, const clang::SourceManager &SM,
                              const clang::CXXMethodDecl *Method,
                              const clang::ASTContext &Context);
std::optional<std::vector<UtilityOwnedSwapOperations>>
approvedUtilitySwapOperations(const State &S, const clang::SourceManager &SM,
                              const clang::CallExpr *Call,
                              UtilityOperation Operation,
                              const clang::ASTContext &Context,
                              std::vector<const clang::CallExpr *> *SelectedPairSDKSwaps = nullptr);
const clang::CXXMethodDecl *
approvedUtilityOwnedFillN(const State &S, const clang::SourceManager &SM,
                          const clang::FunctionDecl *Function,
                          clang::QualType Type,
                          const clang::ASTContext &Context);
const clang::CXXMethodDecl *
approvedUtilityOwnedFill(const State &S, const clang::SourceManager &SM,
                         const clang::FunctionDecl *Function,
                         clang::QualType Type,
                         const clang::ASTContext &Context);
const clang::CXXMethodDecl *
approvedUtilityArrayOwnedFill(const State &S, const clang::SourceManager &SM,
                              const clang::CXXMethodDecl *Method,
                              const clang::ASTContext &Context);
bool approvedUtilityPairMetadata(const State &S,
                                 const clang::SourceManager &SM,
                                 const clang::CXXRecordDecl *Record);
enum class UtilityPairConstruction {
  Default,
  Elements,
  CopyOrMove,
  OwnedCopyOrMove,
  Converting,
};
std::optional<UtilityPairRecord>
approvedUtilityPairRecord(const State &S, const clang::SourceManager &SM,
                          const clang::CXXRecordDecl *Record,
                          const clang::ASTContext &Context);
std::optional<UtilityPairRecord> approvedUtilityReferencePairRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<UtilityPairRecord> approvedUtilityMixedReferencePairRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<UtilityPairConstruction> approvedUtilityPairConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context,
    std::vector<const clang::CXXConstructExpr *> *SelectedCopies = nullptr);
const clang::CXXConstructExpr *approvedUtilityMakePairConstruction(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
bool approvedUtilityPairFactorySelectionLocation(
    const State &S, const clang::SourceManager &SM, clang::SourceLocation Location,
    const clang::FunctionDecl *Function);
std::optional<std::vector<const clang::CXXConstructExpr *>>
approvedUtilityMakePairSelectedCopies(const State &S,
                                      const clang::SourceManager &SM,
                                      const clang::CallExpr *Call,
                                      const UtilityPairRecord &Pair,
                                      const clang::ASTContext &Context);
enum class UtilityPairElementAssignmentKind { SourceOwned, StringCopy, StringMove, ViewCopy, OwnerMove };
struct UtilityPairElementAssignment {
  const clang::CXXOperatorCallExpr *Call = nullptr;
  UtilityPairElementAssignmentKind Kind = UtilityPairElementAssignmentKind::SourceOwned;
};
std::optional<UtilityPairRecord> approvedUtilityPairAssignment(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXOperatorCallExpr *Assignment,
    const clang::ASTContext &Context,
    std::vector<UtilityPairElementAssignment> *SelectedAssignments =
        nullptr);
std::optional<UtilityOperation>
approvedUtilityPairComparisonChildOperation(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXOperatorCallExpr *Call, const clang::ASTContext &Context);
std::optional<std::vector<const clang::CXXOperatorCallExpr *>>
approvedUtilityPairSelectedComparisons(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXOperatorCallExpr *Call, const clang::ASTContext &Context);
// A logical tuple element may be an ordinary field or an authenticated empty
// base. Keeping its value type separate from its storage supports projections
// without inventing an SDK field for an empty-base subobject.
struct UtilityTupleElement {
  const clang::FieldDecl *Field;
  const clang::CXXRecordDecl *EmptyBase = nullptr;
  clang::QualType ValueType;
  uint64_t OffsetBits = 0;

  UtilityTupleElement(const clang::FieldDecl *Field, uint64_t OffsetBits = 0)
      : Field(Field), ValueType(Field->getType()), OffsetBits(OffsetBits) {}
  UtilityTupleElement(const clang::CXXRecordDecl *EmptyBase,
                      clang::QualType ValueType, uint64_t OffsetBits)
      : Field(nullptr), EmptyBase(EmptyBase), ValueType(ValueType),
        OffsetBits(OffsetBits) {}
  clang::QualType getType() const { return ValueType; }
  clang::SourceLocation getLocation() const {
    return Field ? Field->getLocation() : EmptyBase->getLocation();
  }
};
struct UtilityTupleRecord {
  const clang::CXXRecordDecl *Record;
  std::vector<UtilityTupleElement> Elements;
  uint64_t StoragePaddingBytes = 0;
  bool SelectedStringCarrierValues = false;
  // Value children recursively retain selected construction and cleanup.
  // References retain their bindings without owning their referents.
  bool RequiresSelectedElementOperations = false;
};
// Draft metadata only. Runtime admission also requires a completed, bounded
// source proof of both constructors, their signatures and consumed helpers.
struct UtilityPairPiecewiseElement {
  const clang::FieldDecl *Field;
  UtilityTupleRecord Tuple;
  const clang::Expr *Initializer;
  std::vector<std::pair<const clang::CallExpr *, unsigned>> Getters;
  std::vector<const clang::CallExpr *> Forwarders;
};
struct UtilityPairPiecewiseConstruction {
  UtilityPairRecord Pair;
  const clang::CXXConstructorDecl *PublicConstructor;
  const clang::CXXConstructorDecl *PrivateConstructor;
  const clang::CXXConstructExpr *Delegation;
  std::vector<UtilityPairPiecewiseElement> Elements;
};
std::optional<UtilityPairPiecewiseConstruction>
approvedUtilityPairPiecewiseConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);

// Sema-safe identity only: this description never asks for an instantiated
// definition, layout, special member or body. Runtime placeholder capture and
// projection require their own selected source and lifetime certificates.
struct FunctionalBindPlaceholderIdentity {
  const clang::ClassTemplateSpecializationDecl *Record;
  const clang::ClassTemplateDecl *Primary;
  const clang::NonTypeTemplateParmDecl *Parameter;
  unsigned Rank;
};
std::optional<FunctionalBindPlaceholderIdentity>
describeFunctionalBindPlaceholderIdentity(
    const State &S, const clang::SourceManager &SM, clang::QualType Type,
    const clang::ASTContext &Context);

// The original operand and actual SDK declaration, never a constexpr value
// or permission to access an arbitrary SDK variable at runtime.
struct FunctionalBindPlaceholderOperandSource {
  FunctionalBindPlaceholderIdentity Identity;
  const clang::Expr *Operand;
  const clang::DeclRefExpr *Reference;
  const clang::VarDecl *Variable;
};
std::optional<FunctionalBindPlaceholderOperandSource>
describeFunctionalBindPlaceholderOperandSource(
    const State &S, const clang::SourceManager &SM, const clang::Expr *Operand,
    const clang::ASTContext &Context);

// Inert shape only. Factory/default, lifecycle, invocation, ordinary callback
// body and lifetime proofs must complete before any SDK runtime use is granted.
struct FunctionalBindStorage {
  const clang::CXXRecordDecl *Record, *WeakResult;
  const clang::FieldDecl *Callable, *BoundArguments;
  clang::QualType CallableType;
  UtilityTupleRecord Arguments;
  uint64_t CallableOffsetBits, BoundOffsetBits, SizeBytes, AlignmentBytes;
};
std::optional<FunctionalBindStorage>
describeFunctionalBindStorage(const State &S, const clang::SourceManager &SM,
                              const clang::CXXRecordDecl *Record,
                              const clang::ASTContext &Context);


// Inert explicit-result wrapper only. The selected derived constructor,
// invoke_r body, conversion, reference lifetime and base bind operations still
// need independent complete source certificates before any runtime use.
struct FunctionalBindExplicitResultStorage {
  const clang::CXXRecordDecl *Record;
  FunctionalBindStorage Base;
  clang::QualType ResultType;
  const clang::TypedefNameDecl *ResultAlias;
};
std::optional<FunctionalBindExplicitResultStorage>
describeFunctionalBindExplicitResultStorage(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);


// Original member-pointer storage shape only. Actual selected source graphs,
// member bodies, capture/lifetime operations and lowering remain independent.
struct FunctionalBindMemberStorage {
  FunctionalBindStorage Storage;
  const clang::CXXRecordDecl *Owner;
  uint64_t CallableSizeBytes, CallableAlignmentBytes;
};
std::optional<FunctionalBindMemberStorage>
describeFunctionalBindMemberStorage(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);


// Original standard functional-object descriptions only. These carry no
// completed bind source, lifecycle or lowering permission.
struct FunctionalBindStandardStorage {
  FunctionalBindStorage Storage;
  FunctionalObjectRecord Object;
};
std::optional<FunctionalBindStandardStorage>
describeFunctionalBindStandardStorage(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);


// Borrowed storage has its own shape description. Copying this wrapper must
// preserve its pointer binding; this description supplies no body, lifecycle,
// default/query proof or runtime permission for either the wrapper or referent.
struct FunctionalBindReferenceStorage {
  FunctionalBindStorage Storage;
  FunctionalReferenceRecord Reference;
};
std::optional<FunctionalBindReferenceStorage>
describeFunctionalBindReferenceStorage(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);


// These are descriptions of the original selected source, not operation
// certificates. The default/trait/alias/partial graph and tuple leaves must
// close independently before either construction or lowering is permitted.
struct FunctionalBindFactorySource {
  FunctionalBindStorage Storage;
  const clang::CallExpr *SourceCall;
  const clang::FunctionDecl *Factory;
  const clang::CXXConstructExpr *Construction;
  const clang::CXXConstructExpr *WeakBaseConstruction;
  const clang::Expr *CallableInitializer;
  const clang::CXXConstructExpr *BoundConstruction;
  std::vector<const clang::CallExpr *> FactoryForwards;
  const clang::CallExpr *CallableForward;
  std::vector<const clang::CallExpr *> BoundForwards;
  std::vector<std::optional<FunctionalBindPlaceholderOperandSource>> Placeholders;
  // Only an exact selected ordinary operation; never a runtime certificate.
  const clang::CXXConstructExpr *CallableCopy = nullptr;
  const clang::CXXConstructExpr *ExplicitResultConstruction = nullptr;
};
struct FunctionalBindFactoryInitializers {
  const clang::CXXConstructExpr *WeakConstruction;
  const clang::Expr *CallableInitializer;
  const clang::CXXConstructExpr *BoundConstruction;
  const clang::CallExpr *CallableForward;
  std::vector<const clang::CallExpr *> BoundForwards;
  std::vector<std::optional<FunctionalBindPlaceholderOperandSource>> Placeholders;
  const clang::CXXConstructExpr *CallableCopy;
};

// Exact source nodes only. Neither forwarding chain proves the base's
// initializer/default graph, copies, target body or runtime construction.
struct FunctionalBindExplicitResultFactorySource {
  FunctionalBindExplicitResultStorage Storage;
  const clang::CallExpr *SourceCall;
  const clang::FunctionDecl *Factory;
  const clang::TypedefDecl *FactoryAlias;
  const clang::CXXConstructExpr *Construction, *BaseConstruction;
  std::vector<const clang::CallExpr *> FactoryForwards, BaseForwards;
  FunctionalBindFactoryInitializers BaseInitializers;
};
std::optional<FunctionalBindExplicitResultFactorySource>
describeFunctionalBindExplicitResultFactorySource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

// Actual selected SDK expressions only. No base invocation, object value,
// conversion, ordinary body, default or reference-lifetime proof is implied.
struct FunctionalBindExplicitResultCallSource {
  FunctionalBindExplicitResultStorage Storage;
  const clang::CXXOperatorCallExpr *SourceCall, *BaseCall;
  const clang::CXXMethodDecl *Method;
  const clang::Expr *Object, *ResultExpression;
  const clang::CXXStaticCastExpr *BaseCast;
  const clang::CallExpr *InvokeR, *ReturnWrapper, *Invoke;
  std::vector<const clang::CallExpr *> CallForwards, InvokeRForwards, ReturnForwards;
  std::vector<const clang::CXXStaticCastExpr *> InvokeCasts;
  std::vector<const clang::ImplicitCastExpr *> ResultCasts;
};
std::optional<FunctionalBindExplicitResultCallSource>
describeFunctionalBindExplicitResultCallSource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

std::optional<FunctionalBindFactorySource>
describeFunctionalBindExplicitResultBaseFactorySource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

bool sameFunctionalBindPlaceholderOperands(
    const FunctionalBindFactorySource &Left,
    const FunctionalBindFactorySource &Right);
std::optional<FunctionalBindFactorySource>
describeFunctionalBindFactorySource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
// The member address belongs to this exact factory operand. Canonical binder
// type equality never supplies the stored value's member identity.
struct FunctionalBindMemberFactorySource {
  FunctionalBindMemberStorage Storage;
  FunctionalBindFactorySource Factory;
  const clang::UnaryOperator *Address;
  const clang::ValueDecl *Member;
};
std::optional<FunctionalBindMemberFactorySource>
describeFunctionalBindMemberFactorySource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

// Original local value path only. Each factory address remains attached to
// this object's selected copies and source occurrences, never its binder type.
struct FunctionalBindMemberValueSource {
  FunctionalBindMemberStorage Storage;
  const clang::FunctionDecl *Owner;
  const clang::Expr *Object;
  std::vector<const clang::VarDecl *> Variables;
  std::vector<const clang::CXXConstructExpr *> Copies;
  std::vector<const clang::Expr *> Wrappers;
  FunctionalBindMemberFactorySource Factory;
  std::vector<const clang::DeclRefExpr *> References;
};
std::optional<FunctionalBindMemberValueSource>
describeFunctionalBindMemberValueSource(
    const State &S, const clang::SourceManager &SM, const clang::Expr *Object,
    const clang::ASTContext &Context);

// Only the original selected __invoke body and its exact local member value.
// Factory/default/query, get/unwrap, copies, ordinary bodies and lifetimes
// remain separate source obligations before any complete call can run.
struct FunctionalBindMemberInvokeBodySource {
  FunctionalBindMemberValueSource Value;
  const clang::CXXOperatorCallExpr *SourceCall;
  const clang::CXXMethodDecl *Wrapper;
  const clang::CallExpr *Apply, *Invoke;
  const clang::FunctionDecl *Selected;
  const clang::BinaryOperator *Access;
  const clang::CXXMemberCallExpr *MemberCall;
  const clang::CXXStaticCastExpr *ReceiverForward;
  std::vector<const clang::CXXStaticCastExpr *> ArgumentForwards;
  bool ReceiverIsPointer;
};
std::optional<FunctionalBindMemberInvokeBodySource>
describeFunctionalBindMemberInvokeBodySource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

// Source-only owned-object description. The existing runtime factory entry
// remains restricted to function pointers until complete source proofs close.
std::optional<FunctionalBindFactorySource>
describeFunctionalBindOwnedFactorySource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

// Original factory and selected implicit SDK wrapper copy only. The source
// graph and ordinary referent body/lifetime are independent later obligations.
struct FunctionalBindReferenceFactorySource {
  FunctionalBindReferenceStorage Storage;
  FunctionalBindFactorySource Factory;
};
std::optional<FunctionalBindReferenceFactorySource>
describeFunctionalBindReferenceFactorySource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

struct FunctionalBindNestedArgumentSource;
struct FunctionalBindArgumentSource {
  const clang::CallExpr *Get, *Unwrap;
  const clang::CXXConstructExpr *WrapperCopy;
  std::optional<FunctionalReferenceAccessCall> Reference;
  clang::QualType ForwardedType;
  // Actual selected SDK nodes only. These grant no capture, projection or
  // runtime permission until the complete source proof closes them.
  unsigned PlaceholderRank = 0;
  const clang::VarDecl *PlaceholderIndex = nullptr;
  const clang::CallExpr *PlaceholderGet = nullptr, *PlaceholderForward = nullptr;
  std::shared_ptr<const FunctionalBindNestedArgumentSource> Nested;
};
struct FunctionalBindCallSource {
  FunctionalBindStorage Storage;
  const clang::CXXOperatorCallExpr *SourceCall;
  const clang::CXXMethodDecl *Method;
  const clang::Expr *Object;
  const clang::CallExpr *Apply, *Invoke, *Target;
  const clang::CXXConstructExpr *Indices, *CallArguments;
  std::vector<const clang::CallExpr *> CallForwards;
  std::vector<FunctionalBindArgumentSource> Arguments;
  std::vector<const clang::CXXStaticCastExpr *> InvokeCasts;
  const clang::CXXOperatorCallExpr *OwnedRoot = nullptr;
  std::vector<unsigned> OwnedPath;

  bool hasExplicitResultOwner() const {
    return OwnedRoot && SourceCall && OwnedRoot != SourceCall && OwnedPath.empty();
  }
};

struct FunctionalBindExplicitResultInvocationSource {
  FunctionalBindExplicitResultCallSource Wrapper;
  FunctionalBindCallSource Base;
  std::optional<FunctionalBindMemberInvokeBodySource> Member;
};
bool sameFunctionalBindExplicitResultWrapper(
    const FunctionalBindExplicitResultCallSource &A, const FunctionalBindExplicitResultCallSource &B,
    const clang::ASTContext &Context);
bool approvedFunctionalBindExplicitResultLifecycle(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindFactorySource &Factory, const clang::CXXMethodDecl *Method,
    const clang::ASTContext &Context, llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnedQueries, std::set<const clang::CXXMethodDecl *> &MemberQueries);

bool approvedFunctionalBindExplicitResultInvocationSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindExplicitResultInvocationSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnedQueries, std::set<const clang::CXXMethodDecl *> &MemberQueries,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias);

std::optional<FunctionalBindExplicitResultInvocationSource>
describeFunctionalBindExplicitResultInvocationSource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

// Member-only source witnesses. The data-member Selected.Target is null;
// Member.Access retains its actual lvalue operation. These descriptions do not
// complete source graphs or authorize ordinary operations, lifetime or lowering.
struct FunctionalBindMemberCommonCallSource {
  FunctionalBindCallSource Selected;
  FunctionalBindMemberInvokeBodySource Member;
};
std::optional<FunctionalBindMemberCommonCallSource>
describeFunctionalBindMemberCommonCallSource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

// Original member __invoke signature nodes. Data access remains an expression,
// never an invented call. Defaults, traits, function uses and ordinary bodies
// still require independent closure before runtime admission.
struct FunctionalBindMemberInvokeSignatureSource {
  const clang::FunctionDecl *Function, *Primary;
  const clang::TemplateTypeParmDecl *Constraint;
  const clang::TypeSourceInfo *ConstraintDefault;
  const clang::TypeAliasTemplateDecl *ConstraintAlias;
  const clang::Expr *PrimaryReturn, *PrimaryException, *ActualReturn, *ActualException;
  const clang::Expr *SignatureExpression, *SpecializedExpression;
  const clang::BinaryOperator *SignatureAccess, *SpecializedAccess;
  std::vector<const clang::CallExpr *> Declvals, SpecializedDeclvals;
  unsigned Bullet;
};
std::optional<FunctionalBindMemberInvokeSignatureSource>
describeFunctionalBindMemberInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const FunctionalBindMemberCommonCallSource &Given, const clang::ASTContext &Context);

std::optional<FunctionalBindMemberInvokeSignatureSource>
describeFunctionalBindMemberValueQueryInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const FunctionalBindMemberCommonCallSource &Given, const clang::ASTContext &Context);



// Original AST witnesses only. Root and Path identify the enclosing owned
// occurrence; a copied descriptor never points into a temporary parent value.
// A nested result type or selected node supplies no completed SDK permission.
struct FunctionalBindNestedArgumentSource {
  const clang::CXXOperatorCallExpr *Root = nullptr, *Parent = nullptr;
  unsigned Slot = 0;
  std::vector<unsigned> Path;
  const clang::CallExpr *Get = nullptr, *Unwrap = nullptr, *Expand = nullptr;
  const clang::TypedefNameDecl *IndexAlias = nullptr;
  const clang::CXXConstructExpr *Indices = nullptr;
  std::vector<const clang::CallExpr *> IncomingGets, IncomingForwards;
  clang::QualType ResultType;
  FunctionalBindCallSource Invocation;
};
std::optional<FunctionalBindCallSource>
describeFunctionalBindCallSource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
// Source-only ordinary callable metadata. The existing runtime and nested
// occurrence descriptions remain function-pointer-only until independent
// source, ordinary operation/lifetime and C23 lowering checks are complete.
struct FunctionalBindOwnedCallSource {
  FunctionalBindCallSource Selected;
  const clang::CXXMethodDecl *Target;
  const clang::Expr *Receiver;
};

struct FunctionalBindStandardCallSource {
  FunctionalBindCallSource Selected;
  const clang::CXXMethodDecl *Method;
  FunctionalOperationInfo Operation;
};
std::optional<FunctionalBindFactorySource>
describeFunctionalBindStandardFactorySource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<FunctionalBindStandardCallSource>
describeFunctionalBindStandardCallSource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

std::optional<FunctionalBindOwnedCallSource>
describeFunctionalBindOwnedCallSource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

// Borrowed callable metadata retains both SDK dispatcher layers and the
// ordinary referent target. No body, lifetime or lowering permission follows.
struct FunctionalBindReferenceCallSource {
  FunctionalBindReferenceStorage Storage;
  FunctionalBindCallSource Selected;
  FunctionalReferenceInvokeCall Reference;
  const clang::CallExpr *ReferentInvoke;
  const clang::CallExpr *ReferentTarget;
  const clang::CXXMethodDecl *WrapperMethod;
  const clang::Expr *WrapperReceiver;
};
std::optional<FunctionalBindReferenceCallSource>
describeFunctionalBindReferenceCallSource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

std::optional<FunctionalBindFactorySource>
freshFunctionalBindExplicitResultBaseFactorySource(
    const State &S, const clang::SourceManager &SM, const FunctionalBindFactorySource &Factory,
    const clang::ASTContext &Context);
std::optional<FunctionalBindMemberFactorySource>
describeFunctionalBindMemberFactoryOccurrence(
    const State &S, const clang::SourceManager &SM, const FunctionalBindFactorySource &Factory,
    const clang::ASTContext &Context);
std::optional<FunctionalBindFactorySource>
describeFunctionalBindStandardFactoryOccurrence(
    const State &S, const clang::SourceManager &SM, const FunctionalBindFactorySource &Factory,
    const clang::ASTContext &Context);
std::optional<FunctionalBindReferenceFactorySource>
describeFunctionalBindReferenceFactoryOccurrence(
    const State &S, const clang::SourceManager &SM, const FunctionalBindFactorySource &Factory,
    const clang::ASTContext &Context);

std::optional<FunctionalBindOwnedCallSource>
describeFunctionalBindOwnedCallOccurrence(
    const State &S, const clang::SourceManager &SM, const FunctionalBindCallSource &Call,
    const clang::ASTContext &Context);
std::optional<FunctionalBindStandardCallSource>
describeFunctionalBindStandardCallOccurrence(
    const State &S, const clang::SourceManager &SM, const FunctionalBindCallSource &Call,
    const clang::ASTContext &Context);

std::optional<FunctionalBindCallSource>
describeFunctionalBindCallSourceOccurrence(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context);

// These descriptions retain the selected library path. They provide neither
// runtime permission nor a completed ordinary source/trait certificate.
struct FunctionalBindTupleConstructionSource {
  const clang::CXXConstructExpr *Tuple, *Implementation;
  std::vector<const clang::CXXConstructExpr *> Leaves, Copies;
  std::vector<const clang::Expr *> Initializers;
  std::vector<const clang::CallExpr *> Forwards;
  std::vector<const clang::StaticAssertDecl *> Assertions;
};
std::optional<FunctionalBindTupleConstructionSource>
describeFunctionalBindTupleConstructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindFactorySource &Factory, const clang::ASTContext &Context);

std::optional<FunctionalBindTupleConstructionSource>
describeFunctionalBindCallTupleConstructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context);

// Original owned caller's incoming tuple and tag constructions only. These
// descriptions do not grant tuple, callable or runtime operation permission.
std::optional<FunctionalBindTupleConstructionSource>
describeFunctionalBindOwnedCallTupleConstructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context);
std::optional<FunctionalBindTupleConstructionSource>
describeFunctionalBindMemberCallTupleConstructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberCommonCallSource &Call, const clang::ASTContext &Context);

std::optional<FunctionalBindTupleConstructionSource>
describeFunctionalBindStandardCallTupleConstructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context);

// Logical C23 storage only. This layout description grants no SDK operation,
// base conversion, lifecycle, default/trait source, body or lifetime permission.
struct FunctionalBindNaturalLayout {
  FunctionalBindStorage Storage;
  bool PaddedBase;
  clang::QualType BaseStorageType;
};
// Exact SDK scalar function-object layout only. The descriptor grants no
// source/lifecycle or runtime operation for this adapter.
std::optional<FunctionalBindNaturalLayout>
describeFunctionalBindStandardNaturalLayout(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);

std::optional<FunctionalBindNaturalLayout>
describeFunctionalBindNaturalLayout(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);

// Original signature and body nodes are separate obligations. A signature
// selection may leave its body and exception specification uninstantiated.
struct FunctionalBindInvokeSignatureSource {
  const clang::FunctionDecl *Function, *Primary;
  const clang::Expr *PrimaryReturn, *PrimaryException;
  const clang::Expr *ActualReturn, *ActualException;
  const clang::CallExpr *SignatureCall;
  std::vector<const clang::CallExpr *> Declvals;
  const clang::CallExpr *SpecializedCall;
  std::vector<const clang::CallExpr *> SpecializedDeclvals;
  std::shared_ptr<const FunctionalBindNestedArgumentSource> Nested;
};
std::optional<FunctionalBindInvokeSignatureSource>
describeFunctionalBindInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const FunctionalBindStorage &Storage,
    llvm::ArrayRef<clang::QualType> Forwarded, const clang::ASTContext &Context);


// Declaration-only probe metadata; this cannot certify a runtime SDK body.
std::optional<FunctionalBindInvokeSignatureSource>
describeFunctionalBindNestedInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const FunctionalBindNestedArgumentSource &Nested, const clang::ASTContext &Context);

// Original primary/specialized signature, declval and optional body/exception
// nodes only. No completed source graph or ordinary runtime body is granted.
std::optional<FunctionalBindInvokeSignatureSource>
describeFunctionalBindOwnedInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const FunctionalBindOwnedCallSource &Given,
    const clang::ASTContext &Context);
std::optional<FunctionalBindInvokeSignatureSource>
describeFunctionalBindStandardInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const FunctionalBindStandardCallSource &Given,
    const clang::ASTContext &Context);

std::optional<FunctionalBindInvokeSignatureSource>
describeFunctionalBindOwnedValueQueryInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const FunctionalBindOwnedCallSource &Given,
    const clang::ASTContext &Context);
std::optional<FunctionalBindInvokeSignatureSource>
describeFunctionalBindStandardValueQueryInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const FunctionalBindStandardCallSource &Given,
    const clang::ASTContext &Context);

struct FunctionalBindTryCallSignatureSource {
  const clang::CXXMethodDecl *Function;
  const clang::ClassTemplateSpecializationDecl *Owner;
  const clang::TypeAliasDecl *Result;
  const clang::CallExpr *ResultCall, *Invoke;
  FunctionalBindInvokeSignatureSource Dispatcher;
  std::vector<const clang::FunctionTemplateDecl *> Ancestors;
  std::vector<const clang::CallExpr *> Declvals;
  // Real original member-template signatures, paired with Ancestors in order.
  // These witnesses still need full traversal and never supply runtime bodies.
  std::vector<const clang::CallExpr *> OriginalInvokes;
  std::vector<const clang::CallExpr *> OriginalCallableDeclvals, OriginalArgumentDeclvals;
};


// The dispatcher retains its actual member call or data lvalue expression.
// No generic SignatureCall or SpecializedCall is invented for a data member.
struct FunctionalBindMemberTryCallSignatureSource {
  const clang::CXXMethodDecl *Function;
  const clang::ClassTemplateSpecializationDecl *Owner;
  const clang::TypeAliasDecl *Result;
  const clang::CallExpr *ResultCall, *Invoke;
  FunctionalBindMemberInvokeSignatureSource Dispatcher;
  std::vector<const clang::FunctionTemplateDecl *> Ancestors;
  std::vector<const clang::CallExpr *> Declvals;
  // Real original member-template signatures, paired with Ancestors in order.
  // These witnesses still need full traversal and never supply runtime bodies.
  std::vector<const clang::CallExpr *> OriginalInvokes;
  std::vector<const clang::CallExpr *> OriginalCallableDeclvals, OriginalArgumentDeclvals;
};

std::optional<FunctionalBindMemberTryCallSignatureSource>
describeFunctionalBindMemberTryCallSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const FunctionalBindMemberCommonCallSource &Given,
    const clang::ASTContext &Context);

std::optional<FunctionalBindMemberTryCallSignatureSource>
describeFunctionalBindMemberValueQueryTryCallSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const FunctionalBindMemberCommonCallSource &Given,
    const clang::ASTContext &Context);
std::optional<FunctionalBindTryCallSignatureSource>
describeFunctionalBindTryCallSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const FunctionalBindStorage &Storage,
    llvm::ArrayRef<clang::QualType> Forwarded, const clang::ASTContext &Context);


// Descriptions only. Every selected special member and its subobject source
// must close independently before these shapes enter a runtime verified map.
// The actual unselected declaration-only ellipsis candidate is a type witness.
// Its source, sentinel definition and result comparison still close separately.
std::optional<FunctionalBindTryCallSignatureSource>
describeFunctionalBindNestedTryCallSignatureSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const FunctionalBindNestedArgumentSource &Nested, const clang::ASTContext &Context);

// Source metadata only. The retained declaration chain, original declvals,
// result alias and invoke signature all still require independent traversal.
std::optional<FunctionalBindTryCallSignatureSource>
describeFunctionalBindOwnedTryCallSignatureSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const FunctionalBindOwnedCallSource &Given, const clang::ASTContext &Context);
std::optional<FunctionalBindTryCallSignatureSource>
describeFunctionalBindStandardTryCallSignatureSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const FunctionalBindStandardCallSource &Given, const clang::ASTContext &Context);

std::optional<FunctionalBindTryCallSignatureSource>
describeFunctionalBindOwnedValueQueryTryCallSignatureSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const FunctionalBindOwnedCallSource &Given, const clang::ASTContext &Context);
std::optional<FunctionalBindTryCallSignatureSource>
describeFunctionalBindStandardValueQueryTryCallSignatureSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const FunctionalBindStandardCallSource &Given, const clang::ASTContext &Context);

struct FunctionalBindTryCallFallbackSource {
  const clang::CXXMethodDecl *Function;
  const clang::CXXRecordDecl *Sentinel;
  std::vector<const clang::FunctionTemplateDecl *> Ancestors;
  std::vector<const TemplateUseSource *> Uses;
};
std::optional<FunctionalBindTryCallFallbackSource>
describeFunctionalBindTryCallFallbackSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindTryCallSignatureSource &Probe,
    const FunctionalBindStorage &Storage,
    llvm::ArrayRef<const TemplateUseSource *> Sources, const clang::ASTContext &Context);

std::optional<FunctionalBindTryCallFallbackSource>
describeFunctionalBindOwnedTryCallFallbackSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindTryCallSignatureSource &Probe,
    const FunctionalBindOwnedCallSource &Owned,
    const FunctionalBindStorage &Storage,
    llvm::ArrayRef<const TemplateUseSource *> Sources, const clang::ASTContext &Context);
std::optional<FunctionalBindTryCallFallbackSource>
describeFunctionalBindStandardTryCallFallbackSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindTryCallSignatureSource &Probe,
    const FunctionalBindStandardCallSource &Owned,
    const FunctionalBindStorage &Storage,
    llvm::ArrayRef<const TemplateUseSource *> Sources, const clang::ASTContext &Context);

std::optional<FunctionalBindTryCallFallbackSource>
describeFunctionalBindOwnedValueQueryTryCallFallbackSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindTryCallSignatureSource &Probe,
    const FunctionalBindOwnedCallSource &Owned,
    const FunctionalBindStorage &Storage,
    llvm::ArrayRef<const TemplateUseSource *> Sources, const clang::ASTContext &Context);
std::optional<FunctionalBindTryCallFallbackSource>
describeFunctionalBindStandardValueQueryTryCallFallbackSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindTryCallSignatureSource &Probe,
    const FunctionalBindStandardCallSource &Owned,
    const FunctionalBindStorage &Storage,
    llvm::ArrayRef<const TemplateUseSource *> Sources, const clang::ASTContext &Context);

struct FunctionalBindExplicitResultCopySource {
  FunctionalBindExplicitResultStorage Storage;
  const clang::CXXConstructExpr *Construction;
  const clang::Expr *Object;
};
std::optional<FunctionalBindExplicitResultCopySource>
describeFunctionalBindExplicitResultCopySource(
    const State &S, const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);

struct FunctionalBindCopySource {
  FunctionalBindNaturalLayout Layout;
  const clang::CXXConstructExpr *Construction;
  const clang::Expr *Object;
};
std::optional<FunctionalBindCopySource>
describeFunctionalBindCopySource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
std::optional<FunctionalBindCopySource>
describeFunctionalBindStandardCopySource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);

struct FunctionalBindDestructionSource {
  FunctionalBindNaturalLayout Layout;
  const clang::CXXDestructorDecl *Destructor;
};
std::optional<FunctionalBindDestructionSource>
describeFunctionalBindDestructionSource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor, const clang::ASTContext &Context);
std::optional<FunctionalBindDestructionSource>
describeFunctionalBindStandardDestructionSource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor, const clang::ASTContext &Context);


struct FunctionalBindDeclvalSource {
  const clang::CallExpr *Call, *HelperCall, *PrimaryHelperCall;
  const clang::FunctionDecl *Function, *Helper;
  const clang::TemplateTypeParmDecl *Parameter;
  std::vector<const clang::FunctionTemplateDecl *> HelperOverloads;
};
std::optional<FunctionalBindDeclvalSource>
describeFunctionalBindDeclvalSource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    clang::QualType Input, const clang::ASTContext &Context);


// Sema callback collection only. This predicate must not complete a record or
// grant ordinary source, runtime, selected body, default, trait or lifetime use.
bool retainFunctionalBindConstraintRoot(
    const State &S, const clang::SourceManager &SM, TemplateSourceKind Kind,
    const clang::NamedDecl *Template, const clang::Decl *Declaration,
    const clang::Type *Type, const clang::TypeSourceInfo *Underlying,
    clang::SourceLocation Location);

bool matchesFunctionalBindSelectedSource(
    const State &S, const clang::SourceManager &SM,
    const SelectedTemplateCallSource &Source, const clang::ASTContext &Context);


struct FunctionalBindTupleTagSource {
  const clang::CXXConstructExpr *Construction;
  const clang::CXXRecordDecl *Record;
  const clang::TypeSourceInfo *Written;
};
std::optional<std::vector<FunctionalBindTupleTagSource>>
describeFunctionalBindTupleTagSources(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindFactorySource &Factory, const clang::ASTContext &Context);

std::optional<std::vector<FunctionalBindTupleTagSource>>
describeFunctionalBindCallTupleTagSources(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context);
std::optional<std::vector<FunctionalBindTupleTagSource>>
describeFunctionalBindOwnedCallTupleTagSources(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context);
std::optional<std::vector<FunctionalBindTupleTagSource>>
describeFunctionalBindMemberCallTupleTagSources(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberCommonCallSource &Call, const clang::ASTContext &Context);

std::optional<std::vector<FunctionalBindTupleTagSource>>
describeFunctionalBindStandardCallTupleTagSources(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context);

bool shouldRetainFunctionalBindSpecialMemberSource(
    const State &S, const clang::SourceManager &SM, const clang::CXXMethodDecl *Method);


// Source certificates are purpose bound and never admit ordinary SDK calls.
// The caller must separately finish runtime operands, callbacks and lifetimes.
// These are independent standard-target source roots. Their descriptions
// do not classify an SDK object as a source-owned user callable.
std::optional<FunctionalBindTupleConstructionSource>
describeFunctionalBindStandardTupleConstructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindFactorySource &Factory, const clang::ASTContext &Context);
std::optional<std::vector<FunctionalBindTupleTagSource>>
describeFunctionalBindStandardTupleTagSources(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindFactorySource &Factory, const clang::ASTContext &Context);
bool approvedFunctionalBindStandardCallAuxiliarySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindStandardCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

bool approvedFunctionalBindStandardCallGetSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindStandardCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

bool approvedFunctionalBindStandardCallUnwrapSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindStandardCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

bool approvedFunctionalBindStandardCallInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindStandardCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

bool approvedFunctionalBindStandardCallInvokeBodySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindStandardCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

bool approvedFunctionalBindStandardCallCompleteSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindStandardCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);


// A fresh owned member address binds this one source graph. Ordinary owner
// copy/destruction signatures remain exported obligations for the caller.
std::optional<FunctionalBindTupleConstructionSource>
describeFunctionalBindMemberTupleConstructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberFactorySource &Factory, const clang::ASTContext &Context);
// Native member-pointer encoding is opaque to C23. Only a separately proved
// closed member value may use this size/alignment-equivalent reserved storage.
// This description grants no value, body, copy, destruction or lifetime permission.
struct FunctionalBindMemberNaturalLayout {
  FunctionalBindNaturalLayout Layout;
  clang::QualType CallableStorageType;
};
std::optional<FunctionalBindMemberNaturalLayout>
describeFunctionalBindMemberNaturalLayout(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<FunctionalBindCopySource>
describeFunctionalBindMemberCopySource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
std::optional<FunctionalBindDestructionSource>
describeFunctionalBindMemberDestructionSource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor, const clang::ASTContext &Context);

std::optional<std::vector<FunctionalBindTupleTagSource>>
describeFunctionalBindMemberTupleTagSources(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberFactorySource &Factory, const clang::ASTContext &Context);
bool approvedFunctionalBindMemberCopySource(
    const State &S, const clang::SourceManager &SM, const FunctionalBindCopySource &Copy,
    const FunctionalBindMemberFactorySource &Factory, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnerQueries,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});
bool approvedFunctionalBindMemberDestructionSource(
    const State &S, const clang::SourceManager &SM, const FunctionalBindDestructionSource &Destruction,
    clang::SourceLocation Location,
    const FunctionalBindMemberFactorySource &Factory, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnerQueries,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

bool approvedFunctionalBindMemberFactorySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberFactorySource &Factory, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnerQueries,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

// Independent factory/get and factory/get/unwrap proofs. Exact local member
// values own these roots; full invoke/default/query, ordinary body/lifetime and
// C23 lowering remain separate obligations before runtime admission.
bool approvedFunctionalBindMemberCallGetSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberCommonCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnerQueries,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});
bool approvedFunctionalBindMemberCallUnwrapSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberCommonCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnerQueries,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

// Exact member dispatcher signature/default/declval sources only.
bool approvedFunctionalBindMemberCallInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberCommonCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnerQueries,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

bool approvedFunctionalBindMemberCallTryCallSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberCommonCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnerQueries,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

bool approvedFunctionalBindMemberCallCompleteSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberCommonCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnerQueries,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

bool approvedFunctionalBindMemberCallValueQuerySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberCommonCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnerQueries,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

bool approvedFunctionalBindMemberCallInvokeBodySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberCommonCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnerQueries,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

bool approvedFunctionalBindStandardFactorySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindFactorySource &Factory, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

bool approvedFunctionalBindStandardCopySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCopySource &Copy,
    const FunctionalBindFactorySource &Factory, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

bool approvedFunctionalBindStandardDestructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindDestructionSource &Destruction,
    clang::SourceLocation Location,
    const FunctionalBindFactorySource &Factory, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

bool approvedFunctionalBindFactorySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindFactorySource &Factory, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

// Only the SDK factory graph is certified. Exported ordinary signatures,
// constructor/copy/lifetime behavior and runtime lowering remain obligations.
bool approvedFunctionalBindOwnedFactorySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindFactorySource &Factory, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnedQuerySources,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

// Root-bound borrowed factory metadata graph only. Ordinary bodies, runtime
// argument evaluation and both wrapper/referent lifetimes remain separate.
std::optional<FunctionalBindTupleConstructionSource>
describeFunctionalBindReferenceTupleConstructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindFactorySource &Factory, const clang::ASTContext &Context);
std::optional<std::vector<FunctionalBindTupleTagSource>>
describeFunctionalBindReferenceTupleTagSources(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindFactorySource &Factory, const clang::ASTContext &Context);
// Exact borrowed wrapper signatures only. The referent signature/body and
// both runtime invoke layers remain independent source obligations.
std::optional<FunctionalBindInvokeSignatureSource>
describeFunctionalBindReferenceInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const FunctionalBindReferenceCallSource &Given,
    const clang::ASTContext &Context);

std::optional<FunctionalBindInvokeSignatureSource>
describeFunctionalBindReferenceValueQueryInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const FunctionalBindReferenceCallSource &Given,
    const clang::ASTContext &Context);

std::optional<FunctionalBindTryCallSignatureSource>
describeFunctionalBindReferenceTryCallSignatureSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const FunctionalBindReferenceCallSource &Given, const clang::ASTContext &Context);

std::optional<FunctionalBindTryCallSignatureSource>
describeFunctionalBindReferenceValueQueryTryCallSignatureSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const FunctionalBindReferenceCallSource &Given, const clang::ASTContext &Context);

std::optional<FunctionalBindTryCallFallbackSource>
describeFunctionalBindMemberTryCallFallbackSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberTryCallSignatureSource &Probe,
    const FunctionalBindMemberCommonCallSource &Owned,
    const FunctionalBindStorage &Storage,
    llvm::ArrayRef<const TemplateUseSource *> Sources, const clang::ASTContext &Context);

std::optional<FunctionalBindTryCallFallbackSource>
describeFunctionalBindMemberValueQueryTryCallFallbackSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindMemberTryCallSignatureSource &Probe,
    const FunctionalBindMemberCommonCallSource &Owned,
    const FunctionalBindStorage &Storage,
    llvm::ArrayRef<const TemplateUseSource *> Sources, const clang::ASTContext &Context);

std::optional<FunctionalBindTryCallFallbackSource>
describeFunctionalBindReferenceTryCallFallbackSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindTryCallSignatureSource &Probe,
    const FunctionalBindReferenceCallSource &Owned,
    const FunctionalBindStorage &Storage,
    llvm::ArrayRef<const TemplateUseSource *> Sources, const clang::ASTContext &Context);

std::optional<FunctionalBindTryCallFallbackSource>
describeFunctionalBindReferenceValueQueryTryCallFallbackSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindTryCallSignatureSource &Probe,
    const FunctionalBindReferenceCallSource &Owned,
    const FunctionalBindStorage &Storage,
    llvm::ArrayRef<const TemplateUseSource *> Sources, const clang::ASTContext &Context);

// Incoming argument graphs for one exact borrowed call root; no body or runtime grant.
std::optional<FunctionalBindTupleConstructionSource>
describeFunctionalBindReferenceCallTupleConstructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context);

std::optional<std::vector<FunctionalBindTupleTagSource>>
describeFunctionalBindReferenceCallTupleTagSources(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context);

bool approvedFunctionalBindReferenceCallAuxiliarySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindReferenceCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &ReferentQuerySources);

bool approvedFunctionalBindReferenceCallGetSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindReferenceCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &ReferentQuerySources);

bool approvedFunctionalBindReferenceCallUnwrapSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindReferenceCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &ReferentQuerySources);

// Whole borrowed call graph: ordinary referent body and runtime execution
// remain separate obligations before any lowering map may be published.
bool approvedFunctionalBindReferenceCallInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindReferenceCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &ReferentQuerySources);

bool approvedFunctionalBindReferenceCallInvokeBodySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindReferenceCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &ReferentQuerySources);

bool approvedFunctionalBindReferenceCallCompleteSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindReferenceCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &ReferentQuerySources);

// Inner invoke/probe metadata comes from the exact reference_wrapper get()/
// forwarding chain and its real referent method, never a synthetic bind record.
std::optional<FunctionalBindInvokeSignatureSource>
describeFunctionalBindReferenceReferentInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const FunctionalBindReferenceCallSource &Given,
    const clang::ASTContext &Context);

std::optional<FunctionalBindTryCallSignatureSource>
describeFunctionalBindReferenceReferentTryCallSignatureSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const FunctionalBindReferenceCallSource &Given, const clang::ASTContext &Context);

std::optional<FunctionalBindTryCallFallbackSource>
describeFunctionalBindReferenceReferentTryCallFallbackSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindTryCallSignatureSource &Probe,
    const FunctionalBindReferenceCallSource &Owned,
    const FunctionalBindStorage &Storage,
    llvm::ArrayRef<const TemplateUseSource *> Sources, const clang::ASTContext &Context);

bool approvedFunctionalBindReferenceReferentQuerySources(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindReferenceCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &ReferentQuerySources);

// Shape refresh only; every runtime use still needs its own completed source.
std::optional<FunctionalBindNaturalLayout>
describeFunctionalBindRuntimeLayout(const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<FunctionalBindCopySource>
describeFunctionalBindRuntimeCopy(const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
std::optional<FunctionalBindDestructionSource>
describeFunctionalBindRuntimeDestruction(const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor, const clang::ASTContext &Context);

// Borrowed wrappers retain their own SDK layout/copy/destructor. These
// descriptions never request or copy the referenced ordinary object's lifetime.
std::optional<FunctionalBindNaturalLayout>
describeFunctionalBindReferenceNaturalLayout(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<FunctionalBindCopySource>
describeFunctionalBindReferenceCopySource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
std::optional<FunctionalBindDestructionSource>
describeFunctionalBindReferenceDestructionSource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor, const clang::ASTContext &Context);

bool approvedFunctionalBindReferenceCopySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCopySource &Copy, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &ReferentQuerySources);

bool approvedFunctionalBindReferenceDestructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindDestructionSource &Destruction, clang::SourceLocation Location,
    const clang::ASTContext &Context, llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &ReferentQuerySources);

bool approvedFunctionalBindReferenceFactorySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindReferenceFactorySource &Factory, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &ReferentQuerySources,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias = {});

// Only the selected bullet-7 signature/default/declval source is certified.
// The owned operator, runtime helper bodies and all ordinary/lifetime roots
// remain independent obligations before any runtime registration or lowering.
// Empty call-argument tuple and exact __indices sources only; no runtime call.
bool approvedFunctionalBindCallAuxiliarySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

// Complete original/selected call source; ordinary callbacks, operands and
// lifetimes remain required before runtime registration.
bool approvedFunctionalBindCallCompleteSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

// Exact stored tuple get and leaf source only; no runtime registration.
// Complete SDK invocation graph only. Ordinary selected signature, body and
// lifetime closure and runtime lowering remain independent obligations.
bool approvedFunctionalBindOwnedCallCompleteSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindOwnedCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnedQuerySources);

bool approvedFunctionalBindCallGetSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

bool approvedFunctionalBindCallUnwrapSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

// Exact selected bullet-7 signature and complete original body source only.
// Operator/apply/get/unwrap and ordinary callback/lifetime roots are separate.
// Successful declaration-only probe signature source; no fallback/result grant.
// Real unselected ellipsis signatures; no selected-call or result grant.
bool approvedFunctionalBindCallTryCallFallbackSource(
    const State &S, const clang::SourceManager &SM, const FunctionalBindCallSource &Call,
    const clang::CXXMethodDecl *Function, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

bool approvedFunctionalBindCallTryCallSignatureSource(
    const State &S, const clang::SourceManager &SM, const FunctionalBindCallSource &Call,
    const clang::CXXMethodDecl *Function, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

bool approvedFunctionalBindCallInvokeBodySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

bool approvedFunctionalBindCallInvokeSignatureSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCallSource &Call, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

bool approvedFunctionalBindCopySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCopySource &Copy, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);
// Source graphs only. Export exact ordinary signature dependencies after
// whole-graph success; runtime copies and cleanup need independent closure.
bool approvedFunctionalBindOwnedCopySource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindCopySource &Copy, const clang::ASTContext &Context,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnedQuerySources);
bool approvedFunctionalBindOwnedDestructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindDestructionSource &Destruction, clang::SourceLocation Location,
    const clang::ASTContext &Context, llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnedQuerySources);

bool approvedFunctionalBindDestructionSource(
    const State &S, const clang::SourceManager &SM,
    const FunctionalBindDestructionSource &Destruction, clang::SourceLocation Location,
    const clang::ASTContext &Context, llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);


struct FunctionalNotFnStorage {
  const clang::CXXRecordDecl *Record, *Forwarder, *Operation;
  const clang::FieldDecl *BoundArguments;
  const clang::CXXRecordDecl *Tuple;
  const clang::FieldDecl *TupleBase;
  const clang::CXXRecordDecl *TupleImplementation, *TupleLeaf;
  UtilityTupleElement Callable;
  clang::QualType CallableType;
};
std::optional<FunctionalNotFnStorage>
describeFunctionalNotFnStorage(const State &S, const clang::SourceManager &SM,
                              const clang::CXXRecordDecl *Record,
                              const clang::ASTContext &Context);
// Source-owned arithmetic-field callables keep independent ordinary lifecycle
// and body obligations. This description alone admits no SDK runtime operation.
std::optional<FunctionalNotFnStorage>
describeFunctionalNotFnOwnedStorage(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
// A separate storage role: copying the wrapper keeps its pointer binding. The
// referent's ordinary source/body and lifetime are never supplied by this shape.
struct FunctionalNotFnReferenceStorage {
  FunctionalNotFnStorage Storage;
  FunctionalReferenceRecord Reference;
};
std::optional<FunctionalNotFnReferenceStorage>
describeFunctionalNotFnReferenceStorage(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);

// Exactly two authenticated storage layers over the existing arithmetic-result
// function-pointer slice. Descriptions supply no default, body or lifetime grant.
struct FunctionalNotFnNestedStorage {
  FunctionalNotFnStorage Outer, Inner;
};
std::optional<FunctionalNotFnNestedStorage>
describeFunctionalNotFnNestedStorage(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);

struct FunctionalNotFnFactorySource {
  FunctionalNotFnStorage Storage;
  const clang::FunctionDecl *Factory;
  const clang::CXXConstructExpr *Construction;
  const clang::CXXInheritedCtorInitExpr *InheritedInitialization;
  // These are original AST nodes, rather than reconstructed initializers.
  std::vector<const clang::CXXConstructExpr *> SelectedConstructions;
  std::vector<const clang::CallExpr *> ForwardingCalls;
  const clang::Expr *CallableInitializer;
  const clang::CXXConstructExpr *CallableConstruction;
};
std::optional<FunctionalNotFnFactorySource>
describeFunctionalNotFnFactorySource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
// Descriptions of the actual defaulted SDK lifecycle path. They supply no
// runtime permission, completed ordinary body, trait or default-source proof.
struct FunctionalNotFnCopySource {
  FunctionalNotFnStorage Storage;
  const clang::CXXConstructExpr *Construction;
  std::vector<const clang::CXXConstructExpr *> SDKConstructions;
  const clang::CXXConstructExpr *CallableConstruction = nullptr;
  bool Move = false;
  bool TrivialCallableConstruction = false;
};
std::optional<FunctionalNotFnCopySource>
describeFunctionalNotFnCopySource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
struct FunctionalNotFnDestructionSource {
  FunctionalNotFnStorage Storage;
  const clang::CXXDestructorDecl *Destructor;
  std::vector<const clang::CXXDestructorDecl *> SDKDestructors;
  const clang::CXXDestructorDecl *CallableDestructor = nullptr;
  bool TrivialCallableDestruction = false;
};
std::optional<FunctionalNotFnDestructionSource>
describeFunctionalNotFnDestructionSource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor,
    const clang::ASTContext &Context);
enum class FunctionalNotFnSourceMode { Runtime, Signature, Exception };
struct FunctionalNotFnCallSource {
  // Keep the actual call root distinct from a specialization's first
  // retained deduction/default occurrence.
  const clang::CXXOperatorCallExpr *SourceCall;
  FunctionalNotFnStorage Storage;
  const clang::CXXMethodDecl *Method;
  const clang::Expr *Object;
  const clang::ImplicitCastExpr *Receiver;
  const clang::CallExpr *BoundGet;
  const clang::CallExpr *BoundMove;
  const clang::CXXOperatorCallExpr *OperationCall;
  const clang::Expr *Negation;
  const clang::CallExpr *InvokeCall;
  const clang::CallExpr *DispatchCall;
  const clang::CallExpr *TargetCall;
  std::vector<const clang::CallExpr *> ForwardingCalls;
  FunctionalNotFnSourceMode Mode;
};
std::optional<FunctionalNotFnCallSource>
describeFunctionalNotFnCallSource(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context, FunctionalNotFnSourceMode Mode);

// The SDK-origin inner root is meaningful only through this exact owned outer
// root. Its independent runtime/signature/exception roots are all retained.
struct FunctionalNotFnNestedCallSource {
  FunctionalNotFnNestedStorage Storage;
  FunctionalNotFnCallSource OuterRuntime, OuterSignature, OuterException;
  FunctionalNotFnCallSource InnerRuntime, InnerSignature, InnerException;
  const clang::FunctionDecl *Dispatcher;
};
std::optional<FunctionalNotFnNestedCallSource>
describeFunctionalNotFnNestedCallSource(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);

struct FunctionalNotFnNestedFactorySource {
  FunctionalNotFnFactorySource Outer;
  FunctionalNotFnCopySource InnerCopy;
};
std::optional<FunctionalNotFnNestedFactorySource>
describeFunctionalNotFnNestedFactorySource(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);

struct FunctionalNotFnOwnedCallSource {
  FunctionalNotFnCallSource Selected;
  const clang::CXXMethodDecl *CallableMethod;
  const clang::FunctionDecl *Dispatcher;
};
std::optional<FunctionalNotFnOwnedCallSource>
describeFunctionalNotFnOwnedCallSource(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);

struct FunctionalNotFnReferenceCallSource {
  FunctionalNotFnCallSource Selected;
  FunctionalReferenceInvokeCall Reference;
  const clang::FunctionDecl *Dispatcher;
  const clang::FunctionDecl *ReferentDispatcher;
};
std::optional<FunctionalNotFnReferenceCallSource>
describeFunctionalNotFnReferenceCallSource(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);

// This binds the original retained Sema event to one selected factory. The
// primary default, substituted spelling and converted spelling are distinct
// obligations; matching their canonical result does not finish any of them.
struct FunctionalNotFnFactoryTemplateSource {
  FunctionalNotFnFactorySource Selected;
  // Own the callback records: completing another SDK type may append to the
  // Consumer's vectors. Their AST roots already live in ASTContext storage.
  SelectedTemplateCallSource Selection;
  TemplateUseSource Use;
  const clang::FunctionTemplateDecl *Primary;
  const clang::TypeSourceInfo *PrimaryDefault, *SubstitutedDefault,
      *ConvertedDefault;
};
std::optional<FunctionalNotFnFactoryTemplateSource>
describeFunctionalNotFnFactoryTemplateSource(
    const State &S, const clang::SourceManager &SM,
    const SelectedTemplateCallSource &Selection, const TemplateUseSource &Use,
    const clang::ASTContext &Context);


// Bind only the actual nested decay_t end token in the three independently
// authenticated default spellings. This does not complete their type graph.
bool functionalNotFnFactorySplitTypeEnd(
    const State &S, const clang::SourceManager &SM,
    const clang::ASTContext &Context,
    const FunctionalNotFnFactoryTemplateSource &Factory, clang::TypeLoc Location,
    clang::SourceLocation End);

// Collection is purpose-bound and inert. Consuming the selected factory's
// default/alias/trait source and granting runtime use remain separate checks.
bool retainFunctionalNotFnConstraintRoot(
    const State &S, const clang::SourceManager &SM, TemplateSourceKind Kind,
    const clang::NamedDecl *Template, const clang::Decl *Declaration,
    const clang::Type *Type, const clang::TypeSourceInfo *Underlying,
    clang::SourceLocation Location);

// Match an actual retained callback to its original expression. Inherited
// construction keeps the real selected base declaration and derived AST node;
// this identity check grants no factory, signature or body permission.
bool matchesFunctionalNotFnSelectedSource(
    const State &S, const clang::SourceManager &SM,
    const SelectedTemplateCallSource &Source, const clang::ASTContext &Context);

// A storage descriptor grants no selected call permission. The allowlist
// records certificates only after the exact retained source graph completes.
std::optional<FunctionalNotFnStorage>
approvedFunctionalNotFnPointerStorage(const State &S,
    const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
// These descriptions bind one ordinary callback result and its selected
// negation. The ordinary checker must still complete their source and body.
const clang::CXXRecordDecl *approvedFunctionalNotFnPointerResultRecord(
    const State &S, const clang::SourceManager &SM, clang::QualType Result,
    const clang::ASTContext &Context);
const clang::CXXMethodDecl *approvedFunctionalNotFnPointerNegation(
    const State &S, const clang::SourceManager &SM,
    const FunctionalNotFnCallSource &Call, const clang::ASTContext &Context);
bool approvedFunctionalNotFnPointerFactorySource(const State &S,
    const clang::SourceManager &SM, const clang::ASTContext &Context,
    const FunctionalNotFnFactoryTemplateSource &Factory,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias);
bool approvedFunctionalNotFnOwnedFactorySource(
    const State &S, const clang::SourceManager &SM, const clang::ASTContext &Context,
    const FunctionalNotFnFactoryTemplateSource &Factory,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnedQuerySources,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias);

bool approvedFunctionalNotFnPointerCallDefaults(const State &S,
    const clang::SourceManager &SM, const clang::ASTContext &Context,
    const FunctionalNotFnCallSource &Call, const TemplateUseSource &Use,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

struct FunctionalNotFnTupleTagSource {
  const clang::CXXConstructExpr *Construction;
  const clang::CXXRecordDecl *Record;
  const clang::TypeSourceInfo *Written;
};
// Retain the four actual tuple dispatch-tag constructions. Their original
// make_tuple_indices/make_tuple_types aliases still need source completion.
std::optional<std::vector<FunctionalNotFnTupleTagSource>>
describeFunctionalNotFnTupleTagSources(
    const State &S, const clang::SourceManager &SM,
    const FunctionalNotFnFactorySource &Factory, const clang::ASTContext &Context);


bool approvedFunctionalNotFnOwnedCallDefaults(
    const State &S, const clang::SourceManager &SM, const clang::ASTContext &Context,
    const FunctionalNotFnCallSource &Call, const TemplateUseSource &Use,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &OwnedQuerySources);

// Exact retained Reference-specific default/query and implicit lifecycle source
// proofs remain separate from layout and from the ordinary emitted method body.
bool approvedFunctionalNotFnReferenceFactorySource(
    const State &S, const clang::SourceManager &SM, const clang::ASTContext &Context,
    const FunctionalNotFnFactoryTemplateSource &Factory,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias);
bool approvedFunctionalNotFnReferenceCopySource(
    const State &S, const clang::SourceManager &SM, const clang::ASTContext &Context,
    const FunctionalNotFnCopySource &Copy,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);
bool approvedFunctionalNotFnReferenceCallDefaults(
    const State &S, const clang::SourceManager &SM, const clang::ASTContext &Context,
    const FunctionalNotFnReferenceCallSource &Call, const TemplateUseSource &Use,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::set<const clang::CXXMethodDecl *> &ReferenceQuerySources);

bool approvedFunctionalNotFnNestedFactorySource(
    const State &S, const clang::SourceManager &SM, const clang::ASTContext &Context,
    const FunctionalNotFnFactoryTemplateSource &Factory,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    const std::function<bool(const clang::TypedefNameDecl *)> &SourceAlias);
bool approvedFunctionalNotFnNestedCallDefaults(
    const State &S, const clang::SourceManager &SM, const clang::ASTContext &Context,
    const FunctionalNotFnNestedCallSource &Call,
    llvm::ArrayRef<const TemplateUseSource *> Sources,
    llvm::ArrayRef<const SelectedTemplateCallSource *> Selections,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);
bool approvedFunctionalNotFnNestedCopySource(
    const State &S, const clang::SourceManager &SM, const clang::ASTContext &Context,
    const FunctionalNotFnCopySource &Copy,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);
bool approvedFunctionalNotFnNestedDestructionSource(
    const State &S, const clang::SourceManager &SM, const clang::ASTContext &Context,
    const FunctionalNotFnNestedStorage &Storage,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);

bool shouldRetainFunctionalNotFnSpecialMemberSource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXMethodDecl *Method, const clang::ASTContext &Context);


bool pinnedUtilityMonostateType(const State &S, const clang::SourceManager &SM,
                                const clang::CXXRecordDecl *Record);
bool approvedUtilityMonostateMetadata(const State &S, const clang::SourceManager &SM,
                                      const clang::CXXRecordDecl *Record,
                                      const clang::ASTContext &Context);
bool approvedUtilityMonostateConstruction(const State &S,
    const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
std::optional<bool> approvedUtilityMonostateComparison(const State &S,
    const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityMonostateHash {
  const clang::Expr *Receiver;
  const clang::Expr *Value;
  uint64_t Result;
};
std::optional<UtilityMonostateHash> approvedUtilityMonostateHash(const State &S,
    const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
bool pinnedUtilityVariantType(const State &S, const clang::SourceManager &SM,
                              const clang::CXXRecordDecl *Record);
bool approvedUtilityVariantMetadata(const State &S,
    const clang::SourceManager &SM, const clang::CXXRecordDecl *Record);
struct UtilityVariantRecord {
  const clang::CXXRecordDecl *Record;
  const clang::FieldDecl *Implementation;
  const clang::FieldDecl *Value;
  const clang::FieldDecl *Index;
  std::vector<const clang::FieldDecl *> Alternatives;
};
std::optional<UtilityVariantRecord> approvedUtilityVariantRecord(
    const State &S, const clang::SourceManager &SM, clang::QualType Type,
    const clang::ASTContext &Context);
struct UtilityVariantConstruction {
  UtilityVariantRecord Variant;
  bool Copy;
  unsigned Index;
  const clang::Expr *Input;
  const clang::Expr *InPlaceTag;
};
std::optional<UtilityVariantConstruction> approvedUtilityVariantConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
struct UtilityVariantValueAssignment {
  UtilityVariantRecord Variant;
  const clang::Expr *Receiver;
  const clang::Expr *Input;
  clang::QualType Parameter;
  unsigned Index;
  bool Arrow;
  bool InputFirst;
};
std::optional<UtilityVariantValueAssignment> approvedUtilityVariantValueAssignment(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityVariantEmplace {
  UtilityVariantRecord Variant;
  const clang::MemberExpr *Callee;
  unsigned Index;
  const clang::Expr *Input;
};
std::optional<UtilityVariantEmplace> approvedUtilityVariantEmplace(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityVariantVisit {
  std::vector<UtilityVariantRecord> Variants;
  clang::QualType Callable;
  std::vector<clang::QualType> Arguments;
  clang::QualType Result;
  std::vector<const clang::CXXMethodDecl *> Methods;
  bool InlineLambda = false;
};
std::optional<UtilityVariantVisit> approvedUtilityVariantVisit(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityVariantComparison {
  UtilityVariantRecord Variant;
  clang::BinaryOperatorKind Operation;
};
std::optional<UtilityVariantComparison> approvedUtilityVariantComparison(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityVariantZeroVisit {
  clang::QualType Parameter;
  clang::QualType Result;
};
std::optional<UtilityVariantZeroVisit> approvedUtilityVariantZeroVisit(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityVariantQuery {
  UtilityVariantRecord Variant;
  const clang::MemberExpr *Callee;
  bool Valueless;
};
std::optional<UtilityVariantQuery> approvedUtilityVariantQuery(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityVariantAlternative {
  UtilityVariantRecord Variant;
  unsigned Index;
};
std::optional<UtilityVariantAlternative> approvedUtilityVariantGet(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    clang::ASTContext &Context);
std::optional<UtilityVariantAlternative> approvedUtilityVariantGetIf(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<UtilityVariantAlternative> approvedUtilityVariantHolds(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityVariantAssignment {
  const clang::Expr *Receiver;
  const clang::Expr *Source;
  bool Arrow;
  bool SourceFirst;
};
std::optional<UtilityVariantAssignment> approvedUtilityVariantAssignment(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityVariantSwap {
  const clang::Expr *Left;
  const clang::Expr *Right;
  clang::QualType Type;
  bool Arrow;
};
std::optional<UtilityVariantSwap> approvedUtilityVariantSwap(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
inline constexpr llvm::StringLiteral UtilityAnyTag = "nct_any_tag";
inline constexpr llvm::StringLiteral UtilityAnyStorage = "nct_any_storage";
inline constexpr llvm::StringLiteral UtilityAnyWords = "nct_any_words";
inline constexpr llvm::StringLiteral UtilityAnyInteger = "nct_any_integer";
inline constexpr unsigned UtilityAnyIntegerTag = 1;
inline constexpr llvm::StringLiteral UtilityAnyUnsigned = "nct_any_unsigned";
inline constexpr unsigned UtilityAnyUnsignedTag = 2;
inline constexpr llvm::StringLiteral UtilityAnyBoolean = "nct_any_boolean";
inline constexpr unsigned UtilityAnyBooleanTag = 3;
inline constexpr llvm::StringLiteral UtilityAnyFloat = "nct_any_float";
inline constexpr unsigned UtilityAnyFloatTag = 4;
inline constexpr llvm::StringLiteral UtilityAnyDouble = "nct_any_double";
inline constexpr llvm::StringLiteral UtilityAnyLongLong = "nct_any_long_long";
inline constexpr llvm::StringLiteral UtilityAnyUnsignedLongLong = "nct_any_unsigned_long_long";
inline constexpr llvm::StringLiteral UtilityAnyChar = "nct_any_char";
inline constexpr llvm::StringLiteral UtilityAnySignedChar = "nct_any_signed_char";
inline constexpr llvm::StringLiteral UtilityAnyUnsignedChar = "nct_any_unsigned_char";
inline constexpr llvm::StringLiteral UtilityAnyShort = "nct_any_short";
inline constexpr llvm::StringLiteral UtilityAnyUnsignedShort = "nct_any_unsigned_short";
inline constexpr llvm::StringLiteral UtilityAnyLong = "nct_any_long";
inline constexpr llvm::StringLiteral UtilityAnyUnsignedLong = "nct_any_unsigned_long";
inline constexpr llvm::StringLiteral UtilityAnyWideChar = "nct_any_wide_char";
inline constexpr llvm::StringLiteral UtilityAnyChar16 = "nct_any_char16";
inline constexpr llvm::StringLiteral UtilityAnyChar32 = "nct_any_char32";
inline constexpr llvm::StringLiteral UtilityAnyVoidPointer = "nct_any_void_pointer";
inline constexpr llvm::StringLiteral UtilityAnyConstVoidPointer = "nct_any_const_void_pointer";
inline constexpr llvm::StringLiteral UtilityAnyNullPointer = "nct_any_null_pointer";

struct UtilityAnyScalar {
  unsigned Tag;
  llvm::StringLiteral Field;
};
struct UtilityAnyPointerScalar {
  clang::QualType Type;
  UtilityAnyScalar Scalar;
};
llvm::SmallVector<UtilityAnyPointerScalar, 37> utilityAnyPointerScalars(
    const clang::ASTContext &Context);
std::optional<UtilityAnyScalar> utilityAnyInlineScalar(clang::QualType Type,
    const clang::ASTContext &Context);
enum class UtilityAnyOperation { HasValue, Reset };
struct UtilityAnyCall {
  UtilityAnyOperation Operation;
  const clang::MemberExpr *Callee;
  const clang::CXXRecordDecl *Record;
};

struct UtilityAnyIntegerConstruction {
  const clang::CXXRecordDecl *Record;
  clang::QualType ValueType;
  const clang::Expr *InPlaceTag;
  const clang::Expr *Input;
  clang::QualType Parameter;
};
bool approvedUtilityAnySizeofConstruction(const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
std::optional<UtilityAnyIntegerConstruction> approvedUtilityAnyIntegerConstruction(
    const State &S, const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
std::optional<UtilityAnyIntegerConstruction> approvedUtilityAnyIntegerMake(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityAnyIntegerEmplacement {
  const clang::CXXRecordDecl *Record;
  clang::QualType ValueType;
  const clang::MemberExpr *Callee;
  const clang::Expr *Input;
  clang::QualType Parameter;
};
std::optional<UtilityAnyIntegerEmplacement> approvedUtilityAnyIntegerEmplacement(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

enum class UtilityAnyTransferOperation { Copy, Move, Swap, AssignInteger };
struct UtilityAnyTransfer {
  const clang::CXXRecordDecl *Record;
  const clang::Expr *Receiver;
  const clang::Expr *Input;
  bool Arrow;
  bool InputFirst;
  UtilityAnyTransferOperation Operation;
  clang::QualType Parameter;
};
std::optional<UtilityAnyTransfer> approvedUtilityAnyTransfer(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

bool approvedUtilityAnyRecord(const State &S, const clang::SourceManager &SM,
                                    const clang::CXXRecordDecl *Record,
                                    const clang::ASTContext &Context);
bool approvedUtilityAnyConstruction(const State &S, const clang::SourceManager &SM,
                                          const clang::CXXConstructExpr *Construction,
                                          const clang::ASTContext &Context);
std::optional<UtilityAnyCall> approvedUtilityAnyCall(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

struct UtilityAnyActiveCast {
  const clang::CXXRecordDecl *Record;
  const clang::DeclRefExpr *Owner;
};

std::optional<UtilityAnyActiveCast> approvedUtilityAnyActiveValueCast(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
const clang::CXXRecordDecl *approvedUtilityAnyPointerCast(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

bool pinnedUtilityAnyType(const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record);
bool approvedUtilityAnyMetadata(const State &S,
    const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
bool approvedUtilityTupleMetadata(const State &S,
                                  const clang::SourceManager &SM,
                                  const clang::CXXRecordDecl *Record);
std::optional<UtilityTupleRecord>
approvedUtilityTupleRecord(const State &S, const clang::SourceManager &SM,
                           const clang::CXXRecordDecl *Record,
                           const clang::ASTContext &Context);
std::optional<UtilityTupleRecord> approvedUtilityReferenceTupleRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<UtilityTupleRecord> approvedUtilityMixedReferenceTupleRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
// Exact lexical query signatures consume retained semantic selections, never
// runtime constructor bodies or ownership helpers.
bool approvedUtilityTupleConstructionSignature(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);
// Retention is inert: only the exact completed trait root may consume these
// SDK selections. Function/location and construction identities remain distinct.
using UtilityPairFunctionSources = std::map<
    std::pair<const clang::FunctionDecl *, unsigned>,
    std::vector<const TemplateUseSource *>>;
using UtilityPairSelectionSources = std::map<
    const clang::Expr *, std::vector<const SelectedTemplateCallSource *>>;
// Metadata only: a completed pair source graph must bind the exact query.
// This descriptor authenticates its retained SDK wrapper conversion root.
bool approvedUtilityPairReferenceQueryCall(
    const State &S, const clang::SourceManager &SM,
    const clang::TypeTraitExpr *Query, const clang::CallExpr *Call,
    const clang::ASTContext &Context,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);
bool approvedUtilityPairTraitSelectionLocation(
    const State &S, const clang::SourceManager &SM,
    clang::SourceLocation Location, const clang::FunctionDecl *Function);
bool approvedUtilityPairConstructorTemplateSource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const TemplateUseSource &Source,
    const clang::ASTContext &Context,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits,
    std::vector<const clang::TypeTraitExpr *> &Queries,
    std::vector<const clang::Type *> &TypeSpellings,
    std::vector<const clang::CXXMethodDecl *> &SourceMembers,
    const UtilityPairFunctionSources &Functions,
    const UtilityPairSelectionSources &Selections,
    const clang::CallExpr *Factory = nullptr);
bool approvedUtilityTupleConstructorQueryTemplateSource(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructorDecl *Constructor, const TemplateUseSource &Source,
    const clang::ASTContext &Context,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);
// The public tuple_cat return signature supplies metadata, never a selected
// element construction or permission to execute its lazy body.
bool approvedUtilityTupleCatSignatureQuery(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);
bool approvedUtilityTupleCatQueryTemplateSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const TemplateUseSource &Source, const clang::ASTContext &Context,
    const std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &Members,
    const std::map<const clang::TypeTraitExpr *, OperationTraitSource> &Traits);
enum class UtilityTupleConstruction {
  Default,
  Elements,
  CopyOrMove,
  OwnedCopyOrMove,
  Converting,
  Pair,
};
std::optional<UtilityTupleConstruction>
approvedUtilityTupleConstruction(const State &S, const clang::SourceManager &SM,
                                 const clang::CXXConstructExpr *Construction,
                                 const clang::ASTContext &Context,
                                 std::vector<const clang::CXXConstructExpr *>
                                     *SelectedCopies = nullptr);
std::optional<std::vector<const clang::CXXConstructExpr *>>
approvedUtilityMakeTupleSelectedCopies(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const UtilityTupleRecord &Tuple,
    const clang::ASTContext &Context);
enum class UtilityTupleAssignment {
  CopyOrMove,
  Converting,
  Pair,
};
std::optional<UtilityTupleAssignment>
approvedUtilityTupleAssignment(const State &S, const clang::SourceManager &SM,
                               const clang::CXXOperatorCallExpr *Assignment,
                               const clang::ASTContext &Context);
struct UtilityArrayRecord {
  const clang::CXXRecordDecl *Record;
  const clang::FieldDecl *Elements;
  clang::QualType ElementType;
  uint64_t Size;
};
bool approvedUtilityArrayMetadata(const State &S,
                                  const clang::SourceManager &SM,
                                  const clang::CXXRecordDecl *Record);
std::optional<UtilityArrayRecord>
approvedUtilityArrayRecord(const State &S, const clang::SourceManager &SM,
                           const clang::CXXRecordDecl *Record,
                           const clang::ASTContext &Context);
// A nonempty SDK row requiring per-element ownership transfers and cleanup.
std::optional<UtilityArrayRecord>
approvedUtilityManagedArrayRecord(const State &S, const clang::SourceManager &SM,
                           const clang::CXXRecordDecl *Record,
                           const clang::ASTContext &Context);
struct UtilityArraySwapQuery {
  std::vector<const clang::TypeTraitExpr *> Operations;
};
std::optional<UtilityArraySwapQuery> approvedUtilityArraySwapQuery(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
bool approvedUtilityArrayConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context,
    const clang::CXXConstructorDecl **Selected = nullptr);
std::optional<UtilityArrayRecord>
approvedUtilityArrayAssignment(const State &S, const clang::SourceManager &SM,
                               const clang::CXXOperatorCallExpr *Assignment,
                               const clang::ASTContext &Context,
                               const clang::CXXMethodDecl **Selected = nullptr);
// Authenticated tuple-like storage shared by tuple_cat and apply. Pair and
// tuple elements retain logical field/base projections; arrays share one field.
struct UtilityTupleLikeSource {
  std::vector<UtilityTupleElement> Elements;
  const clang::FieldDecl *ArrayElements;
  clang::QualType ArrayElementType;
  uint64_t ArraySize;

  uint64_t size() const {
    return ArrayElements ? ArraySize : Elements.size();
  }
  clang::QualType elementType(unsigned Index) const {
    return ArrayElements ? ArrayElementType : Elements[Index].getType();
  }
};
// Layout evidence for an authenticated unevaluated tuple_cat signature only.
// This descriptor grants no runtime construction, access or lifetime operation.
std::optional<UtilityTupleLikeSource>
approvedUtilityTupleCatQueryLayout(const State &S, const clang::SourceManager &SM,
                                   clang::QualType Type,
                                   const clang::ASTContext &Context);
std::optional<UtilityUniquePtrRecord>
approvedUtilityTupleCatQueryOwnerLayout(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
// apply and tuple_cat may consume owned array and tuple elements. Selected
// callback or result construction must separately prove every owned element.
std::optional<UtilityTupleLikeSource>
approvedUtilityTupleLikeSource(const State &S, const clang::SourceManager &SM,
                               clang::QualType Type,
                               const clang::ASTContext &Context,
                               bool AllowNontrivialArrayElements = false,
                               bool AllowNontrivialTupleElements = false);
bool approvedUtilityTupleLikeGet(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Get,
    clang::QualType Parameter, const UtilityTupleLikeSource &Tuple,
    unsigned Index, const clang::ASTContext &Context);
bool approvedUtilityTupleLikeSizeTrait(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    clang::QualType Object, const UtilityTupleLikeSource &Tuple,
    const clang::ASTContext &Context);
const clang::TypedefNameDecl *approvedUtilityTupleLikeElementTrait(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    clang::QualType Object, const UtilityTupleLikeSource &Tuple, unsigned Index,
    const clang::ASTContext &Context);
struct UtilityMakeFromTupleCall {
  UtilityTupleLikeSource Tuple;
  clang::QualType ResultType;
  const clang::FunctionDecl *Factory, *Helper;
  const clang::CallExpr *Expansion;
  const clang::Expr *Operation;
  std::vector<std::pair<const clang::CallExpr *, unsigned>> Elements;
  const clang::TypeTraitExpr *Constructibility;
  const clang::VarTemplateSpecializationDecl *Constraint;
  bool SignatureQuery;
};
std::optional<UtilityMakeFromTupleCall> approvedUtilityMakeFromTupleCall(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context, bool SignatureQuery = false);
struct UtilityTupleCatCall {
  UtilityTupleRecord Result;
  std::vector<UtilityTupleLikeSource> Sources;
  std::vector<const clang::CXXConstructExpr *> SelectedCopies;
};
std::optional<UtilityTupleCatCall>
approvedUtilityTupleCatCall(const State &S, const clang::SourceManager &SM,
                            const clang::CallExpr *Call,
                            const clang::ASTContext &Context);
struct UtilityInitializerListRecord {
  const clang::CXXRecordDecl *Record;
  const clang::FieldDecl *Begin, *Size;
  clang::QualType ElementType;
};
bool approvedUtilityInitializerListMetadata(const State &S,
                                            const clang::SourceManager &SM,
                                            const clang::CXXRecordDecl *Record);
std::optional<UtilityInitializerListRecord>
approvedUtilityInitializerListRecord(const State &S,
                                     const clang::SourceManager &SM,
                                     const clang::CXXRecordDecl *Record,
                                     const clang::ASTContext &Context);
enum class UtilityInitializerListConstruction {
  Default,
  CopyOrMove,
};
std::optional<UtilityInitializerListConstruction>
approvedUtilityInitializerListConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
std::optional<UtilityInitializerListRecord>
approvedUtilityInitializerListAssignment(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXOperatorCallExpr *Assignment,
    const clang::ASTContext &Context);
struct UtilityInitializerListExpression {
  UtilityInitializerListRecord List;
  const clang::MaterializeTemporaryExpr *Backing;
  uint64_t Size;
};
std::optional<UtilityInitializerListExpression>
approvedUtilityInitializerListExpression(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXStdInitializerListExpr *Expression,
    const clang::ASTContext &Context);
struct UtilityStringViewRecord {
  const clang::CXXRecordDecl *Record;
  const clang::FieldDecl *Data, *Size;
  // Only set by approvedUtilityStringViewOperand, never by a layout query.
  const clang::CXXConversionDecl *Conversion = nullptr;
  const clang::CXXRecordDecl *sourceRecord() const {
    return Conversion ? Conversion->getParent() : Record;
  }
};
struct UtilityStringRecord {
  const clang::CXXRecordDecl *Record;
  clang::QualType PointerType;
  uint64_t ShortCapacity;
  bool AlternateLayout;
};
std::optional<UtilityStringRecord>
approvedUtilityStringRecord(const State &S, const clang::SourceManager &SM,
                            const clang::CXXRecordDecl *Record,
                            const clang::ASTContext &Context);
enum class UtilityStringConstruction {
  Default,
  CString,
  PointerLength,
  Range,
  Fill,
  InitializerList,
  Copy,
  Move,
  Substring,
  View,
  ViewSubstring,
  AllocatorDefault,
  AllocatorCopy,
  AllocatorMove,
};
std::optional<UtilityStringConstruction>
approvedUtilityStringConstruction(const State &S,
                                  const clang::SourceManager &SM,
                                  const clang::CXXConstructExpr *Construction,
                                  const clang::ASTContext &Context);
enum class UtilityStringAssignment { Copy, Move };
std::optional<UtilityStringAssignment>
approvedUtilityStringAssignment(const State &S,
                                const clang::SourceManager &SM,
                                const clang::CXXOperatorCallExpr *Assignment,
                                const clang::ASTContext &Context);
bool approvedUtilityStringDestructor(const State &S,
                                     const clang::SourceManager &SM,
                                     const clang::CXXDestructorDecl *Destructor,
                                     const clang::ASTContext &Context);

struct UtilityBitsetRecord {
  const clang::CXXRecordDecl *Record = nullptr;
  const clang::CXXRecordDecl *Base = nullptr;
  const clang::FieldDecl *Storage = nullptr;
  uint64_t Bits = 0;
  uint64_t Words = 0;
};
struct UtilityBitsetProxyRecord {
  const clang::CXXRecordDecl *Record = nullptr;
  const clang::CXXRecordDecl *Base = nullptr;
  const clang::FieldDecl *Word = nullptr;
  const clang::FieldDecl *Mask = nullptr;
  bool ReadOnly = false;
};
struct UtilityVectorAllocator {
  const clang::FieldDecl *Storage;
  const clang::CXXMethodDecl *Allocate, *Deallocate;
  const clang::ClassTemplateSpecializationDecl *Traits;
  const clang::CXXMethodDecl *SelectOnCopy = nullptr;
  bool CopySelectionSupported = true;
  const clang::CXXMethodDecl *ConstructDefault = nullptr;
  const clang::CXXMethodDecl *ConstructFill = nullptr;
  const clang::CXXMethodDecl *ConstructMove = nullptr;
  const clang::CXXMethodDecl *Destroy = nullptr;
  std::optional<uint64_t> MaximumCount = std::nullopt;
  // Keep the exact selected definition even when its literal can be folded.
  // Only MaximumMethod denotes a callback which must run at the SDK site.
  const clang::CXXMethodDecl *LiteralMaximumMethod = nullptr;
  const clang::CXXMethodDecl *MaximumMethod = nullptr;
  std::optional<uint64_t> MinimumCount = std::nullopt;
  const clang::FieldDecl *PointerStorage = nullptr;
  const clang::FieldDecl *ConstPointerStorage = nullptr;
  bool Stateless = false;

  bool allocationMayThrow() const {
    return !Allocate->getType()->castAs<clang::FunctionProtoType>()->isNothrow();
  }
  const clang::CXXMethodDecl *constructionForValue(bool RValue) const {
    return RValue && ConstructMove ? ConstructMove : ConstructFill;
  }
  bool hasConstructionHook() const { return ConstructDefault || ConstructFill || ConstructMove; }
  bool hasLifetimeHook() const { return hasConstructionHook() || Destroy; }
};

struct UtilityPackedVectorRecord {
  const clang::CXXRecordDecl *Record;
  clang::QualType PointerType;
  std::optional<UtilityVectorAllocator> Allocator = std::nullopt;
};
enum class UtilityPackedVectorConstruction { Default, Count, Fill, Copy, Move };
std::optional<UtilityPackedVectorRecord> approvedUtilityPackedVectorRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<UtilityPackedVectorConstruction> approvedUtilityPackedVectorConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
bool approvedUtilityPackedVectorDestructor(const State &S,
    const clang::SourceManager &SM, const clang::CXXDestructorDecl *Destructor,
    const clang::ASTContext &Context);
struct UtilityPackedVectorIterator {
  const clang::CXXRecordDecl *Record, *Vector;
  const clang::FieldDecl *Segment, *Offset;
  bool ReadOnly;
};
std::optional<UtilityPackedVectorIterator> approvedUtilityPackedVectorIteratorRecord(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
std::optional<UtilityPackedVectorIterator> approvedUtilityPackedVectorIteratorConstruction(
    const State &S, const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
std::optional<UtilityBitsetProxyRecord> approvedUtilityBitsetProxyRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);

enum class UtilityBitsetConstruction { Default, UnsignedValue, Copy, LiteralText, LiteralString };
struct UtilityBitsetCall {
  UtilityOperation Operation;
  uint64_t Position = 0;
  const clang::Expr *Receiver = nullptr;
  unsigned ArgumentOffset = 0;
  const clang::CXXRecordDecl *Record = nullptr;
  bool DynamicPosition = false;
};
std::optional<UtilityBitsetRecord> approvedUtilityBitsetRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<UtilityBitsetRecord> approvedBitsetHashObject(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Input,
    const clang::ASTContext &Context);
std::optional<std::vector<uint64_t>> approvedUtilityBitsetLiteralWords(
    const State &S, const clang::SourceManager &SM, const clang::CXXConstructExpr *C,
    const clang::ASTContext &Context);
std::optional<UtilityBitsetConstruction> approvedUtilityBitsetConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
std::optional<UtilityBitsetCall> approvedUtilityBitsetCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);



// Rebinding changes the allocated type, not the identity or order of
// source-visible effects. Iterator layout alone supplies no heap hooks.
struct UtilityLinkedNodeEvents {
  const clang::Expr *BeforeAllocate = nullptr;
  const clang::Expr *BeforeDeallocate = nullptr;
  const clang::Expr *AfterDeallocate = nullptr;
  const clang::CXXRecordDecl *Rebound = nullptr;
};
struct UtilityForwardListNodeRecord {
  const clang::CXXRecordDecl *Record = nullptr;
  const clang::CXXRecordDecl *BeginNode = nullptr;
  const clang::FieldDecl *Next = nullptr;
  const clang::FieldDecl *Value = nullptr;
  UtilityLinkedNodeEvents Events{};
};
struct UtilityForwardListRecord {
  const clang::CXXRecordDecl *Record = nullptr;
  UtilityForwardListNodeRecord Node;
};
struct UtilityForwardListIteratorRecord {
  const clang::CXXRecordDecl *Record = nullptr;
  const clang::FieldDecl *Pointer = nullptr;
  UtilityForwardListNodeRecord Node;
  bool Const = false;
};
bool approvedUtilityLinkedListAllocator(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context, const char **Reason = nullptr);
// A node either owns one selected object or a fixed row. For a fixed
// row return the selection inside the compiler-generated indexed loop.
const clang::CXXConstructExpr *approvedUtilityLinkedListOwnerTransfer(
    const State &S, const clang::SourceManager &SM, clang::QualType Type,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
bool approvedUtilityLinkedListOptionalStorage(
    const State &S, const clang::SourceManager &SM, clang::QualType Type,
    const clang::ASTContext &Context);
const clang::CXXConstructorDecl *approvedUtilityLinkedListDefaultConstructor(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record);
std::optional<UtilityForwardListRecord> approvedUtilityForwardListRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<UtilityForwardListIteratorRecord> approvedUtilityForwardListIteratorRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);

enum class UtilityForwardListConstruction {
  Default, Allocator, InitializerList, PointerRange, IteratorRange, Count, FillCount, Copy, Move, AllocatorMove, IteratorDefault, IteratorCopy, IteratorConstConversion
};
enum class UtilityForwardListOperation {
  Empty, GetAllocator, MaxSize, Begin, End, BeforeBegin, Front, PushFront, PopFront, InsertAfter, EraseAfter, EraseRange, Clear, MoveAssign,
  SpliceAll, SpliceOne, SpliceRange, EmplaceFront, EmplaceAfter,
  Reverse, Swap, FreeSwap, CopyAssign, AssignInitializerList, AssignInitializerListOperator, AssignCount, AssignPointerRange, AssignIteratorRange, Merge, Sort, MergeWithOrder, SortWithOrder, RemoveValue, Unique, RemoveIf, UniqueWithPredicate, Resize, ResizeFill,
  InsertAfterCount, InsertAfterInitializerList, InsertAfterPointerRange, InsertAfterIteratorRange,
  OwnerEqual, OwnerNotEqual, OwnerLess, OwnerGreater, OwnerLessEqual, OwnerGreaterEqual,
  IteratorDereference, IteratorArrow, IteratorPreIncrement, IteratorPostIncrement,
  IteratorEqual, IteratorNotEqual, IteratorAssign
};

struct UtilityForwardListCall {
  UtilityForwardListOperation Operation;
  const clang::Expr *Receiver = nullptr;
  const clang::FunctionDecl *Function = nullptr;
  unsigned ArgumentOffset = 0;
  std::optional<uint64_t> Maximum = std::nullopt;
  std::optional<bool> ObjectOrderDescending = std::nullopt;
  const clang::FunctionDecl *DefaultRecordComparison = nullptr;
  const clang::CXXConstructExpr *EmplacedRecordConstruction = nullptr;
  const clang::CXXMethodDecl *SelectedRecordAssignment = nullptr;
  bool NeedsRawNodeRollback = false;
  const clang::CXXConstructExpr *OrderParameterCopy = nullptr;
};
std::optional<UtilityForwardListConstruction> approvedUtilityForwardListConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context,
    const clang::CXXConstructExpr **ElementConstruction = nullptr);
bool approvedUtilityForwardListDestructor(const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor, const clang::ASTContext &Context);
std::optional<UtilityForwardListCall> approvedUtilityForwardListCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);


struct UtilityListNodeRecord {
  const clang::CXXRecordDecl *Record = nullptr;
  const clang::CXXRecordDecl *Base = nullptr;
  const clang::FieldDecl *Prev = nullptr;
  const clang::FieldDecl *Next = nullptr;
  const clang::FieldDecl *Value = nullptr;
  UtilityLinkedNodeEvents Events{};
};
struct UtilityListRecord {
  const clang::CXXRecordDecl *Record = nullptr;
  UtilityListNodeRecord Node;
};
struct UtilityListIteratorRecord {
  const clang::CXXRecordDecl *Record = nullptr;
  const clang::FieldDecl *Pointer = nullptr;
  UtilityListNodeRecord Node;
  bool Const = false;
};
std::optional<UtilityListRecord> approvedUtilityListRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<UtilityListIteratorRecord> approvedUtilityListIteratorRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);

enum class UtilityListConstruction {
  Default, Allocator, Count, CountFill, Range, InitializerList, Copy, Move, IteratorDefault, IteratorCopy, IteratorConstConversion
};
enum class UtilityListOperation {
  CopyAssign, MoveAssign, AssignCount, AssignRange, AssignInitializer, Swap, SpliceAll, SpliceOne, SpliceRange, Empty, Size, GetAllocator, MaxSize, Begin, End, ReverseBegin, ReverseEnd, Front, Back, PushFront, PushBack, PopFront, PopBack, Insert, InsertCount, InsertRange, InsertInitializer, Emplace, EmplaceFront, EmplaceBack, Erase, EraseRange, Resize, ResizeFill, Clear, Reverse, Remove, Unique, RemoveIf, UniqueWithPredicate, Merge, Sort,
  OwnerEqual, OwnerNotEqual, OwnerLess, OwnerGreater, OwnerLessEqual, OwnerGreaterEqual,
  IteratorDereference, IteratorArrow, IteratorPreIncrement, IteratorPostIncrement, IteratorPreDecrement, IteratorPostDecrement,
  IteratorEqual, IteratorNotEqual, IteratorAssign
};

struct UtilityListCall {
  UtilityListOperation Operation;
  const clang::Expr *Receiver = nullptr;
  const clang::FunctionDecl *Function = nullptr;
  unsigned ArgumentOffset = 0;
  std::optional<uint64_t> Maximum = std::nullopt;
  std::optional<bool> Descending = std::nullopt;
  const clang::FunctionDecl *DefaultRecordComparison = nullptr;
  const clang::CXXConstructExpr *EmplacedRecordConstruction = nullptr;
  const clang::CXXMethodDecl *SelectedRecordAssignment = nullptr;
  bool NeedsRawNodeRollback = false;
  const clang::CXXConstructExpr *OrderParameterCopy = nullptr;
};
std::optional<UtilityListConstruction> approvedUtilityListConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context,
    const clang::CXXConstructExpr **ElementConstruction = nullptr);
bool approvedUtilityListDestructor(const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor, const clang::ASTContext &Context);
std::optional<UtilityListCall> approvedUtilityListCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);


inline unsigned utilityDequeBlockElements(unsigned ElementBytes) {
  // Keep the block geometry of the pinned libc++ deque.
  return ElementBytes < 256 ? 4096 / ElementBytes : 16;
}

struct UtilityDequeRecord {
  const clang::CXXRecordDecl *Record = nullptr;
  const clang::CXXRecordDecl *Map = nullptr;
  const clang::FieldDecl *First = nullptr;
  const clang::FieldDecl *Begin = nullptr;
  const clang::FieldDecl *End = nullptr;
  const clang::FieldDecl *Cap = nullptr;
  const clang::FieldDecl *Start = nullptr;
  const clang::FieldDecl *Size = nullptr;
  clang::QualType ElementType;
  std::optional<UtilityPairRecord> OwningPair = std::nullopt;
  std::optional<UtilityTupleRecord> OwningTuple = std::nullopt;
  std::optional<UtilityArrayRecord> OwningArray = std::nullopt;
};
struct UtilityDequeIteratorRecord {
  const clang::CXXRecordDecl *Record = nullptr;
  const clang::FieldDecl *MapPointer = nullptr;
  const clang::FieldDecl *Pointer = nullptr;
  bool Const = false;
  clang::QualType ElementType;
};
std::optional<UtilityDequeRecord> approvedUtilityDequeRecord(const State &S,
    const clang::SourceManager &SM, const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<std::vector<const clang::CXXConstructExpr *>>
approvedUtilityDequeOwnerElementCopy(const State &S, const clang::SourceManager &SM,
    const UtilityDequeRecord &Owner, const clang::ASTContext &Context);
std::optional<UtilityDequeIteratorRecord> approvedUtilityDequeIteratorRecord(const State &S,
    const clang::SourceManager &SM, const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);

enum class UtilityDequeConstruction { Default, Allocator, InitializerList, Copy, Move, Count, CountFill, PointerRange, CountAllocator, CountFillAllocator, PointerRangeAllocator, CopyAllocator, MoveAllocator,
  IteratorDefault, IteratorCopy, IteratorConstConversion };
enum class UtilityDequeOperation { Empty, Size, Begin, End, Front, Back, Index, At, CopyAssign, MoveAssign, Swap, Resize, ResizeFill, AssignCount, AssignPointerRange, AssignInitializerList, Erase, EraseRange, InsertCopy, InsertMove, EmplacePosition, InsertCount, InsertPointerRange, InsertInitializerList,
  PushFront, PushBack, EmplaceFront, EmplaceBack, PopFront, PopBack, Clear, IteratorDereference, IteratorArrow,
  IteratorPreIncrement, IteratorPostIncrement, IteratorPreDecrement, IteratorPostDecrement,
  IteratorAssign, IteratorAdvance, IteratorRetreat, IteratorAdd, IteratorSubtract,
  IteratorIndex, IteratorEqual, IteratorNotEqual, IteratorLess, IteratorGreater,
  IteratorLessEqual, IteratorGreaterEqual, IteratorDifference, IteratorReverseAdd };

struct UtilityDequeCall {
  UtilityDequeOperation Operation;
  const clang::Expr *Receiver = nullptr;
  const clang::FunctionDecl *Function = nullptr;
  unsigned ArgumentOffset = 0;
  std::optional<unsigned> OptionalSegmentTailBytes = std::nullopt;
};
std::optional<UtilityDequeConstruction> approvedUtilityDequeConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
bool approvedUtilityDequeDestructor(const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor, const clang::ASTContext &Context);
std::optional<UtilityDequeCall> approvedUtilityDequeCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);

struct UtilityValarrayRecord {
  const clang::CXXRecordDecl *Record = nullptr;
  const clang::FieldDecl *Begin = nullptr;
  const clang::FieldDecl *End = nullptr;
  clang::QualType ElementType;
};
std::optional<UtilityValarrayRecord> approvedUtilityValarrayStorage(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<UtilityValarrayRecord> approvedUtilityValarrayRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);

struct UtilityValarrayIndexedOperand {
  const clang::Expr *Source;
  const clang::Expr *Indices;
  const clang::CXXRecordDecl *IndexStorage;
  clang::QualType ElementType;
  bool Mask;
  bool RvalueIndices;
};

enum class UtilityValarrayConstruction { Default, Count, Fill, PointerCount, InitializerList, Copy, Move, MutableSlice, MutableIndexed, MutableGSlice };
enum class UtilityValarrayScalarOperation {
  Size, Subscript, CompoundAssign, ArrayCompoundAssign, Sum, Minimum, Maximum, CopyAssign, MoveAssign, FillAssign, ListAssign, Resize, Swap, Begin, End, Shift, CircularShift, Apply, UnaryMaterialization, UnaryAssignment, SliceMaterialization, SliceFill, SliceArrayAssignment, SliceProxyAssignment, ConstSliceAssignment, MutableSliceOwnerAssignment, BinaryMaterialization, BinaryAssignment, MathMaterialization, MathAssignment, MathBinaryMaterialization, MathBinaryAssignment, BinaryObserver, MathObserver, SliceObserver, IndexedFill, IndexedArrayAssignment, IndexedProxyAssignment, SelectionExpressionAssignment, ConstIndexedMaterialization, IndexedObserver, IndexedOwnerAssignment, UnaryObserver, BinaryCompoundAssignment, SliceDescriptorObserver, SliceDescriptorAssignment, DefaultGSliceObserver, DefaultGSliceMaterialization, GSliceReduction, GSliceWrite, GSliceProxyAssignment, GSliceOwnerAssignment, ShapedGSliceObserver, ShapedGSliceMaterialization, StoredGSliceObserver, GSliceDescriptorAssignment
};

struct UtilityValarrayGSliceOperand {
  const clang::Expr *Owner;
  const clang::CXXConstructExpr *Construction;
  const clang::Expr *Stored;
};

struct UtilityValarrayCall {
  UtilityValarrayScalarOperation Operation;
  const clang::Expr *Receiver = nullptr;
  const clang::CXXMethodDecl *Method = nullptr;
  unsigned ArgumentOffset = 0;
  const clang::FunctionDecl *Function = nullptr;
  const clang::Expr *ExpressionInput = nullptr;
  const clang::CXXConstructExpr *Slice = nullptr;
  std::vector<const clang::CallExpr *> NestedOperands{};

  std::vector<llvm::StringRef> ElementMath{};
  std::optional<UtilityValarrayIndexedOperand> IndexedOperand;

  const clang::CallExpr *nestedOperand(const clang::Expr *Input, const clang::ASTContext &Context) const;
  const clang::CXXConstructExpr *GSlice = nullptr;
  const clang::Expr *StoredGSlice = nullptr;
  std::optional<UtilityValarrayGSliceOperand> GSliceSource;
  const clang::CXXConstructExpr *SliceSource = nullptr;
  std::optional<UtilityValarrayIndexedOperand> IndexedSource;
};
llvm::StringRef valarrayPredicateFunctor(clang::OverloadedOperatorKind Operation);

struct UtilityValarraySliceSubscript {
  const clang::Expr *Receiver;
  const clang::CXXConstructExpr *Descriptor;
};
std::optional<UtilityValarraySliceSubscript> valarraySliceSubscript(const clang::CallExpr *Call);
const clang::CXXMemberCallExpr *valarrayShiftCall(const clang::CallExpr *Call);
const clang::CXXMemberCallExpr *valarrayApplyCall(const clang::CallExpr *Call);

struct UtilityValarrayIndexSubscript {
  const clang::Expr *Receiver;
  const clang::Expr *Index;
  const clang::CXXRecordDecl *TableRecord = nullptr;
  bool Mask = false;
  bool Generalized = false;
};
std::optional<UtilityValarrayIndexSubscript> valarrayExpressionIndexSubscript(
    const clang::CallExpr *Call, const clang::ASTContext &Context);

struct UtilityValarrayConstructionProof {
  UtilityValarrayConstruction Kind;
  const clang::Expr *SliceInput = nullptr;
  const clang::CXXConstructExpr *Slice = nullptr;
  std::optional<UtilityValarrayIndexedOperand> IndexedOperand;
  const clang::Expr *StoredGSlice = nullptr;
};
std::optional<UtilityValarrayConstructionProof> approvedUtilityValarrayConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
bool approvedUtilityValarrayDestructor(const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor, const clang::ASTContext &Context);
std::optional<UtilityValarrayCall> approvedUtilityValarrayCall(
    const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);

struct UtilitySliceRecord {
  const clang::CXXRecordDecl *Record;
  const clang::FieldDecl *Start, *Size, *Stride;
};
std::optional<UtilitySliceRecord> approvedUtilitySliceRecord(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
bool approvedUtilitySliceConstruction(const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);

struct UtilityGSliceRecord {
  const clang::CXXRecordDecl *Record, *IndexOwner;
  const clang::FieldDecl *Extents, *Strides, *Indices;
};
std::optional<UtilityGSliceRecord> approvedUtilityGSliceRecord(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
bool approvedUtilityGSliceConstruction(const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);

struct UtilityVectorRecord {
  const clang::CXXRecordDecl *Record;
  clang::QualType ElementType, PointerType;
  bool OwningElement;
  const clang::CXXConstructorDecl *DefaultElementConstructor;
  const clang::CXXConstructorDecl *CopyElementConstructor;
  // Construction from an rvalue may select the checked const copy constructor.
  const clang::CXXConstructorDecl *MoveElementConstructor;
  const clang::CXXMethodDecl *ShiftElementAssignment;
  const clang::CXXMethodDecl *CopyElementAssignment;
  std::optional<UtilityVectorAllocator> Allocator = std::nullopt;
  bool CopyOnRelocation = false;
  std::optional<UtilityPairRecord> OwningPair = std::nullopt;
  std::optional<UtilityTupleRecord> OwningTuple = std::nullopt;
  // Nontrivial move construction must stay on the selected allocator path.
  bool RequiresMoveConstructionHook = false;
  // Reusing initialized vector storage must call the selected operator=.
  bool RequiresSourceCopyAssignment = false;
};
std::optional<UtilityVectorRecord>
approvedUtilityVectorRecord(const State &S, const clang::SourceManager &SM,
                            const clang::CXXRecordDecl *Record,
                            const clang::ASTContext &Context);
std::optional<UtilityVectorRecord>
approvedUtilityVectorRuntimeRecord(const State &S,
                                   const clang::SourceManager &SM,
                                   const clang::CXXRecordDecl *Record,
                                   const clang::ASTContext &Context);

std::optional<std::vector<const clang::CXXConstructExpr *>>
approvedUtilityVectorOwningPairMove(
    const State &S, const clang::SourceManager &SM, const UtilityPairRecord &Pair,
    const clang::ASTContext &Context);
std::optional<std::vector<const clang::CXXConstructExpr *>>
approvedUtilityVectorOwningTupleMove(
    const State &S, const clang::SourceManager &SM, const UtilityTupleRecord &Tuple,
    const clang::ASTContext &Context);

struct UtilityPriorityQueueRecord {
  const clang::CXXRecordDecl *Record;
  const clang::FieldDecl *ContainerField, *ComparatorField;
  UtilityVectorRecord Container;
  const clang::CXXRecordDecl *Comparator;
};
std::optional<UtilityPriorityQueueRecord> approvedUtilityPriorityQueueRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);


enum class UtilityPriorityQueueOperation { Empty, Size, Top, Push, Pop, Emplace, CopyAssign, MoveAssign, Swap };
struct UtilityPriorityQueueCall {
  UtilityPriorityQueueOperation Operation;
  const clang::Expr *Receiver;
  const clang::FunctionDecl *Function;
  const clang::CXXRecordDecl *Record;
  unsigned ArgumentOffset;
};

enum class UtilityPriorityQueueConstruction {
  Default, Copy, Move, Comparator, CopyContainer, MoveContainer,
  PointerRange, RangeCopyContainer, RangeMoveContainer
};
std::optional<UtilityPriorityQueueConstruction> approvedUtilityPriorityQueueConstructionKind(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);

bool approvedUtilityPriorityQueueConstruction(const State &S,
    const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
bool approvedUtilityPriorityQueueDestructor(const State &S,
    const clang::SourceManager &SM, const clang::CXXDestructorDecl *Destructor,
    const clang::ASTContext &Context);
std::optional<UtilityPriorityQueueCall> approvedUtilityPriorityQueueCall(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

const clang::CXXConstructorDecl *approvedUtilityVectorEmplaceConstructor(
    const State &S, const clang::SourceManager &SM,
    const UtilityVectorRecord &Vector, const clang::CallExpr *Call,
    unsigned FirstArgument, const clang::ASTContext &Context);
const clang::CXXConstructorDecl *approvedUtilityVectorEmplaceUnwind(
    const State &S, const clang::SourceManager &SM, const UtilityVectorRecord &Vector,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
enum class UtilityVectorException { None, LengthError, OutOfRange, LogicError, BadAlloc, Exception };
UtilityVectorException approvedUtilityVectorException(const State &S, const clang::SourceManager &SM,
                                                       const clang::CXXRecordDecl *Record);
struct UtilityStandardExceptionThrow {
  unsigned Tag;
  llvm::StringRef Message;
};
std::optional<UtilityStandardExceptionThrow> approvedUtilityStandardExceptionThrow(
    const State &S, const clang::SourceManager &SM, const clang::CXXThrowExpr *Throw,
    const clang::ASTContext &Context);
const clang::VarDecl *approvedUtilityVectorExceptionObserver(
    const State &S, const clang::SourceManager &SM, const clang::CXXMemberCallExpr *Call,
    const clang::ASTContext &Context);
bool approvedUtilityVectorReserveLengthError(const State &S, const clang::SourceManager &SM,
    const UtilityVectorRecord &Vector, const clang::CallExpr *Call, const clang::ASTContext &Context);
bool approvedUtilityVectorPushBackLengthError(
    const State &S, const clang::SourceManager &SM, const UtilityVectorRecord &Vector,
    const clang::CallExpr *Call, const clang::ASTContext &Context);
bool approvedUtilityVectorResizeLengthError(const State &S, const clang::SourceManager &SM,
    const UtilityVectorRecord &Vector, const clang::CallExpr *Call, const clang::ASTContext &Context);
std::optional<FunctionalReferenceRecord> approvedUtilityVectorReferenceEmplace(
    const State &S, const clang::SourceManager &SM,
    const UtilityVectorRecord &Vector, const clang::CallExpr *Call,
    unsigned FirstArgument, const clang::ASTContext &Context);
enum class UtilityVectorNestedEmplace {
  Count,
  CountValue,
  Range,
  InitializerList,
};
std::optional<UtilityVectorNestedEmplace> approvedUtilityVectorNestedEmplace(
    const State &S, const clang::SourceManager &SM,
    const UtilityVectorRecord &Vector, const clang::CallExpr *Call,
    unsigned FirstArgument, const clang::ASTContext &Context);
enum class UtilityVectorOptionalEmplace {
  Empty,
  InPlaceDefault,
  Value,
};
std::optional<UtilityVectorOptionalEmplace>
approvedUtilityVectorOptionalEmplace(const State &S,
                                     const clang::SourceManager &SM,
                                     const UtilityVectorRecord &Vector,
                                     const clang::CallExpr *Call,
                                     unsigned FirstArgument,
                                     const clang::ASTContext &Context);
enum class UtilityVectorStringEmplace {
  CString,
  PointerLength,
  Fill,
  View,
  StringSubstring,
  ViewSubstring,
  Range,
  InitializerList,
};
std::optional<UtilityVectorStringEmplace> approvedUtilityVectorStringEmplace(
    const State &S, const clang::SourceManager &SM,
    const UtilityVectorRecord &Vector, const clang::CallExpr *Call,
    unsigned FirstArgument, const clang::ASTContext &Context);
bool approvedUtilityVectorUniquePtrPointerEmplace(
    const State &S, const clang::SourceManager &SM,
    const UtilityVectorRecord &Vector, const clang::CallExpr *Call,
    unsigned FirstArgument, const clang::ASTContext &Context);
const clang::CXXMethodDecl *approvedUtilityVectorElementComparison(
    const State &S, const clang::SourceManager &SM,
    const UtilityVectorRecord &Vector, clang::OverloadedOperatorKind Operator,
    const clang::ASTContext &Context);
const clang::FunctionDecl *approvedUtilityVectorFriendComparison(
    const State &S, const clang::SourceManager &SM,
    const UtilityVectorRecord &Vector, clang::OverloadedOperatorKind Operator,
    const clang::ASTContext &Context);
const clang::FunctionDecl *approvedUtilityVectorNamespaceComparison(
    const State &S, const clang::SourceManager &SM,
    const UtilityVectorRecord &Vector, clang::OverloadedOperatorKind Operator,
    const clang::ASTContext &Context);
enum class UtilityVectorConstruction {
  Default,
  Allocator,
  Count,
  CountValue,
  Range,
  InitializerList,
  Copy,
  CopyWithAllocator,
  Move
};
std::optional<UtilityVectorConstruction>
approvedUtilityVectorConstruction(const State &S,
                                  const clang::SourceManager &SM,
                                  const clang::CXXConstructExpr *Construction,
                                  const clang::ASTContext &Context,
                                  const clang::CXXConstructorDecl **DefaultAllocator =
                                      nullptr,
                                  const clang::CXXMethodDecl **ElementHook = nullptr);
enum class UtilityVectorAssignmentKind { Copy, Move };
struct UtilityVectorAssignment {
  UtilityVectorAssignmentKind Kind;
  bool PropagateAllocator;
  const clang::FunctionDecl *AllocatorNotEqual = nullptr;
  std::optional<UtilityUniquePtrRecord> ElementMoveOwner;
  const clang::CXXMethodDecl *AllocationCallback = nullptr;
  const clang::CXXMethodDecl *RangeConstruction = nullptr;
  std::optional<UtilityPairRecord> PairPrefixAssignment;
  bool RequiresLivePrefixAssignment = false;
  bool TransfersAfterAllocatorComparison = false;
};
std::optional<UtilityVectorAssignment>
approvedUtilityVectorAssignment(const State &S, const clang::SourceManager &SM,
                                const clang::CXXOperatorCallExpr *Assignment,
                                const clang::ASTContext &Context,
                                const char **Unsupported = nullptr);
bool approvedUtilityVectorDestructor(const State &S,
                                     const clang::SourceManager &SM,
                                     const clang::CXXDestructorDecl *Destructor,
                                     const clang::ASTContext &Context);
bool approvedUtilityStringTraitsTag(const State &S, const clang::SourceManager &SM,
                                    const clang::CXXRecordDecl *Record);
bool approvedUtilityStringTraitsOwner(const State &S, const clang::SourceManager &SM,
                                      const clang::CXXRecordDecl *Record);
bool approvedUtilityStringViewMetadata(const State &S,
                                       const clang::SourceManager &SM,
                                       const clang::CXXRecordDecl *Record);
std::optional<UtilityStringViewRecord>
approvedUtilityStringViewRecord(const State &S, const clang::SourceManager &SM,
                                const clang::CXXRecordDecl *Record,
                                const clang::ASTContext &Context);
std::optional<UtilityStringViewRecord>
approvedUtilityStringViewOperand(const State &S, const clang::SourceManager &SM,
                                 const clang::CXXRecordDecl *Record,
                                 const clang::ASTContext &Context);
enum class UtilityStringViewConstruction {
  Default,
  CopyOrMove,
  PointerAndSize,
  Pointer,
};
std::optional<UtilityStringViewConstruction>
approvedUtilityStringViewConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
std::optional<UtilityStringViewRecord> approvedUtilityStringViewAssignment(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXOperatorCallExpr *Assignment,
    const clang::ASTContext &Context);
struct UtilityOptionalRecord {
  const clang::CXXRecordDecl *Record;
  const clang::CXXRecordDecl *StorageBase, *DestructBase;
  const clang::FieldDecl *Value, *Engaged;
  clang::QualType ElementType;
  uint64_t TailPaddingBytes = 0;
  // A source aggregate with implicit scalar copy and a checked destructor.
  // Only an active payload may be read; the carrier is never copied whole.
  bool ScalarPayload = false;
};
std::optional<FunctionalReferenceRecord>
approvedUtilityOptionalReferenceEmplace(const State &S,
                                        const clang::SourceManager &SM,
                                        const UtilityOptionalRecord &Optional,
                                        const clang::CallExpr *Call,
                                        const clang::ASTContext &Context);
struct UtilitySourceComparison {
  const clang::CXXMethodDecl *Member;
  const clang::FunctionDecl *Friend, *Namespace;
};
std::optional<UtilitySourceComparison> approvedUtilityTrivialSourceComparison(
    const State &S, const clang::SourceManager &SM, clang::QualType Element,
    clang::OverloadedOperatorKind Operator, const clang::ASTContext &Context);
bool approvedUtilityOptionalMetadata(const State &S,
                                     const clang::SourceManager &SM,
                                     const clang::CXXRecordDecl *Record);
std::optional<UtilityOptionalRecord>
approvedUtilityOptionalRecord(const State &S, const clang::SourceManager &SM,
                              const clang::CXXRecordDecl *Record,
                              const clang::ASTContext &Context);
// Layout, element lifetime, and the right to copy a representation are
// independent. Use the carrier only for field layout and typed accesses.
std::optional<UtilityOptionalRecord>
approvedUtilityManagedOptionalRecord(const State &S, const clang::SourceManager &SM,
                                     const clang::CXXRecordDecl *Record,
                                     const clang::ASTContext &Context);
std::optional<UtilityOptionalRecord>
approvedUtilityOptionalCarrier(const State &S, const clang::SourceManager &SM,
                               const clang::CXXRecordDecl *Record,
                               const clang::ASTContext &Context);
bool approvedUtilityManagedOptionalDestructor(const State &S, const clang::SourceManager &SM,
                                              const clang::CXXDestructorDecl *Destructor,
                                              const clang::ASTContext &Context);
bool approvedUtilityManagedOptionalEmpty(const State &S, const clang::SourceManager &SM,
                                         const clang::CXXConstructExpr *Construction,
                                         const clang::ASTContext &Context);
bool approvedUtilityManagedOptionalTransfer(const State &S, const clang::SourceManager &SM,
                                            const clang::CXXConstructExpr *Construction,
                                            bool Move, const clang::ASTContext &Context);
bool approvedUtilityTrivialScalarOptionalStorage(
    const State &S, const clang::SourceManager &SM, clang::QualType Type,
    const clang::ASTContext &Context);
bool approvedUtilityTrivialAllocatorOptionalStorage(
    const State &S, const clang::SourceManager &SM, clang::QualType Type,
    const clang::ASTContext &Context);
std::optional<UtilityPairRecord> approvedUtilityVectorAllocatorIntegralPair(
    const State &S, const clang::SourceManager &SM, clang::QualType Type,
    const clang::ASTContext &Context);
std::optional<clang::QualType>
utilityScalarComparisonType(const clang::ASTContext &Context,
                            clang::QualType Left, clang::QualType Right,
                            bool RequireOrderedObject = false);
std::optional<clang::QualType>
utilityCallbackEqualityType(const clang::ASTContext &Context,
                            clang::QualType Left, clang::QualType Right);
std::optional<clang::QualType>
utilityCallbackComparisonType(const clang::ASTContext &Context,
                              clang::QualType Left, clang::QualType Right);
enum class UtilityOptionalConstruction {
  Empty,
  InPlaceDefault,
  InPlaceValue,
  CopyOrMove,
  Converting,
  Value,
};
std::optional<UtilityOptionalConstruction>
approvedUtilityOptionalConstruction(const State &S,
                                    const clang::SourceManager &SM,
                                    const clang::CXXConstructExpr *Construction,
                                    const clang::ASTContext &Context);
enum class UtilityOptionalAssignment {
  Empty,
  CopyOrMove,
  Converting,
  Value,
};
std::optional<UtilityOptionalAssignment>
approvedUtilityOptionalAssignment(const State &S,
                                  const clang::SourceManager &SM,
                                  const clang::CXXOperatorCallExpr *Assignment,
                                  const clang::ASTContext &Context);
bool approvedUtilityNulloptExpression(const State &S,
                                      const clang::SourceManager &SM,
                                      const clang::Expr *Expression,
                                      const clang::ASTContext &Context);
bool approvedUtilityInPlaceExpression(const State &S,
                                      const clang::SourceManager &SM,
                                      const clang::Expr *Expression,
                                      const clang::ASTContext &Context);
bool approvedUtilityInPlaceType(const State &S, const clang::SourceManager &SM,
                                clang::QualType Type,
                                const clang::ASTContext &Context);
bool approvedUtilityPiecewiseConstructExpression(const State &S,
    const clang::SourceManager &SM, const clang::Expr *Expression,
    const clang::ASTContext &Context);
bool approvedUtilityPiecewiseConstructType(const State &S,
    const clang::SourceManager &SM, clang::QualType Type,
    const clang::ASTContext &Context);
bool approvedUtilityOptionalBaseCast(const State &S,
                                     const clang::SourceManager &SM,
                                     const clang::CastExpr *Cast,
                                     const clang::ASTContext &Context);
const clang::Expr *approvedUtilityOptionalRawHasValueReceiver(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXMemberCallExpr *Call, const clang::ASTContext &Context);
struct UtilityReverseIteratorRecord {
  const clang::CXXRecordDecl *Record;
  const clang::FieldDecl *Legacy, *Current;
  clang::QualType IteratorType;
  const clang::FieldDecl *WrappedCurrent;
  clang::QualType PointerType, OrderedElementType;
  uint64_t OrderedValueOffset;
  clang::QualType ListElementType;

  clang::QualType linkedElementType() const {
    return ListElementType.isNull() ? OrderedElementType : ListElementType;
  }
};
struct UtilityWrapIteratorRecord {
  const clang::CXXRecordDecl *Record;
  const clang::FieldDecl *Current;
  clang::QualType IteratorType;
};
bool approvedUtilityWrapIteratorMetadata(const State &S,
                                         const clang::SourceManager &SM,
                                         const clang::CXXRecordDecl *Record);
std::optional<UtilityWrapIteratorRecord>
approvedUtilityWrapIteratorRecord(const State &S,
                                  const clang::SourceManager &SM,
                                  const clang::CXXRecordDecl *Record,
                                  const clang::ASTContext &Context);
enum class UtilityWrapIteratorConstruction { Default, CopyOrMove, Converting };
std::optional<UtilityWrapIteratorConstruction>
approvedUtilityWrapIteratorConstruction(const State &S,
                                        const clang::SourceManager &SM,
                                        const clang::CXXConstructExpr *Construction,
                                        const clang::ASTContext &Context);
bool approvedUtilityWrapIteratorAssignment(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXOperatorCallExpr *Assignment,
    const clang::ASTContext &Context);
bool approvedUtilityReverseIteratorMetadata(const State &S,
                                            const clang::SourceManager &SM,
                                            const clang::CXXRecordDecl *Record);
std::optional<UtilityReverseIteratorRecord>
approvedUtilityReverseIteratorRecord(const State &S,
                                     const clang::SourceManager &SM,
                                     const clang::CXXRecordDecl *Record,
                                     const clang::ASTContext &Context, bool AllowLinked = false);
enum class UtilityReverseIteratorConstruction {
  Default,
  Iterator,
  CopyOrMove,
  Converting,
};
std::optional<UtilityReverseIteratorConstruction>
approvedUtilityReverseIteratorConstruction(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
struct UtilityReverseIteratorAssignment {
  UtilityReverseIteratorRecord Destination, Source;
  bool Converting;
};
std::optional<UtilityReverseIteratorAssignment>
approvedUtilityReverseIteratorAssignment(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXOperatorCallExpr *Assignment,
    const clang::ASTContext &Context);
inline constexpr bool utilityVectorScalarObserver(UtilityOperation Operation) {
  return Operation == UtilityOperation::VectorSize ||
         Operation == UtilityOperation::VectorCapacity ||
         Operation == UtilityOperation::VectorMaxSize ||
         Operation == UtilityOperation::VectorEmpty;
}
std::optional<UtilityOperation>
approvedUtilityOperation(const State &S, const clang::SourceManager &SM,
                         const clang::CallExpr *Call,
                         const clang::ASTContext &Context);
// Record the failed source obligation during the same bounded graph walk.
// Speculative and lowering queries use approvedUtilityOperation as before.
struct UtilityOperationIssue {
  const clang::CXXConstructorDecl *UnprovedCountCopy = nullptr;
};
std::optional<UtilityOperation>
checkUtilityOperationSource(const State &S, const clang::SourceManager &SM,
                            const clang::CallExpr *Call, const clang::ASTContext &Context,
                            UtilityOperationIssue *Issue);
const clang::CXXConstructorDecl *approvedUtilityMemoryDefaultConstructor(
    const State &S, const clang::SourceManager &SM, clang::QualType Element,
    const clang::ASTContext &Context);
const clang::CXXConstructorDecl *approvedUtilityMemorySourceConstructor(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    UtilityOperation Operation, const clang::ASTContext &Context);
bool approvedUtilityUniquePtrDefaultArgumentSignature(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXDefaultArgExpr *Default,
    const clang::FunctionDecl *Function, unsigned Index,
    clang::ASTContext &Context);
bool approvedUtilityDefaultArgument(const State &S,
                                    const clang::SourceManager &SM,
                                    const clang::CXXDefaultArgExpr *Default,
                                    const clang::FunctionDecl *Function,
                                    unsigned Index, clang::ASTContext &Context);
bool approvedUtilityConstant(const State &S, const clang::SourceManager &SM,
                             const clang::CallExpr *Call,
                             clang::ASTContext &Context,
                             clang::APValue &Value);
bool approvedCstddefNull(const State &S, const clang::SourceManager &SM,
                        const clang::Expr *Expression);
struct UtilityUnorderedTableRecord {
  const clang::CXXRecordDecl *Record;
  clang::QualType BucketPointerType, NodePointerType, NodeType, KeyType;
  uint64_t NodeBytes, ValueOffsetBytes;
  bool HasMappedValue = true;
  clang::QualType MappedType;
  uint64_t MappedOffsetBytes = 0;
};
std::optional<UtilityUnorderedTableRecord> approvedUtilityUnorderedMapRecord(
    const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context,
    const std::function<bool(clang::QualType)> &Complete = {});
std::optional<UtilityUnorderedTableRecord> approvedUtilityUnorderedSetStorage(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
struct UtilityUnorderedSetListConstruction {
  UtilityUnorderedTableRecord Table;
  UtilityInitializerListRecord List;
  bool HasBucketCount;
};
std::optional<UtilityUnorderedSetListConstruction> approvedUtilityUnorderedSetListConstruction(
    const State &S, const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
struct UtilityUnorderedSetStorageConstruction {
  UtilityUnorderedTableRecord Table;
  bool HasBucketCount;
};
std::optional<UtilityUnorderedSetStorageConstruction> approvedUtilityUnorderedSetStorageConstruction(
    const State &S, const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
struct UtilityUnorderedSetOwnershipConstruction {
  UtilityUnorderedTableRecord Table;
  bool Move;
};
std::optional<UtilityUnorderedSetOwnershipConstruction> approvedUtilityUnorderedSetOwnershipConstruction(
    const State &S, const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
std::optional<UtilityUnorderedSetStorageConstruction> approvedUtilityUnorderedSetRangeConstruction(
    const State &S, const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
std::optional<UtilityOperation> approvedUtilityUnorderedSetValueOperation(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityUnorderedMapIteratorRecord {
  const clang::CXXRecordDecl *Record, *Underlying;
  const clang::FieldDecl *Storage, *Node;
  UtilityUnorderedTableRecord Owner;
  clang::QualType ValueType;
  bool Const;
  bool Local = false;
  const clang::FieldDecl *Bucket = nullptr, *BucketCount = nullptr;
};
std::optional<UtilityUnorderedMapIteratorRecord> approvedUtilityUnorderedMapIteratorRecord(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context,
    const std::function<bool(clang::QualType)> &Complete = {});
std::optional<UtilityUnorderedMapIteratorRecord> approvedUtilityUnorderedIteratorRecord(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context,
    const std::function<bool(clang::QualType)> &Complete = {});
struct UtilityUnorderedSetInsertion {
  UtilityUnorderedTableRecord Table;
  UtilityUnorderedMapIteratorRecord Iterator;
  std::optional<UtilityPairRecord> ResultPair;
  bool Hinted;
  bool ValueInitialized;
};
std::optional<UtilityUnorderedSetInsertion> approvedUtilityUnorderedSetInsertion(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityUnorderedSetIteratorErase {
  UtilityUnorderedTableRecord Table;
  UtilityUnorderedMapIteratorRecord Iterator;
};
std::optional<UtilityUnorderedSetIteratorErase> approvedUtilityUnorderedSetIteratorErase(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityUnorderedSetEqualRange {
  UtilityUnorderedTableRecord Table;
  UtilityUnorderedMapIteratorRecord Iterator;
  UtilityPairRecord Pair;
};
std::optional<UtilityUnorderedSetEqualRange> approvedUtilityUnorderedSetEqualRange(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
enum class UnorderedMapInsertionKind { Pair, KeyValue, KeyOnly, Default, Piecewise };
struct UtilityUnorderedMapInsertion {
  UtilityUnorderedTableRecord Map;
  UtilityUnorderedMapIteratorRecord Iterator;
  std::optional<UtilityPairRecord> ResultPair, ArgumentPair;
  UnorderedMapInsertionKind Kind;
  unsigned Offset;
  bool AssignExisting;
  std::optional<UtilityTupleRecord> KeyTuple, ValueTuple;
};
std::optional<UtilityUnorderedMapInsertion> approvedUtilityUnorderedMapInsertion(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityUnorderedMapEqualRange {
  UtilityUnorderedTableRecord Map;
  UtilityPairRecord Pair;
  UtilityUnorderedMapIteratorRecord Iterator;
};
std::optional<UtilityUnorderedMapEqualRange> approvedUtilityUnorderedMapEqualRange(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
enum class UnorderedMapRangeKind { Pointer, Iterator, InitializerList };
struct UtilityUnorderedMapRangeInsertion {
  UtilityUnorderedTableRecord Map;
  UtilityPairRecord Pair;
  std::optional<UtilityUnorderedMapIteratorRecord> Iterator;
  std::optional<UtilityInitializerListRecord> List;
  clang::QualType PointerType;
  UnorderedMapRangeKind Kind;
};
std::optional<UtilityUnorderedMapRangeInsertion> approvedUtilityUnorderedMapRangeInsertion(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
bool approvedUtilityUnorderedIteratorMetadata(const State &S,
    const clang::SourceManager &SM, const clang::CXXRecordDecl *Record);
enum class UtilityUnorderedMapIteratorConstruction { Default, CopyOrMove, Converting };
std::optional<UtilityUnorderedMapIteratorConstruction>
approvedUtilityUnorderedMapIteratorConstruction(const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
bool approvedUtilityUnorderedMapIteratorDestructor(const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
enum class UtilityOperation;
bool approvedUnorderedMapMethodSource(const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
std::optional<UtilityOperation> approvedUtilityUnorderedTableAssignment(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityUnorderedMapRangeConstruction {
  UtilityUnorderedMapRangeInsertion Input;
  unsigned InputCount;
  std::optional<unsigned> BucketIndex;
};
std::optional<UtilityUnorderedMapRangeConstruction>
approvedUtilityUnorderedMapRangeConstruction(const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
enum class UtilityUnorderedMapConstructionKind { Default, Allocator, Copy, Move, Buckets, Range };
bool approvedUtilityUnorderedTableDefaultArgument(
    const State &S, const clang::SourceManager &SM, const clang::CXXDefaultArgExpr *Default,
    const clang::FunctionDecl *Function, unsigned Index, clang::ASTContext &Context);
std::optional<FunctionalObjectRecord> approvedUtilityAssociativePolicyQuery(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<UtilityAllocatorRecord> approvedUtilityAssociativeAllocatorQuery(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<UtilityUnorderedMapConstructionKind>
approvedUtilityUnorderedMapConstruction(const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
bool approvedUtilityUnorderedMapDestructor(const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor, const clang::ASTContext &Context);
std::optional<UtilityOperation> approvedUtilityUnorderedMapIteratorOperation(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<UtilityOperation> approvedUtilityUnorderedMapOperation(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
bool approvedSequenceContainerMetadataRecord(const State &S,
    const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
bool pinnedAssociativeContainerType(const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record);
bool approvedAssociativeContainerMetadataRecord(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
bool approvedEmptyHashSetRecord(const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
bool approvedEmptyHashSetConstruction(const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
bool approvedEmptyHashSetDestructor(const State &S, const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor, const clang::ASTContext &Context,
    llvm::StringRef *Failure = nullptr);
struct UtilityContainerObserver {
  const clang::MemberExpr *Member;
  std::optional<uint64_t> Maximum;
};
bool approvedHashSetBucketSource(
    const State &S, const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const clang::CXXRecordDecl *Owner, const clang::ASTContext &Context);
std::optional<UtilityOperation> approvedEmptyHashSetBucketOperation(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
const clang::MemberExpr *approvedEmptyHashSetSetMaxLoadFactor(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<UtilityContainerObserver> approvedEmptyHashSetObserver(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityOrderedSetStorage {
  const clang::CXXRecordDecl *Record, *Tree;
  clang::QualType NodeType, LinkType, SentinelType;
  uint64_t NodeBytes, ValueOffsetBytes, MappedOffsetBytes;
  bool Multi;
  clang::QualType MappedPairType, MappedValueType;
  bool Descending;
};
std::optional<UtilityOrderedSetStorage> approvedUtilityOrderedSetStorage(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context,
    const std::function<bool(clang::QualType)> &Complete = {});

const clang::CXXRecordDecl *approvedOrderedSetIteratorRecord(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context, const UtilityOrderedSetStorage *Owner = nullptr, UtilityOrderedSetStorage *Resolved = nullptr);
bool approvedOrderedSetIteratorCopyConstruction(const State &S,
    const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
enum class OrderedSetIteratorOperation {
  Begin, End, ReverseBegin, ReverseEnd, Find, LowerBound, UpperBound, EqualRange, Dereference, Arrow,
  Increment, PostIncrement, Decrement, PostDecrement, Equal, NotEqual
};
struct UtilityOrderedSetIteratorCall {
  OrderedSetIteratorOperation Operation;
  UtilityOrderedSetStorage Storage;
  const clang::MemberExpr *Endpoint;
  const clang::Expr *First, *Second;
  std::optional<UtilityPairRecord> Pair{};
};
std::optional<UtilityOrderedSetIteratorCall> approvedOrderedSetIteratorCall(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

enum class OrderedSetMutation { Clear, Key, Position, Range };
struct UtilityOrderedSetMutation {
  OrderedSetMutation Operation;
  UtilityOrderedSetStorage Storage;
  const clang::MemberExpr *Receiver;
};
std::optional<UtilityOrderedSetMutation> approvedOrderedSetMutation(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

struct UtilityMapPiecewiseArguments {
  UtilityTupleRecord Key, Value;
};

enum class OrderedInsertionKind { Insert, Emplace, TryEmplace, InsertOrAssign };

struct UtilityOrderedSetInsertion {
  UtilityOrderedSetStorage Storage;
  std::optional<UtilityPairRecord> Result, Input;
  OrderedInsertionKind Kind;
  std::optional<UtilityMapPiecewiseArguments> Piecewise;
  bool Hinted;
};
std::optional<UtilityOrderedSetInsertion> approvedOrderedSetInsertion(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

std::optional<UtilityOrderedSetStorage> approvedOrderedSetComparison(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<UtilityOrderedSetStorage> approvedOrderedSetMerge(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<UtilityOrderedSetStorage> approvedOrderedSetAssignment(const State &S,
    const clang::SourceManager &SM, const clang::CallExpr *Call, const clang::ASTContext &Context, bool Move);
std::optional<UtilityOrderedSetStorage> approvedUtilityOrderedMapStorage(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
bool approvedOrderedMapSelectedBody(const State &S, const clang::SourceManager &SM,
    const clang::FunctionDecl *Function, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
std::optional<UtilityOrderedSetStorage> approvedOrderedMapSubscript(const State &S,
    const clang::SourceManager &SM, const clang::CallExpr *Call, const clang::ASTContext &Context);
std::optional<UtilityOrderedSetStorage> approvedOrderedMapBoundedAt(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<UtilityOrderedSetStorage> approvedOrderedSetCopyConstruction(
    const State &S, const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
bool approvedOrderedSetMoveConstruction(const State &S, const clang::SourceManager &SM,
    const clang::CXXConstructExpr *Construction, const clang::ASTContext &Context);
const clang::MemberExpr *approvedOrderedSetSwap(const State &S, const clang::SourceManager &SM,
    const clang::CallExpr *Call, const clang::ASTContext &Context);

struct UtilityOrderedSetListInput {
  UtilityOrderedSetStorage Storage;
  UtilityInitializerListRecord List;
  std::optional<UtilityPairRecord> Pair;
};
std::optional<UtilityOrderedSetListInput> approvedOrderedSetListConstruction(
    const State &S, const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
std::optional<UtilityOrderedSetListInput> approvedOrderedSetListInsertion(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<UtilityOrderedSetListInput> approvedOrderedSetListAssignment(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityOrderedSetRangeInput {
  UtilityOrderedSetStorage Storage;
  clang::QualType IteratorType;
  std::optional<UtilityPairRecord> Pair;
  std::optional<UtilityReverseIteratorRecord> Reverse;
};
std::optional<UtilityOrderedSetRangeInput> approvedOrderedSetRangeInsertion(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<UtilityOrderedSetRangeInput> approvedOrderedSetRangeConstruction(
    const State &S, const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
bool approvedOrderedSetSelectedBody(const State &S,
    const clang::SourceManager &SM, const clang::FunctionDecl *Function,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
std::optional<UtilityOrderedSetStorage> approvedOrderedSetCount(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

bool approvedOrderedContainerRuntimeRecord(const State &S,
    const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
bool approvedOrderedContainerEmptyConstruction(const State &S,
    const clang::SourceManager &SM, const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context, llvm::StringRef *Failure = nullptr);
bool approvedOrderedContainerDestructor(const State &S,
    const clang::SourceManager &SM, const clang::CXXDestructorDecl *Destructor,
    const clang::ASTContext &Context);
std::optional<UtilityContainerObserver> approvedOrderedContainerObserver(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UtilityOrderedValueComparator {
  const clang::CXXRecordDecl *Record, *Owner;
  const clang::FieldDecl *Comparator;
  UtilityPairRecord Pair;
  bool Descending;
};
std::optional<UtilityOrderedValueComparator> approvedOrderedValueComparatorRecord(
    const State &S, const clang::SourceManager &SM, const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context);
const clang::MemberExpr *approvedOrderedValueComparatorFactory(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
std::optional<UtilityOrderedValueComparator> approvedOrderedValueComparatorCall(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

clang::QualType approvedOrderedContainerObserverQuery(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
bool approvedAssociativeContainerLayoutQuery(
    const State &S, const clang::SourceManager &SM, clang::QualType Type,
    const clang::ASTContext &Context);
bool approvedUnorderedMapMetadataRecord(const State &S, const clang::SourceManager &SM,
    const clang::CXXRecordDecl *Record, const clang::ASTContext &Context);
bool approvedCstddefTypeQuery(const State &S,
                             const clang::SourceManager &SM,
                             const clang::UnaryExprOrTypeTraitExpr *Query,
                             clang::ASTContext &Context);
std::optional<llvm::APSInt>
approvedCstddefOffset(const State &S, const clang::SourceManager &SM,
                      const clang::Expr *Expression,
                      clang::ASTContext &Context);

std::string digest(llvm::StringRef Text);
bool validExportName(llvm::StringRef Name);
bool isolateProjectEnvironment();
bool ordinaryMethod(const clang::CXXMethodDecl *Method);
const clang::CXXThrowExpr *exceptionThrowStatement(const clang::Stmt *Statement);
const clang::CXXConstructExpr *exceptionCatchCopy(
    const clang::VarDecl *Variable, const clang::ASTContext &Context);
bool ordinaryOperator(const clang::FunctionDecl *Function);
bool ordinaryConversion(const clang::CXXConversionDecl *Conversion);
bool ordinaryCallbackPrototype(const clang::FunctionProtoType *Prototype);
clang::QualType functionCallResultType(clang::QualType DeclaredResult,
                                       const clang::ASTContext &Context);
bool functionReferenceCast(const clang::CastExpr *Cast,
                           const clang::ASTContext &Context);
const clang::CallExpr *userConversionCall(const clang::CastExpr *Cast,
                                        clang::ASTContext &Context);
bool ordinaryCopyAssignment(const clang::CXXMethodDecl *Method);
bool defaultedCopyAssignment(const clang::CXXMethodDecl *Method);
bool defaultedMoveAssignment(const clang::CXXMethodDecl *Method);
bool defaultedAssignment(const clang::CXXMethodDecl *Method);
bool supportedCopyAssignment(const clang::CXXMethodDecl *Method);
bool ordinaryMoveAssignment(const clang::CXXMethodDecl *Method);
bool supportedAssignment(const clang::CXXMethodDecl *Method);
struct GeneratedArrayAssignment {
  const clang::Expr *Destination, *Source;
  clang::QualType Type;
};
std::optional<GeneratedArrayAssignment> generatedArrayAssignment(
    const clang::CallExpr *Call, const clang::CXXMethodDecl *Owner,
    clang::ASTContext &Context);
bool callableMethod(const clang::CXXMethodDecl *Method);
bool fullExpressionTemporary(const clang::MaterializeTemporaryExpr *Temporary,
                             const clang::ASTContext &Context);
const clang::VarDecl *automaticTemporaryOwner(
    const clang::MaterializeTemporaryExpr *Temporary, clang::ASTContext &Context);
const clang::Expr *referenceListInitializer(const clang::InitListExpr *List,
                                          clang::ASTContext &Context);
const clang::InitListExpr *emptyVoidInitializer(const clang::Expr *Expression);
std::optional<unsigned> concretePackSize(const clang::SizeOfPackExpr *E);
const clang::Expr *templateValueReplacement(
    const clang::SubstNonTypeTemplateParmExpr *Substitution,
    clang::ASTContext &Context);
const clang::Expr *
defaultArgumentInitializer(const clang::ParmVarDecl *Parameter,
                           const clang::ASTContext &Context);
const clang::Expr *
selectedDefaultArgument(const clang::CXXDefaultArgExpr *Default,
                        const clang::ASTContext &Context);
struct RangeForComponents {
  const clang::VarDecl *Range, *Begin, *End, *Variable;
};
std::optional<RangeForComponents> rangeForComponents(const clang::CXXForRangeStmt *Loop);
bool ordinaryConstructor(const clang::CXXConstructorDecl *Constructor);
const clang::CXXConstructExpr *constructorConversion(const clang::CastExpr *Cast,
                                                   clang::ASTContext &Context);
bool ordinaryDestructor(const clang::CXXDestructorDecl *Destructor);
bool defaultedLifecycle(const clang::CXXMethodDecl *Method);
bool defaultedCopyConstructor(const clang::CXXConstructorDecl *Constructor);
bool defaultedMoveConstructor(const clang::CXXConstructorDecl *Constructor);
bool defaultedCopyOrMoveConstructor(const clang::CXXConstructorDecl *Constructor);
bool supportedConstructor(const clang::CXXConstructorDecl *Constructor);
bool needsDestruction(clang::QualType Type);
const clang::CXXPseudoDestructorExpr *scalarDestruction(
    const clang::CallExpr *Call, clang::ASTContext &Context);
const clang::Expr *directMethodReference(const clang::CallExpr *Call);
// Only the built-in null test is recognized here. The binding pass must
// still prove a unique non-weak initializer and every use of the slot.
struct LocalPointerTest {
  const clang::DeclRefExpr *Read;
  bool IfPresent;
};
std::optional<LocalPointerTest> localPointerTest(const State &S,
    const clang::SourceManager &SM, const clang::Expr *E,
    const clang::ASTContext &Context);
const clang::Expr *directFunctionReference(const clang::CallExpr *Call);
const clang::DeclRefExpr *localFunctionPointerLoad(const State &S,
    const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
// Shared by binding discovery and the independent SDK call validator.
inline constexpr unsigned LocalFunctionPointerCopyLimit = 8;
const clang::DeclRefExpr *copiedFunctionPointerSource(const State &S,
    const clang::SourceManager &SM, const clang::VarDecl *Slot,
    const clang::ASTContext &Context);

// Canonical integral carrier spellings after Clang resolves source types.
inline unsigned integerBits(llvm::StringRef T) {
  if (T == "bool") return 1;
  if (T == "i8" || T == "u8") return 8;
  if (T == "i16" || T == "u16") return 16;
  if (T == "i64" || T == "u64") return 64;
  if (T == "int" || T == "uint") return 32;
  return 0;
}
inline bool unsignedInteger(llvm::StringRef T) {
  return T == "uint" || T == "u8" || T == "u16" || T == "u64" || T == "bool";
}

struct StaticDestruction {
  std::string Global, Function;
  clang::QualType Type;
  clang::SourceLocation Location;
};
struct CheckedEmptyBase {
  const clang::CXXRecordDecl *Derived, *Base;
  const clang::CXXBaseSpecifier *Specifier;
  const clang::TypeSourceInfo *Source;
  std::string Member;
};
struct ArrayAllocationLayout {
  clang::QualType Element;
  uint64_t ElementBytes = 0, CookieBytes = 0, CountOffset = 0;
  bool StoresElementSize = false;
};
enum class RuntimeArrayInitialization { None, Zero, DefaultConstruction, Aggregate };
struct ArrayNewInfo {
  std::optional<uint64_t> Count;
  const clang::Expr *BoundBeforeConversion = nullptr;
  const clang::Expr *Initializer = nullptr, *Filler = nullptr;
  uint64_t PrefixCount = 0;
  RuntimeArrayInitialization Repeated = RuntimeArrayInitialization::None;
};
bool omittedDefaultConstruction(const clang::Expr *Init, clang::QualType Element,
                                clang::ASTContext &Context);
struct LocalDecomposition {
  // Native-array bindings have no FieldDecl; their exact projection is checked.
  std::vector<std::pair<const clang::BindingDecl *, const clang::FieldDecl *>>
      Bindings;
  bool TupleLike = false;
  bool Complete = false;
};
struct DecompositionTupleBinding {
  const clang::DecompositionDecl *Owner;
  const clang::VarDecl *Holding;
  const clang::CallExpr *Get;
  const clang::TypedefNameDecl *ElementTrait;
};
struct DecompositionArrayCopy {
  const clang::DecompositionDecl *Owner;
  const clang::ArrayInitLoopExpr *Loop, *Parent;
  const clang::ArrayInitIndexExpr *Index;
};
enum class HeapUse { SourceExpression, SDKAllocator };

class Adapter {
public:
  State &S;
  clang::ASTContext &Context;
  clang::SourceManager &Sources;
  std::map<const clang::Decl *, std::string> Names;
  std::map<const clang::FunctionTemplateDecl *, std::size_t> TemplateOrdinals;
  std::map<const clang::FunctionTemplateDecl *, const clang::CXXRecordDecl *>
      FriendTemplateIdentityOwners;
  std::vector<clang::FunctionDecl *> Functions;
  bool HasThrow = false;
  static constexpr unsigned VectorLengthErrorTag = 1u << 31;
  static constexpr unsigned VectorOutOfRangeTag = VectorLengthErrorTag + 1;
  static constexpr unsigned BadAllocExceptionTag = VectorOutOfRangeTag + 1;
  static constexpr llvm::StringLiteral VectorExceptionMessage = "vector";
  static constexpr llvm::StringLiteral DequeExceptionMessage = "deque";
  bool HasBadAllocThrow = false;
  llvm::DenseMap<const clang::CXXThrowExpr *, UtilityStandardExceptionThrow> StandardExceptionThrows;
  std::map<const clang::Type *, unsigned> AdditionalExceptionTags;
  std::map<unsigned, clang::QualType> ExceptionDestructions;
  std::set<const clang::FunctionDecl *> ExceptionFunctions;
  std::set<const clang::CallExpr *> DirectExceptionCalls;
  std::set<const clang::VarDecl *> CheckedAutomaticDestructions;
  llvm::DenseMap<const clang::CallExpr *, const clang::FunctionDecl *> BoundExceptionTargets;
  std::set<const clang::VarDecl *> ElidedExceptionPointers;
  llvm::DenseMap<const clang::CallExpr *, const clang::DeclRefExpr *> BoundAllocatorTargets;
  std::set<const clang::VarDecl *> ElidedAllocatorPointers;
  llvm::DenseMap<const clang::CallExpr *, unsigned> ContainerExceptionSources;
  std::set<const clang::CallExpr *> LocalVectorLengthSources;
  llvm::DenseMap<const clang::CallExpr *, const clang::VarDecl *> VectorExceptionObservers;
  llvm::DenseMap<const clang::CallExpr *, const clang::CXXConstructorDecl *>
      CheckedEmplacementConstructors;
  std::set<const clang::CallExpr *> CheckedLinkedNodeEmplacements;
  llvm::DenseMap<const clang::CXXConstructExpr *,
                 llvm::SmallVector<const clang::CXXMethodDecl *, 2>>
      VectorConstructionHooks;
  llvm::DenseMap<const clang::CallExpr *,
                 llvm::SmallVector<const clang::CXXMethodDecl *, 2>>
      AllocatorCallbackCalls;
  llvm::ArrayRef<const clang::CXXMethodDecl *>
  allocatorCallbacks(const clang::CallExpr *Call) const {
    const auto It = AllocatorCallbackCalls.find(Call);
    if (It == AllocatorCallbackCalls.end())
      return {};
    return It->second;
  }
  std::set<const clang::CXXConstructExpr *> ExceptionVectorConstructions;
  std::set<const clang::CXXConstructExpr *> ExceptionLocalElementConstructions;
  llvm::DenseMap<const clang::CXXNewExpr *, const clang::FunctionDecl *>
      HeapVectorExceptionDeallocations;
  bool checkVectorFancyPointerSources();
  UtilityVectorException vectorExceptionType(clang::QualType Type) const;
  unsigned exceptionTag(clang::QualType Type) const;
  llvm::SmallVector<unsigned, 3> exceptionHandlerTags(clang::QualType Type) const;
  bool checkExceptionType(clang::QualType Type, bool Thrown);
  // Identity metadata only; authorization is repeated for every typed use.
  std::map<std::string, const clang::FunctionDecl *> DefaultHeapIdentities;
  std::map<std::string, json::Object> UsedDefaultHeapLocations;
  std::string StringHashHelperName;
  clang::SourceLocation StringHashHelperLocation;
  std::vector<clang::CXXRecordDecl *> Records;
  std::vector<const clang::CXXRecordDecl *> Destructions;
  std::set<const clang::CXXRecordDecl *> RequiredDestructions;
  std::set<const clang::CXXRecordDecl *> BaseConstructorRecords;
  std::vector<const clang::CXXConstructorDecl *> BaseConstructors;
  std::map<const clang::CXXConstructorDecl *, const clang::CXXConstructorDecl *> RequiredBaseConstructors;
  std::vector<StaticDestruction> StaticDestructions;
  std::vector<clang::VarDecl *> Globals;
  std::map<const clang::VarDecl *, json::Object> ConstantStaticInitializers;
  std::map<const clang::VarDecl *, json::Object> StaticReferenceInitializers;
  std::map<const clang::DeclRefExpr *, const clang::Stmt *>
      SDKFunctionConstantValueUses;
  std::set<const clang::VarDecl *> ConstantStaticTemporaryOwners;
  std::set<const clang::VarDecl *> CheckedConstantTemporaryOccurrences;
  std::set<const clang::Expr *> SeparateArrayFillers;
  // Consumer owns callback records until HandleTranslationUnit returns.
  // Lazy Sema completion must append to the same maps consulted here.
  std::map<const clang::TypeTraitExpr *, OperationTraitSource> &OperationTraits;
  std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &SpecialMembers;
  bool CheckingSource = false;
  std::function<bool(clang::QualType, clang::SourceLocation)> CompleteSDKRecord;
  std::function<std::optional<TemplateSourceEventBatch>(std::size_t, std::size_t)>
      SnapshotTemplateSourceEvents;
  std::function<void()> SynchronizeTemplateSourceEvents;
  std::set<const clang::CallExpr *> VerifiedTupleFactories;
  std::set<const clang::CXXConstructExpr *> VerifiedPairPiecewiseConstructions;
  std::vector<const clang::TypeTraitExpr *> PendingOperationQueries;
  std::set<const clang::TypeTraitExpr *> DeferredOperationQueries, VerifiedOperationQueries;
  std::map<const clang::StringLiteral *, std::string> StringObjects;
  json::Array StringGlobals;
  std::map<const clang::MaterializeTemporaryExpr *, std::string> StaticTemporaryObjects;
  std::size_t StaticTemporarySerial = 0;
  json::Array StaticTemporaryGlobals;
  std::set<const clang::VarDecl *> StaticLocals;
  std::set<const clang::VarDecl *> DynamicStaticObjects;
  std::map<const clang::VarDecl *, llvm::APSInt> StaticMemberValues;
  std::map<const clang::Decl *, clang::FunctionDecl *> FunctionDeclarations;
  std::map<const clang::Decl *, clang::VarDecl *> GlobalDeclarations;
  std::map<std::string, json::Object> MappedFunctions;
  std::map<const clang::CXXRecordDecl *, std::size_t> StorageUnits;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityPairs;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityTuples;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityArrays;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityInitializerLists;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityStringViews;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityStrings;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityBitsets;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityBitsetProxies;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityPackedVectorIterators;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityForwardLists;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityLists;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityOrderedContainers;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityOrderedSetIterators;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityEmptyHashSets;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityPriorityQueues;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityDeques;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityValarrays;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityVectors;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityUnorderedMapIterators;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityUnorderedMaps;
  std::set<const clang::CXXRecordDecl *> RequiredAssociativeNodes;
  std::set<const clang::CXXRecordDecl *> RequiredRandomEngines;
  std::set<const clang::CXXRecordDecl *> RequiredSeedSequences;
  std::set<const clang::CXXRecordDecl *> RequiredUniformDistributionRecords;
  std::set<const clang::CXXRecordDecl *> RequiredScalarRealDistributionRecords;
  std::set<const clang::CXXRecordDecl *> RequiredBernoulliRecords;
  std::set<const clang::CXXRecordDecl *> RequiredVectorDistributionRecords;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityAnys;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityMonostates;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityVariants;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityOptionals;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityReverseIterators;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityWrapIterators;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityDefaultDeletes;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityUniquePtrs;
  std::set<const clang::CXXRecordDecl *> RequiredUtilityAllocators;
  std::set<const clang::CXXRecordDecl *> RequiredFunctionalObjects;
  std::set<const clang::CXXRecordDecl *> RequiredFunctionalReferences;
  std::set<const clang::CXXRecordDecl *> RequiredFunctionalNotFnPointers;
  // Layout metadata is separate from the final runtime operation maps.
  std::set<const clang::CXXRecordDecl *> RequiredFunctionalBindRecords;
  std::set<const clang::CXXRecordDecl *> RequiredFunctionalBindExplicitResultRecords;
  // Metadata ownership only; ordinary tuple/value admission never reads this map.
  std::map<const clang::CXXRecordDecl *, std::set<const clang::CXXRecordDecl *>> RequiredFunctionalBindTuples;
  std::function<bool(const clang::CXXRecordDecl *)> CheckBindDestructionSource;
  // Empty until exact production source/body/operand/lifetime gates publish
  // their own purpose-bound certificates. A shape description never inserts.
  std::map<const clang::CXXRecordDecl *, FunctionalBindNaturalLayout> VerifiedBindRecords;
  std::map<const clang::CallExpr *, FunctionalBindFactorySource> VerifiedBindFactories;
  std::map<const clang::CallExpr *, FunctionalBindCallSource> VerifiedBindCalls;
  std::map<const clang::CallExpr *, FunctionalBindExplicitResultInvocationSource> VerifiedBindExplicitResultCalls;
  std::map<const clang::CXXConstructExpr *, FunctionalBindExplicitResultCopySource> VerifiedBindExplicitResultCopies;
  std::map<const clang::CallExpr *, FunctionalBindReferenceCallSource> VerifiedBindReferenceCalls;
  // Published only with each exact factory/value/call and its complete SDK,
  // ordinary body, copy and lifetime proofs. Record/type equality never picks
  // a stored member; the native member-pointer bytes remain opaque padding.
  std::map<const clang::CXXRecordDecl *, FunctionalBindMemberNaturalLayout> VerifiedBindMemberRecords;
  std::map<const clang::CallExpr *, FunctionalBindMemberFactorySource> VerifiedBindMemberFactories;
  std::map<const clang::CallExpr *, FunctionalBindMemberCommonCallSource> VerifiedBindMemberCalls;
  std::map<const clang::CXXConstructExpr *, FunctionalBindCopySource> VerifiedBindCopies;
  std::map<const clang::CXXRecordDecl *, FunctionalBindDestructionSource> VerifiedBindDestructions;
  std::map<const clang::CallExpr *, FunctionalNotFnFactorySource> VerifiedNotFnFactories;
  std::map<const clang::CallExpr *, FunctionalNotFnCallSource> VerifiedNotFnCalls;
  std::map<const clang::CallExpr *, FunctionalNotFnReferenceCallSource> VerifiedNotFnReferenceCalls;
  // Published only after independent retained defaults and both query graphs
  // close; selected lifecycle uses its own exact nested source gate.
  std::map<const clang::CallExpr *, FunctionalNotFnNestedCallSource> VerifiedNotFnNestedCalls;
  std::set<const clang::CXXMethodDecl *> NotFnOwnedQuerySources;
  std::set<const clang::CXXMethodDecl *> NotFnReferenceQuerySources;
  std::map<const clang::CXXConstructExpr *, FunctionalNotFnCopySource> VerifiedNotFnCopies;
  std::map<const clang::CXXRecordDecl *, FunctionalNotFnDestructionSource> VerifiedNotFnDestructions;
  std::map<const clang::CXXRecordDecl *, CheckedEmptyBase> EmptyBases;
  std::map<const clang::VarDecl *, const clang::CXXForRangeStmt *> RangeDeclarations;
  std::map<const clang::VarDecl *, LocalDecomposition> Decompositions;
  std::map<const clang::BindingDecl *, const clang::FieldDecl *> DecompositionBindings;
  std::map<unsigned, std::vector<const TemplateUseSource *>> DecompositionTraitSources;
  std::map<const clang::BindingDecl *, DecompositionTupleBinding> DecompositionTupleBindings;
  std::map<const clang::VarDecl *, const clang::BindingDecl *> DecompositionHoldingBindings;
  std::map<const clang::CallExpr *, const clang::BindingDecl *> DecompositionGetBindings;
  std::map<const clang::ArrayInitLoopExpr *, DecompositionArrayCopy> DecompositionArrayCopies;
  std::map<const clang::Expr *, const clang::ArrayInitLoopExpr *> DecompositionArrayNodes;
  std::size_t ExpandedNodes = 0;
  Adapter(State &S, clang::ASTContext &C,
          std::map<const clang::TypeTraitExpr *, OperationTraitSource> &OperationTraits,
          std::map<const clang::CXXMethodDecl *, SpecialMemberSource> &SpecialMembers)
      : S(S), Context(C), Sources(C.getSourceManager()),
        OperationTraits(OperationTraits), SpecialMembers(SpecialMembers) {}
  json::Object loc(clang::SourceLocation L) const;
  void reject(clang::SourceLocation L, llvm::StringRef Construct,
              llvm::StringRef Reason, llvm::StringRef Code = "TR0201");
  std::string name(const clang::NamedDecl *D);
  std::string identity(const clang::NamedDecl *D);
  std::string ownerTU(const clang::NamedDecl *D) const;
  json::Object evidence(const clang::NamedDecl *D, llvm::StringRef Kind);
  void addProjectMetadata();
  std::string type(clang::QualType T, clang::SourceLocation L,
                   bool AllowVoid = false, unsigned Depth = 0);
  bool requireUtilityPair(const clang::CXXRecordDecl *Record,
                          clang::SourceLocation Location,
                          unsigned Depth = 0);
  bool requireUtilityTuple(const clang::CXXRecordDecl *Record,
                           clang::SourceLocation Location, unsigned Depth = 0);
  bool requireFunctionalBindTupleStorage(const FunctionalBindStorage &Storage,
      clang::SourceLocation Location, unsigned Depth = 0);
  std::string functionalBindTupleStorageType(const FunctionalBindStorage &Storage,
      clang::SourceLocation Location);
  std::optional<FunctionalBindNaturalLayout> verifiedFunctionalBindLayout(const clang::CXXRecordDecl *Record);
  std::optional<UtilityTupleRecord> verifiedFunctionalBindTupleLayout(const clang::CXXRecordDecl *Record);
  json::Object zeroFunctionalBindTupleStorage(const FunctionalBindStorage &Storage,
      clang::SourceLocation Location);
  bool requireUtilityArray(const clang::CXXRecordDecl *Record,
                           clang::SourceLocation Location,
                           unsigned Depth = 0);
  bool requireUtilityInitializerList(const clang::CXXRecordDecl *Record,
                                     clang::SourceLocation Location,
                                     unsigned Depth = 0);
  bool requireUtilityStringView(const clang::CXXRecordDecl *Record,
                                clang::SourceLocation Location,
                                unsigned Depth = 0);
  bool requireUtilityString(const clang::CXXRecordDecl *Record,
                            clang::SourceLocation Location,
                            unsigned Depth = 0);
  bool requireUtilityUnorderedMapIterator(const clang::CXXRecordDecl *Record,
      clang::SourceLocation Location, unsigned Depth);
  bool requireUtilityUnorderedMap(const clang::CXXRecordDecl *Record,
      clang::SourceLocation Location, unsigned Depth = 0);
  bool requireAssociativeNode(const clang::CXXRecordDecl *Record,
      clang::SourceLocation Location, unsigned Depth);
  bool requireUtilityBitset(const clang::CXXRecordDecl *Record, clang::SourceLocation Location, unsigned Depth);
  bool requireUtilityForwardList(const clang::CXXRecordDecl *Record, clang::SourceLocation Location, unsigned Depth);
  bool requireUtilityList(const clang::CXXRecordDecl *Record, clang::SourceLocation Location, unsigned Depth);
  bool requireUtilityPriorityQueue(const clang::CXXRecordDecl *Record, clang::SourceLocation Location, unsigned Depth);
  bool requireUtilityDeque(const clang::CXXRecordDecl *Record, clang::SourceLocation Location, unsigned Depth);
  bool requireUtilityValarray(const clang::CXXRecordDecl *Record, clang::SourceLocation Location, unsigned Depth);
  bool requireUtilitySlice(const clang::CXXRecordDecl *Record, clang::SourceLocation Location, unsigned Depth);
  bool requireUtilityGSlice(const clang::CXXRecordDecl *Record, clang::SourceLocation Location, unsigned Depth);
  bool requireUtilityVector(const clang::CXXRecordDecl *Record,
                            clang::SourceLocation Location,
                            unsigned Depth = 0);
  std::string anyStorageType(const clang::CXXRecordDecl *Record);
  std::string variantStorageType(const clang::CXXRecordDecl *Record);
  bool requireUtilityOptional(const clang::CXXRecordDecl *Record,
                              clang::SourceLocation Location,
                              unsigned Depth = 0);
  bool requireUtilityReverseIterator(const clang::CXXRecordDecl *Record,
                                     clang::SourceLocation Location,
                                     unsigned Depth = 0);
  bool requireUtilityWrapIterator(const clang::CXXRecordDecl *Record,
                                  clang::SourceLocation Location,
                                  unsigned Depth = 0);
  bool requireUtilityDefaultDelete(const clang::CXXRecordDecl *Record,
                                   clang::SourceLocation Location,
                                   unsigned Depth = 0);
  bool requireUtilityUniquePtr(const clang::CXXRecordDecl *Record,
                               clang::SourceLocation Location,
                               unsigned Depth = 0);
  bool requireUtilityAllocator(const clang::CXXRecordDecl *Record,
                               clang::SourceLocation Location,
                               unsigned Depth = 0);
  bool requireFunctionalObject(const clang::CXXRecordDecl *Record,
                               clang::SourceLocation Location,
                               unsigned Depth = 0);
  bool requireFunctionalReference(const clang::CXXRecordDecl *Record,
                                  clang::SourceLocation Location,
                                  unsigned Depth = 0);
  std::string functionPointerType(clang::QualType T, clang::SourceLocation L,
                                  unsigned Depth = 0);
  bool typeClassificationValue(const clang::TypeTraitExpr *Query);
  void checkQueryType(clang::QualType T, clang::SourceLocation L,
                      bool AllowIncompleteArrays = false,
                      bool AllowIncompleteRecords = false, unsigned Depth = 0,
                      bool CatStorageMetadata = false);
  void checkTypeOnly(clang::QualType T, clang::SourceLocation L);
  uint64_t arrayTypeQueryValue(const clang::ArrayTypeTraitExpr *Query);
  bool emptyBaseChainShape(const clang::CXXRecordDecl *Record);
  const CheckedEmptyBase *emptyBase(const clang::CXXRecordDecl *Record);
  const CheckedEmptyBase *emptyBaseInitializer(const clang::CXXConstructorDecl *Constructor,
                                               const clang::CXXCtorInitializer *Initializer);
  std::vector<const CheckedEmptyBase *> emptyBaseCast(const clang::CastExpr *Cast);
  bool functionAddressTarget(const clang::FunctionDecl *F, clang::SourceLocation L);
  bool standardPlacementAllocation(const clang::FunctionDecl *F,
                                   bool Array) const;
  const clang::FunctionDecl *allocationFunction(const clang::FunctionDecl *F,
                                               bool Allocate, clang::SourceLocation L,
                                               bool Array, clang::QualType Element,
                                               HeapUse Use = HeapUse::SourceExpression);
  const clang::FunctionDecl *allocatorHeapFunction(bool Allocate,
                                                   clang::QualType Element,
                                                   clang::SourceLocation L,
                                                   bool Array = false,
                                                   HeapUse Use = HeapUse::SDKAllocator);
  const clang::FunctionDecl *
  defaultDeleteFunction(const UtilityDefaultDeleteRecord &Deleter,
                        const clang::CXXDeleteExpr *Delete,
                        clang::SourceLocation L);
  const clang::FunctionDecl *
  uniquePtrDeleteFunction(const UtilityUniquePtrRecord &Owner,
                          clang::SourceLocation L);
  ArrayAllocationLayout arrayAllocationLayout(clang::QualType Object,
      bool UsualDeleteWantsSize, clang::SourceLocation L, bool RecordUse = false);
  ArrayNewInfo arrayNewInfo(const clang::CXXNewExpr *N);
  bool nativeHeapABI() const;
  bool defaultHeapDeclaration(const clang::FunctionDecl *F) const;
  bool defaultHeapFunction(const clang::FunctionDecl *F, bool Allocate,
                           bool Array, clang::QualType Element, HeapUse Use) const;
  void retainDefaultHeapCalls(const json::Array &Body);
  std::string stringHashName(clang::SourceLocation L);
  json::Object lowerStringHash();
  json::Object lowerDefaultHeap(const clang::FunctionDecl *F,
                                const json::Object &Location);
  std::string nativeHeapImport(const clang::FunctionDecl *F, clang::SourceLocation L);
  json::Object functionAddress(const clang::FunctionDecl *F, clang::SourceLocation L);
  std::size_t storageUnits(clang::QualType T, unsigned Depth = 0);
  void chargeExpansion(std::size_t Nodes, clang::SourceLocation L);
  json::Object literal(const llvm::APSInt &Value, llvm::StringRef Type,
                       clang::SourceLocation L);
  json::Object floatingLiteral(const llvm::APFloat &Value,
                               clang::SourceLocation L);
  void checkStringLiteral(const clang::StringLiteral *Literal);
  json::Object stringInitializer(const clang::StringLiteral *Literal);
  json::Object stringObject(const clang::StringLiteral *Literal);
  const clang::VarDecl *staticTemporaryOwner(const clang::MaterializeTemporaryExpr *Temporary) const;
  json::Object staticTemporaryObject(const clang::MaterializeTemporaryExpr *Temporary);
  void checkConstantTemporaryOccurrences(const clang::VarDecl *Owner);
  json::Object dynamicStaticTemporaryObject(const clang::MaterializeTemporaryExpr *Temporary,
                                            const clang::VarDecl *Owner);
  json::Object constantPointer(const clang::APValue &Value, clang::QualType T,
                               clang::SourceLocation L, bool ReferenceBinding = false);
  std::string mapping(const clang::CallExpr *Call);
  json::Object zero(clang::QualType T, clang::SourceLocation L);
  json::Object constant(const clang::APValue &V, clang::QualType T,
                        clang::SourceLocation L);
  bool registerDecomposition(const clang::DecompositionDecl *Declaration);
  const LocalDecomposition *
  decomposition(const clang::VarDecl *Declaration) const;
  const clang::Expr *decompositionBinding(const clang::BindingDecl *Binding) const;
  const DecompositionTupleBinding *tupleDecompositionBinding(const clang::BindingDecl *Binding) const;
  const DecompositionTupleBinding *decompositionHolding(const clang::VarDecl *Variable) const;
  const DecompositionArrayCopy *decompositionArrayCopy(const clang::Stmt *Node) const;
  const clang::FieldDecl *
  recordBindingField(const clang::BindingDecl *Binding) const;
  bool registerRangeFor(const clang::CXXForRangeStmt *Loop);
  const clang::CXXForRangeStmt *rangeForOwner(const clang::VarDecl *Variable) const;
  const clang::VarDecl *temporaryOwner(const clang::MaterializeTemporaryExpr *Temporary);
  json::Object lower(clang::FunctionDecl *Function);
  std::string baseConstructorName(const clang::CXXConstructorDecl *Constructor);
  std::string requireBaseConstructor(const clang::CXXConstructorDecl *Constructor,
                                     clang::SourceLocation Location);
  json::Object lowerBaseConstructor(const clang::CXXConstructorDecl *Constructor);
  json::Object lowerConstructorBody(const clang::CXXConstructorDecl *Constructor);
  json::Object lowerCompleteConstructor(const clang::CXXConstructorDecl *Constructor);
  json::Object lowerStartup(llvm::ArrayRef<const clang::VarDecl *> Objects);
  std::string requireStaticDestruction(llvm::StringRef Global, clang::QualType Type,
                                       clang::SourceLocation Location);
  json::Object lowerStaticDestruction(const StaticDestruction &Object);
  std::string destructionName(const clang::CXXRecordDecl *Record);
  void requireDestruction(const clang::CXXRecordDecl *Record,
                          clang::SourceLocation Location);
  json::Object lowerDestruction(const clang::CXXRecordDecl *Record);
  void run(llvm::ArrayRef<ExplicitFunctionInstantiationSource> Directives = {},
           llvm::ArrayRef<ExplicitStaticDataInstantiationSource> StaticDirectives = {},
           llvm::ArrayRef<TemplateUseSource> TemplateUses = {},
           llvm::ArrayRef<FunctionSpecializationSource> Specializations = {},
           llvm::ArrayRef<VariableTypeSource> VariableTypes = {},
           llvm::ArrayRef<SelectedTemplateCallSource> SelectedCalls = {},
           llvm::ArrayRef<ExplicitMemberClassInstantiationSource> MemberClassDirectives = {},
           llvm::ArrayRef<FriendFunctionSource> FriendFunctions = {},
           llvm::ArrayRef<FriendDeclarationSource> FriendDeclarations = {},
           llvm::ArrayRef<FriendFunctionTemplateSource> FriendTemplates = {},
           llvm::ArrayRef<FunctionTemplateBodySource> TemplateBodies = {},
           llvm::ArrayRef<FriendClassTemplateSource> FriendClasses = {});
};
struct UtilityAssociativeNodeRecord {
  using OwnerStorage = std::variant<UtilityUnorderedTableRecord, UtilityOrderedSetStorage>;
  const clang::CXXRecordDecl *Record, *Specifics;
  OwnerStorage Owner;
  clang::QualType NodeType, PointerType, KeyType, AllocatorType;
  uint64_t NodeBytes;
  bool HasMappedValue;
  const clang::FieldDecl *Pointer, *Allocator;
  uint64_t AllocatorValueOffset, EngagedOffset;
};
std::optional<UtilityAssociativeNodeRecord> associativeNodeRecord(
    const State &S,const clang::SourceManager &SM,const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context,
    const std::function<bool(clang::QualType)> &Complete = {});
enum class AssociativeNodeOperation { Empty, Boolean, Key, Mapped, Allocator, Swap, MoveAssign };
struct AssociativeNodeCall {
  UtilityAssociativeNodeRecord Info;
  AssociativeNodeOperation Operation;
  const clang::Expr *Object;
  unsigned Offset;
};
std::optional<AssociativeNodeCall> associativeNodeCall(
    const State &S,const clang::SourceManager &SM,const clang::CallExpr *Call,
    const clang::ASTContext &Context);
enum class AssociativeNodeConstruction { Default, Move };
std::optional<AssociativeNodeConstruction> associativeNodeConstruction(
    const State &S,const clang::SourceManager &SM,const clang::CXXConstructExpr *Construction,
    const clang::ASTContext &Context);
bool associativeNodeDestructor(const State &S,const clang::SourceManager &SM,
    const clang::CXXDestructorDecl *Destructor,const clang::ASTContext &Context);
struct AssociativeNodeInsertResult {
  const clang::CXXRecordDecl *Record;
  std::optional<UtilityUnorderedMapIteratorRecord> UnorderedIterator;
  UtilityAssociativeNodeRecord Node;
  const clang::FieldDecl *Position,*Inserted,*Handle;
};
std::optional<AssociativeNodeInsertResult> associativeNodeInsertResult(
    const State &S,const clang::SourceManager &SM,const clang::CXXRecordDecl *Record,
    const clang::ASTContext &Context,
    const std::function<bool(clang::QualType)> &Complete = {});
enum class UnorderedNodeTransferKind { ExtractKey,ExtractIterator,Insert,HintInsert };
struct UnorderedNodeTransfer {
  UtilityUnorderedTableRecord Map;
  UtilityAssociativeNodeRecord Node;
  std::optional<UtilityUnorderedMapIteratorRecord> Iterator;
  std::optional<AssociativeNodeInsertResult> Result;
  UnorderedNodeTransferKind Kind;
  unsigned Offset;
};
std::optional<UnorderedNodeTransfer> unorderedNodeTransfer(
    const State &S,const clang::SourceManager &SM,const clang::CallExpr *Call,
    const clang::ASTContext &Context);

struct OrderedNodeExtraction {
  UtilityOrderedSetStorage Tree;
  UtilityAssociativeNodeRecord Node;
  const clang::MemberExpr *Receiver;
  bool ByIterator;
};
std::optional<OrderedNodeExtraction> orderedNodeExtraction(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

struct OrderedNodeInsertion {
  UtilityOrderedSetStorage Tree;
  UtilityAssociativeNodeRecord Node;
  const clang::MemberExpr *Receiver;
  std::optional<AssociativeNodeInsertResult> Result;
  bool Hinted;
};
std::optional<OrderedNodeInsertion> orderedNodeInsertion(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);

bool associativeNodeBaseCast(const State &S, const clang::SourceManager &SM,
    const clang::CastExpr *Cast, const clang::ASTContext &Context);
std::optional<UtilityUnorderedTableRecord> unorderedTableMerge(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UnorderedTableListAssignment {
  UtilityUnorderedTableRecord Table;
  UtilityInitializerListRecord List;
  std::optional<UtilityPairRecord> Pair;
  const clang::Expr *Object;
  unsigned Offset;
  bool RightBeforeLeft;
};
std::optional<UnorderedTableListAssignment> unorderedTableListAssignment(
    const State &S,const clang::SourceManager &SM,const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct AssociativeNodeResultCall {
  AssociativeNodeInsertResult Result;
  const clang::Expr *Object;
  unsigned Offset;
  bool Swap, RightBeforeLeft;
};
std::optional<AssociativeNodeInsertResult> associativeNodeResultConstruction(
    const State &S,const clang::SourceManager &SM,const clang::CXXConstructExpr *C,
    const clang::ASTContext &Context);
std::optional<AssociativeNodeResultCall> associativeNodeResultCall(
    const State &S,const clang::SourceManager &SM,const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UnorderedTableNonmemberCall {
  UtilityUnorderedTableRecord Table;
  bool Swap, NotEqual;
};
std::optional<UnorderedTableNonmemberCall> unorderedTableNonmemberCall(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
enum class UnorderedIteratorTraversalKind { Advance, Distance, Next };
struct UnorderedIteratorTraversalCall {
  UtilityUnorderedMapIteratorRecord Iterator;
  UnorderedIteratorTraversalKind Kind;
};
std::optional<UnorderedIteratorTraversalCall> unorderedIteratorTraversalCall(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
struct UnorderedGenericSwapCall {
  std::optional<UtilityUnorderedTableRecord> Map;
  std::optional<UtilityAssociativeNodeRecord> Node;
  std::optional<UtilityUnorderedMapIteratorRecord> Iterator;
};
std::optional<UnorderedGenericSwapCall> unorderedGenericSwapCall(
    const State &S, const clang::SourceManager &SM, const clang::CallExpr *Call,
    const clang::ASTContext &Context);
} // namespace nct
#endif
