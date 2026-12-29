//===- SuffixArray.h - Repeated integer sequences -------------*- C++ -*-===//
//
// Part of the LLVM Project, under the Apache License v2.0 with LLVM Exceptions.
// See https://llvm.org/LICENSE.txt for license information.
// SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
//
//===----------------------------------------------------------------------===//

#ifndef LLVM_SUPPORT_SUFFIXARRAY_H
#define LLVM_SUPPORT_SUFFIXARRAY_H

#include "llvm/ADT/ArrayRef.h"
#include "llvm/ADT/STLExtras.h"
#include "llvm/ADT/STLFunctionalExtras.h"
#include "llvm/ADT/SmallVector.h"
#include <algorithm>
#include <cassert>
#include <cstddef>
#include <limits>
#include <numeric>
#include <utility>

namespace llvm {
namespace suffix_array_detail {

// SA-IS (Nong, Zhang and Chan). An S suffix sorts before its successor;
// the others are L. Only the S suffixes immediately following an L (LMS)
// need to be sorted recursively. The unique trailing zero is always LMS.
inline void build(ArrayRef<unsigned> Text, unsigned AlphabetSize,
                  MutableArrayRef<unsigned> SA) {
  const unsigned N = Text.size();
  assert(N >= 2 && Text.back() == 0 && SA.size() == N);
  SmallVector<char> IsS(N);
  IsS.back() = true;
  for (unsigned I = N - 1; I > 0; --I)
    IsS[I - 1] = Text[I - 1] == Text[I] ? IsS[I] : Text[I - 1] < Text[I];
  auto IsLMS = [&](unsigned I) { return I && IsS[I] && !IsS[I - 1]; };

  SmallVector<unsigned> LMS;
  SmallVector<unsigned> Bounds(static_cast<size_t>(AlphabetSize) + 1, 0);
  for (unsigned I = 0; I < N; ++I) {
    ++Bounds[Text[I] + 1];
    if (IsLMS(I))
      LMS.push_back(I);
  }
  std::partial_sum(Bounds.begin(), Bounds.end(), Bounds.begin());

  // Seed bucket ends with LMS suffixes, then induce predecessors from
  // left to right for L suffixes and right to left for S suffixes. Zero
  // doubles as an empty slot since suffix zero has no predecessor.
  auto Induce = [&] {
    std::fill(SA.begin(), SA.end(), 0);
    auto Cursor = Bounds;
    for (unsigned P : llvm::reverse(LMS))
      SA[--Cursor[Text[P] + 1]] = P;
    Cursor = Bounds;
    for (unsigned P : SA)
      if (P && !IsS[P - 1])
        SA[Cursor[Text[P - 1]]++] = P - 1;
    Cursor = Bounds;
    for (unsigned P : llvm::reverse(SA))
      if (P && IsS[P - 1])
        SA[--Cursor[Text[P - 1] + 1]] = P - 1;
  };
  Induce();
  if (LMS.size() == 1)
    return;

  // The first induction orders LMS substrings (through the next LMS
  // symbol, inclusive). Assign equal substrings the same name.
  unsigned M = 0;
  for (unsigned P : SA)
    if (IsLMS(P))
      SA[M++] = P;
  assert(M == LMS.size());
  auto Equal = [&](unsigned A, unsigned B) {
    for (unsigned D = 0;; ++D) {
      if (Text[A + D] != Text[B + D] || IsS[A + D] != IsS[B + D])
        return false;
      if (D && IsLMS(A + D))
        return true;
    }
  };

  // LMS positions are never adjacent, so P/2 is a unique slot and the
  // names fit behind the M sorted positions in SA.
  auto Names = SA.drop_front(M);
  unsigned Name = 0;
  for (unsigned I = 0; I < M; ++I) {
    if (I && !Equal(SA[I - 1], SA[I]))
      ++Name;
    Names[SA[I] / 2] = Name;
  }
  if (Name + 1 < M) {
    for (unsigned I = 0; I < M; ++I)
      Names[I] = Names[LMS[I] / 2];
    build(Names.take_front(M), Name + 1, SA.take_front(M));
    for (unsigned &P : SA.take_front(M))
      P = LMS[P];
  }
  std::copy_n(SA.begin(), M, LMS.begin());
  Induce();
}

} // namespace suffix_array_detail

/// Group positions by their longest prefix shared with another suffix.
/// Report groups of at least two positions and length at least two, with
/// longer matches before their prefixes and positions in ascending order.
/// Each position belongs to at most one group, even on highly periodic input.
/// Text uses symbols in [1, AlphabetSize) followed by a single zero.
/// Time and space are linear in Text.size() + AlphabetSize.
inline void forEachRepeatedSubstring(
    ArrayRef<unsigned> Text, unsigned AlphabetSize,
    function_ref<void(unsigned, ArrayRef<unsigned>)> Visit) {
  if (Text.size() < 4)
    return;
  assert(Text.size() <= std::numeric_limits<unsigned>::max());
  assert(Text.back() == 0 && llvm::all_of(Text.drop_back(), [&](unsigned C) {
           return C && C < AlphabetSize;
         }));
  const unsigned N = Text.size();
  SmallVector<unsigned> SA(N);
  suffix_array_detail::build(Text, AlphabetSize, SA);

  // Kasai's algorithm: LCP[I] compares SA[I-1] with SA[I]. Advancing both
  // suffixes loses at most one matching symbol. The sentinel stops every
  // comparison and is the only suffix without a predecessor.
  SmallVector<unsigned> Rank(N), LCP(N, 0);
  for (unsigned I = 0; I < N; ++I)
    Rank[SA[I]] = I;
  for (unsigned I = 0, Len = 0; I < N - 1; ++I) {
    unsigned J = SA[Rank[I] - 1];
    while (Text[I + Len] == Text[J + Len])
      ++Len;
    if (Len >= 2)
      LCP[Rank[I]] = Len;
    if (Len)
      --Len;
  }

  // Each open LCP interval is identified by its first edge. A suffix's
  // longest match is the greater of its two adjacent LCPs. Assign it to
  // the left interval, revising that choice only if the right one is deeper.
  SmallVector<unsigned> Open{0}, Order;
  for (unsigned I = 1; I < N; ++I) {
    while (LCP[Open.back()] > LCP[I])
      Order.push_back(Open.pop_back_val());
    if (LCP[Open.back()] < LCP[I])
      Open.push_back(I);
    Rank[SA[I]] = Open.back();
    if (LCP[I] > LCP[I - 1])
      Rank[SA[I - 1]] = I;
  }
  while (Open.size() > 1)
    Order.push_back(Open.pop_back_val());

  // Reuse SA and Rank as list heads and next links. Prepending in reverse
  // text order gives sorted starts without a comparison sort per group.
  std::fill(SA.begin(), SA.end(), N);
  for (unsigned I = N; I-- > 0;)
    if (unsigned Group = Rank[I])
      Rank[I] = std::exchange(SA[Group], I);

  SmallVector<unsigned> Starts;
  for (unsigned Group : Order) {
    unsigned First = SA[Group];
    if (First == N || Rank[First] == N)
      continue;
    Starts.clear();
    for (unsigned I = First; I != N; I = Rank[I])
      Starts.push_back(I);
    Visit(LCP[Group], Starts);
  }
}

} // namespace llvm

#endif // LLVM_SUPPORT_SUFFIXARRAY_H
