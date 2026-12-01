//===- X86UD0Encoding.h - Exact x86-64 UD0 fetch bytes ---------*- C++ -*-===//
//
// Part of the LLVM Project, under the Apache License v2.0 with LLVM Exceptions.
// See https://llvm.org/LICENSE.txt for license information.
// SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
//
//===----------------------------------------------------------------------===//

#ifndef LLVM_SUPPORT_X86UD0ENCODING_H
#define LLVM_SUPPORT_X86UD0ENCODING_H

#include <array>
#include <cstdint>

namespace llvm::X86 {

/// The last word is zero-padded. A terminal image may end within the address
/// encoding: the processor decides how many of those bytes it must fetch.
inline bool unpackUD0Encoding(uint64_t Size, uint64_t Low, uint64_t High,
                              std::array<uint8_t, 16> &Bytes) {
  if (Size < 2 || Size > 15)
    return false;
  for (unsigned I = 0; I != Bytes.size(); ++I) {
    Bytes[I] = (I < 8 ? Low : High) >> (8 * (I % 8));
    if (I >= Size && Bytes[I])
      return false;
  }

  unsigned Pos = 0;
  while (Pos < Size) {
    uint8_t B = Bytes[Pos];
    if (!(B >= 0x40 && B <= 0x4f) && B != 0x26 && B != 0x2e && B != 0x36 &&
        B != 0x3e && B != 0x64 && B != 0x65 && B != 0x66 && B != 0x67 &&
        B != 0xf0 && B != 0xf2 && B != 0xf3)
      break;
    ++Pos;
  }
  if (Pos < Size && Bytes[Pos] == 0xd5) {
    if (Pos + 2 >= Size || !(Bytes[Pos + 1] & 0x80))
      return false;
    Pos += 2; // REX2.M0 selects opcode map 1.
  } else if (Pos == Size || Bytes[Pos++] != 0x0f)
    return false;
  if (Pos == Size || Bytes[Pos++] != 0xff)
    return false;
  if (Pos == Size)
    return true;

  const unsigned ModRM = Bytes[Pos++], Mod = ModRM >> 6, RM = ModRM & 7;
  if (Mod == 3)
    return Pos == Size;
  unsigned Base = RM;
  if (RM == 4) {
    if (Pos == Size)
      return true;
    Base = Bytes[Pos++] & 7;
  }
  unsigned Disp = 0;
  if (Mod == 1)
    Disp = 1;
  else if (Mod == 2 || (Mod == 0 && Base == 5))
    Disp = 4;
  return Size - Pos <= Disp;
}

} // namespace llvm::X86

#endif // LLVM_SUPPORT_X86UD0ENCODING_H
