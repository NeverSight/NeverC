#include "llvm/Support/SuffixArray.h"
#include "gtest/gtest.h"

#include <algorithm>
#include <map>
#include <utility>
#include <vector>

namespace {
using Sequence = std::vector<unsigned>;
using Matches = std::vector<std::pair<unsigned, Sequence>>;

Matches findMatches(llvm::ArrayRef<unsigned> Text) {
  unsigned AlphabetSize =
      Text.empty() ? 1 : *std::max_element(Text.begin(), Text.end()) + 1;
  Matches Result;
  llvm::forEachRepeatedSubstring(
      Text, AlphabetSize,
      [&](unsigned Length, llvm::ArrayRef<unsigned> Starts) {
        Result.emplace_back(Length, Starts.vec());
      });
  return Result;
}

TEST(SupportSuffixArrayTest, SkipsEmptyAndSingleSymbolRepeats) {
  EXPECT_TRUE(findMatches({}).empty());
  EXPECT_TRUE(findMatches({0}).empty());
  EXPECT_TRUE(findMatches({1, 1, 0}).empty());
  EXPECT_TRUE(findMatches({1, 2, 1, 3, 1, 0}).empty());
}

TEST(SupportSuffixArrayTest, NestedMatchesUseEachStartOnlyOnce) {
  // The first two occurrences of 1,2 belong to the longer 1,2,3 group.
  // The other two must still match across that nested group.
  const Matches Expected = {{3, {0, 4}}, {2, {8, 11}}, {2, {1, 5}}};
  EXPECT_EQ(findMatches({1, 2, 3, 4, 1, 2, 3, 5, 1, 2, 6, 1, 2, 0}), Expected);
}

TEST(SupportSuffixArrayTest, UniqueSeparatorsStopMatchesAndStartsAreOrdered) {
  const Matches Expected = {{2, {0, 3, 6, 9}}};
  EXPECT_EQ(findMatches({256, 1, 5, 256, 1, 4, 256, 1, 3, 256, 1, 0}),
            Expected);
}

TEST(SupportSuffixArrayTest, DeepOverlappingRunsDoNotEnumerateEveryPrefix) {
  Sequence Text(65536, 1);
  Text.push_back(0);
  const Matches Expected = {{65535, {0, 1}}};
  EXPECT_EQ(findMatches(Text), Expected);
}

// Compute longest matches pairwise, independently of suffix order.
Matches referenceMatches(const Sequence &Text) {
  std::map<Sequence, Sequence> Groups;
  for (unsigned I = 0; I < Text.size(); ++I) {
    unsigned Longest = 0;
    for (unsigned J = 0; J < Text.size(); ++J) {
      if (I == J)
        continue;
      unsigned Len = 0;
      while (I + Len < Text.size() && J + Len < Text.size() &&
             Text[I + Len] == Text[J + Len])
        ++Len;
      Longest = std::max(Longest, Len);
    }
    if (Longest >= 2) {
      auto Begin = Text.begin() + I;
      Groups[Sequence(Begin, Begin + Longest)].push_back(I);
    }
  }
  Matches Result;
  for (const auto &[Prefix, Starts] : Groups)
    if (Starts.size() >= 2)
      Result.emplace_back(Prefix.size(), Starts);
  std::sort(Result.begin(), Result.end());
  return Result;
}

TEST(SupportSuffixArrayTest, ExhaustiveShortInputs) {
  for (unsigned Length = 1, Count = 3; Length <= 8; ++Length, Count *= 3) {
    Sequence Text(Length + 1, 0);
    for (unsigned Code = 0; Code < Count; ++Code) {
      unsigned Value = Code;
      for (unsigned I = 0; I < Length; ++I, Value /= 3)
        Text[I] = Value % 3 + 1;
      auto Actual = findMatches(Text);
      std::sort(Actual.begin(), Actual.end());
      ASSERT_EQ(Actual, referenceMatches(Text)) << testing::PrintToString(Text);
    }
  }
}
} // namespace
