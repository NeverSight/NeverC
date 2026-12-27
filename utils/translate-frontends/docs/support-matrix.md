# C++ translation support matrix

On Linux, link generated C23 programs that sample floating-point distributions with `-lm`. Compile native comparison programs and generated programs with `-fno-fast-math -ffp-contract=off`.

Status: experimental built-in C++ implementation of `cpp-core-v1`,
`cpp-core-v2`, `cpp-project-v1`, and `cpp-math-v1`. NeverC statically contains the pinned full
Clang frontend and approved SDK headers. No separate frontend executable,
Clang/LLVM installation or SDK descriptor is needed for translation. Only C++
input translation is implemented; other language adapters remain future work.
The [design](design.md) defines commands, diagnostics, and artifacts.

## Implementation status

| Capability | Evidence/status |
| --- | --- |
| Built-in full-Clang frontend | Private LLVM/Clang 20.1.8 static build, isolated symbols and C ABI, invoked through the current NeverC executable. The separate `utils/translate-prototype/` experiment is historical feasibility evidence. |
| C++ SDK parsing | Core v2 admits the embedded `<type_traits>`, `<cstdint>`, `<limits>`, `<ratio>`, `<cstddef>`, `<utility>`, `<tuple>`, `<array>`, `<initializer_list>`, `<optional>`, `<iterator>`, `<algorithm>`, `<numeric>`, `<new>`, `<memory>`, `<functional>`, `<cstring>`, `<string_view>`, `<string>`, `<vector>` and `<unordered_map>` closures for compile-time aliases and constants, numeric bounds and rational arithmetic, fundamental metadata, byte operations, scalar utilities, scalar or composite pairs and tuples, fixed value arrays, initializer-list views, scalar or composite optional values, pointer and reverse-iterator operations, bounded pointer algorithms, allocation metadata and authenticated memory/functional-header parsing on supported macOS, Linux and Windows targets. String, string-view and arithmetic vector operations have the bounded direct runtime lowerings described below. Runtime standard-library behavior outside those lowerings and all other core headers remain rejected. Math v1 separately admits the approved `<cmath>` union and minimal macOS SDK metadata. See [source provenance](../../../neverc/lib/Translate/Cpp/SDK/README.md). |
| Compile-time `<type_traits>` in `cpp-core-v2` | Exact angle inclusion uses only the pinned libc++/resource VFS. Resolved aliases and integral/enum constants, including `remove_cv_t`, `is_same_v`, construction/destruction traits and `integral_constant::value`, lower to existing core types and literals. Every consumed header path/hash is driver-approved and recorded in IR/manifests; platform roots, quoted/shadow headers, runtime objects/calls and constant storage identity are rejected. Frontend checks cover the six supported target triples; O0/O2 execution requires implementing CI. See the [type-traits contract](cpp-core-v2.md#compile-time-type_traits). |
| Fixed-width `<cstdint>` in `cpp-core-v2` | Exact angle inclusion exposes target-defined fixed, least, fast, pointer and maximum-width aliases plus the standard limit and constant macros. The nine-file standalone libc++/resource closure is authenticated and recorded; `<type_traits>` composes in either include order. Quoted `"cstdint"`, `<stdint.h>`, platform roots and user shadows remain rejected. Frontend checks cover all six supported target triples; O0/O2 execution requires implementing CI. See the [cstdint contract](cpp-core-v2.md#fixed-width-integers-from-cstdint). |
| Numeric bounds from `<limits>` in `cpp-core-v2` | Integral/enum static members and the documented zero-argument `numeric_limits` methods for admitted integer, float and double types fold through pinned Clang into exact scalar literals. The 16-file libc++/resource closure is authenticated on all six target triples. Objects, storage/method identities, object-qualified calls, long double results, quoted/shadow headers and runtime libc++ calls remain rejected. O0/O2 execution requires implementing CI. See the [limits contract](cpp-core-v2.md#numeric-bounds-from-limits). |
| Compile-time rational arithmetic from `<ratio>` in `cpp-core-v2` | Normalized `ratio` types, arithmetic aliases, comparison traits and C++17 `*_v` constants, plus representable standard SI aliases, fold through pinned Clang without runtime storage or calls. The 15-file libc++/resource closure is identical and platform-free on all six targets. Runtime ratio objects, static-member addresses and quoted/shadow headers remain rejected. O0/O2 execution requires implementing CI. See the [ratio contract](cpp-core-v2.md#compile-time-rational-arithmetic-from-ratio). |
| Fundamental metadata and `std::byte` from `<cstddef>` in `cpp-core-v2` | Target `size_t`, `ptrdiff_t` and `nullptr_t` aliases, including exact pinned `std::size_t` function metadata, pinned `NULL`, `max_align_t` size/alignment queries and checked `offsetof` fold through pinned Clang. `std::byte` storage, all standard bitwise/shift operators and `to_integer` lower directly to scalar IR. The 29-file libc++/resource closure is authenticated on all six target triples. Quoted/C-header forms, raw builtins, union/base offsets, forged declarations and standard-function addresses remain rejected. O0/O2 execution requires implementing CI. See the [cstddef contract](cpp-core-v2.md#fundamental-types-and-bytes-from-cstddef). |
| Scalar utilities and pairs from `<utility>` in `cpp-core-v2` | Exact pinned libc++ declarations provide scalar `move`, `forward`, `move_if_noexcept`, `as_const`, `exchange` and `swap`, plus callback-pointer `exchange` with same-type values or const pointer lvalues, matching named functions and `noexcept` function-pointer values, `nullptr` or mutable/const `nullptr_t` lvalues, with checked move/forward and assignment conversions; direct generic `std::swap` of callback pointers with pinned move calls and source-owned records through selected move operations; scalar or recursively composite `pair` construction, assignment, swap, `make_pair` and `get`; recursive comparisons over authenticated arrays and nested pairs; tuple traits; and compile-time integer-sequence metadata. Corresponding comparison leaves use the heterogeneous scalar arithmetic/pointer boundary; source-record comparisons remain rejected. Composite elements may be source-owned trivial standard-layout records, authenticated reference wrappers, admitted arrays or nested pairs, with recursive assignability required for mutation. Direct element-wise pair construction and `make_pair` also admit source-owned nontrivial standard-layout record fields after authenticating the selected member copy or move construction and factory forwarding; a `ref`/`cref` field may accompany one owned field. Same-type whole-pair copy/move validates the defaulted pair constructor, each selected source-owned member constructor and preserved reference bindings. Converting construction from another admitted value or reference pair validates the pinned owned-field projections, forwarding and selected owned-field copy/move constructors; reference destination fields preserve their bindings. Same-type and compatible heterogeneous pair assignment authenticates the pinned field writes and selected source-owned assignment methods, including writes through reference fields; member/free swap of source-owned fields invokes the selected supported move constructor, assignments and temporary destructor. Wrapper value construction and copying preserve the binding; assignment copies bindings without changing referent values. All admitted pair swaps require exact SDK element-swap and nested pair/array dispatch proofs, including trivial leaves and selected source-owned move operations. Wrapper bindings exchange without referent assignment, including pairs with array siblings. User ADL swaps and source specializations remain rejected. Optional swaps containing wrapper-bearing pairs and tuples authenticate their selected engagement and trivial transfer operations. Const wrapper fields remain copyable but not assignable, volatile wrappers stay excluded, and wrapper-valued comparison leaves remain rejected. The authenticated standalone utility closure has 87 files and the array-plus-utility union has 222; neither adds a libc++ runtime dependency on any of the six targets. Reference-valued pairs admit exact compatible direct and same-type copy/move construction plus public field and index/type `get` access while preserving bindings and referent writes; same-type assignment writes through destination referents in field order without rebinding, and all six comparisons read referent values with the existing recursive heterogeneous rules; member/free swap exchanges referent values without rebinding, compatible converting construction binds value/reference pair fields, and heterogeneous assignment converts field values before writing through destination bindings, and `make_pair` unwraps authenticated `ref`/`cref` arguments into reference fields. Mixed one-reference/one-value pairs admit factory or exact direct construction, same-type copy/move and compatible converting construction, public fields, index/type `get`, same-type or compatible heterogeneous assignment, all six recursive comparisons and member/free swap without rebinding. Ordinary value pairs accept heterogeneous construction and assignment from value/reference/mixed pairs with scalar conversions or exact composite copies into independent storage; assignment writes first then second and returns the destination reference. Native-array swap follows the authenticated scalar, enum and pointer leaf boundary, including function-pointer leaves with verified generic element swap; source-record leaves also invoke authenticated nontrivial move operations when selected; function addresses and forged declarations remain rejected; exact `std::minmax` reference results retain their separate algorithm contract. O0/O2 execution and six-target protocol fixtures cover the admitted reference-pair surface. See the [utility contract](cpp-core-v2.md#scalar-utilities-and-pairs-from-utility). |
| Char string/view hashing in `cpp-core-v2` | Exact direct `std::hash<std::string_view>` and `std::hash<std::string>` authenticate their selected SDK closure and hash logical bytes once with 64-bit CityHash and ABI1 intermediate widths. Pure queries need no algorithm runtime helpers. Private calls and source substitutions remain excluded. See the [hash contract](cpp-core-v2.md#string-and-string-view-hashing). |
| Result construction with `std::make_from_tuple` in `cpp-core-v2` | Exact pinned public calls construct admitted scalar or source-record results from authenticated tuple/pair/array inputs, preserving selected conversions, constructor templates, defaults, C++17 final destinations and separate helper/caller cleanup. Signature-only queries retain both exception layers without runtime helpers. Runtime definitions and reference origins require independent completion; unknown or nested reference provenance, base-bearing results, source replacements, private helpers and standalone addresses remain rejected. See the [factory contract](cpp-core-v2.md#make-from-tuple-result-construction). |
| Value tuples from `<tuple>` in `cpp-core-v2` | Exact pinned libc++ `std::tuple<T...>` specializations authenticate the nonempty implementation's private outer field, indexed leaf bases, admitted scalar or recursively composite values and target offsets, or the dedicated empty specialization's zero-field one-byte layout, before flattening into protocol records. Composite elements may be source-owned nonempty trivial standard-layout records, authenticated reference wrappers, admitted arrays or pairs, or nonempty nested tuples; selected source-owned nontrivial record elements are additionally admitted for direct/factory and same-type whole-tuple copy/move construction, `tuple_cat`, and `apply`. Whole-tuple copy/move proves the defaulted libc++ tuple, implementation and leaf constructors and uses each selected element copy/move, preserving scalar values, reference bindings and once-only source evaluation. Default, element-wise, same-type copy/move and per-element converting construction and assignment, pair conversion, `make_tuple`, member/free swap, recursive same-length heterogeneous comparisons, tuple traits and index-based or unique-type `get` lower without a libc++ runtime dependency; composite conversions require the exact unqualified type and mutation requires recursive assignability. Member/free tuple swap proves the SDK implementation, indexed leaf projections and every selected element operation, including nested ordinary pairs with wrapper values. Wrapper bindings exchange without referent assignment; reference elements swap referent values in element order without rebinding, preserving aliasing, self-swap and once-only outer operand evaluation. User ADL swaps and source operation specializations remain rejected. Exact `make_tuple` unwraps authenticated `ref`/`cref` arguments into all-reference or mixed reference/value results; mixed tuples admit exact direct and same-type copy/move construction, compatible converting construction from tuples or pairs with per-element reference binding or value initialization, while ordinary value tuples may copy or convert referent values from all-reference or mixed tuple/pair sources during construction and element-ordered assignment into independent value storage; mixed tuples also admit index/type `get`, same-type or compatible heterogeneous assignment from tuples or pairs, all six recursive comparisons, member/free swap without rebinding, and `apply` through the existing checked callable boundary. Exact `tie` constructs authenticated lvalue-reference tuples, while `forward_as_tuple` preserves checked `T&`/`T&&` value categories and temporary full-expression lifetime; their index/type `get` and named-function or stored-function-pointer `apply` operations preserve aliases and writes to supported bound objects. Reference tuples additionally admit exact compatible direct element, tuple and value-pair conversion construction plus same-type trivial copy/move construction, preserving the stored bindings; same-type assignment writes through destination bindings without rebinding them, heterogeneous tuple or pair assignment converts source values before writing through, recursive comparisons read referent values, and member/free swap exchanges referent values without rebinding. Exact `apply` over admitted tuples, value/reference/mixed pairs and arrays accepts named functions, stored function pointers, source function objects, authenticated standard scalar function objects, exact `reference_wrapper` forms, direct or stored source member pointers, and temporary or stored `mem_fn` wrappers. Array elements also satisfy the existing composite value and callback rules. Mutable and const lvalues, rvalues, empty arrays and nested arrays retain their element cv/ref categories; empty arrays call a nullary callback without accessing storage, and nested array elements may bind admitted array-reference parameters. Parameters admit checked by-value scalar conversions, exact trivial source-record copies, selected nontrivial source-owned array-element copies or moves, and exact lvalue/rvalue references; results admit scalars, void, references and complete source records constructed directly in the caller destination. Const lvalue-reference parameters additionally bind exact-type xvalue elements without copying them or extending temporary lifetimes; mutable lvalue references still require lvalues. By-value SDK callback parameters/results remain excluded. The callable and source object are each evaluated once; exact SDK helper/get declarations, indices, types and forwarding paths are proved before emitting a direct operation, member projection or one call. User tuple-like protocols and SDK specializations remain rejected. Exact `tuple_cat` accepts zero arguments or authenticated scalar or recursively composite tuple/pair/array sources, plus all-reference or mixed-reference tuple/pair sources; it evaluates all sources once before reading their elements, preserves reference bindings and directly constructs the exact concatenated tuple. Comparisons recurse through authenticated arrays, pairs and tuples to heterogeneous scalar leaves; source-record comparisons remain rejected. The 98-file tuple closure, 108-file scalar-pair union and 231-file array-plus-tuple-plus-utility composite union are platform-free on all six targets. Empty-base-optimized composite, long-double and function-pointer value elements remain rejected; nontrivial-record assignment, swap and heterogeneous construction remain outside the admitted tuple surface. O0/O2 execution and six-target protocol fixtures cover layout and operations. See the [tuple contract](cpp-core-v2.md#value-tuples-from-tuple). |
| Fixed value arrays from `<array>` in `cpp-core-v2` | Exact pinned libc++ `std::array<T, N>` declarations retain their fixed field layout and directly lower capacity, forward and reverse pointer iterators, `data`, indexed/front/back access, constant in-range `at`, `fill`, member/free `swap`, all six scalar or recursively nested-array comparisons and index-based `get`. The zero-length partial specialization authenticates libc++'s aligned private byte storage and exposes an inaccessible synthetic `T` carrier with the same target size/alignment; capacity, null iterators, no-op fill/swap, copy/assignment, empty comparisons and nested zero leaves preserve evaluation effects without reading that carrier. Elements may also be source-owned standard-layout records with nontrivial construction or destruction, or nested admitted arrays; aggregate initialization and selected trivial copy/move construction and assignment preserve value semantics. Defaulted nontrivial array copy/move construction on source-owned record elements authenticates Clang's single-field indexed initializer and calls the selected one-reference element constructor in order, evaluating the source array once and preserving reverse element destruction. Defaulted nontrivial array copy/move assignment on source-owned record elements authenticates Clang's indexed loop and calls the selected element assignment in order, preserving self-assignment and the returned array reference. Member `fill` on source-owned record elements authenticates the pinned fill chain and selected copy assignment, preserving bound-source aliases across element writes. Member/free swap authenticates the selected SDK data projections, range loop, iterator adapters, return-pair construction and leaf swaps; source-owned nontrivial leaves invoke their selected move constructor and assignments and destroy each temporary; source ADL swaps and specializations are rejected. Empty arrays instantiate no element swap while retaining source checks and operand evaluation. Authenticated arrays, including zero-length and nested arrays, bind reference/mixed tuple and pair fields through direct construction, `tie`, `forward_as_tuple` and `ref`/`cref` factory unwrapping; access, assignment, swap and `tuple_cat` preserve bindings. Exact array-reference parameters and results compose with checked `apply`, `invoke`, direct reference-wrapper, native member-pointer and `mem_fn` calls while retaining source-owned callable checks, qualification, evaluation and temporary lifetime. Arrays may also supply `apply`'s element pack, including mutable/const/rvalue, empty and nested sources, subject to the existing composite element and callback boundary and exact SDK `get` proof. Nonempty arrays of source-owned nontrivial standard-layout records pass elements to compatible lvalue, const-lvalue and rvalue reference callbacks without copying, or to exact by-value callbacks through their selected source-owned copy/move constructor and ordinary parameter destruction. Named functions, source-owned function objects, `ref`/`cref` wrappers, member functions and `mem_fn` adapters follow this checked path; nonempty `tuple_cat` copies of these elements use selected source-owned constructors. Empty arrays with source-owned nontrivial record elements contribute no element to `apply` or `tuple_cat`; their layout and source remain checked and operand/callback effects remain once-only. By-value SDK callback parameters/results, volatile elements, user array specializations and unproved whole-array construction or assignment forms remain rejected. Authenticated layout supplies type-query evidence for direct classifications, reference binding, source-owned call results and exact admitted array `get` calls. Aggregate local initializers and array temporaries retain recursive element destruction source, including nontrivial source-owned destructors, reverse nested element order, zero extents and checked potentially throwing trivial destructors; constant `get` results can supply dimensions without executing query operands. Written template arguments and caller expressions remain checked; other SDK callees, constructor and nothrow-destruction roots, and enum-source proofs remain separate. The authenticated 217-file libc++/resource closure is platform-free and adds no runtime libc++ dependency on all six supported targets. Zero-array element access, record comparisons and dynamic or out-of-range `at` remain rejected. O0/O2 execution requires implementing CI. See the [array contract](cpp-core-v2.md#fixed-value-arrays-from-array). |
| Initializer-list views from `<initializer_list>` in `cpp-core-v2` | Exact pinned libc++ `std::initializer_list<T>` specializations retain their checked `const T *` plus `size_t` layout. Braced backing arrays use existing automatic, full-expression and static lifetime rules, including ordered initialization, nontrivial source-record destruction and nested lists. Default, copy/move and assignment operations, member/free `begin` and `end`, `size`, and the matching `<iterator>` range-access overloads lower without a libc++ runtime dependency. The authenticated 10-file closure is identical and platform-free on all six targets. Volatile, incomplete, reference and function elements, function addresses, quoted headers and forged declarations remain rejected. O0/O2 fixtures cover local, temporary, global, nested and nontrivial-element lifetimes. See the [initializer-list contract](cpp-core-v2.md#initializer-list-views-from-initializer_list). |
| Value optionals from `<optional>` in `cpp-core-v2` | Exact pinned libc++ `std::optional<T>` specializations retain an authenticated private base and union layout exposed as a synthetic value-plus-engagement record. Elements may be admitted scalars, source-owned trivial standard-layout records, arrays, pairs or tuples, recursively and with optional top-level `const`. Default, `nullopt`, direct, zero/single-value `in_place`, copy/move and converting construction; copy/move, converting, value and `nullopt` assignment; `has_value`, contextual bool, dereference, implicit or explicit arrow, `reset`, single-value `emplace`, `value_or`, member/free `swap` and zero/single-value `make_optional` lower without libc++. Composite conversion requires exact unqualified types and mutation requires recursive assignability. Member/free swap authenticates all four engagement combinations: exact value swap when both are engaged, no value access when both are empty, and the selected trivial construction, forwarding and reset when one is engaged. Nested wrapper pairs and tuples are supported; user ADL swaps and source operation specializations remain rejected. Operands are evaluated once and self-swap preserves values and bindings. All six value comparisons recurse through authenticated arrays, pairs and tuples to the scalar arithmetic/pointer leaf boundary, while `nullopt` comparisons work for every admitted element; exact matching source-owned trivial record values also call a unique selected Boolean operator for each of the six comparison forms, including optional-versus-record operands in either order with the record argument evaluated once and kept at its original address. The standalone 136-file closure and 253-file array-plus-tuple-plus-utility-plus-optional union are identical and platform-free on all six targets. References, volatile, `long double`, function pointers, nontrivial destruction, throwing `value`, initializer-list emplacement and unrelated in-place tags stay rejected. O0/O2 execution and six-target protocol fixtures cover layout, operations and negative boundaries. See the [optional contract](cpp-core-v2.md#value-optionals-from-optional). |
| Pointer iterator operations from `<iterator>` in `cpp-core-v2` | The exact pinned public header exposes pointer `iterator_traits`, native/admitted-array range access, pointer `advance`, `distance`, `next` and `prev`, and authenticated raw-pointer and admitted string/vector `__wrap_iter` reverse-iterator construction, access, movement, offsets, differences and comparisons. Authenticated forward `__wrap_iter` values also admit implicit trivial copy/move assignment, preserving the returned destination reference and capturing the right iterator before a self-assignment. Those authenticated wrappers also support `advance`, `distance`, `next` and `prev` through checked pointer movement and retain the exact wrapped result type. The 171 consumed libc++/resource files are identical on all six targets and add no platform or runtime dependency. Custom and function-pointer iterators remain rejected; four stream-iterator headers stay disabled until their I/O header closure and runtime operations are admitted. See the [iterator contract](cpp-core-v2.md#iterator-metadata-from-iterator). |
| Pointer and wrapped iterator algorithms from `<algorithm>` in `cpp-core-v2` | The exact pinned public header and its 369-file libc++/resource closure are identical and platform-free on all six targets. Scalar-pointer `copy`, `copy_n`, `move`, `copy_backward`, `move_backward`, `fill`, `fill_n`, `iter_swap`, `swap_ranges`, `reverse`, `reverse_copy`, `rotate` and `rotate_copy` calls lower to pointer loops without a libc++ runtime call; copy, move, reverse-copy and rotate-copy outputs and fill values accept checked direct scalar conversions, while `iter_swap`, `swap_ranges`, `reverse` and `rotate` retain their same-element boundary. The exact `copy`, `copy_n`, three-iterator `move`, `copy_backward`, `move_backward` and `reverse_copy` forms also admit authenticated `std::__wrap_iter<T*>` scalar inputs or outputs, including mixed wrapped/raw ranges; `fill_n`, `swap_ranges` and `iter_swap` admit writable wrapped iterators under the existing conversion or same-element rules, and returned output positions are wrapped into the pinned iterator type. Built-in equality elements, including enums without a source `operator==`, additionally admit `find`, `count`, three- and four-iterator `equal`, `adjacent_find`, `remove`, `remove_copy`, `replace`, `replace_copy`, `unique`, `unique_copy`, `search`, `find_end`, `find_first_of`, `search_n`, three- or four-iterator `mismatch` and three- or four-iterator `is_permutation`; `find`, `count`, `remove`, `remove_copy` and default `search_n` accept a heterogeneous scalar value through a checked equality common type; `find` and `count` also accept authenticated mutable or const `std::__wrap_iter<T*>` scalar ranges, including admitted vector and string iterators, returning a wrapped match or the target pointer-difference count; exact source-owned trivial record elements additionally work in raw-pointer and wrapped ranges through one uniquely selected const member, hidden-friend, or enclosing-namespace free Boolean equality operator, preserving the value argument reference; three- and four-iterator `equal` also accepts those wrapped ranges on either side, including a mixed wrapped/pointer comparison and checked function-pointer predicate forms; its default forms additionally compare exact source-owned trivial record ranges through a uniquely selected Boolean equality operator without copying elements; three- and four-iterator `mismatch` accepts the same independent wrapped or pointer ranges and returns each position in an authenticated iterator pair, including exact source-owned trivial record ranges under a uniquely selected Boolean equality operator; checked function-pointer predicate `equal` and `mismatch` additionally accept two independently typed exact trivial source-record ranges through matching `const Record&` parameters, preserving original element addresses and each mismatch result position, with bounded `equal` checking range lengths before callback invocation; default `adjacent_find` also accepts authenticated wrapped scalar ranges and exact source-owned trivial record ranges through that selected Boolean equality operator, returning the original iterator form; checked function-pointer predicate `adjacent_find` also accepts those authenticated wrapped scalar ranges and returns the matching wrapped iterator; it also accepts exact trivial source-record raw or wrapped ranges through a checked `bool(const Record&, const Record&)` callback and preserves original adjacent element addresses; default and checked function-pointer `unique` and `unique_copy` accept authenticated writable wrapped scalar ranges, with mixed raw or wrapped input and writable output ranges for `unique_copy`, and return the matching iterator type; their checked predicate forms also accept exact trivial source-record raw or wrapped ranges through `bool(const Record&, const Record&)`, with writable input or same-type output and original comparison addresses; checked function-pointer predicate `search`, `find_end`, `find_first_of`, `search_n` and both `is_permutation` forms also accept authenticated wrapped scalar ranges with their checked by-value callback conversions; default `search_n` likewise admits wrapped scalar and exact source-owned trivial record ranges, retaining the value reference and wrapping the result; its checked predicate form also accepts exact trivial source-record raw or wrapped ranges and an exact const record value through `bool(const Record&, const Record&)`, retaining original element and live value references; default `search`, `find_end` and `find_first_of` additionally accept independent raw-pointer or authenticated wrapped ranges of the same exact source-owned trivial record type with that selected Boolean equality operator, and wrapped scalar ranges through the checked common equality type, returning the original first-range iterator form; checked predicate `search`, `find_end` and `find_first_of` additionally accept independently typed exact trivial source-record ranges through matching `const Record&` callback parameters, preserving original element addresses and the first-range iterator form; default three- and four-iterator `is_permutation` also accepts independent raw or authenticated wrapped scalar ranges, and exact same-type trivial source-record ranges through the selected Boolean equality operator while retaining source element addresses; its checked predicate forms also accept those same-type record ranges through an exact `bool(const Record&, const Record&)` function pointer, including mixed raw/wrapped inputs, retaining source addresses and bounded length checks; `fill` and `reverse` accept writable wrapped scalar ranges with their existing conversion and empty-range rules; `iter_swap`, `swap_ranges` and `reverse` additionally accept writable raw or authenticated wrapped ranges of exact source-owned trivial records without a comparison operator, swapping complete values and preserving returned iterator form; `rotate` admits the same writable record ranges and authenticated wrapped scalar ranges, moving complete values and returning the original iterator form; `rotate_copy` accepts independent raw or authenticated wrapped scalar inputs and writable outputs with checked direct conversion and output iterator results; it also copies complete values from const or mutable raw/wrapped ranges of one exact source-owned trivial record type into writable outputs of that type, without a comparison operator; `reverse_copy` shares that record boundary and preserves the raw or wrapped output iterator form; `copy`, three-iterator `move`, `copy_backward` and `move_backward` likewise transfer complete values of the same trivial source-record type across raw or wrapped inputs and writable outputs, retaining the output iterator form; `copy_n` accepts those record ranges with an admitted integral count and preserves a zero-count output position; `fill` and `fill_n` also accept authenticated writable wrapped ranges of exact trivial source records and an exact live const record value, returning the wrapped counted endpoint; default `unique` and `unique_copy` accept exact trivial source-record raw or wrapped ranges with one selected Boolean equality operator, require writable input or same-type output respectively, preserve complete first values and return the original iterator form; `replace` and `replace_copy` also accept a heterogeneous old/new value whose new value converts directly to the destination. Value-based `remove`, `remove_copy`, `replace` and `replace_copy` also accept authenticated wrapped scalar ranges with the same equality, writable-destination and direct-conversion checks, including mixed raw/wrapped copy ranges and wrapped iterator results. Those four value-based forms also admit exact trivial source-record raw or wrapped ranges with one selected Boolean equality operator, exact live const record value references and writable same-type destinations for mutations or copy outputs. Copy-producing forms accept checked direct scalar output conversions. Built-in arithmetic elements, enums without a source `operator<`, and complete non-function object pointers admit default-order `min`, `max`, `clamp`, `minmax`, `min_element`, `max_element`, `minmax_element`, `lower_bound`, `upper_bound`, `equal_range`, `binary_search`, `is_sorted`, `is_sorted_until`, `is_heap`, `is_heap_until`, `make_heap`, `push_heap`, `pop_heap`, `sort_heap`, `sort`, `stable_sort`, `inplace_merge`, `partial_sort`, `partial_sort_copy`, `nth_element`, `next_permutation`, `prev_permutation`, `lexicographical_compare`, `includes`, `merge`, `set_union`, `set_intersection`, `set_difference` and `set_symmetric_difference`. The default two-range equality and ordered forms accept heterogeneous scalar elements through checked common comparison types; ordered bound queries accept a heterogeneous scalar value through a checked ordered common type. Default `lexicographical_compare` and `includes` also accept independent raw or authenticated wrapped scalar ranges and exact same-type trivial source-record ranges with a uniquely selected Boolean less-than operator, preserving original element addresses in both comparison directions. Their scalar comparator forms admit those independent raw or authenticated wrapped scalar ranges through checked Boolean function pointers or standard comparison objects, proving both comparison directions. Their checked comparator forms additionally accept exact same-type trivial source-record ranges through `bool(const Record&, const Record&)`, including mixed raw/wrapped iterators, retaining original element references in both directions without requiring `operator<`. Default `merge` and the four ordered `set_*` algorithms accept independent raw or authenticated wrapped ranges of the same exact trivial source-record type and a writable destination of that type, copying complete values and returning the original output iterator form; their checked comparator forms also accept those same-type record ranges through `bool(const Record&, const Record&)`, comparing original inputs in both directions and writing complete values to exact writable raw or wrapped outputs. Their default scalar forms and default scalar `partial_sort_copy` also accept independent authenticated wrapped or raw input and output ranges under checked common ordering and direct output conversion rules, returning the original output iterator form. Their scalar comparator overloads accept those ranges through checked Boolean function pointers or standard comparison objects after proving both input comparison directions, and both input-to-output and output-heap comparisons for `partial_sort_copy`. Default `is_sorted` and `is_sorted_until` likewise accept exact trivial source-record raw or authenticated wrapped ranges with that selected Boolean less-than operator; the latter returns the original iterator form at the first inversion. Their checked comparator forms also accept those record ranges through `bool(const Record&, const Record&)`, preserving original element addresses and the iterator result without requiring `operator<`. Default `min_element`, `max_element` and `minmax_element` also accept those exact source-record ranges, retain original element addresses and return original raw or wrapped positions with standard first-minimum and last-maximum tie rules. Their checked comparator forms additionally accept exact trivial source-record raw or wrapped ranges through `bool(const Record&, const Record&)`, preserving those addresses, iterator forms and tie rules without requiring `operator<`. `max_element` also accepts a source-owned, standard-layout, trivially copyable object with one checked Boolean `operator()` on exact const record references or admitted scalar parameters, after authenticating the pinned public and internal call chain; it evaluates the object once and retains original iterator results. Default `is_heap` and `is_heap_until` likewise accept exact source-record raw or authenticated wrapped ranges, compare original parent/child elements and return the original first-violation iterator form. Their checked comparator forms also accept those exact record ranges through `bool(const Record&, const Record&)`, retaining original parent/child addresses and the first-violation position. Default direct `min`, `max`, `clamp` and `minmax` additionally accept exact trivial source records with that selected Boolean less-than operator, preserving original comparison referents and returned reference identity. Their checked comparator forms also accept exact trivial source records through `bool(const Record&, const Record&)`, preserving original comparison referents and returned reference identity without requiring `operator<`. Source-owned standard-layout, trivially copyable function objects with a checked `bool operator()(const Record&, const Record&)` also work for these direct extrema, with once-only object evaluation and original record references. Default `lower_bound`, `upper_bound`, `binary_search` and `equal_range` also accept exact same-type trivial source-record keys and raw or authenticated wrapped ranges, preserving original key/element addresses and bound iterator forms. Their checked comparator forms also accept an exact `bool(const Record&, const Record&)` function pointer, preserving original key/element addresses and raw or wrapped iterator results without requiring `operator<`. Source-owned standard-layout function objects with trivial copying/destruction and an exact selected non-template `bool(scalar)` call operator additionally support `find_if`, `find_if_not`, `none_of`, `all_of`, `any_of`, `count_if`, `replace_if`, `replace_copy_if`, `remove_copy_if`, `copy_if`, `is_partitioned`, `partition_copy` and `remove_if`; each algorithm owns one final predicate parameter object, preserves mutable state and lvalue receiver selection, and retains complete source-definition checks. Concrete source class-template predicates (primary, partial and full class specializations) retain their checked arguments and distinct receiver/method identities when the selected non-template call operator is defined in-class; namespace primary templates also admit out-of-line operators with independently checked original declarations/definitions, direct bool/scalar-or-type-parameter signatures, direct outer parameter qualifiers and absent or plain noexcept specifications. More elaborate out-of-line signatures and specialization origins still require source proof; generic operation traits retain their separate restrictions. Reference-taking helpers, internal invoke and identity projection are authenticated without extra predicate copies, and count results retain the target pointer-difference type. `copy_if` and `remove_copy_if` authenticate conditional copying and iterator increments, reread each retained element after the predicate, and accept checked scalar output conversions. `copy_if` additionally authenticates its reference-taking helper, invoke/projection chain, returned pointer pair and exact `make_pair`/`move`/`forward`/field projection dependencies. `is_partitioned` authenticates both scans and selected calls on one receiver, tests the first false element once, and stops at the first later true result. `partition_copy` authenticates independent true/false scalar output conversions, conditional stores, increments and the returned pointer pair construction, including supported structured bindings. `remove_if` authenticates the reference-parameter `find_if` helper, subsequent predicate scan and scalar move stores, retaining predicate state across both phases and avoiding assignments to the retained prefix. Replacement algorithms authenticate conditional stores, preserve a live replacement reference and its alias effects, and check both input-to-output and replacement-to-output scalar conversions. These exact source-object calls also support result/type queries once their SDK specialization is instantiated, retaining source operator, argument and template-source dependencies without evaluating query operands; query-only bodies remain lazy. The pinned `std::ptrdiff_t` alias supplies checked target metadata. Checked unary boolean function-pointer predicates with directly convertible by-value scalar parameters admit `find_if`, `find_if_not`, `count_if`, `all_of`, `any_of`, `none_of`, `copy_if`, `remove_if`, `remove_copy_if`, `replace_if`, `replace_copy_if`, `is_partitioned`, `partition`, `stable_partition`, `partition_copy` and `partition_point`; their copy-producing forms and predicate replacement values accept checked direct scalar output conversions. The six unary predicate queries also accept authenticated mutable or const wrapped scalar ranges and preserve wrapped find result positions. They also admit raw or authenticated wrapped ranges of exact trivial source records for checked Boolean function pointers taking one exact const record reference, retaining original element addresses and query stopping behavior; by-value record callbacks remain rejected. The five predicate copy, remove and replace forms use that const-reference record callback as well, transfer complete values to writable same-type raw or wrapped destinations, and retain live exact replacement references. `for_each` and `for_each_n` likewise admit exact trivial source-record raw or wrapped ranges through checked mutable or const record-reference function pointers, preserving original element addresses, function-pointer or iterator results, and nonpositive counted behavior. `is_partitioned`, `partition_point`, `partition`, `stable_partition` and `partition_copy` likewise admit exact trivial source-record raw or wrapped ranges under checked const-reference Boolean function pointers; mutations move complete records, stable partition retains order, and copying returns independently wrapped or raw writable same-type output positions. Checked binary boolean function-pointer predicates with directly convertible by-value scalar parameters additionally admit `adjacent_find`, three- and four-iterator `equal`, three- and four-iterator `mismatch`, three- and four-iterator `is_permutation`, `unique`, `unique_copy`, `search`, `find_end`, `find_first_of` and `search_n`; the two-range scans and `search_n` value retain their independent heterogeneous scalar source types, and `unique_copy` accepts a checked direct scalar output conversion. Checked scalar function-pointer comparators with directly convertible by-value scalar parameters admit `min_element`, `max_element`, `lower_bound`, `upper_bound`, `equal_range`, `binary_search`, `is_sorted`, `is_sorted_until`, `min`, `max`, `clamp`, `minmax`, `minmax_element`, `lexicographical_compare`, `includes`, `merge`, `set_union`, `set_intersection`, `set_difference`, `set_symmetric_difference`, `is_heap`, `is_heap_until`, `make_heap`, `push_heap`, `pop_heap`, `sort_heap`, `sort`, `stable_sort`, `inplace_merge`, `partial_sort`, `partial_sort_copy`, `nth_element`, `next_permutation` and `prev_permutation`. The scalar-reference `min`, `max`, `minmax` and `clamp` comparator overloads also accept authenticated typed or transparent empty standard `<functional>` objects with selected binary boolean arithmetic operations; their exact instantiated algorithm and operator bodies are proved, the object is evaluated once, and source specializations remain rejected. These four direct algorithms also admit source-owned standard-layout, trivially copyable comparison objects with a checked Boolean `operator()` accepting directly convertible scalar operands by value or exact const scalar references; the algorithm receives one object copy, retains result reference identity, and passes original bound operands to reference parameters. The six heap algorithms and `sort` also admit authenticated typed or transparent empty standard scalar comparison objects; `sort` additionally admits those objects for complete object-pointer elements. The selected instantiated operator body is proved, the object is evaluated once, and comparisons lower without a libc++ call. `sort` also admits authenticated mutable `std::__wrap_iter<T*>` ranges, including scalar `std::vector<T>` iterators, with default ordering, checked function-pointer comparators or those standard comparison objects; the wrapped pointers feed the same heap sorting lowering. Default `sort` additionally admits writable raw-pointer or authenticated wrapped ranges of exact trivial source records with one uniquely selected const member, hidden-friend, or enclosing-namespace free Boolean `operator<`, comparing current range elements and swapping complete values. Its checked comparator form also accepts those writable record ranges through `bool(const Record&, const Record&)` without requiring `operator<`. Default `make_heap`, `push_heap`, `pop_heap` and `sort_heap` admit the same writable source-record ranges and selected comparison; their checked comparator forms also accept those records through `bool(const Record&, const Record&)`, comparing current elements and moving complete values without requiring `operator<`. These four heap mutations also admit authenticated writable wrapped scalar ranges under their existing default or checked comparator forms. Default `next_permutation` and `prev_permutation` admit the same writable source-record ranges; their checked comparator forms also accept those records through `bool(const Record&, const Record&)`, comparing current elements and swapping complete values without requiring `operator<`. Authenticated writable wrapped scalar ranges retain default and checked comparator forms. Default `partial_sort` admits writable raw or authenticated wrapped ranges of those trivial source records with the selected ordering; its checked comparator form also accepts those records through `bool(const Record&, const Record&)`, comparing current elements and moving complete values without requiring `operator<`. Writable wrapped scalar ranges retain default and checked comparator forms. Default `partial_sort_copy` admits raw or authenticated wrapped input and writable output ranges of the same exact trivial source-record type, copying complete values and returning the original output iterator form; its checked comparator form also accepts those same-type record ranges through `bool(const Record&, const Record&)`, comparing current input and output lvalues and copying complete values without requiring `operator<`. Default `nth_element` admits the same writable source-record ranges through a retained trivial pivot and three-way partition; its checked comparator form also accepts those records through `bool(const Record&, const Record&)`, including comparisons with the retained pivot. Writable wrapped scalars retain their comparator forms. Default `stable_sort` and `inplace_merge` admit those writable source-record ranges through a stable merge that compares original element lvalues and moves complete values; their checked comparator forms also accept those records through `bool(const Record&, const Record&)`, preserving stable ordering without requiring `operator<`. Authenticated writable wrapped scalar ranges retain default and checked comparator forms. The `min_element`, `max_element`, `minmax_element`, `lower_bound`, `upper_bound`, `equal_range`, `binary_search`, `is_sorted`, `is_sorted_until`, `is_heap` and `is_heap_until` queries also admit authenticated scalar `std::__wrap_iter<T*>` ranges, retaining default, function-pointer and admitted standard comparator boundaries and wrapping returned iterator positions, including both positions in authenticated pair results. The `stable_sort` and `inplace_merge` comparator overloads admit the same objects on arithmetic scalars through their checked stable merge lowering. The `partial_sort`, `partial_sort_copy` and `nth_element` comparator overloads admit them through checked heap or partition lowering; `partial_sort_copy` authenticates both input/output and output/output selected operations. The `is_sorted`, `is_sorted_until`, `next_permutation` and `prev_permutation` comparator overloads admit the same standard objects on arithmetic scalar ranges with once-only object evaluation. The `lower_bound`, `upper_bound`, `binary_search` and `equal_range` comparator overloads admit them for arithmetic element/value pairs, proving each comparison direction used by the selected algorithm. The `min_element`, `max_element`, `minmax_element`, `lexicographical_compare`, `includes`, `merge` and four ordered set algorithms also admit these objects on arithmetic scalar ranges, proving both selected comparison directions for heterogeneous two-range inputs and lowering comparisons without a libc++ call. Checked function-pointer callbacks with directly convertible by-value scalar parameters also admit `for_each`, `for_each_n`, unary and binary `transform`; transform and zero-parameter generator results may directly convert to their writable output scalar. Unary and binary `transform` additionally accept independently typed exact trivial source-record raw or authenticated wrapped inputs with checked matching `const Record&` callback parameters, exact output-record by-value results and writable raw or wrapped outputs, preserving the output iterator form and original input addresses. Those record inputs may also project through a checked scalar callback result directly convertible to a writable raw or wrapped scalar output. Binary `transform` further accepts one scalar and one exact trivial source-record input in either order, with a checked scalar by-value parameter and exact const record reference, returning a checked scalar or exact output record to a writable raw or wrapped destination. The function-pointer `for_each` and `for_each_n` forms also accept authenticated mutable or const wrapped scalar inputs; `for_each_n` preserves the wrapped result type. Checked function-pointer `copy_if`, `remove_copy_if`, `remove_if`, `replace_if` and `replace_copy_if` also admit authenticated wrapped scalar ranges, with writable destinations, checked direct conversions, mixed raw/wrapped copy ranges and wrapped output or logical-end results. Checked function-pointer `is_partitioned`, `partition_point`, `partition`, `stable_partition` and `partition_copy` likewise accept authenticated wrapped scalar ranges; the pair-returning copy form wraps either output independently under its writable conversion check. Function-pointer unary and binary `transform` accept independent raw or authenticated wrapped scalar inputs and writable outputs with checked callback and destination conversions, retaining the output iterator type. These scalar input forms also admit exact trivial source-record writable raw or wrapped outputs when the callback returns the exact output record by value. Function-pointer `generate` and `generate_n` also accept writable authenticated wrapped scalar outputs, with `generate_n` preserving the wrapped result type. Both forms also accept writable raw or authenticated wrapped exact trivial source-record ranges with checked nullary callbacks returning the same record by value; `generate_n` preserves the raw or wrapped result type, including for non-positive counts. Single-range comparator forms retain one element type. Ordered bound queries accept an independent scalar value in each comparison direction they use, while the two-range lexicographical, inclusion and ordered-output forms accept independent scalar element types. Predicate mutation destinations must be writable; ordered outputs accept checked direct scalar conversions from both input elements; `copy_n`, `fill_n` and `search_n` admit integral and non-scoped enum counts through 64 promoted bits. `mismatch`, `equal_range` and `minmax_element` return authenticated scalar-pointer pairs, while `minmax` returns its exact authenticated pair of const references. Raw-pointer `fill` and `fill_n` also accept source-owned standard-layout records after proving the pinned fill chain, pointer iterator category and selected copy assignment, preserving bound-source aliases across element writes. Source enum comparison overloads, undocumented heterogeneous values and predicates, other record operations and custom iterators remain rejected. Direct `shuffle` and `sample` accept raw-pointer or authenticated wrapped scalar ranges (including admitted vector/string iterators and independent mixed sample inputs/outputs, returning the original output iterator type) and a checked source-owned unsigned generator by reference, preserving the pinned libc++ rejection draws, generator state and stable sample order. Their distribution/helper/trait closure rejects source replacements; Authenticated standard engines described below are also admitted; other `<random>` facilities, custom iterators and record elements remain outside this subset. See the [algorithm contract](cpp-core-v2.md#algorithm-header-from-algorithm). |
| Standard engines from `<random>` in `cpp-core-v2` | Authenticated `linear_congruential_engine` and `mersenne_twister_engine` instances with supported unsigned results through 64 bits, including `minstd_rand0`, `minstd_rand`, `default_random_engine`, `mt19937` and `mt19937_64`. Default/scalar-seed construction, copies, assignment, `seed`, generation, `discard`, `min`/`max`, equality and use with admitted raw/wrapped `shuffle`/`sample` retain LLVM 20 state and the target layout. Selected SDK replacements are rejected. `subtract_with_carry_engine`, `discard_block_engine`, `independent_bits_engine` and `shuffle_order_engine` also support checked nested bases, base construction and `base()`. `seed_seq` supports integral list/raw/wrapped construction, `size`, `param`, unsigned 32/64-bit generation and checked-engine seeding, with selected vector growth/destruction. Zero-modulus LCG seed-sequence seeding is rejected because the pinned SDK divides by zero. Source-defined seed sequences, other distributions, serialization and `random_device` need separate support. See the [engine contract](cpp-core-v2.md#standard-random-engines-from-random). |
| Piecewise constant distributions from `<random>` in `cpp-core-v2` | Pinned float/double default and raw/wrapped arithmetic boundary/weight ranges, parameters, copy and source-preserving rvalue construction, assignment, intervals/densities/bounds, parameter get/set, equality, reset and both sample forms retain three-vector ownership, exact normalization/cumulative areas, strict FP, reserve order and source allocation/release. Fewer than two boundaries select the unit interval without weight reads. Count/list callback constructors retain checked arithmetic value/reference function pointers and source standard-layout function objects, selected copies/default temporaries/destruction, exact midpoint promotions and reference conversions. Zero counts call once; lists with fewer than two boundaries do not call. Long double and serialization remain separate work. |
| Piecewise linear distributions from `<random>` in `cpp-core-v2` | `piecewise_linear_distribution<float/double>` and `param_type` also retain default/range/count/list construction, arithmetic value/reference callbacks and admitted source function objects, copy-on-move ownership, assignment, vector queries, parameters, equality, reset and both sampling forms. Linear callbacks visit actual stored boundary lvalues, including matching reference identity; a zero count visits both endpoints, while lists with fewer than two boundaries do not call. Endpoint densities, trapezoidal normalization, cumulative areas and inverse sampling preserve the pinned operation order and strict float/double rounding. Sampling admits a typed square-root primitive only through the authenticated selected SDK math declarations and bodies; ordinary core-profile math calls remain restricted. Selected copies, default temporaries, destruction, allocation order and capacity reuse are retained. Long double and stream serialization remain separate work. |
| Exponential distributions from `<random>` in `cpp-core-v2` | `exponential_distribution<float/double>` and `param_type` admit default, rate, parameter, copy and move construction, assignment, lambda, bounds, parameters, equality, reset and both sample forms with checked source or SDK generators. Sampling retains RealType canonical subtraction, logarithm, negation and division under the existing strict floating environment, including negative zero and the pinned canonical upper-endpoint infinity. Selected SDK log and infinity declarations, bodies and explicit redeclarations are authenticated; source replacements and ordinary core-profile math calls remain restricted. The typed logarithm uses the C23 backend and hosted CRT/libm log/logf, whose last bits can vary by platform; independent native sample comparisons use small ULP tolerances while generator state and parameter bits remain exact. These distributions need no heap storage. Long double and stream serialization remain separate work. |
| Extreme-value distributions from `<random>` in `cpp-core-v2` | `extreme_value_distribution<float/double>` and `param_type` admit default, location/scale, parameter, copy and move construction, assignment, a/b, bounds, parameters, equality, reset and both sample forms with checked source or SDK generators. The two RealType parameters retain independent value storage and defaults zero/one. Sampling preserves one canonical draw and the pinned RealType expression a-b*log(-log(1-u)), including both logarithm bodies, signed infinite bounds and canonical endpoint results. Default arguments, selected SDK declarations/bodies and every explicit logarithm/infinity redeclaration are checked; source replacements and ordinary core math calls remain restricted. Hosted CRT/libm last bits may differ, so independent native samples use small absolute/relative tolerances while parameter bits, argument effects and generator states remain exact. Long double and stream serialization remain separate work. |
| Normal distributions from `<random>` in `cpp-core-v2` | `normal_distribution<float/double>` and `param_type` admit default, mean/deviation, parameter, copy and move construction, assignment, mean/stddev, bounds, parameters, equality, reset and both sample forms with checked source or SDK generators. Parameters default to zero/one; the distribution also retains its cached spare value and hot flag. Polar sampling preserves paired canonical draws, rejection order and the selected log/sqrt factor; a hot sample consumes no generator draws. Copy/move/assignment preserve cache state, parameter replacement keeps it, reset clears it, and cold-cache copying/comparison never reads the unused spare. Selected SDK layout, defaults, state operations, math bodies and explicit redeclarations are authenticated; source replacements and ordinary core math calls remain restricted. Independent native sampling comparisons allow small platform-math tolerances while cache/parameter behavior and generator states remain exact. Long double and stream serialization remain separate work. |
| Lognormal distributions from `<random>` in `cpp-core-v2` | `lognormal_distribution<float/double>` and `param_type` admit construction, copy/move, assignment, m/s, bounds, parameters, equality, reset and both sample forms with checked source or SDK generators. The exact nested normal state retains its cached spare across copy/move and parameter replacement; reset clears it and cold operations avoid unused spare reads. Sampling applies checked RealType exp to the selected normal result, preserving temporary parameters and generator consumption. Layouts, nested operations, selected log/sqrt/exp bodies and explicit redeclarations remain authenticated. Native comparisons allow small platform-math tolerances; parameters, cache behavior and generator states are exact. Core v2 exp emits a C23 builtin whose hosted CRT/libm import belongs to the backend. Long double and stream serialization remain separate work. |
| Weibull distributions from `<random>` in `cpp-core-v2` | `weibull_distribution<float/double>` and `param_type` admit default, shape/scale, parameter, copy/move construction, assignment, a/b, bounds, parameters, equality, reset and both sample forms with checked source or SDK generators. Shape and scale default to one, bounds are positive zero/infinity, and sampling preserves b*pow(exponential(1),1/a), RealType arithmetic and generator consumption. The selected Weibull/exponential bodies, defaults and log/pow declarations are authenticated. Core v2 pow requires two matching float/double arguments and emits the C23 builtin; hosted CRT/libm imports remain backend-owned. Native values use small math tolerances while parameters and generator states remain exact. Long double and stream serialization remain separate work. |
| Gamma distributions from `<random>` in `cpp-core-v2` | `gamma_distribution<float/double>` and `param_type` admit default, alpha/beta, parameter, copy/move construction, assignment, alpha/beta getters, bounds, parameters, equality, reset and both sample forms with checked source or SDK generators. Alpha and beta default to one; bounds are positive zero/infinity. Sampling preserves the pinned alpha-below/equal/above-one branches, paired draws, every rejection and selected sqrt/log/pow operations. Alpha is copied before generator calls and beta is read at return, preserving parameter mutations during sampling. Selected SDK layouts, defaults, parameter getters, exponential dependencies, math bodies and explicit redeclarations are authenticated. Native comparisons use small math tolerances with exact parameter effects and generator states. No new primitive or SDK/catalog revision is added beyond the existing power support. Long double and stream serialization remain separate work. |
| Chi-squared distributions from `<random>` in `cpp-core-v2` | `chi_squared_distribution<float/double>` and `param_type` admit default, degree, parameter, copy/move construction, assignment, n, bounds, parameters, equality, reset and both sample forms with checked source or SDK generators. The exact layout owns one degree field, defaults to one and has no persistent gamma or cache; bounds are positive zero/infinity. Sampling snapshots the temporary gamma parameters n/2 and 2 before any generator call, then reuses the checked gamma rejection algorithm. Mutations of explicit or stored degrees during sampling remain visible afterwards while the current gamma retains its copied parameters. SDK constructors, getters, gamma/exponential bodies, math helpers and explicit redeclarations remain authenticated. Native values use small math tolerances with exact parameter effects and generator states. Existing math and SDK/catalog versions are unchanged. Long double and stream serialization remain separate work. |
| Fisher F distributions from `<random>` in `cpp-core-v2` | `fisher_f_distribution<float/double>` and `param_type` admit default, m/n, parameter, copy/move construction, assignment, getters, bounds, parameters, equality, reset and both sample forms with checked source or SDK generators. Both degrees default to one, bounds are positive zero/infinity and no cache is stored. Sampling constructs both Gamma shapes m*RealType(.5) and n*RealType(.5) before any draw, with unit scales, then preserves the SDK expression n*x/(m*y) and one permitted operand evaluation order. Later degree reads remain distinct from those copied shapes. The shared Gamma sampler and complete selected SDK constructors, accessors, exponential/math bodies and explicit redeclarations remain authenticated. Native values use small math tolerances with exact generator states and parameter effects. Existing math and SDK/catalog versions are unchanged. Long double and stream serialization remain separate work. |
| Student t distributions from `<random>` in `cpp-core-v2` | `student_t_distribution<float/double>` and `param_type` admit default, degree, parameter, copy/move construction, assignment, n, bounds, parameters, equality, reset and both sample forms with checked source or SDK generators. The degree defaults to one and bounds are negative/positive infinity. The exact layout keeps its own degree and a separate persistent normal state: construction starts the normal cache cold, copy/move/assignment preserve it, parameter replacement keeps it and reset clears it. The pinned Student equality compares only degree parameters, even when normal caches differ. Sampling copies the temporary Gamma shape before any draws, retains the SDK double .5 promotion, normal cache behavior and one permitted order for normal*sqrt(n/gamma). Normal, Gamma, exponential and sqrt/log/pow bodies and explicit redeclarations remain authenticated. Native values use small math tolerances with exact cache effects and engine states. No new primitive or SDK/catalog revision is added. Long double and stream serialization remain separate work. |
| Cauchy distributions from `<random>` in `cpp-core-v2` | `cauchy_distribution<float/double>` and `param_type` admit default, location/scale, parameter, copy/move construction, assignment, a/b, bounds, parameters, equality, reset and both sample forms with checked source or SDK generators. Defaults are zero/one and bounds negative/positive infinity, with no cache. The pinned SDK uses an unsuffixed double pi literal: even float canonical draws promote to double for pi multiplication, tan, scale multiplication and location addition, then narrow only the final result. Lowering preserves that path and a permitted parameter-read order, rather than substituting float pi/tanf or a shifted draw. Selected SDK bodies, actual double tangent signature and explicit redeclarations remain authenticated. The strict core-v2 tan primitive requires one matching float/double operand and emits a C23 builtin; hosted CRT/libm imports belong to the backend. Native values use small math tolerances with exact parameters and generator states. Long double and stream serialization remain separate work. |
| Poisson integer distributions from `<random>` in `cpp-core-v2` | `poisson_distribution<IntType>` and `param_type` support the eight standard short/int/long/long long signed and unsigned result types, default/mean/parameter/copy/move construction, assignment, mean, bounds, parameters, equality, reset and both sampling forms with checked source or SDK generators. The mean defaults to one; either infinity is replaced by the largest double as in the pinned SDK. All ten double parameter fields are initialized and copied. Sampling retains the small-mean product loop and the large-mean cold normal, squeeze, exponential proposals and acceptance expressions, with exact generator consumption. Results use the SDK integer saturation thresholds before conversion, including 64-bit boundaries. Strict core-v2 trunc requires one matching float/double argument and emits a C23 builtin. Normal, exponential, math and clamp helpers and their explicit redeclarations remain authenticated. The C23 backend owns hosted math imports. Stream serialization remains separate work. |
| Negative binomial and geometric distributions from `<random>` in `cpp-core-v2` | `negative_binomial_distribution<IntType>`, `geometric_distribution<IntType>` and their `param_type` support all eight standard integer result types, default/value/parameter/copy/move construction, assignment, getters, bounds, parameters, equality, reset and both sampling forms. Negative binomial snapshots k/p before draws, preserving the SDK repeated-Bernoulli path when k <= 21*p and its Gamma<double>→Poisson<IntType> mixture otherwise. Geometric constructs the same negative-binomial path with k=1, so its probability threshold also preserves the exact SDK engine consumption. Nested distributions are temporary; no persistent cache is introduced. Integer promotions, parameter mutation, nested SDK bodies and selected math/clamp redeclarations are checked. No new primitive or SDK/catalog revision is added. Stream serialization remains separate work. |
| Binomial integer distributions from `<random>` in `cpp-core-v2` | `binomial_distribution<IntType>` and `param_type` support all eight standard integer result types, default/trial-count/probability/parameter/copy/move construction, assignment, t/p, bounds, parameters, equality, reset and both sampling forms. Defaults are one trial and probability .5; max is the current trial count. The exact SDK modal probability, odds ratio and mode are cached only for interior probabilities. Endpoint copies and parameter operations avoid reading indeterminate cached fields, and endpoint sampling consumes no engine values. Interior sampling preserves the SDK one-draw modal recurrence, lower branch before upper branch, integer promotions and live parameter reads. Strict double log-gamma retains the selected target ABI: lgamma_r with a local sign on non-Windows targets, lgamma on Windows. SDK helpers, selected exp/log/log-gamma declarations, imports and complete bodies remain checked. No SDK/catalog revision changes; stream serialization remains separate work. |
| Uniform integer distributions in `cpp-core-v2` | Checked `uniform_int_distribution<T>` and `param_type` for pinned non-bool integer types through 64 bits; construction/defaults, copying/assignment, bounds, parameters, equality, reset and both call forms preserve target layout and LLVM 20 rejection/state behavior. Checked engines and admitted source generators support negative, narrow, full-width and single-point intervals. See the [integer distribution contract](cpp-core-v2.md#uniform-integer-distributions-from-random). |
| Uniform real distributions and canonical generation in `cpp-core-v2` | Checked float/double `uniform_real_distribution` and `param_type` operations plus `generate_canonical<Real, Bits>` for checked engines/admitted source generators. SDK draw order, bit clamping, floating formula, source guards and target layout remain intact under the existing strict core-v2 floating contract. Bits zero and real singleton ranges still consume draws. See the [real distribution contract](cpp-core-v2.md#uniform-real-distributions-and-canonical-generation). |
| Bernoulli distributions in `cpp-core-v2` | Checked `bernoulli_distribution`/`param_type` layout and probability/parameter operations, copies/assignment, reset, equality and both generator call forms. Checked SDK engines and admitted source generators preserve double canonical draws and state even at probabilities 0/1; strict floating settings and selected SDK replacement guards remain intact. See the [Bernoulli contract](cpp-core-v2.md#bernoulli-distributions-from-random). |
| Discrete distributions in `cpp-core-v2` | Checked `discrete_distribution<IntType>`/`param_type` with default/list/raw or wrapped arithmetic range/parameter/copy/move construction, assignments, probabilities, bounds, parameters, equality, reset and both generator calls. Four-argument function-generated weights accept ordinary unary function pointers with core arithmetic value/reference signatures and checked source bodies. Reference arguments retain converted temporaries; double reference reads preserve SDK allocation/release order. Midpoints, conversions, callback counts and vector growth are preserved. Ordinary source standard-layout function objects retain checked source copy construction/destruction and the selected operator, actual outer/inner parameter identities, mutable state and self identity. Direct param_type construction retains only its own parameter. The nested parameter ends after weight initialization; outer/direct parameters survive to the complete expression end, including zero/one counts. Checked concrete primary, partial and full class-template specializations also retain ordinary source checks when the selected non-template call operator is defined in the class body. Strict normalization and threshold arithmetic preserve empty/single-weight and zero-weight semantics; internal and returned vectors retain allocation and ownership behavior. Selected SDK replacements remain rejected. See the [discrete contract](cpp-core-v2.md#discrete-distributions-from-random). |
| Numeric algorithms from `<numeric>` in `cpp-core-v2` | The exact pinned public header and its 126-file libc++/resource closure are identical and platform-free on all six targets. Default `iota`, `accumulate`, `inner_product`, `partial_sum`, `adjacent_difference`, `reduce`, two-range `transform_reduce`, `inclusive_scan` and `exclusive_scan` calls on admitted non-promoted integer, `float` or `double` pointer ranges lower directly. `iota` accepts an independent arithmetic initial value, including non-boolean narrow integers, through a checked direct conversion to the writable output element, which may also be narrow. It also accepts authenticated writable wrapped scalar ranges, including vector iterators, under the same initial-value rules. Default and checked function-pointer `accumulate` also accept authenticated mutable or const wrapped arithmetic ranges while retaining the independent accumulator type and by-value callback restrictions. Four-argument `accumulate` additionally accepts exact trivial source-record raw or wrapped inputs through a checked callback taking an arithmetic accumulator by value and each original record as an exact const reference, with a directly convertible scalar result stored after every call. Default and checked function-pointer `inner_product` also accept independent raw or authenticated wrapped arithmetic inputs with the checked accumulator and operand conversions; directly value-initialized standard function-object pairs accept those authenticated ranges under the checked arithmetic conversion rules. Its six-argument function-pointer form additionally accepts exact trivial source records in either raw or wrapped input and arithmetic values in the other, with an exact const record-reference and checked scalar transform callback in input order plus a checked by-value arithmetic reduction callback. Both input ranges may instead hold independently typed exact trivial source records, each passed by exact const reference to the transform callback before the same scalar reduction. Default, initialized and checked function-pointer `reduce` also accept authenticated mutable or const wrapped arithmetic ranges, retaining zero or explicit initial values on empty ranges. Default two-range and checked function-pointer unary or two-range `transform_reduce` also accept independent raw or authenticated wrapped arithmetic inputs with the checked accumulator and operand conversions; directly value-initialized standard function-object pairs accept those authenticated ranges under the checked arithmetic conversion rules. The checked unary form additionally accepts exact trivial source-record inputs through a `const Record&` transform callback. The checked two-range form accepts records in either or both independently typed input ranges through matching `const Record&` callback parameters, while arithmetic input parameters remain by value; scalar transform results feed the checked arithmetic reduction callback. Default and checked function-pointer `partial_sum` and `adjacent_difference` accept authenticated wrapped arithmetic inputs and writable wrapped outputs, including mixed raw-pointer ranges; they return the matching output iterator and preserve empty-range and in-place behavior. Default and checked function-pointer inclusive, exclusive and transformed scans also accept authenticated wrapped arithmetic inputs and writable wrapped outputs, independently mixed with raw pointers, under their existing initial-value and callback conversion rules. Default `accumulate`, `reduce`, `inner_product` and two-range `transform_reduce` additionally admit non-boolean narrow integer inputs and initial values, including an independent narrow second range for the two-range forms. Default `partial_sum`, `adjacent_difference`, `inclusive_scan` and `exclusive_scan` admit narrow inputs; adjacent differences preserve integer promotion before output conversion, and `exclusive_scan` also admits a narrow initial accumulator. Default `accumulate`, `inner_product`, initialized `reduce`, two-range `transform_reduce` and `exclusive_scan` accept an independent arithmetic initial value through checked common arithmetic, while `inner_product` and two-range `transform_reduce` also accept an independent numeric second-range element. The corresponding operation-taking forms also accept function pointers with directly convertible scalar results and by-value scalar parameters, including heterogeneous second-range callbacks for `inner_product` and two-range `transform_reduce`, unary `transform_reduce`, initialized `inclusive_scan`, both `transform_inclusive_scan` forms and `transform_exclusive_scan`; initialized scans may combine in an independent arithmetic accumulator type and convert it directly to the writable output element. Function-pointer `accumulate` and `reduce` also admit independent arithmetic input and accumulator types, including non-boolean narrow integers; `partial_sum` and `adjacent_difference` admit narrow inputs and writable scalar outputs with the adjacent callback result converted directly to the output. Function-pointer `inclusive_scan` and `exclusive_scan` also admit narrow inputs and, for initialized forms, narrow accumulators. The six-argument `inner_product` and two-range `transform_reduce` forms also accept directly empty-initialized `std::plus`, `std::minus`, `std::multiplies` and `std::divides` pairs, plus integer-only `std::modulus`, `std::bit_and`, `std::bit_or` and `std::bit_xor`, with exact arithmetic input/accumulator types for typed objects and narrow typed results converted before reduction; five-argument unary `transform_reduce` accepts an empty `std::negate`, integral `std::bit_not` or `std::logical_not` transformation with those reductions under the documented typed conversion rules; both dual-operation forms also admit `std::logical_and` and `std::logical_or` as reductions or two-range transformations with a `bool` result, and the two-range forms admit six standard comparison transforms or reductions yielding `bool`, with comparison reductions also available to unary `transform_reduce`; their callback forms admit independent arithmetic accumulators and heterogeneous narrow input ranges; five-argument unary `transform_reduce` also admits narrow inputs and an independent arithmetic accumulator. Function-pointer `transform_inclusive_scan` and `transform_exclusive_scan` admit narrow inputs and narrow accumulators in initialized forms. Their initialized forms additionally accept exact trivial source-record raw or wrapped inputs through a unary `const Record&` transform callback, a checked arithmetic accumulator and writable scalar output. The no-init inclusive form retains its pinned input-element accumulator boundary. Output ranges are writable, arguments and callbacks are retained once, and empty or in-place scans retain their sequential behavior. `gcd` and `lcm` additionally accept non-boolean built-in integer combinations through 64 bits, including narrow and mixed-signedness arguments, and return the exact common type. The four-argument `accumulate`, `reduce`, `partial_sum` and `adjacent_difference` forms, the four- and five-argument `inclusive_scan` forms, and the five-argument `exclusive_scan` form additionally retain source-owned trivial binary objects or authenticated typed/transparent `<functional>` binary objects on their documented arithmetic inputs. Object-taking `accumulate`, `reduce`, `partial_sum` and `adjacent_difference` also admit non-boolean narrow integer inputs; `accumulate` and `reduce` permit a different arithmetic accumulator, including non-boolean narrow integers, with a checked common type. Adjacent-difference operation results convert directly to the writable output element. The initialized object-taking `inclusive_scan` also accepts a different checked arithmetic initial type with source-owned, transparent SDK or directly converted typed SDK operations; `exclusive_scan` supports source-owned, transparent SDK and directly converted typed SDK objects for that mixed pair. Both initialized object-taking scans also admit non-boolean narrow integer inputs and initial values, with each result converted back to the accumulator type. The no-init object-taking `inclusive_scan` also accepts a narrow integer input and seeds its first value directly. Other callable objects, reference callback parameters or results outside the documented record inputs, record callback results, heterogeneous accumulator/value forms outside the documented operations, enums, other record forms, custom iterators, wider integers, function addresses for the numeric algorithms and the remaining numeric algorithms are rejected. See the [numeric contract](cpp-core-v2.md#numeric-header-from-numeric). |
| Standard function objects, reference wrappers and invocation from `<functional>` in `cpp-core-v2` | The exact pinned C++17 public header and its 346-file libc++/resource closure are identical and platform-free on all six targets. Calls on typed and transparent specializations of all 19 C++17 arithmetic, bitwise, comparison and logical standard function objects lower directly for integral types through 64 bits, `float` and `double` where the selected operator is valid. Transparent specializations accept heterogeneous admitted operands with Clang-selected built-in conversions. The six typed and transparent comparison objects additionally admit non-volatile complete object pointers; equality/inequality also admit `void *`. Incomplete object pointees remain outside the core-v2 type boundary. Typed comparison and logical objects also admit a top-level `const` scalar argument, and typed pointer comparisons admit top-level `const` pointers. Exact empty objects use an authenticated one-byte carrier and support trivial construction, assignment, local and global storage, copying and by-value passing. Exact integral `std::hash` specializations from `bool` through `unsigned long`, plus `long long` and `unsigned long long`, also use that carrier and lower to target `size_t` for temporary, stored, copied and by-value objects, support same-type copy and move assignment, and call directly or through `std::invoke`; the receiver is evaluated before the argument. Wide values preserve their bits on 64-bit targets after authenticating the exact inherited `__scalar_hash` implementation. The exact C++17 `nullptr_t` hash specialization returns its pinned libc++ constant through the same object, assignment and invocation boundary. Exact `float` and `double` hash specializations authenticate the scalar base and zero-normalizing outer operator: both signed zeros hash to zero, while other values hash their IEEE representation. Complete enum hashes authenticate the primary `hash`, its exact `__enum_hash<E, true>` base, the underlying-type cast and the nested integer hash, then reuse the matching narrow or wide algorithm through the same object forms. Exact non-volatile object-, void- or fixed-arity ordinary function-pointer hashes with object-pointer size and alignment authenticate the pinned pointer partial specialization and union body, then reproduce ABI-v1 eight-byte CityHash through those object forms. Exact object `std::reference_wrapper<T>` and `std::reference_wrapper<const T>`, plus exact fixed-arity function wrappers with admitted scalar, object-pointer or fixed-arity ordinary function-pointer values and exact lvalue- or rvalue-reference parameters and results, retain the authenticated target ABI layout: one pointer slot under the Itanium ABI and an empty-base storage slot plus the pointer under the Microsoft ABI; they support direct matching-lvalue construction, direct and wrapper-taking `std::ref`/`std::cref`, trivial copy/move construction, same-type assignment and `get()` with preserved qualification and one-time evaluation. Wrapper-taking calls preserve the referenced target, with `cref` adding `const` for object targets. Object forms also support implicit reference conversion. Wrappers around admitted standard function objects, stored fixed-arity function pointers and admitted function referents call directly or through `std::invoke`; exact scalar, object-pointer, function-pointer and complete source-owned record lvalue or rvalue references preserve their source storage and qualification, and the wrapper and referenced callable are retained before argument evaluation. Wrappers around exact source-owned record callables use the same forms when Clang selects an admitted defined lvalue or const-lvalue `operator()`, retaining the referenced object identity, mutations and reference results. Exact specialization, member template, `std::forward`, body and source provenance are authenticated; narrow integer promotion, result conversion and one-time eager argument evaluation are preserved. Exact C++17 `std::invoke` calls additionally lower fixed-arity ordinary functions and stored function pointers with directly convertible by-value scalar parameters, exact fixed-arity ordinary function pointers including function-name decay, or exact admitted lvalue or rvalue references to those values or complete source-owned records, preserving scalar, object-pointer, function-pointer, lvalue- or rvalue-reference or `void` results and retaining the callable before evaluating arguments. They also accept every admitted typed or transparent standard function object, including temporary and stored objects, through the same authenticated operations and conversions. Exact source-owned record callables lower when Clang selects an admitted defined nonstatic `operator()` with the same argument and result boundary; lvalue, const-lvalue and rvalue-qualified overloads, reference results, receiver-first evaluation and temporary lifetime are preserved, including source-owned record reference parameters and results. Direct named addresses of owned nonstatic member functions and admitted non-volatile scalar, object-pointer or fixed-arity ordinary function-pointer fields lower on exact-class lvalue, full-expression temporary, pointer or `std::reference_wrapper` receivers. Method calls preserve receiver-before-argument sequencing; field projections preserve their qualified lvalue or xvalue category; materialized temporary receivers are destroyed at their C++ lifetime boundary, object-pointer values use checked qualification-preserving conversions, exact scalar, object-pointer or function-pointer lvalue- or rvalue-reference parameters and results preserve storage identity; source-owned record reference parameters and results preserve the same identity, and field calls retain their qualified lvalue result, including reads of declared-const fields; projected function pointers may be called or reseated through that result. Directly initialized local member pointers for admitted methods or data fields may be retained across statements and passed to `std::invoke`; their storage is authenticated and erased before the same direct method call or field projection is emitted. Exact same-type local copy/move-initializer chains, including the admitted `<utility>` reference adapters, are also authenticated and erased; those adapters may wrap the authenticated pointer at its final `std::invoke`, native member operation or `std::mem_fn` factory use. Admitted direct addresses and stored data-member pointers may additionally be applied with native `.*` or `->*` on an exact lvalue, pointer or full-expression temporary receiver, preserving the field glvalue and const qualification contributed by either the field or receiver, including native `.*` lifetime extension by a local reference. Admitted direct addresses and stored member-function pointers may also be called with native `.*` or `->*` on an exact object, pointer or full-expression temporary through the same fixed-arity method boundary, preserving receiver-before-argument sequencing and admitted lvalue- or rvalue-reference parameters and admitted lvalue- or rvalue-reference results; `&&`-qualified methods require the temporary receiver. Exact `std::mem_fn` wrappers built from those direct named addresses or authenticated local member-pointer initializer chains authenticate and erase the pinned wrapper before calling directly or as the immediate callable of `std::invoke` through the same boundary. Directly initialized local wrappers for admitted methods or data fields may be retained across statements and called through either form; exact same-type local copy/move-initializer chains, including the admitted `<utility>` reference adapters, are authenticated and erased with their carriers. The same adapters may wrap an authenticated local wrapper at its final direct call or `std::invoke` use. Other cv-qualified typed specializations, function-object addresses or pointers, user-defined operands, `long double`, volatile-object, volatile-void or variadic function-pointer hashes, `std::function`, binder forms beyond the checked `std::bind` subset, searchers, reassigned or null member pointers, `mem_fn` copies or moves from parameters, reassigned `mem_fn` objects, base adjustments, volatile reference wrappers or receivers, other reference signatures and variadic targets remain rejected. Const lvalue-reference parameters also bind same-unqualified-type xvalues through invoke, direct reference-wrapper calls and member adapters, including already materialized arguments; original storage and temporary cleanup remain unchanged. These exact-reference bindings add no scalar conversions, base adjustments or nested pointer qualification changes. O0/O2 execution and six-target protocol fixtures cover the admitted operations, storage, reference wrappers and invocation. See the [functional contract](cpp-core-v2.md#functional-header-from-functional). |
| Allocation metadata and placement from `<new>` in `cpp-core-v2` | The exact pinned C++17 public header and its 37-file libc++/resource closure are identical and platform-free on all six targets. `std::nothrow_t`, scalar `std::align_val_t` values and the interference-size constants remain compile-time or scalar metadata. Exact `std::launder` calls on admitted non-volatile scalar, fixed-array and source-record object pointers return the retained pointer once without a libc++ call. Exact standard single-object and constant-array placement new expressions evaluate the storage argument once and reuse it without an allocation call; the checked array ABI supplies any required cookie offset. Volatile, void and function pointees, function addresses, runtime nothrow tags, direct or redeclared placement functions, allocation-failure handlers, runtime placement-array bounds, quoted/shadow headers and forged declarations remain rejected. See the [`<new>` contract](cpp-core-v2.md#new-header-from-new). |
| Memory utilities from `<memory>` in `cpp-core-v2` | The exact pinned C++17 public header and its 267-file libc++/resource closure are identical and platform-free on all six targets. Raw-pointer `pointer_traits`, exact `std::allocator<T>` and exact `std::allocator_traits<std::allocator<T>>` identities, nested aliases, rebinds and constants resolve through authenticated compile-time metadata. Exact `uses_allocator<T, std::allocator<U>>` identities, inherited aliases and compatible values also resolve. Exact single-object `std::default_delete<T>` and unbounded-array `std::default_delete<T[]>` specializations, including complete bounded inner extents, preserve authenticated one-byte stateless carriers; default, copy/move and admitted cv-converting construction plus calls through checked object or flattened reverse array destruction and a Clang-selected source-defined scalar or array class/global delete lower directly. Exact single-object `std::unique_ptr<T, D>` and unbounded-array `std::unique_ptr<T[], D>` specializations, including multidimensional owners, preserve authenticated pointer-sized carriers when `D` is the matching default deleter or a source-owned by-value empty, standard-layout, trivial one-byte deleter with one exact source-defined `void operator()(pointer) noexcept`; default, null, compatible raw-pointer, matching raw-pointer/null plus an argument bound to the exact deleter lvalue or rvalue parameter, same-type move, assignment, `nullptr` assignment, pointer observation, mutable/const `get_deleter` references, boolean conversion, release, reset, member/free swap, all six comparisons between admitted same-category owners with qualification-compatible raw pointers regardless of deleter specialization, all six bidirectional `nullptr` comparisons, and automatic or static destruction lower through the matching checked default scalar or array class/global-delete path, or a guarded custom operator call. Default deleters additionally admit const-adding converting moves. Scalar owners expose dereference and arrow; array owners expose subscript. Every admitted nonstatic member accepts an object or exact raw-pointer receiver, preserving pointee `const`, owner identity and one-time evaluation. Exact single-object `std::make_unique<T>(args...)` plus unbounded-array `std::make_unique<T[]>(count)`, including complete bounded inner extents, for integer constant expressions from zero through 65536 authenticate the pinned factory, matching selected scalar or array global/class allocation, and owner construction, then value-initialize flattened scalars or call the selected source-owned non-template `noexcept` record constructor, including authenticated source-owned trailing defaults evaluated once per constructed object, and return that same owner without a libc++ call. Exact runtime allocator objects preserve the authenticated one-byte stateless libc++ representation through a synthetic byte field. Their default, copy/move and non-void converting construction, same-type assignment, heterogeneous comparison, deprecated C++17 `address` and complete-element `max_size` lower directly without libc++ calls. Exact allocator and allocator-traits `construct` authenticate the pinned placement-new/forwarding body and directly value-initialize writable scalars or invoke supported source-owned `noexcept` default, multi-argument, copy and move constructors for complete source-owned records, including authenticated source-owned trailing defaults evaluated once. Exact allocator and traits `allocate`/`deallocate` forwarding evaluates receivers, hints, pointers and counts and calls checked global new/delete for complete default-new-aligned elements; allocation counts must be proven within `max_size`. One-byte elements admit runtime counts after target `size_t` conversion, preserving signed conversions, expression effects and temporary cleanup; larger elements accept nonoverflowing integer constant expressions or a final implicit conversion from an unsigned builtin type, including `bool`, whose entire target value range fits `max_size`. Full-width, signed, promoted and enum runtime counts remain outside that range proof. Deallocation counts may be runtime values. Exact allocator member `destroy` accepts its matching raw element pointer; exact allocator-traits `destroy` preserves the pinned member or `destroy_at` fallback for admitted scalar or complete source-record pointers. Traits `max_size` and copy selection reuse the checked size and stateless-record paths. Exact `std::addressof(T&)` and raw-pointer `pointer_traits<T *>::pointer_to(T&)` calls directly return checked addresses of non-volatile scalar, pointer, array or source-record lvalues, preserve pointee `const`, evaluate their argument once and bypass overloaded `operator&`. Exact `destroy_at`, `destroy` and `destroy_n` calls accept raw pointers to scalar objects and complete source-owned non-union records. Trivial destruction has no runtime body; nontrivial records call their checked destruction helper in forward order, with exact argument evaluation, counted return advancement and the lifetime alias policy. The ten C++17 `uninitialized_*` copy, move, fill, default and value construction forms lower for writable raw pointers to matching scalars or complete source-owned non-union records. Trivial records use direct storage operations; zero-parameter nothrow default constructors support default/value construction, while authenticated helpers may select exact source-owned non-template nothrow copy or move constructors for copy/fill/move. Pointer and pointer-pair results, argument evaluation and the lifetime alias policy remain exact. Volatile objects, rvalues for address utilities, function pointers, fancy pointers, custom allocator traits, default-heap, unproven-count or over-aligned allocator allocation, other allocator-traits forwarding calls, throwing/converted allocator construction, array-element destruction, custom iterators, heterogeneous, union or non-source-record uninitialized construction, function addresses, quoted/shadow headers and forged declarations remain rejected. Stateful, reference, non-raw-pointer, nontrivial, overloaded, ref-qualified or throwing custom deleters, const-removing or base-adjusting converting moves, base-adjusting heterogeneous ownership comparisons, `get_deleter` member-function addresses, runtime-count/throwing/over-aligned `make_unique`, other smart pointers and other ownership factories await separate runtime contracts. See the [memory-header contract](cpp-core-v2.md#memory-header-from-memory). |
| Builtin driver, semantic protocol, artifact checks | Implemented with CLI/IR/artifact tests; production protocol is separate from the P0 prototype format. |
| Experimental `cpp-core-v1` | Implemented: programs/modules, `-O0`/`-O2` full-value comparison, rejection, relocation, output ownership and cancellation tests. Platform and delivery evidence is listed below. |
| Experimental `cpp-core-v2` | Adds 8/16/32/64-bit integers, IEEE float/double, character literals, constant size/alignment queries, checked type aliases and integral enums, static assertions, bounded object pointers, live lvalue/rvalue references, fixed local arrays/array fields, array decay/indexing and switch control flow to the single-source core contract. Source/carrier sizes, ABI alignments and record field offsets are independently checked against NeverC and guarded in generated code. See the [core v2 contract](cpp-core-v2.md); earlier v1 CI evidence does not establish v2 execution support. |
| Empty base chains in `cpp-core-v2` | Source-owned one-byte standard-layout nonvirtual single-base chains use real first-member C storage. Checked ordinary/template construction, generated copying/moving/assignment and destruction preserve base effects, order and identity. Internal base constructor entries preserve initialization roles through delegation and share local static guards with complete-object entries. Nonempty objects, inherited constructors and other layouts remain excluded. Paired source/protocol, six-target layout, native exit order, saved-NC O0/O2 and relocation checks require implementing CI. See the [empty-chain contract](cpp-core-v2.md#empty-base-chains). |
| Function type metadata in `cpp-core-v2` | Ordinary callback function types and their direct lvalue/rvalue references pass through templates, aliases, defaults, packs, deduction, queries and transforms while retaining exact signature source, adjusted bounds and noexcept dependencies. Actual pointers/callbacks keep existing carriers and body requirements; runtime function-reference carriers and record/array values in signatures remain restricted. Paired controls, eight-ABI identities, 23 runtime checkpoints and relocation require implementing CI. See the [function metadata contract](cpp-core-v2.md#bare-function-type-metadata). |
| Unary type transforms in `cpp-core-v2` | Sixteen pinned transforms check both original input and result, exact substituted operand source, and final consumed dependencies. Erased aliases retain template source; dependent parameter declarations and irrelevant pointee layouts remain lazy. No new runtime carrier or helper. Paired cases, eight-ABI identities/widths, thirty runtime checkpoints, O0/O2 and relocation require implementing CI. See the [type-transform contract](cpp-core-v2.md#unary-type-transforms). |
| Array type queries in `cpp-core-v2` | __array_rank and __array_extent use checked types and nonnegative constant integer indices, preserving native size_t values without operand effects. Fixed-type template indices receive deferred evaluation and actual substitution in the private frontend; constant-evaluated dimension contexts and explicit pack collection preserve nested constexpr calls and folds. The final source graph retains exact type and dimension roots, including cached/default/generated value dependencies even for zero or out-of-range results. Unknown-bound arrays retain rank and zero outer extent, checked inner bounds and alias/template source. Owned incomplete non-union record elements retain type identity without an invented layout; real definitions retain full checks. Metadata pointer/reference wrappers preserve source identity without adding runtime carriers. Unsupported elements and implicit class-conversion indices remain excluded. Paired source/protocol, producer source-state audits, O0/O2 and relocation require implementing CI. See the [array-query contract](cpp-core-v2.md#array-type-queries). |
| Builtin type classification in `cpp-core-v2` | Thirty-seven unary predicates, binary __is_same (also __is_same_as), and __is_base_of classify admitted source types, including void and checked function signatures, final classes, C++17 literal types and source padding/trivial-copy representation properties. Destructibility and trivial destruction preserve deletion/access and lazy template bodies/specifications for admitted records; nothrow record values/arrays use the checked operation contract while reference destruction uses its unconditional result. Standard record final is admitted across existing generic and nested class shapes; other attributes and virtual methods retain their restrictions. Source identity survives shared C carriers; all retained TypeLoc operands, selected defaults and substitutions remain checked without executing unevaluated effects. Every supported concrete result closes its type/expression dependency graph, including alias bounds, consumed layout and generated value source, without selecting metadata-only hypothetical operations. Unknown-bound arrays and owned incomplete non-union record metadata retain exact type identity in aliases and template arguments, including ordinary/trivial destructibility short circuits. Real definitions retain full checks; runtime carriers remain restricted, and operation queries use their separate retained-source proof, including incomplete record identities where no referent operation is selected. Unsupported operand types and other trait kinds remain rejected. Paired source/protocol, O0/O2 and relocation checks require implementing CI; standard headers and complete C++/STL remain unfinished. See the [classification contract](cpp-core-v2.md#builtin-type-classification). |
| Checked operation traits in `cpp-core-v2` | Construction, assignment, implicit conversion and nothrow destruction predicates preserve Clang results for admitted non-record operands, including references, fixed arrays and pointers to admitted records. Unknown-bound array operands admit checked metadata, exact reference binding/decay and construction/destruction short circuits without runtime carriers; failed record operations still need complete retained source. Owned incomplete non-union records can supply identity for nonowning pointer/reference operations and exact pre-operation false results; selected lazy method return signatures retain explicit complete-carrier checks. Construction has at most 64 argument types; all written type sources and defaults remain checked. Complete implicit trivial record operations additionally use independently checked retained roots, synthetic reference/decay operands and implicit owning-subobject operation families. User operations use exact completed ordinary or original inline template definitions, converted synthetic operands and recursive destruction proofs in a deferred source pass before lowering. Concrete template source requires raw original-body identity and completed selected/definition signatures; no unused body is instantiated, and implicit/defaulted bodies cannot supply user-body completion. Retained nothrow construction/assignment/conversion also check already-resolved selected exception specifications without requesting resolution. Constructor queries also check exact completed ordinary or instantiated template parameter defaults, unchanged initializer wrappers and nested destruction dependencies, with source collection through unevaluated operands and TypeLoc; lazy template destructor prvalues still need signature proof when destruction is consumed. A written `decltype` terminal call and its parentheses/built-in comma-right result wrappers add no temporary destruction; actual arguments, comma-left temporaries and callee source remain checked. Nothrow defaults additionally check already-resolved actual callee specifications. Rebuilt nondependent exception expressions require completion of both original and resolved nodes. Shared written type nodes across specializations do not replace each actual resolved expression’s first source check. Referenced unused inline friends require exact paired source and concrete signature completion while retaining lazy bodies and unselected defaults. Source dependencies can use ordinary trivial defaulting with implicit subobject families or separately completed generated initializer/body/layout nodes; record-array memcpy retains its omitted assignment-family proof. Inline template defaulting additionally requires actual defaulting, completed concrete signatures and the exact single-stage inline defaulting origin. Actually visited retained nothrow-destruction queries can trigger the first check of a missing inline class-template destructor signature; exact TSI nodes are never replayed, unused body events stay lazy, and signature/generated work drains before final validation. The exact owned base/field/array graph can supply further already resolved inline-defaulted class signatures for first checking, bounded by record identity and 64 levels. Child source nodes do not alter the root event or result; unresolved template-child completion and local-class context are not inferred. Complete retained record-prvalue operation results can request the same existing owning signatures; reference results do not consume referent destruction. Construction, assignment and conversion traits can compose checked ordinary class-template constructor/operator signatures while unused inline bodies remain uninstantiated. Each exact selected expression in the retained operation graph requires its own completion, including nested arguments and conversions. Actual redeclarations, defaults, resolved exceptions and owning destruction of consumed record temporaries remain checked; opaque operands and default initializers are traversal leaves. Authorized ordinary destructor signatures may supply query-source dependencies. Runtime operations still require checked bodies. Dependent operation queries in non-type parameter declaration types admit direct type parameters from the same exact written list; concrete substitutions retain their own semantic/source checks. Member-template constructors, assignments and conversions also require exact successful selection evidence, checked canonical arguments and a separate completed dependency graph for consumed template defaults, even when the body already exists; actual signature frames cannot borrow caller arguments. Template assignment checks the exact direct selected reference and original operator location against existing deduction source. Copied primaries additionally require a bounded raw origin chain with matching checked source ordinals, exact selected class edges and a terminal inline body; member-specialization stops and borrowed later definitions remain excluded. Actual copied primaries keep their inner argument frames, while outer substitutions retain their actual class instances. Exact defaulted construction/assignment roots can use the final completed generated-source proof, preserving original operand, exception and lifetime checks; nontrivial roots need an existing generated body, and selected ordinary defaults can use the same final proof with exact initializer, callee and lifetime checks. Earlier selected declarations retain their later defaulted family's generated-source dependencies; family classification does not replace actual signature/body completion. Template defaults require normal completion of the exact actual parameter/initializer under its matching concrete context and a completed inline-origin constructor definition; explicit arguments preserve unused default laziness. Record-value and fixed-array nothrow destruction retain the exact selected destructor and resolved prototype snapshot, requiring completed source and implicit, checked explicitly defaulted or completed user owning destruction. Written defaulting requires the actual declaration family and every original type-source node; implicit nontrivial owners retain the recursive proof without instantiating a body. Deleted/access short circuits preserve false without consuming a lazy specification; reference nothrow destruction performs no destructor lookup. Other unmaterialized template bodies, separate template definitions, copied member-template origins, template defaulted destructors lacking signature completion, uninstantiated or rewritten defaults, incomplete selection and unresolved exception dependencies still need further source evidence. Implicit trivial construction composes its own family proof with the separate exact record-prvalue destruction proof, including selected defaults; nothrow construction and destruction retain their independent Clang booleans. Paired diagnostics, 24 scalar, 18 implicit-record and 120 user-operation saved-NC O0/O2 checkpoints, relocation and eighteen scalar booleans across eight ABIs require implementing CI. Standard headers and full C++/STL remain unfinished. See the [operation contract](cpp-core-v2.md#non-record-operation-traits). |
| Ordinary default C++ heap in `cpp-core-v2` | Authenticated implicit/SDK scalar and array new/delete use checked native malloc/free, including zero-size normalization and sized release. Source overrides retain precedence; the complete six-signature replacement family, typed allocation pairing, ordinary alignment and hosted CRT ABI are checked. Direct operator calls, function addresses and failure/exception runtime remain outside this admission. Query-only source adds no heap wrappers. See the [allocation contract](cpp-core-v2.md#single-object-allocation-and-placement-reuse). |
| Native C heap in `cpp-core-v2` | Exact source-owned global C declarations admit direct malloc/calloc/realloc/free through checked IR and independent native CRT/size_t evidence. A volatile indirect realloc bridge preserves the process allocator's zero-size and failure behavior under generated C23 optimization. Definitions take priority; function values, arbitrary imports and explicit attributes remain rejected. Win32 cdecl, saved-target guards, source/protocol/IR checks and O0/O2 bidirectional C-client allocation/resize/free interoperability require implementing CI. Default throwing C++ allocation, headers and full C++/STL remain unfinished. See [native heap](cpp-core-v2.md#native-c-heap-calls). |
| Constant array allocation in `cpp-core-v2` | Source-owned new[] admits strict constant outer lengths, including zero, fixed inner dimensions and selected placement/templates. delete[] recovers runtime count and original storage before reverse destruction. Generic Itanium, Apple ARM64 and MSVC cookies require independent ABI metadata; nullable allocation skips cookie writes and initialization. Six-target protocol, malformed metadata, relocation and O0/O2 C-client/runtime checks require implementing CI. Throwing runtime new bounds, cookie-free MSVC sized deletion, allocation-failure handling, exceptions and full C++/STL remain unfinished. See the [array contract](cpp-core-v2.md#constant-array-allocation). |
| Runtime class array allocation in `cpp-core-v2` | Source-owned nonthrowing class new[] without placement evaluates the bound once, preserves pre-conversion negative checks and normal positive-wide size_t conversion, and rejects invalid byte/prefix lengths with null before any allocator call. Explicit prefixes retain enclosing temporary lifetimes; direct omitted constructors have per-element cleanup. Six-target width, paired source/protocol, relocation and O0/O2 C-client checks require implementing CI. Repeated aggregate/list fillers may initialize actual element storage after a role-aware proof excludes separate temporary objects; selected defaults, nested arrays and live references are checked. Arbitrary temporary-producing fillers, throwing/placement runtime new, C++ allocation-failure handling and full C++/STL remain unfinished. See the [runtime contract](cpp-core-v2.md#runtime-array-allocation). |
| Static destruction in `cpp-core-v2` | Complete static records, arrays and lifetime-extended temporaries register native CRT cleanup on completion; root registration precedes ordinary full-expression cleanup. Constant roots preserve their data and guard only registration. Linux/Darwin use __cxa_atexit with module ownership; explicit MSVC Windows uses atexit with exact x86 C calling convention. Independent ABI checks, typed cleanup helpers, CFG ownership and cyclic/conditional registration verification retain const rules. Source/protocol, malformed IR, O0/O2 C callback interleaving, native library unload and sixteen-thread first-use fixtures require implementing CI. TLS, exceptions, remaining standard headers, manual/DynCode loading and complete C++/STL remain unfinished. See the [destruction contract](cpp-core-v2.md#static-destruction). |
| Nonlocal dynamic initialization in `cpp-core-v2` | Admitted scalar/pointer/callback/record/array/reference definitions and materialized template instances initialize before main through a checked internal native constructor. Definition order, macro ordering, zero/constant phase, permanent temporary children, full-expression cleanup and source-owned new use existing typed operations. Local statics retain first-use semantics. Program and separate C-client O0/O2 fixtures require implementing CI. TLS, exceptions, remaining standard headers and manual/DynCode loading remain separate work. See the [startup contract](cpp-core-v2.md#nonlocal-dynamic-initialization). |
| Binary floating values in `cpp-core-v2` | IEEE `float`/`double` values, arithmetic, source-selected conversions, references/pointers, fields/arrays, callbacks and zero/constant scalar static storage. Exact literal bits, independently checked carrier/record layouts, default floating environment and no implicit contraction; fast-math and excess precision are rejected. Source/protocol, IR and O0/O2 fixtures require implementing-revision CI. Long double, complex types, standard headers remain unfinished. See the [floating contract](cpp-core-v2.md#binary-floating-point-values). |
| nullptr_t template values in `cpp-core-v2` | Concrete nullptr_t, auto and dependent scalar arguments, defaults and bounded packs reuse typed null IR across admitted function/class/alias/variable/member/partial/full contexts. Exact canonical type/value and retained written/default/parameter sources remain checked. Pointer-typed null arguments stay rejected. Paired 33 accepted, 20 source-boundary rejection and 5 invalid-C++ cases, O0/O2 identity and relocation fixtures require implementing CI. See [template null values](cpp-core-v2.md#nullptr-template-values); full C++/STL remains unfinished. |
| Null pointer values in `cpp-core-v2` | Distinct `decltype(nullptr)` storage, aliases, deduction, references, fields/arrays, supported callback signatures and zero/constant scalar static or variable-template objects. Pointer conversions retain source effects and cleanup; independent object addresses, layout, boolean/equality rules and checked source folding are covered by paired source/protocol, IR and O0/O2 fixtures. nullptr_t non-type arguments follow the template-value row; standard headers beyond the pinned set remain unsupported. See [null values](cpp-core-v2.md#null-pointer-values); native CI of the implementing revision is required. |
| Fixed arrays in `cpp-core-v2` | Implemented with O0/O2 execution and protocol/forged-IR regression cases. Includes multidimensional arrays, pointer/reference aliasing, source-order initialization and subscript evaluation. Extent/expansion limits and VLA exclusions are in the [core v2 contract](cpp-core-v2.md). New array cases still require revision-specific native CI evidence; the older results below do not verify them. |
| Defined scalar static data members in `cpp-core-v2` | Defined integer/bool/enum/float/double members, including inline/constexpr and out-of-line definitions, share ordinary typed global storage. Constant/zero initialization, receiver effects, temporary cleanup and lasting static aliases are covered by fixtures. Uses requiring object identity need a definition in this source unit; declaration-only const scalar values follow the next row; other static types remain restricted. Native validation requires the implementing revision. |
| Declaration-only static constants in `cpp-core-v2` | Non-inline const integer/bool/enum members with checked in-class constant initializers support non-ODR value reads, discarded results and unevaluated uses without a separate definition. They emit typed values, no source global or field, and preserve receiver effects and temporary cleanup. Address/reference uses, including discarded or skipped uses, still require a definition (`TR0203`). Full C++/STL remains unfinished; native validation requires the implementing revision. |
| Concrete standard-layout class templates in `cpp-core-v2` | Up to 64 type/scalar parameters, type defaults, explicit instantiation/specialization, aliases, fixed fields/arrays and selected field initializers. Instances use canonical record/field identities, explicit layout and existing copy/reference/return/destruction operations. Written defaults/types/arguments remain checked. Nested classes and instantiated non-template friends follow the contracts below; full STL remains unfinished; native results require implementing CI. |
| Class-template scalar static data in `cpp-core-v2` | Integer/bool/enum/float/double zero or constant initialization, inline/constexpr and out-of-line definitions, explicit instantiation/specialization, shared canonical globals and separate template instances. Unused members stay lazy; materialized initializers and every written directive retain source checks. Declaration-only const reads create no storage; evaluated address/reference uses require definitions. Receiver effects and cleanup use ordinary typed operations. Other static types, full C++17/STL remain unfinished; native validation requires implementing CI. |
| Ordinary named class-template methods in `cpp-core-v2` | Selected instance/static methods, const/ref overloads, defaults/noexcept, explicit instantiation/specialization, static factories, scalar static locals and member ranges of admitted standard-layout templates. Bodies/defaults stay lazy until instantiated; selected calls and explicit declarations require definitions. Ordinary receiver/result ABI and per-instance method/local/storage identity; written outer parameter types remain checked. Own member function templates follow their separate row; class-template operators follow their separate row. Native validation requires implementing CI; full C++/STL remains unfinished. |
| User-provided class-template constructors in `cpp-core-v2` | Ordinary/default/explicit/converting/copy/move constructors, checked defaults, out-of-line definitions and explicit instantiation/specialization of standard-layout instances. Existing destination/source ABI, member initialization order, field/array lifetimes and local/static identities. Selected construction requires a definition; unused bodies/defaults stay lazy. Inherited constructors remain excluded; delegation follows its separate row. Native validation requires implementing CI; full C++/STL remains unfinished. |
| Deleted function declarations in `cpp-core-v2` | Supported ordinary, special-member, operator, friend and template declarations participate in Clang checking and emit no executable definition. Selected deleted calls/addresses retain `TR0202`; other missing definitions retain `TR0203`. Deleted defaulted moves preserve selected copy fallbacks; guaranteed elision and move-only objects use existing lifetime lowering. Source/protocol and O0/O2 fixtures require implementing CI. See the [declaration contract](cpp-core-v2.md#deleted-function-declarations). |
| Const data members in `cpp-core-v2` | Supported scalar/record/pointer/callback/array fields, generic and nested classes, final-destination initialization and source-selected copy/move construction. Addresses and const reference/decay types remain intact, including const pointers with mutable pointees. Source-invalid writes and deleted assignments retain language diagnostics; deleted/defaulted-deleted declarations follow their separate contract. Paired source/protocol and O0/O2 fixtures require implementing CI. See the [const-member contract](cpp-core-v2.md#const-data-members). |
| Delegating constructors in `cpp-core-v2` | Ordinary and concrete generic classes, chains, copy/move delegation and selected constructor templates reuse the same final receiver. Target construction runs once; argument cleanup precedes the delegating body, and members are not initialized twice. Source selection, missing definitions and unsupported operations retain their checks. Paired source/protocol and O0/O2 fixtures require implementing CI; [inheritance and exception unwinding remain separate](cpp-core-v2.md#delegating-constructors). |
| User-provided class-template destructors in `cpp-core-v2` | Nonvirtual destructors, out-of-line definitions, explicit instantiation/specialization and checked selected exception specifications. Used definitions are required even for direct object returns; type-only/unevaluated queries keep unused bodies lazy. Internal receiver-pointer helpers preserve body-before-reverse-member/array cleanup and existing temporary/reference/parameter/result lifetimes. Bounded demand queue avoids forcing unused implicit wrappers. Explicit destructor calls and full C++17/STL remain unfinished; native validation requires implementing CI. |
| Defaulted class-template special members in `cpp-core-v2` | In-class/out-of-line default/copy/move constructors, copy/move assignment and nonvirtual destruction of admitted instances. Exact defaulting origin, concrete signatures, lazy queries and owned generated definitions retain Clang semantics. Member order, zeroing distinctions, source/destination identity, reference results and reverse cleanup use ordinary typed helpers. Explicit specialization cannot inherit primary defaulting. Native O0/O2 and protocol fixtures require implementing CI; complete C++17/STL remains unfinished. |
| Class-template operators and conversions in `cpp-core-v2` | User-provided operators, copy/move assignment and explicit/implicit conversions of admitted instances retain selected overloads, C++17 sequencing, aliases, result storage and lifetimes. Out-of-line definitions, explicit instantiation/specialization and per-instance scalar static locals use ordinary typed calls without runtime template parameters. Unused bodies/defaults remain lazy; selected declarations and all materialized bodies require source/definition checks. Allocation, standard headers and complete C++17/STL remain unfinished; native results require implementing CI. |
| Instantiated local classes and written directives in `cpp-core-v2` | Local-class members inside admitted function/member instances preserve concrete origin, ordinary calls, storage, lifecycle and per-instance scalar static locals; all materialized bodies are checked. Every explicit function-instantiation directive keeps written arguments, types, conversion names, qualifiers and attribute checks, including extern/no-effect repetitions. Canonical reuse creates no duplicate runtime function. Source budgets and existing restrictions remain; native results require implementing CI and full C++17/STL remains unfinished. |
| Concrete free function templates in `cpp-core-v2` | Up to 64 type/integer/bool/enum/nullptr_t parameters, scalar C++17 auto and dependent scalar types, array-bound deduction, explicit specialization/instantiation, resolved defaults, recursion and imports. Values become typed constants with no runtime template parameter. Equivalent arguments share instances; different values/types and primaries keep separate local types/static storage. Written value arguments and parameter types remain checked; unused generic bodies/defaults stay lazy. Unused implicit free specializations under sizeof/decltype/noexcept retain checked signatures and resolved specifications when the owned primary has a definition or is a non-friend namespace declaration with no definition; existing bodies stay lazy. Unused non-friend namespace ordinary/operator calls, with or without an owned primary definition, also require a completed source graph for selection, erased template defaults, actual arguments and consumed function defaults, including false results. Used instances and explicit instantiations still require concrete definitions. Unsupported dependent friend class-template forms, pointer/reference/class values and complete STL remain unfinished; native validation requires implementing CI. |
| Concrete parameter packs in `cpp-core-v2` | Type/scalar packs in admitted namespace function/operator and class templates; at most 64 primary parameters and 64 elements per pack. Expanded storage, typed sizeof... counts, resolved folds, reference collapse and existing lifetimes; exact owned origins and every materialized element remain checked. The same-list dependent count TypeLoc exception is metadata only. Empty fold patterns stay lazy. Unsupported dependent friend class-template forms, bases and complete C++17/STL remain unfinished; native results require implementing CI. |
| Scalar template parameter defaults in `cpp-core-v2` | Integer/bool/enum and scalar auto defaults for admitted function/operator/class/namespace-alias templates, earlier-parameter expressions, inherited defaults, deduction, specialization/instantiation and constexpr conversions. Equivalent explicit/omitted arguments share typed identities and static storage. Nondependent source is checked; dependent defaults stay lazy until a reached selected use or explicit declaration. Original/converted evidence preserves source checks, while failed substitution/conversion retains SFINAE fallback. No runtime template parameters. Pointer/reference/record values and complete C++17/STL remain unfinished; native validation requires implementing CI. |
| Partial declaration source checks in `cpp-core-v2` | Written class/variable partials and copied member variable partials retain successful primary argument and resolved parameter type source, even when inner arguments remain dependent or no partial is selected. Retained pack source does not waive C++ specialization ordering or deduction rules; invalid patterns remain TR0202. Generic full member variable source collection also retains pending arguments. Native CI is required. |
| Friend function templates in `cpp-core-v2` | Admitted ordinary/generic class bodies support free named/operator templates, ADL/private access, inner/outer defaults and packs, references, lifetimes, local classes and separate static identities. Exact copied/written declarations and compatible body context remain distinct. Canonical namespace merges preserve their existing identities. Unproved normalization/copy chains and unsupported dependent friend class-template forms remain separate work; native behavior requires implementing-revision CI. |
| Friend class templates in `cpp-core-v2` | Ordinary/generic granting classes support exact class-template targets, namespace introductions, existing and supported qualified targets, access by specializations and shared target/static identity. Original written defaults are invalid; inherited defaults remain checked. Exact written/copied target sources, lookup/default headers and actual definitions stay distinct. Unsupported dependent friend representations remain separate work; native behavior requires implementing-revision CI. |
| Ordinary function pointers in `cpp-core-v2` | Typed default-ABI scalar/reference signatures, defined ordinary free/static targets, indirect postfix capture before arguments, callback parameters/results, fields/arrays and constant global/static callback storage. Unsupported callback forms, independent ABI/layout checks and standalone-only scope are specified in the [callback contract](cpp-core-v2.md#ordinary-function-pointers). Native validation requires implementing-revision CI. |
| Concrete function-template pointers in `cpp-core-v2` | Explicit and target-deduced free/static template instances, supported owners and visible friends, exact selected source checks, shared canonical direct/indirect function and static-local identity. Default callback ABI/signature restrictions and standalone scope remain in force. See the [template callback contract](cpp-core-v2.md#concrete-function-template-pointers); native validation requires implementing-revision CI. |
| Callback variable templates in `cpp-core-v2` | Constant/zero-initialized namespace and static-member instances, supported partial/full owners, fixed/dependent callback types and direct auto, exact declaration/type/initializer sources, canonical storage and independent reseating. Default callback and standalone limits remain; see the [storage contract](cpp-core-v2.md#callback-variable-templates). Native validation requires implementing-revision CI. |
| Instantiated non-template friend types in `cpp-core-v2` | Admitted generic class bodies retain type-parameter, alias, nested-type and specialization grants using exact original/substituted sources. Embedded Sema checks access; ignored nonclass types still need source checks. No runtime friendship entry is added. Unsupported dependent friend class-template forms, type expansions and unproved copy chains remain separate work; native validation requires the implementing revision. |
| Instantiated non-template friends in `cpp-core-v2` | Admitted generic class bodies retain named/free-operator friends, ADL/private access, canonical namespace merging, local classes and scalar static locals without a receiver. Exact original/selected/granting sources remain separate; different normalized original signatures require independent complete nondependent type/default/noexcept evidence. Unsupported dependent friend class-template forms/type expansions remain unfinished. Native CI is required; normal source fixtures do not prove AST-merge normalization coverage. |
| Member class templates in `cpp-core-v2` | Ordinary named record owners support primaries, partial/full specializations, defaults, bounded packs and out-of-line definitions. Concrete types, field dependency order, method receivers, lifetimes and scalar static identity compose with supported member function/alias/variable templates. Inheritance, allocation-failure handling and full C++/STL remain unfinished. Eighteen O0/O2 checkpoints and paired protocol fixtures require implementing-revision native CI. |
| Member class templates with template owners in `cpp-core-v2` | Nested primary/partial instances, direct full specializations in concrete outer scopes and own member-template specializations preserve distinct outer/inner parameter levels, definition origins, layouts, receivers and scalar static objects. Hidden copied partials retain resolved source checks even when unselected. Copied full declarations follow the separate full-source contract; ordinary nested generic records follow their own checked body contract. Native CI of the implementing revision is required. |
| Copied class-scope full member classes in `cpp-core-v2` | Original dependent full declarations and actual concrete copies retain separate checked argument/default/type sources, exact full body origins and outer substitutions. The full body adds no parameter level. Existing layouts, member templates, receivers, lifetimes and scalar static identity apply; unused copies are checked. Inheritance, allocation-failure handling and complete C++/STL remain unfinished. Native CI of the implementing revision is required. |
| Ordinary nested classes in generic owners in `cpp-core-v2` | Named ordinary member records, concrete copies and own written specializations preserve zero template levels, exact body origins, lazy uninstantiated bodies and existing layout/receiver/lifetime/static-storage rules. Member templates compose with checked outer substitutions. Every explicit member-class directive retains its written qualifier, including extern/no-effect repetitions. Anonymous records, unions, unsupported dependent friend class-template forms, friend-type expansions, inheritance, allocation-failure handling and full C++/STL remain unfinished. Paired protocol fixtures and seventeen O0/O2 checkpoints require implementing-revision native CI. |
| Concrete member variable templates in `cpp-core-v2` | Scalar static members in admitted records and concrete outer primary/partial/full instances; defaults, bounded packs, inner partial/full and own member specializations, inline and out-of-line definitions. Exact prior declarations and selected source are checked; equivalent instances share canonical storage, while other arguments retain independent objects. Non-inline const reads need no storage; evaluated addresses/references require definitions. Twenty-two O0/O2 checkpoints and paired protocol/storage/receiver/relocation fixtures require implementing CI. Dependent outer class-scope full specializations retain original and concrete source: resolved argument/default/parameter-type syntax is checked immediately and pending source after instantiation. Callback results follow their separate row; other results, full C++/STL remain unfinished. |
| Concrete member alias templates in `cpp-core-v2` | Admitted ordinary records, including nested records, and concrete class primary/partial/full instances; type/scalar/auto/enum arguments, defaults and bounded packs; supported value, pointer, reference, array and record results. Exact outer/inner source and origin checks precede erasure. Nondependent declarations are checked even when unused; dependent underlying types remain lazy until substitution. Paired source/protocol, nine O0/O2 checkpoints and relocation require implementing CI. Allocation and full C++/STL remain unfinished. |
| Concrete member function templates in `cpp-core-v2` | Named/static methods, operators, constructors and conversions of admitted records and class instances, bounded type/scalar packs, defaults, external definitions and specialization. Inner/outer identities retain shared or distinct code and storage. Selected calls, defaults, materialized bodies and explicit directives preserve exact source; receivers, references, results and lifetimes use existing typed operations. Paired source/protocol, 20 O0/O2 checkpoints, closure and relocation require implementing CI. Inheritance, allocation-failure handling and full C++/STL remain unfinished. |
| Namespace scalar variable templates in `cpp-core-v2` | Integer/bool/enum zero or constant initialization, resolved auto, selected partials, full specializations, defaults and bounded type/scalar packs. Source-defined C++17 traits feed assertions, if constexpr and other template arguments. Equivalent instances share global storage; type-only uses do not force unused definitions. Actual use/default, first/definition type and materialized initializer source remain checked in the exact selected instance context. Paired source/protocol, 20 O0/O2 storage checkpoints, closure and relocation fixtures require implementing CI. Member variables and callbacks follow their separate rows; other result types, complete C++/STL remain unfinished. |
| Namespace class-template partial specializations in `cpp-core-v2` | Selected type/scalar/auto/pack patterns, primary fallback, ordering, full-specialization precedence and admitted concrete members retain separate primary and deduced argument identities. Exact successful deduction and substituted pattern source are checked, including non-type parameter types and empty packs. Paired source/protocol, 18 O0/O2 runtime checkpoints, storage/lifetime, closure and relocation fixtures are included; native results require the implementing revision's CI. Existing 64-entry bounds apply; template-template parameters, bases and full standard headers remain follow-up work. |
| Namespace alias templates in `cpp-core-v2` | Owned type/scalar/auto parameters, concrete packs, defaults, alias chains, namespace imports and supported scalar/void/pointer/reference/array/class types. Exact reached source uses retain written arguments and substituted underlying TypeLocs; canonical records/functions/static objects are reused. Selected defaults and non-type parameter types preserve caller context, exact deduction evidence and explicit declarations; empty deduced function packs retain their parameter type substitution. Limits: 64 parameters/elements/depth and 200000 source units. Member aliases follow their separate row; template-template parameters and full STL remain unfinished. |
| Namespace operator function templates in `cpp-core-v2` | Ordinary free operator templates retain deduction, ADL, explicit calls, specialization/instantiation, canonical local/static identity and checked source/definitions. Explicit parameters, references and record result destinations use existing typed calls with C++17 sequencing and full lifetime cleanup. Iterator free operators are included. Unsupported dependent friend class-template forms, allocation-failure handling, standard headers and complete C++17/STL remain unfinished; native validation requires implementing CI. |
| Resolved constexpr-if in `cpp-core-v2` | Ordinary and admitted concrete-template constant branch selection emits only the selected substatement, preserves runtime init/condition-variable storage and reverse cleanup, and avoids discarded automatic storage under outer switch registration. Ordinary functions check both source branches; Clang omits discarded dependent template branches. The stricter definition requirement remains; C++23 consteval branches stay excluded. Native validation requires the implementing revision; full C++/STL remains unfinished. |
| Inline namespaces in `cpp-core-v2` | Owned named/anonymous inline namespaces, transitive visibility, reopening, combined qualified lookup and bidirectional ADL retain original global/function/type identities. Different version namespaces remain distinct. Aliases, using imports and macro-spelled C++17 forms are included; explicit C++20 nested inline syntax and unsupported source remain excluded. Native validation requires the implementing revision; full C++/STL remains unfinished. |
| Resolved namespace imports in `cpp-core-v2` | Namespace aliases, using-directives and ordinary using-declarations in namespace/block scopes retain original function, object and type identities, resolved lookup, defaults and cleanup. Repeated/comma imports and unscoped namespace/local enumerators are included. Class imports, inherited constructors, unsupported template forms, foreign targets and C++20 enumerator imports remain excluded. Native validation requires the implementing revision; full C++/STL remains unfinished. |
| Statically initialized scalar locals in `cpp-core-v2` | Non-volatile integer/bool/enum static locals use zero or fully checked constant initialization and preserve values, addresses and escaped aliases across calls, recursion and lexical exits. Different scopes and overloads retain distinct objects; switch/loop entry does not create an automatic shadow or repeat initialization. Static locals in constexpr functions, TLS and unsupported static local types retain their separate restrictions. Dynamic local initialization follows the next row. Native validation requires the implementing revision; full C++/STL remains unfinished. |
| Dynamic local static initialization in `cpp-core-v2` | First-use scalar/pointer/callback/record/fixed-array initialization and reference bindings to existing objects in non-constexpr functions, including const objects; required destructors follow the static destruction contract. Actual parameters/locals/this, canonical storage, zero initialization, constructor destinations and full-expression cleanup are preserved. CFG-verified ownership and native lock-free 32-bit acquire/release guards synchronize callers; AArch64 helpers disable outlining and inlining. Paired source/protocol, malformed-IR, O0/O2, sixteen-thread visibility and assembly checks require implementing CI. Dynamic lifetime-extended temporaries and nonlocal startup follow their own contracts. TLS, exceptions/retry and complete C++/STL remain unfinished. |
| Named nested records in `cpp-core-v2` | Named non-template nested classes preserve source access, canonical scope identity and their own storage/receiver. By-value field and array dependencies are emitted first; pointer cycles keep forward declarations. Fixtures cover aliases, factories, out-of-line/local types, copy/move, cleanup and nested iterators. Anonymous nested records, templates and inheritance remain restricted; native validation requires the implementing revision. |
| Non-template friends in `cpp-core-v2` | Resolved friend functions/types preserve source access, hidden-friend ADL, selected operators, defaults and canonical redeclarations. Runtime behavior uses ordinary typed calls and storage. Fixtures cover legal grants, illegal access/lookup, factories, aliases, ADL ranges and cleanup. Unsupported dependent friend class-template forms, friend-type expansions and unsupported friend forms stay rejected; native results require the implementing revision. |
| Nonpublic data members in `cpp-core-v2` | Private/protected fields in supported standard-layout classes retain Clang access checks and ordinary typed storage. Fixtures cover factories, defaults, aliases, generated copies/moves, private arrays and cleanup; illegal external access stays rejected. Mixed-access non-standard-layout classes, unsupported dependent friend class-template forms, inheritance and anonymous nested records remain separate work. Native results require the implementing revision. |
| Local record structured bindings in `cpp-core-v2` | Automatic local direct-member decomposition of source-owned non-volatile trivial standard-layout aggregates with public supported scalar or ordinary object-pointer fields. `auto` copies or directly constructs one hidden value object; `auto&`, `const auto&` and `auto&&` alias fields with their actual cv qualification. Initialization occurs once; exact extending temporary owners retain their lexical lifetime, while aliases add no lifetime. C++17 `if`/`switch` init-statements and ordinary `for` initialization are allowed; decomposition condition variables in `if`/`while`/`for`/`switch` remain rejected. User tuple-like decomposition, unions/bases, nested or array fields, reference/mutable/bit-field or nonpublic fields, volatile/nontrivial records, static/thread-local/global storage remain excluded. Native arrays follow their separate binding contract. See the [local record contract](cpp-core-v2.md#local-record-structured-bindings). |
| Local native-array structured bindings in `cpp-core-v2` | Automatic local value and reference decomposition of supported native fixed arrays, including multidimensional row bindings. Sources execute once; lvalue/xvalue value forms preserve selected element copy/move operations and per-element default-argument cleanup, while prvalues initialize the destination directly. Existing supported nontrivial source-record construction and reverse array destruction are retained. Reference forms preserve cv qualification, alias identity and exact complete-object temporary extension. Existing type, extent, source and expansion limits apply. User tuple-like decomposition, variable/unknown/zero extents, unsupported element operations, static/thread-local/global storage and condition variables remain excluded. See the [local array contract](cpp-core-v2.md#local-array-structured-bindings). |
| Local SDK structured bindings in `cpp-core-v2` | Automatic local decomposition of admitted `std::pair`, `std::tuple` and nonempty `std::array` storage. Value/reference owners, value/reference/mixed elements, shallow const and lvalue/rvalue reference collapsing preserve aliases and independent value copies. Exact retained SDK size/element traits and selected `get` declarations are checked before lowering. Owner full-expression cleanup precedes hidden reference initialization; exact complete-object temporary extension and scope cleanup are retained. User tuple protocols, source trait/get specializations, volatile or unsupported elements, static/global declarations and condition variables remain excluded. See the [SDK binding contract](cpp-core-v2.md#local-sdk-structured-bindings). |
| Range-based `for` in `cpp-core-v2` | Supported fixed arrays and source-defined member/ADL ranges use typed calls and separate range/iteration cleanup scopes. Includes values, references, admitted record/native-array/SDK structured bindings, record iterators, distinct sentinels and abrupt exits. Binding owners initialize from the selected dereference once per iteration, preserving native-array element copy/default-argument cleanup and reverse destruction. O0/O2 and protocol fixtures check one-time initialization, storage identity and destruction order. Native results require the implementing revision; unsupported class-template forms, standard headers and STL containers remain separate work. |
| Switch in `cpp-core-v2` | Implemented using existing verified branch/label/jump IR, with O0/O2 execution and source rejection cases for selector effects, fallthrough, nested entry and loop control. GNU ranges and other attributes remain excluded. New switch cases still require revision-specific native CI evidence. |
| Pointer arithmetic in `cpp-core-v2` | Object-pointer offsets/differences and increment/compound assignment use verified strides and typed null/zero helpers. Includes forged-IR bounds checks and O0/O2 execution fixtures for arrays, rows, records and operand sequencing. Native results must be established for the implementing revision; full STL remains unfinished. |
| Object pointer ordering in `cpp-core-v2` | Relational comparisons preserve array/subobject/equal-pointer rules and choose a consistent order for unrelated objects through an independently verified unsigned address carrier on native x86/AArch64. Composite types, qualifiers, one-time operand evaluation and source/wire cast restrictions remain checked. Source, forged-IR and O0/O2 fixtures require implementing CI. See the [ordering contract](cpp-core-v2.md#object-pointer-ordering). |
| Reference members in `cpp-core-v2` | Object-reference fields use checked pointer carriers: construction binds, ordinary access dereferences, and copy/move preserves aliases. Const containers retain mutable referents; source-deleted operations remain deleted. Automatic aggregate temporaries follow exact Clang ownership and container-before-temporary cleanup. Constant static aggregates and dynamic local aggregate groups retain storage identity; constant and runtime materializing default elements retain distinct identities. A bounded private semantic expansion preserves outer-reference lifetimes and exact omitted-element cleanup, including one-element arrays; ordinary AST consumers keep their existing behavior. Source/protocol, IR, O0/O2 and concurrent-reader fixtures require implementing CI; full C++/STL remains unfinished. See the [binding contract](cpp-core-v2.md#reference-members). |
| Live rvalue references in `cpp-core-v2` | `T&&` aliases, parameters/results, conditional xvalues and ordinary `&&` methods retain the address of existing live scalar, pointer, record and array objects. Named rvalue references remain lvalues; resolved overloads and admitted source copies are preserved. Fixtures cover signatures, aliases, sequencing, arrays, cleanup counts and relocation. Static lifetime extension and unsupported moves remain excluded; full-expression temporary calls follow their separate row; native results require the implementing revision. |
| Ordinary methods in `cpp-core-v2` | Named nonvirtual instance/const/ref-qualified and static methods of admitted records use verified ordinary calls with an explicit this pointer where required. Protocol checks cover signatures, identity and receiver copies; O0/O2 no-inline fixtures cover mutation, const overloads, reference returns and receiver/argument effects. Unsupported special-member forms and STL remain excluded; temporary receivers follow their separate row; native results require the implementing revision. |
| Ordinary constructors in `cpp-core-v2` | User-provided default/converting/explicit constructors for standard-layout records with admitted copying and destruction. Fixtures check final destination identity, field declaration order, per-element array construction, materialization, hidden signatures and old-profile rejection. Exceptions and STL remain outside this increment; native results require the implementing revision. |
| Record call storage in `cpp-core-v2` | By-value record parameters use separate caller-prepared objects; record results use explicit destination pointers. Source-required copies and reference aliases remain intact. Protocol fixtures cover hidden signatures, direct forwarding, parameter separation and v1 compatibility; O0/O2 no-inline fixtures cover identity, mutation, recursion, receiver sequencing and nested initialization. User moves follow the separate row below; this convention does not admit STL; native results require the implementing revision. |
| Record destruction in `cpp-core-v2` | Ordinary user destructors and implicit containing-record destruction use typed calls and explicit cleanup at normal scope/full-expression exits. O0/O2 no-inline fixtures cover reverse local/member/array order, branches, loop jumps, parameter/result ownership, temporary completion order and captured conditions/return values. Protocol fixtures check helper signatures, ownership, reverse members and relocation. Exception unwinding remains excluded; explicit destruction and static lifetime extension/destruction follow their own contracts; native results require the implementing revision. |
| User copy operations in `cpp-core-v2` | Ordinary user-provided copy constructors and copy assignment with lvalue-reference sources execute through checked destination/receiver calls. O0/O2 fixtures cover selected source overloads, side effects, actual object identities, returned aliases, lifetime counts and operator-vs-member-call ordering. Protocol fixtures check selected functions, no extra prvalue copying, full signatures and relocation. Broader ordinary operators follow their separate row; native results require the implementing revision. |
| User move operations in `cpp-core-v2` | Ordinary user-provided move construction and assignment from live `R&&`/`const R&&` sources preserve selected overloads, actual destinations, source mutations, returned aliases and syntax-dependent operand order. Explicit constructors and ref-qualified assignment keep their source rules. Moving leaves normal source/target cleanup intact. O0/O2 and protocol fixtures cover these effects, complete signatures, direct prvalue forwarding and relocation. Static lifetime extension, exceptions, templates and full STL remain in development; native results require the implementing revision. |
| Generated moves in `cpp-core-v2` | Implicit and explicitly defaulted move construction/assignment preserve selected member copy or move operations, nested array order, actual storage and normal source/target cleanup. Trivial operations preserve stored pointers; generated field defaults do not rerun. Assignment reads source values after operand effects. Existing implicit trivial inline temporary operations remain supported with separate full-expression and automatic-reference lifetime contracts. O0/O2 and protocol fixtures cover fallback, order, aliases, defaults, owners, lazy definitions, typed array stores and relocation. Full C++/STL remains in development; native results require the implementing revision. |
| Ordinary operators in `cpp-core-v2` | Member/free overloads preserve selected calls, C++17 sequencing, reference aliases, by-value parameters and record results. Overloaded logical operators evaluate both operands. Free assignment parameters initialize RHS-first in both syntaxes and are destroyed in reverse order. Ordinary assignment signatures admit supported value/result types; generated special-member restrictions remain. O0/O2 and protocol fixtures cover operator categories, order, lifetimes, signatures and relocation. Allocation-failure handling and complete STL remain in development; native results require the implementing revision. |
| Conversion functions in `cpp-core-v2` | Ordinary live-receiver conversions preserve the selected call, explicit/contextual selection, reference aliases and direct object-result destinations. Following standard conversions and selected copy/move operations remain visible. Const/ref qualifiers, constexpr and noexcept follow C++17. O0/O2 and protocol fixtures cover effects, lifetimes, signatures, cleanup and relocation. Static lifetime extension and complete STL remain in development; native results require the implementing revision. |
| Full-expression temporary calls in `cpp-core-v2` | Scalar/record temporary reference arguments and temporary receivers retain actual storage until the full-expression ends, after the selected call and callee parameter cleanup. Record subobjects share the same owner; conditions and loops preserve guarded reverse destruction. Fixtures cover real addresses, operators/conversions, user/generated moves, result destinations, cleanup and relocation. Static lifetime extension remains excluded; standalone fixed-array temporaries follow their separate contract; native results require the implementing revision. |
| Automatic reference lifetime extension in `cpp-core-v2` | Ordinary automatic local references retain admitted scalar/enum/pointer/record temporaries in one actual destination until their lexical scope ends. Braces preserve aliases; record subobjects keep the complete owner where C++ grants extension. Nested full-expression temporaries retain shorter lifetimes. Fixtures cover copies/moves, returns, conditional owners, loop exits, guarded cleanup and relocation. Static references and reference fields follow their separate contracts; TLS and full STL remain unfinished; standalone fixed arrays follow their separate contract; native results require the implementing revision. |
| Default arguments in `cpp-core-v2` | Admitted functions, methods, call operators and user constructors evaluate resolved defaults at each omitted argument, preserving declaration lookup, references and actual value destinations. User copy/move constructors can have trailing defaults. Array omitted elements and generated copies clean default temporaries per element; explicit clauses retain the enclosing full expression. Unused and overridden non-template defaults remain inspected; template defaults are checked once instantiated. Native evidence requires implementing CI; templates and complete STL remain unfinished. |
| Void expressions in `cpp-core-v2` | Void casts, void()/void{}, supported aliases, calls, returns, comma expressions and conditional branches retain operand effects and existing temporary cleanup. Discarded nonvolatile lvalues are not loaded; record/array temporaries still construct and destroy normally. The protocol contains no void storage or value operands. Full source checks remain active in constant, query, dead and discarded contexts; unsupported types, volatile objects and complete STL remain excluded. Native evidence requires implementing CI. |
| Empty records in `cpp-core-v2` | Empty standard-layout records and stateless callable/conversion objects retain one-byte size/alignment, actual storage, selected operations and cleanup. Source fields/offsets stay empty; an internal NC byte provides storage. Trivial copies still evaluate operands, arrays count empty elements against budgets, and the consumer verifies layout and initializer arity. Fixtures cover identity, parameter/result destinations, lifetimes and manifest consistency; native evidence requires implementing CI. Inheritance, virtual dispatch, templates and complete STL remain excluded. |
| Standalone array temporaries in `cpp-core-v2` | Bounded scalar/enum/pointer/record arrays have one actual destination and complete owner, including multidimensional arrays, omitted fillers, discarded values, calls, decay/indexing and automatic reference extension. Elements initialize in order and are destroyed in reverse order; aliases retain typed addresses. Fixtures check element identity, cleanup, query purity, resource limits and relocation. Static lifetimes and reference fields follow their separate contracts; TLS and complete STL remain unfinished; native results require the implementing revision. |
| Source-defined allocation in `cpp-core-v2` | Single-object new/delete preserve selected global/class/template allocator calls, exact layout size, placement/default-argument lifetimes, returned storage identity, source cv and nonthrowing null behavior. Delete captures once, destroys first and passes the saved address plus selected size/alignment. Explicit placement reuse shares checked alias carriers; new objects have no lexical cleanup. Untouched implicit global sized delete/delete[] may forward to the matching checked namespace unsized definition; explicit sized replacements remain authoritative, and original array cookie metadata is retained. Other missing default/reserved runtime remains TR0203. Paired protocol cases and 27 O0/O2 runtime checkpoints require implementing CI. Array expressions follow their separate row; allocation-failure handling, exceptions, standard headers and full C++/STL remain unfinished. See the [contract](cpp-core-v2.md#single-object-allocation-and-placement-reuse). |
| Explicit destruction in `cpp-core-v2` | Direct nonvirtual record destruction and scalar pseudo-destructor calls preserve receiver effects, const receiver addresses and existing reverse cleanup. Unevaluated template queries keep bodies lazy; explicit calls retain automatic cleanup obligations. Independently checked `memory_lifetimes` enables recursive `may_alias` carriers without weakening types, layout or const permissions. Source/protocol and saved-NC O0/O2/strict-aliasing fixtures require implementing CI. Allocation-failure handling, throwing runtime array-new bounds, exceptions, standard headers and full C++/STL remain unfinished. See the [contract](cpp-core-v2.md#explicit-destruction). |
| Noexcept in `cpp-core-v2` | Standard resolved `noexcept`, computed true/false specifications and C++17 `throw()` retain source semantics. Constant queries account for selected functions and temporary destruction without executing operands or creating owners. Written operands/specifications remain inspected, even in unused code. O0/O2 and protocol fixtures cover effects, special members, redeclarations, bool literals, signatures and relocation. Throwing, catching and stack unwinding remain in development; native results require the implementing revision. |
| Generated/defaulted lifecycle in `cpp-core-v2` | Implicit and explicitly defaulted default constructors preserve final destinations, declaration order, nested member/array construction and C++ default/value initialization. In-class/out-of-line defaulted destructors use reverse member cleanup. Fixtures cover lazy trivial and unevaluated definitions, transitive discovery, complete signatures, identity, cleanup, zero-initialization differences and relocation. Exception unwinding and STL remain outside this milestone; native results require the implementing revision. |
| Default member initializers in `cpp-core-v2` | Supported field defaults retain declaration/element order, actual destination identity and nested `this` contexts. Explicit initialization overrides the selected field; implicit/defaulted copies and assignment do not rerun defaults, while user copy constructors can select defaults for omitted members. Constructor and aggregate temporary cleanup boundaries remain distinct. Written unused/overridden defaults are checked. Fixtures include partial arrays, const complete objects, lazy construction, signatures and relocation; native results require the implementing revision. |
| Generated copy construction in `cpp-core-v2` | Implicit and explicitly defaulted copy constructors retain selected member copying for nested records and multidimensional arrays. Source arrays are captured once; elements use actual destinations in increasing index order. O0/O2 fixtures check copy effects, mutable sources, pointers, by-value/return storage and destruction counts; protocol fixtures check canonical signatures, selected calls, exact source/destination indices, trivial field copies, lazy definitions and relocation. Broader C++/STL remain in development; native results require the implementing revision. |
| Generated copy assignment in `cpp-core-v2` | Implicit and explicitly defaulted assignment preserves selected member calls, nested array loops, source order and receiver reference results. Generated trivial array copies use bounded typed stores without external memory-copy calls, including records with nontrivial lifecycle. Trivial assignment captures references before reading source values. O0/O2 fixtures cover aliases, mutable sources, self/chained assignment, side effects and destruction counts; protocol fixtures check helper signatures, loops, typed stores, captures, builtin rejection, lazy definitions and relocation. Templates and complete STL remain in development; native results require the implementing revision. |
| Multi-file project translation | P3A implemented: compilation-database selection, owned headers, per-unit semantic analysis, ODR/linkage checks, combined source/header emission, and original/generated program/library comparison at `-O0`/`-O2`. |
| NeverC math mappings | P3B implemented behind explicit `cpp-math-v1`, pinned SDK/declaration provenance, exact runtime capability checks, and a runtime link probe. The [mapping gates](runtime-mapping.md) include numeric/environment differentials and installed output execution. |
| C string and memory operations from `<cstring>` in `cpp-core-v2` | Exact pinned `std::strlen`, `std::strspn`, `std::strcspn`, `std::strcmp`, `std::strncmp`, `std::memcmp`, both const-preserving `std::memchr`, `std::strchr`, `std::strrchr`, `std::strpbrk` and `std::strstr` overloads, plus `std::strcpy`, `std::strncpy`, `std::strcat`, `std::strncat`, `std::memcpy`, `std::memmove` and `std::memset` calls lower to byte scans or writes without a runtime libc call. Six-target protocol and O0/O2 execution check unsigned-byte ordering, embedded zero bytes, zero counts, overlapping and nonoverlapping byte moves, filling, and one-time argument evaluation. Global C names, other string and memory functions, and quoted headers remain rejected. See the [cstring contract](cpp-core-v2.md#c-string-scans-from-cstring). |
| `<string_view>` metadata and runtime in `cpp-core-v2` | The pinned C++17 header and its 240-file platform-free closure parse on all six core targets. Authenticated metadata exposes `size_type`, `npos`, and constant size/alignment queries. The exact `char`/`char_traits<char>` view supports default, copy, pointer-and-length, and zero-terminated pointer construction; copy assignment; `size`, `length`, `max_size`, `empty`, `data`, pointer and reverse iterators, read-only element access, prefix/suffix removal, member `swap`, all six non-template `compare` overloads over whole views, positional ranges and C-string or counted pointer inputs, six free comparison operators, `find(char, size_t)`, `find(string_view, size_t)`, `rfind(char, size_t)` and `rfind(string_view, size_t)`, plus zero-terminated and counted pointer patterns for both directional searches; four character-set search families over character, view, C-string and counted pointer sets, all with their pinned default positions; `substr(size_t, size_t)` and `copy(char*, size_t, size_t)` with their default positions and counts. NeverC resource shims supply the target `mbstate_t` layout and `EOF` without admitting C stdio calls. Other view types and operations remain unsupported. See the [string-view contract](cpp-core-v2.md#string-view-header-and-metadata-from-string_view). |
| `<string>` in `cpp-core-v2` | The pinned C++17 header and its 286-file libc++/resource closure parse with reduced transitive includes. `std::string` exposes `size_type`, `npos` and constant size/alignment queries. For the default `char` specialization, authenticated default, C-string, pointer-and-length, raw or wrapped character range, count-and-character fill, one-argument initializer-list, copy, move, string-source substring and string-view construction, conversion to string_view, whole or sliced view-source append/assign/positional insert/replace and view operator+=, view-source compare and six find/character-set search families, copy and move assignment, assignment from `const char*`, `char`, or an initializer list, destruction, size/length/capacity/max_size/empty/get_allocator, data/c_str, mutable and const begin/end, cbegin/cend, rbegin/rend and crbegin/crend iterators, subscript, mutable and const front/back access, clear, push_back(char), pop_back, reserve(size_type), shrink_to_fit() and its C++17 reserve() alias, both resize overloads, append(const char*, size_type), append(const char*), append(size_type, char), append(const string&), string-source slice, initializer list, or raw/wrapped character range, operator+=(char/const char*/const string&/initializer list), all twelve operator+ forms, assign(const char*), assign(const char*, size_type), assign(const string&), assign(size_type, char), assign(initializer list), string-source slice, or raw/wrapped character range, positional erase with default arguments, iterator single/range erase, five positional insert overloads including string-source slices, iterator-position insert for characters, fills, raw or wrapped ranges and initializer lists, five positional replace overloads including string-source slices, and iterator-range replace for strings, C strings, counted pointers, fills, raw or wrapped ranges, and initializer lists, copy(char*, size_type, size_type), substr(size_type, size_type), member/free swap, all six non-template `compare` overloads over whole strings, positional ranges and C-string or counted pointer inputs, six string/string relation operators, twelve string/C-string relation overloads, and find/rfind and four character-set searches for character, string, C-string, and counted pointer patterns have direct lowering across both pinned libc++ string layouts. Host O0/O2 fixtures cover inline and allocated strings, independent copies and substrings, capacity reuse and growth, target-specific max_size values and 23-character capacity boundaries, moves, clearing, push/pop, resize/reserve/shrink-to-fit, fill, pointer, string and range append with self-reference, operator+=, initializer-list construction, assignment and append, lvalue and rvalue concatenation, self-referenced assignment, pointer, character and range assignment, in-place positional and iterator erase, positional and iterator insert, string-source slices, positional and iterator-range replace, byte copy, swap without allocation, unsigned-byte comparison, forward/reverse and character-set search, mutable, const and reverse traversal, iterator base/arrow/subscript, prefix and postfix movement, offsets, compound offsets, equality/difference, and lifetime release; six target triples pass frontend translation. Other modifiers, character and allocator types, and throwing length/allocation paths remain unsupported. The minimal C `stdio.h` shim supplies `remove(const char*)` for libc++ overload resolution but admits no runtime C stdio call. See the [string header contract](cpp-core-v2.md#string-header-and-metadata-from-string). |
| `<unordered_map>` metadata and runtime in `cpp-core-v2` | The pinned `std::unordered_map<int, int>` with exact SDK default hash, equality and allocator admits aliases, public type members, type identity and target layout queries. Its 271-file closure parses on all six core targets. Default lifetimes, runtime pointers/references, size/load observers, both `operator[]` overloads, `count`, key `erase`, `clear`, `rehash`, `reserve`, bucket queries, capacity limits and member `swap` use authenticated storage and source heap hooks. Mutable/const iterator values, conversion, dereference/arrow, increment/equality, `begin`/`end`, `cbegin`/`cend`, `find`, range loops and structured bindings retain authenticated node order and const-key references. Iterator and range erasure return the next mutable iterator. Int-reference and int-pair insert/emplace, try_emplace and insert_or_assign, with their hint forms, preserve duplicate results and allocation-time value reads; zero-argument emplace and hint-only emplace_hint retain SDK candidate-node allocation before lookup and deletion on duplicate keys; piecewise int/int emplace and hint forms retain authenticated tag/tuple forwarding and candidate construction after allocation; other emplace argument types remain separate work. Allocator-only and allocator-extended copy/move constructors plus get_allocator retain stateless default-allocator semantics and argument effects. Bucket-count constructors retain exact default policies, authenticated omitted arguments, allocator shorthands and SDK bucket rounding after argument evaluation. Raw int-pair, default-map-iterator and exact value_type initializer-list constructors compose with bucket/policy and allocator forms, initial rehash before source reads and first-value duplicate insertion. hash_function and key_eq return exact default stateless functors with single receiver evaluation and existing functional-object copying/call behavior. Local iterator values and bucket begin/end/cbegin/cend retain three-word node/index/count storage, const conversion and bucket-bounded traversal; local iterator input ranges retain captured bucket metadata for insertion and constructors. Node handles preserve ownership and stable element addresses across extract, move and node insertion; ordinary duplicates return ownership in result.node, hinted duplicates retain the source. Member/ADL swap and const-handle mutable key/mapped access are authenticated. Same-default-map lvalue/rvalue merge preserves node addresses, retains duplicate ownership in the source and completes destination preparation before unlinking. Initializer-list assignment preserves capacity, load policy and C++17 operand order while reusing nodes; duplicate reused candidates are freed, correcting the documented pinned-SDK ownership leak. Native equivalence excludes only that explicitly retained defect. Insert-return records support exact implicit SDK move construction/assignment and direct std::swap, retaining member order around node destruction and source-state reads. Copy/move construction and assignment retain SDK node reuse, bucket storage, transferred addresses, sentinel repair and source heap-hook ordering. Mutable/const equal_range and raw-pair-pointer, default-map-iterator and initializer-list range insertion retain unique-key order, first-value duplicate behavior and single endpoint evaluation. `at`, custom policies, other element types and source redeclarations remain rejected. See the [metadata contract](cpp-core-v2.md#unordered-map-metadata-from-unordered_map). Nonmember equality/inequality compares contents independently of buckets and insertion order; exact qualified/ADL swap exchanges storage and repairs sentinels while retaining node addresses. Both operands are evaluated once; reference-only use needs no heap definitions. Global/local mutable/const iterators compose with exact std::distance, std::advance and std::next, preserving by-value captures, referenced cursors and bucket metadata through checked forward loops. Generic `std::swap<T>` additionally accepts the default map, node handles and mutable/const global/local iterators, preserving ownership, sentinel links and bucket metadata through authenticated move/destructor closures. Unused node/result aliases and pointer/reference/array identity queries authenticate and complete SDK storage without requiring heap definitions. Insert-return records also admit implicit default/value construction, with value-only bool zeroing, arrays/source fields/factories and existing ordered aggregate initialization. |
| `<vector>` runtime in `cpp-core-v2` | The pinned C++17 header and its 300-file libc++/resource closure parse on all six core targets. Authenticated `std::vector<T, std::allocator<T>>` uses the exact three-pointer libc++ layout for non-boolean integer, floating, object pointer or void pointer elements; source-owned standard-layout records with trivial default/copy/move construction, assignment and destruction; recursively admitted, assignable `std::pair` values with trivial copy/move construction and destruction, including two convertible scalar arguments to back or positional emplace; authenticated trivially assignable `std::array` values; authenticated trivial scalar, nested scalar optional, assignable fixed-array, or source-owned trivial-record `std::optional` values; and exact pinned `std::string`, admitted `std::unique_ptr<T, D>`, or recursively admitted `std::vector` owning elements. Direct lowering for trivial elements covers default, bounded count/fill/list, pointer and wrapped iterator range, copy and move construction; copy, move and initializer-list assignment; destruction; size, capacity, max_size, empty, get_allocator, data, element/front/back access; clear, push/pop, zero- or one-argument `emplace_back` with exact element types, begin/end, rbegin/rend, cbegin/cend, crbegin/crend and const iteration, iterator base/arrow/subscript, prefix and postfix movement, offsets, compound offsets, equality/difference and mutable-to-const conversion; reserve/resize/shrink_to_fit; single-value lvalue/rvalue, counted-value, pointer and wrapped iterator range, and initializer-list insert; zero- or one-argument positional emplace with exact element types; counted-value, pointer and wrapped iterator range, and initializer-list assign; single-position and range erase; member/free swap; all six vector/vector comparison operators for arithmetic and complete object pointer elements, and equality/inequality for void pointer elements. Incomplete object pointers remain outside the core-v2 type boundary. Host O0/O2 execution checks storage ownership, growth, aliased inserts, `emplace_back` references, positional emplace return positions, forward/reverse iterator access, insert/erase return positions and empty ranges, assignment capacity reuse and growth, occupied and empty capacity shrinking, swap ownership and lifetime, lexicographic comparison including empty, prefix, signed and floating ranges, and trivial-record construction, growth with aliasing, access, insert/erase, assignment, copy/move, resize and swap. For exact pinned string and admitted unique-pointer owning elements, default/count construction, move construction/assignment, push/emplace_back from nonconst rvalues, pop, reserve/resize/shrink_to_fit, clear, single/range erase, insert from a single rvalue, positional emplace with zero arguments or one nonconst rvalue, access, swap and destruction lower with per-element transfer and cleanup; host O0/O2 and six-target translation fixtures cover these paths. Exact pinned string elements also support deep-copy vector construction and assignment, including self-assignment and capacity reuse, plus lvalue and const-rvalue copies for push_back, emplace_back, insert and positional emplace. Bounded fill construction, resize(count, value), assign(count, value), and counted insert clone string elements before growth or release, including aliased values; unique-pointer elements remain noncopyable. Initializer-list and raw/wrapped pointer range construction, assignment and insertion also deep-copy pinned string elements, with host O0/O2 and six-target translation coverage. Pinned string elements also accept narrow character pointers or arrays, pointer-and-length inputs, count-and-character fill, and exact pinned `std::string_view` values in back and positional emplace, constructing before vector growth or shifting. Substring emplacement also accepts an exact pinned string plus a position and optional count, or a pinned string view plus a position and count, clipping to the remaining bytes and copying aliased sources before storage changes. Matching raw character pointers and authenticated mutable or const wrapped string iterators also supply ordered emplacement ranges, copying embedded NUL bytes and aliased source elements before storage changes. Exact pinned `std::initializer_list<char>` inputs likewise copy every listed byte before back or positional emplacement. All six vector/vector comparisons are also supported for pinned string elements by byte content, for default-deleter unique-pointer elements with built-in base pointees by stored pointer value, and for source-owned trivial or resource elements with unique supported const member, class-defined hidden-friend, or enclosing-namespace free equality and less-than operators; lexicographic prefix rules apply. Exact source-owned element constructors also admit positional and back emplacement from scalar values, scalar or source-record references, array-decayed object pointers and null pointers. Scalar and array unique-pointer elements with pinned default or admitted empty custom deleters also accept matching raw element pointers and null pointers in back and positional emplace, with an optional exact deleter argument, capturing ownership before vector storage changes and evaluating the deleter argument once. Pointer emplacement may add `const` to the same scalar or array pointee type. Nested vectors support default/count construction, move insertion and emplacement, growth, reserve, shrink, erase, clear and recursive destruction; copy construction and assignment recursively deep-copy inner buffers when leaf elements are copyable; lvalue push_back, emplace_back, insert and positional emplace also clone nested elements before outer storage moves. Bounded fill construction, resize(count, value), assign(count, value) and counted insert deep-copy each inner vector. Raw-pointer and authenticated wrapped iterator range construction, assignment and insertion deep-copy nested elements. Checked initializer-list construction, assignment and insertion also deep-copy nested elements. All six vector comparisons accept authenticated pair elements with admitted scalar, nested pair, scalar array, or optional fields holding scalars, nested scalar optionals, assignable fixed arrays, or source-owned trivial records with selected comparisons, authenticated scalar or scalar-optional arrays including nested arrays, and authenticated scalar, nested scalar, fixed-array, or source-owned trivial-record optionals with selected comparisons, and recurse through nested vectors with admitted integer or floating, complete object pointer, exact pinned string, authenticated scalar or nested pair, scalar array or scalar optional, default-deleter unique-pointer with a built-in scalar or array pointee, or source-owned trivial or resource leaves with a unique supported const member, hidden-friend, or namespace equality and less-than operator; nested void pointers support equality and inequality, and other nested copy operations and comparisons remain rejected. Scalar, nested optional, assignable fixed-array, and source-owned trivial-record optional elements accept directly convertible scalar or exact stored record values, nullopt, and in-place back or positional emplacement, with aliased inputs captured before growth or shifting. Other pinned owning-element emplacement signatures and unique-pointer comparisons with source-associated ADL operators remain rejected. Function pointer and other nontrivial record elements, other allocators, remaining methods and throwing allocation/length-error behavior are still unsupported. See the [vector contract](cpp-core-v2.md#vector-header-and-metadata-from-vector). |
| String literals and constant arrays in `cpp-core-v2` | Exact narrow/UTF-8/UTF-16/UTF-32/wide code units, static read-only literal lvalues, const aliases, character-array initialization/zero fill, record field copies and source-owned constant namespace arrays. Folded complete trees, const storage, layout and relocation have source/protocol/IR and O0/O2 fixtures; native results require implementing-revision CI. General dynamic lifetime and complete `std::string`/`std::vector` behavior remain unfinished; their admitted subsets and authenticated `<cstring>` scans are covered separately. See the [storage contract](cpp-core-v2.md#string-literals-and-constant-arrays). |
| Fixed-array static storage in `cpp-core-v2` | Zero/constant-initialized mutable and const namespace arrays, function-local statics, defined class static arrays and admitted class/variable-template instances. Canonical storage, nested record elements, source const rules, receiver effects and instance separation retain typed checks and O0/O2 fixtures. Dynamic initialization/guards and static reference lifetime extension/destruction follow their own contracts; TLS remains unfinished. See the [static array contract](cpp-core-v2.md#fixed-array-static-storage). |
| Static object pointers in `cpp-core-v2` | Zero or checked symbolic addresses in namespace/local/member static pointers, arrays and admitted class/variable-template instances. Exact global/literal targets, typed array/field paths, final one-past addresses, const rules, source definitions and stable instance identity. C23 constant emission supports forward object declarations without runtime initialization. Dynamic pointer initializers follow the first-use and startup contracts. TLS, allocation-failure handling and full STL remain unfinished; native evidence requires implementing CI. See the [address contract](cpp-core-v2.md#static-object-pointer-storage). |
| Static reference bindings in `cpp-core-v2` | Constant bindings in namespace/local/member static references and admitted template instances. Immutable pointer carriers retain original object identity, const permissions, array extents, chains, strings and receiver cleanup; assignment writes the referent. Null/one-past bindings, function/nonstatic-member references, TLS retain restrictions. Dynamic bindings follow the first-use and startup contracts. Paired source/protocol, IR, relocation and O0/O2 fixtures require implementing CI. See the [alias contract](cpp-core-v2.md#static-reference-bindings). |
| Static temporary lifetime extension in `cpp-core-v2` | Constant temporaries and synchronized first-use construction of local static temporaries, registering required destruction at completion. Exact extending reference or aggregate owners retain complete permanent storage, subobject aliases, self pointers, constness, selected conditional arms and template identity. An independent dynamic binding or aggregate owns its zero-initialized IR children through checked `initialization_owner` metadata and one publication guard. Exceptions, TLS and full STL remain unfinished. Source/protocol, IR, relocation, O0/O2 and concurrent-reader fixtures require implementing CI. See the [lifetime contract](cpp-core-v2.md#dynamic-local-static-temporaries). |
| Static record objects in `cpp-core-v2` | Constant-initialized mutable/const namespace, local and class static records, including admitted template instances. Actual object evaluation preserves constexpr construction, default fields, self pointers and copy semantics; trivial static default construction receives zero initialization. Layout, canonical identity, mutation, receiver effects and relocation have paired source/protocol, IR and O0/O2 fixtures requiring implementing CI. TLS and full STL remain unfinished. See the [record contract](cpp-core-v2.md#static-record-objects). |
| Built-in frontend/SDK delivery | Implemented in normal NeverC builds; upstream Clang is a pinned build-time source input. Runtime and installation evidence is tracked separately below. |
| Deduced reference conversions in `cpp-core-v2` | `decltype(auto)` and collapsing `auto&&` preserve supported reference results, receiver constness, selected calls and actual aliases. Ineligible value-returning template bodies stay lazy during reference-only candidate filtering. Fresh reference arguments deduce necessary results before compatibility checks; the direct-binding filter does not exempt a candidate from result deduction needed for later indirect initialization. Source checks and C++ diagnostics remain active. Full C++17/STL is unfinished; native evidence requires implementing CI. [Contract](cpp-core-v2.md#deduced-reference-conversions). |

## `cpp-core-v1` acceptance contract — P2

One C++17 source unit, native hosted user space, no includes. The profile is
immutable after release; broader behavior requires an explicitly selected new
profile. All unlisted constructs remain unsupported until entered into this
matrix with lowering and rejection tests.

| Construct | Contract |
| --- | --- |
| Types | `int`, `unsigned int` (both exactly 32 bits in this initial profile), `bool`, `void`; source target widths/conversions must agree with the generated target. |
| Aggregates | Nonempty simple records composed of supported fields, explicit aggregate initialization, copy, and field access. Reject recursive by-value records, user-defined constructors/destructors/member functions, inheritance, unions, bitfields, access/lifetime features outside this subset. |
| Functions | Supported by-value arguments/results and locals; ordinary functions and scalar recursion; namespace and overload resolution performed by Clang. No external function dependencies. |
| Initialization | Preserve explicit initialization and permitted source initialization semantics. Do not silently zero-initialize an uninitialized C++ local. No dynamic global initialization or static locals. |
| Arithmetic/conversions | Source integer promotions, usual signed/unsigned conversions, unsigned wrap, comparisons, and bool conversion. The guarantee covers defined source executions; it does not promise complete static detection of arbitrary undefined behavior. |
| Control flow | Branches/loops, early return, short-circuit `&&`/`||`, and supported scalar expressions. Lower effects explicitly; do not inherit C evaluation order accidentally. Additional statement forms require explicit support/tests. |
| Names | Namespaces and resolved overloads; deterministic emitted identities, with file identity for internal linkage. Avoid NeverC/runtime reserved names. |
| Globals | V1 profiles retain compile-time constants. Core v2 also supports mutable integer/bool/enum/float/double namespace globals with zero or fully checked constant initialization and one owned definition; reads, references and pointers share that storage. Fixed arrays follow their static-storage contract; records follow their static-object contract; dynamic initialization follows the first-use and startup contracts. Native results require the implementing revision. |
| Entry points | No-argument `int main()` when present; modules may omit `main`. Never invent an entry point. |
| C ABI exports | Explicit supported scalar parameter/result signatures; no aggregate ABI, class ABI, or foreign-object identity guarantee. |
| Preprocessing | All includes rejected, including unused includes. Time-dependent and path-observing macros (`__FILE__`, `__BASE_FILE__`, `__FILE_NAME__`) are rejected. Admitted macro inputs are recorded. Unsupported directives/pragma behavior must be diagnosed. |

The following are rejected: pointers/references, arrays, floating-point types,
enums, unions/bitfields, user-defined special members/member functions,
templates, inheritance/virtual dispatch, exceptions, RTTI, lambdas, variadics,
volatile/atomic operations, static locals, dynamic global initialization,
foreign-function dependencies, and unsupported preprocessing/options. Rejection
applies to all selected owned declarations/definitions, even unused code.

This is a source migration contract. It does not preserve arbitrary C++ binary
ABI, support the whole C++ standard, or automatically translate an ecosystem.
Naïve source-to-source printing is not an accepted implementation.

## Explicit extension profiles

| Profile | Extension | Status |
| --- | --- | --- |
| `cpp-project-v1` | `cpp-core-v1` plus explicitly selected compilation-database inputs, owned project headers, dependency closure, shared types/linkage, scalar C ABI boundaries, and explicit target validation. | Implemented; host and delivery evidence below. |
| `cpp-math-v1` | `cpp-project-v1` plus the bounded binary64 operations below and approved `std::fabs(double)`/`std::floor(double)` mappings. | Implemented; SDK/runtime gates and host evidence below. |
| String library follow-up | Exact byte operations with encoding/NUL/aliasing/ownership/lifetime/allocation-error contract. NeverC UTF-8 `string` is not automatically `std::string`. | Core v2 literals and constant-array storage are implemented above; `std::string` library operations and allocation remain unfinished. |
| Trivial-vector follow-up | Exact element/operation list with bounds, invalidation, storage, lifetime, growth/overflow, and allocation-error behavior. | Unversioned and unimplemented. |

Project and math profiles require `--compdb`, `--project-root`, explicitly selected
source files, and `--out-dir` or `--check`. They emit one `translated.nc` and
`translated.h`, after analyzing each original translation unit independently.
The [context contract](p3-compilation-context.md) defines supported options,
response files, selection, and raw versus normalized input hashes; the
[project contract](p3-project-emission.md) defines linkage and ODR restrictions.

Math accepts binary64 literals, value copies, parameters/results and aggregate
fields; conversions between `double` and supported bool/int32/uint32 values;
unary `+`/`-`; and comparisons. General double arithmetic, compound arithmetic,
increment/decrement, `float`, `long double`, and source floating-environment APIs
remain rejected. Source builtin NaN/infinity constructors, bit casts, and
`numeric_limits` are rejected; runtime NaNs and infinities may enter through
module parameters. Constant folding cannot hide an unsupported source construct.
The accepted source options fix no fast math and disabled FP contraction. The
FP contract `cpp.math.binary64.masked.v1` requires masked traps and the documented
binary64 environment; it does not authorize arbitrary FP options or operations.

Math requires an explicit x86_64 or arm64 macOS 15.0 target and the approved
`neverc-embedded-clang20.1.8-libcxx200100-macos15.5-r19` distribution. Equivalent Darwin
target spellings are accepted only when their effective deployment is macOS
15.0. The immutable built-in catalog approves 381 original headers and
NeverC-authored version metadata; there is no external SDK selection or host
discovery. Standard-library overloads or distributions outside this boundary fail.

P3B uses P3A include/context handling. Full Clang may parse standard-library
internals to resolve approved operations, but those bodies are not recursively
translated. An ignored header must not hide owned code, custom specializations,
or unapproved calls. Broader profiles are never inferred from an include.

## Host/target evidence

The original process-separated implementation passed 126 integrated tests on
both native arm64 and Rosetta x86_64, including SDK/runtime gates, environment
isolation, O0/O2 execution and full-value differentials. Its installed generated
output also ran independently of the old frontend and SDK descriptor. Those
runs are a semantic regression baseline, not proof of the new built-in delivery.

| Host / source target | Built-in implementation evidence | Support boundary |
| --- | --- | --- |
| macOS arm64 / `arm64-apple-macosx15.0.0` | Earlier recorded built-in core protocol suite: 73 passed. Earlier built-in project and math suites passed 33 and 49 cases respectively. Isolated fresh-prefix installation, translation and O0/O2 execution passed with default mimalloc, Python plugins and bundled Python enabled. Full integrated-suite status is recorded below. | Native macOS runner; bounded profiles only. |
| macOS under Rosetta x86_64 / `x86_64-apple-darwin24.6.0` | Prior 126-test process-separated baseline above. Local built-in validation was not completed. | Math target is explicitly macOS 15.0; built-in and native Intel execution are not established. |
| Linux x64 / arm64 | At `b02468ad`, the [x64](https://github.com/NeverSight/NeverC/actions/runs/34596323748) and [arm64](https://github.com/NeverSight/NeverC/actions/runs/34596323441) formal CI workflows completed successfully. | Workflow completion evidence only; per-test execution and installed-prefix translation were not separately reviewed here. The math profile remains restricted to its approved macOS targets. |
| Windows x64 / arm64 | At `b02468ad`, the [x64 Clang](https://github.com/NeverSight/NeverC/actions/runs/34596323650) and [arm64 Clang](https://github.com/NeverSight/NeverC/actions/runs/34596323464) logs verify the built-in build, embedded-runtime relink, installation and full CTest run. Counts and skips are recorded below. | Bounded profiles and explicit test skips; installation of the compiler is distinct from an installed-prefix C++ translation smoke. The math profile remains restricted to its approved macOS targets. |
| Android, kernel, freestanding, dyncode | Outside initial hosted translation profile. Existing NeverC support for such modes is not translator validation. | Not advertised. |

The arm64 SDK probes explicitly select their target. A NeverC build under Rosetta
can default to x86_64 on the same arm64 machine; its source and generated targets
must be aligned explicitly and its execution evidence recorded separately.

The passing arm64 installation smoke used the real CMake installation components
for NeverC, resource headers, standard resources and the macOS arm64 runtime.
Its sandbox denied both development source/build trees, Homebrew and the system
developer directory. Inside that sandbox, the installed compiler translated
core, project and math fixtures, built and executed their output at `-O0` and
`-O2`, and linked separate C clients for the generated modules. Recursive dynamic
dependency inspection found no external Clang/LLVM libraries. Installed license
notices and all 267 catalog source entries were verified by hash: 266 original
headers and NeverC's version metadata. The installed compiler retained its
bundled Python and ordinary system dependencies. This smoke does not substitute
for a complete regression run on every advertised host.

Before built-in integration, an additional arm64-compiler → x86_64-target probe with default mimalloc enabled
could not complete its runtime link on this host. This combination is not in the
accepted matrix. After the process-cleanup fix, the driver returned `TR0404` at
the link stage in about 60 seconds, published a failure report, and removed staging
without publishing generated artifacts. The OS kept the killed compiler child
unreapable; the driver reported that condition instead of waiting indefinitely.
The old x86_64 baseline used the matching Rosetta compiler with mimalloc off.

NeverC's existing compiler target matrix must not be copied into the translator's
support claims. Each advertised combination requires matching source/generated
data models, SDK provenance, runtime capabilities when used, and execution on a
matching runner. Cross-compilation alone is insufficient.

Other language adapters remain planned in issue #16's order: E Language after
the C++ P3 baseline, then Python, Go, Rust, TS, and JS. C compilation continues
through the existing direct NeverC path.

## Repository regression validation

The early local built-in arm64 integrated run passed 131 of 132 tests. Its
remaining shadow-header assertion was corrected; the second local run stopped
when full validation moved to GitHub CI. These are historical results. The
earlier local protocol and installation evidence above predates the numeric byte
initializer for MSVC, Windows path normalization and full-host symbol audit.

At code revision [`b02468ad1ccda72b16393e4fab9147c201f2ee1f`](https://github.com/NeverSight/NeverC/commit/b02468ad1ccda72b16393e4fab9147c201f2ee1f),
all ten formal CI workflows completed successfully: seven platform builds,
the C++ frontend tools, code quality, and documentation/test-dependency checks.
This includes the [macOS arm64 workflow](https://github.com/NeverSight/NeverC/actions/runs/34596323438).
Linux and macOS evidence for this revision is workflow completion only; no
additional per-test, numerical-observation or installed-prefix smoke results
are inferred here from those workflow statuses.

The Windows Clang build, installation and test logs were reviewed separately.
Both architectures completed the initial and embedded-runtime executable links,
passed the private/host ABI audit, and installed `neverc.exe`. Each CTest
inventory contained 2,899 tests:

| Windows Clang runner | Passed | Skipped | Failed |
| --- | ---: | ---: | ---: |
| x64 | 2,829 | 70 | 0 |
| arm64 | 2,780 | 119 | 0 |

Each runner's `neverc-translate.*` group contained 130 passed and 21 skipped
tests. The skips cover three independent reference-compiler comparisons,
15 macOS-specific math tests, two POSIX process fixtures and one controlled
long-path test. The logs do not identify which long-path environment condition
caused that skip. Core/project protocol tests and the executable core translation
fixtures passed. Windows does not register the math protocol suite.

The separate `cpp-frontend-tools` workflow exercises the archive-index parser
and ABI collision checks on Linux, Windows and macOS before the full compiler
builds finish. Compiler builds also run those checks against their real archives,
including Clang LTO and MSVC LTCG inputs.
The macOS workflow includes the fresh-prefix installation smoke with reads of
the checkout, selected Xcode developer directory and installed Homebrew/developer
roots denied to NeverC and its generated programs. That gate checks installed
core, project and math translation at O0/O2. Its current detailed smoke log was
not separately reviewed for the CI summary above; earlier measured installation
evidence remains recorded in its own section.

The repository gate requires default mimalloc and Python-plugin options enabled,
with bundled Python for the installed configuration. `PluginGlobalState`
validates symbols from the enabled Python plugin implementation; a development build with that option disabled does not
satisfy that artifact check. Python plugins are an existing compiler extension
mechanism and do not provide Python-to-NeverC source translation.

The external Clang reference compiler and its own headers/SDK are independent
test oracles only. Production translation and built-in SDK admission tests do
not select an external frontend or require an SDK environment variable.
Arm64 CI builds must use a native execution environment so CMake's recorded host
architecture matches the compiler and managed Python runtime. The DynCode test
loader also explicitly selects arm64 when its test harness is arm64.

The focused translation suite covers source/IR equivalence, SDK/runtime
admission, project closure, bounded file and JSON input, process cancellation,
artifact publication and environment isolation. The frontend protocol suites
exercise all owned declarations, including unreachable unsupported source, and
ensure pruned mapped calls leave no unused mapping metadata. Installed-prefix
checks use normal CMake installation components and verify translation plus
generated project/math execution at O0/O2 with development Clang/SDK/source paths
unavailable. They also inspect symbols and dependencies outside that sandbox.
No repository test exclusion is added by this change.


`cpp-core-v2` default-deleter owner exchange: Exact direct `std::exchange` calls also accept admitted scalar or array `std::unique_ptr` owners with the pinned default deleter, replacing them with a same-type rvalue owner or `nullptr`. Arguments evaluate once before ownership moves; self exchange, returned and ignored owners, outer assignment aliases and extended result lifetimes preserve their cleanup. Pure signature queries create no ownership or heap helpers. Selected SDK declaration, constructor, assignment, helper and exception-trait sources remain checked; custom or converting owners and standalone function addresses remain excluded.

`cpp-core-v2` default-deleter owner hashes: Exact direct `std::hash<std::unique_ptr<T>>` calls support admitted scalar and array owners with the pinned default deleter. Hashing borrows the owner, evaluates receiver and argument once, and hashes its observed pointer with the checked SDK pointer algorithm; null, const and moved owners retain native behavior. Temporary arguments keep full-expression cleanup. Pure signature queries preserve the SDK operator’s potentially throwing signature without selecting pointee destruction or adding heap helpers. Enabling traits, selected get and hash declarations, byte helpers and ABI arithmetic retain source checks; stateful, reference, potentially throwing or fancy-pointer deleters, independent addresses remain excluded.

`cpp-core-v2` empty custom-deleter owner hashes: Direct `std::hash<std::unique_ptr<T,D>>` also accepts the existing admitted empty, trivial source-owned custom deleter with its checked noexcept body and plain element pointer. Hashing never invokes the deleter; original owner cleanup and temporary argument lifetimes retain their effects. Queries and borrowing add no hash or ownership helpers beyond the original source deleter definitions. The existing custom-deleter layout and source contract remains required.

Runtime `std::hash<T*>` authenticates the complete selected pinned byte algorithm, including its primary and partial declarations, word loads, memcpy and CityHash ABI branch. This proof also applies through invoke, apply and reference wrappers, including ignored results; unique-owner hashes reuse it. Signature queries retain their separate body-free checks and add no runtime helpers.

The admitted scalar/array `std::hash<std::unique_ptr<T,D>>` also supports invoke, apply, direct reference_wrapper calls and invoke/apply of the wrapper, with default or existing empty custom deleters. Exact owner arguments and tuple elements are borrowed at their original address; receiver/argument effects and temporary owner/tuple cleanup retain their original lifetime. Runtime checks authenticate the actual selected adapter and complete hash sources, including ignored results. Pure queries preserve the potentially throwing signature without requiring hash/get/byte bodies or adding runtime helpers. Source-to-owner conversions remain outside this increment.

Reference tuples borrow admitted owners. Value tuples use the selected same-type move constructor, clear the source owner, and destroy owning elements in reverse tuple order; owner elements never use bitwise copying.

Admitted float/double/long-long hashes authenticate the selected scalar declaration families, exact union initialization, parameter store and return, plus the complete selected byte algorithm for two-word delegates. The same runtime proof applies through invoke, apply and callable reference wrappers, including ignored results. Scalar apply and apply-of-wrapper signature queries bind their actual retained SDK call without consuming hash/scalar/byte bodies or adding runtime helpers; original source function definitions remain independent. Signed-zero normalization, scalar conversions and argument effects are preserved. This does not expand integer widths or admit long double.

Exact admitted char string/view hashes support invoke, apply, direct reference_wrapper calls and invoke/apply of the wrapper. String arguments borrow their original const-reference address; view parameters receive an independent value snapshot. Receiver and argument effects occur once. Selected flat and nested string/view tuple copy/move operations and temporary cleanup preserve ownership and lifetime. Runtime calls, including ignored results, require the complete selected SDK byte algorithm. Pure signature queries, including default view temporaries and substituted runtime byte-copy helpers, validate the actual selected call without adding algorithm or heap helpers. Source-to-carrier conversions remain deferred.

Exact SDK reference_wrapper arguments of admitted unique owners, char strings and string views are accepted by their hash calls and the existing invoke/apply/callable-wrapper routes. ref/cref, copied or const wrappers and selected tuple argument slots retain their actual referent binding. Owners and strings borrow the referent address; views receive the selected independent value copy. Wrapper/referent effects and full-expression cleanup keep their original order and lifetime. Runtime calls, including ignored results, authenticate the selected SDK conversion/access and complete hash sources. Pure signature queries retain original conversion and exception sources without requiring runtime bodies or adding hash/heap helpers. Source-defined conversions and substituted SDK access methods remain rejected.

Selected nested tuple values containing admitted char strings, string views and unique owners retain recursive operation proofs through construction, whole copy/move, get, tuple_cat and checked apply. String copies own independent buffers; view copies have independent bindings; owners move without copying and clear the source. Reference elements retain their referent binding. Every value layer preserves the selected SDK constructor, forwarding/getter sources, argument effects and reverse cleanup, including temporary nested tuples and ignored results. Layout and pure signature queries retain their original exception and source dependencies without granting runtime construction/destruction or adding heap/deletion helpers. This does not admit generic bitwise copies of owning tuples or source substitutions.

Pure tuple_cat signature queries accept authenticated tuple, pair and array inputs whose elements are admitted scalar, reference, char string/view, unique-owner or recursively nested carriers. Const and zero-length arrays retain their actual element identities. Layout and signature checks do not select owner construction or pointee deletion bodies; actual written arguments, SDK template families, defaults and exception sources remain checked. Query permissions belong to each exact call and its input/result types. Runtime construction, copying, movement and cleanup keep their separate selected-operation requirements.

Within the admitted value domain, direct std::pair constructor template calls authenticate their exact selected deduction, template defaults, constraint helpers and exception sources. Default construction checks the selected implicit-default path and the explicit primary fallback. Nested pair/array operations retain actual selected subobjects; source-owned inputs finish ordinary type, constructor-default, exception and destruction checks. Replaced SDK helpers and source macros remain refused, including native-valid replacements. Runtime value and cleanup support retains its separate requirements.

Selected std::pair value construction, whole-pair copying/movement and converting construction admit non-const char string and string-view elements through their exact SDK operations. String copies use independent buffers, string moves clear the source, and view copies preserve their own binding to the live buffer. Source-owned returns and discarded temporaries retain argument effects and reverse cleanup. Factories, default construction, assignment and const value destinations retain their existing operation requirements.

Selected std::pair element, whole-pair move and converting constructors transfer existing admitted non-const unique_ptr elements through the exact selected move operation. Scalar and array owners with their admitted default or empty custom deleters preserve source clearing, argument effects and recursive cleanup, including returns and discarded temporaries. Other operations retain their own signature and source requirements.

std::make_pair constructs admitted string, string_view and unique_ptr elements through the authenticated SDK factory and its selected pair constructor. Each call preserves independent string copies, move-source clearing, borrowed view and ref/cref bindings, argument effects and result cleanup. Defaults, constraints, explicitness, noexcept and selected wrapper conversions require their exact source; other operations retain their own requirements.

`cpp-core-v2`: Selected std::pair default construction initializes admitted non-const char string, string-view and std::unique_ptr fields through their exact child constructors. It validates the original SDK constraints, implicit-default path and exception source, preserving scalar zero values, empty strings, null views/owners and recursive cleanup. Empty custom deleters retain their existing trivial-construction boundary.

`cpp-core-v2`: Selected std::pair assignment and member/free swap use the original selected string, string_view and unique_ptr operations. Assignments preserve destination references, independent string copies, cleared moved owners and deletion of previous targets; swaps preserve borrowed bindings, field order, owner addresses and cleanup. Constraints, exception expressions, forwarding and each child operation retain their exact SDK or source requirements.

`cpp-core-v2`: Selected std::pair comparisons preserve the original field order and short-circuit behavior for admitted char string, string_view and unique_ptr elements. String and view relations compare unsigned bytes, embedded zeros and lengths; owner relations compare the observed pointers without moving or deleting them. Reference bindings and once-only outer operand effects are preserved. Each selected pair operator, child comparison and consumed SDK helper requires its original source.

`cpp-core-v2`: Selected std::pair piecewise construction initializes admitted scalar, source-owned record, string, string_view and unique_ptr fields from two tuple parameter objects. It preserves argument effects, value-tuple copies, first-before-second construction, selected trailing defaults and cleanup. Both SDK constructor layers, get/forward uses, deductions and exception sources require independent checks. Reference fields require live caller referents; references into by-value tuple parameters and unproved empty-base tuple projections remain refused.

`cpp-core-v2`: Direct `std::not_fn` factories store admitted ordinary function pointers and call the resulting adaptor through `&`, `const&`, `&&`, and `const&&`. The pointer is captured once; callable and argument effects, reference bindings, forwarding, arithmetic-result logical negation, and temporary cleanup retain their original order. Selected SDK declarations, deductions, defaults, constraints, exception sources, and runtime bodies require independent source checks. Stateful or move-only callable objects, callable `std::reference_wrapper`, and custom `operator!` results require further support. NeverC remains C23-only.

`cpp-core-v2`: Admitted function-pointer `std::not_fn` adapters now support result-type queries and `std::is_nothrow_invocable` for `&`, `const&`, `&&` and `const&&`, including `noexcept` callbacks. The factory retains the pinned SDK's potentially throwing exception signature. Queries do not execute the callback; runtime calls keep the existing forwarding, logical negation and cleanup behavior. Other callable-object forms still require further support.

`cpp-core-v2`: Admitted function-pointer `std::not_fn` adapters can negate a returned ordinary trivial aggregate with arithmetic fields through its checked, non-ref-qualified `const operator!`. The arithmetic result type is preserved, including results such as `int`; the selected operator and callback execute once per runtime call. Result-type queries do not execute either body. Callback results with nontrivial destruction still require further support.

`cpp-core-v2`: `std::not_fn` also admits ordinary non-template callable classes stored by value, with a checked call operator returning `bool`. Checked construction, copy/move operations and destruction preserve state and cleanup. The selected `&`, `const &`, `&&` or `const &&` call operator executes once per runtime call. This covers copied state, move-only storage and factory side effects. `std::ref` and `std::cref` also bind admitted ordinary non-template callable classes whose checked call operator returns `bool` and takes scalar arguments. Copying the adapter preserves the borrowed binding without copying or destroying the referent; the caller must keep the referent alive. Two layers of `std::not_fn` over an admitted ordinary function pointer preserve one leaf call and both negations; copies preserve the inner adapter. Greater nesting, nested callable objects, lambdas and callable templates still require further support.


`cpp-core-v2`: Fully bound `std::bind` adapters store an admitted ordinary function pointer and one or two scalar arguments, including checked `std::ref` scalar bindings. Factory argument expressions execute once; by-value captures observe argument side effects and retain their values after the original variables change. Copies preserve independent stored values and shared borrowed bindings. Calls through const or rvalue receivers require a compatible checked callback; rvalue calls retain the adapter's stored state. Void and live reference results, result-type queries and bind-expression queries are supported. Exception queries retain the pinned SDK signature. Other callable forms require further support. NeverC remains C23-only.


`cpp-core-v2`: Fully bound `std::bind` adapters with an admitted ordinary function pointer also accept one or two unused scalar call arguments. Each call argument is evaluated once; its effects occur before the callback reads stored values or borrowed bindings. Receiver selection precedes those argument effects. Checked const and rvalue receivers, void and live reference results, and reentry through the same adapter retain these rules. Other callable forms require further support. NeverC remains C23-only.


`cpp-core-v2`: `std::bind` also accepts an admitted ordinary nullary function pointer with zero stored arguments. The factory captures the pointer once; copies, const calls and rvalue calls preserve that captured target. Calls accept zero, one or two unused scalar arguments and evaluate their effects once before invoking the target. Admitted scalar, void and live reference results retain their checked behavior. The empty SDK tuple and selected call sources are authenticated. Other callable forms require further support. NeverC remains C23-only.

`cpp-core-v2`: The checked nested `std::bind` subset accepts the documented ordinary function-pointer targets, scalar captures and inputs, placeholders, and borrowed scalar references. Copies retain independent captured values and shared references. Nested effects precede callback value reads, including late reference and placeholder reads; const and temporary adapters retain the selected SDK source and lifetime checks.

`cpp-core-v2`: The checked `std::bind` subset additionally accepts ordinary non-template callable classes with the admitted trivial stored state, selected trivial copy construction and destruction, scalar captures and scalar inputs. Checked const and mutable call operators preserve receiver cv/ref selection. Each call uses the stored callable's address; copying an adapter retains independent owned state, and moving the adapter expression still invokes its stored callable as an lvalue. Microsoft layouts retain the exact reserved empty-base prefix and field offsets.

`cpp-core-v2`: The checked `std::bind` subset also borrows admitted ordinary non-template callable classes through `std::ref` and `std::cref`. Copies of the adapter share the original object and observe its current state; they do not copy or destroy the referent. A const adapter may still call a mutable referent through `std::ref`, while `std::cref` requires a compatible const call operator. Scalar inputs and the selected original SDK sources remain checked. The caller must keep the referred object alive. Microsoft layouts preserve both the bind and reference-wrapper empty-base prefixes and the actual pointer offset.

The checked `std::bind` subset also accepts the admitted typed and transparent standard arithmetic, comparison, logical and bitwise function objects on scalar inputs. Adapter copies and const calls retain the checked SDK layout and selected operations. Every incoming argument is evaluated once before invoking the function object, including arguments to logical operations.

The checked `std::bind` subset also accepts source-proven ordinary member-function and data-member targets. Admitted trivial owned copies, borrowed objects, pointers and placeholder-supplied receivers preserve receiver identity, const selection, live data references and independent adapter copies. Selected method bodies and every factory/copy/destruction source remain checked. Member-pointer storage retains the native target size and alignment.

Additional checks satisfy 78 member-bind expectations and 42 translations producing 84 LLVM IR files across six 64-bit targets.

Qualified implementation `813a7045ed8b` passes 6 source syntax checks, all 750 expectations across 6 ABIs, 144 native reference executions, 221 selected GTests, 182 translated O0/O2 executions and 832 frontend requests. The unchanged original 606-request regression and its 450-request subset satisfy every expectation. The original 64-level, 200,000-node and 60-second source limits remain. Adapter assignment, address escape, retargeted values, conditional receiver provenance and further STL coverage remain unfinished. NeverC's public source language remains C23-only.

[Placeholder call cases](../../ci/cpp-bind-placeholder-cases.json)

## R19 checked allocator and bitset operations

| Private `cpp-core-v2` surface | Admitted operations | Boundary |
| --- | --- | --- |
| `std::scoped_allocator_adaptor<std::allocator<int>>` | Default construction, allocation without a hint, deallocation, zero- or one-value integer construction, and integer destruction. | The outer allocator is the pinned default integer allocator and the inner allocator pack is empty. Copying, converting constructors and other element or allocator types require further work. |
| `std::bitset<N>` | Default, unsigned-long-long and trivial copy construction; copy assignment; `size()`, `count()`, `any()`, `all()`, `none()`; whole and proven-position mutation and queries; complement, equality, bitwise operators and shifts, including compound assignment. Subscript, proxy operations, mixed proxy and bool swap, whole-value swap, lossless unsigned conversions, pinned hash, checked narrow pointer and string construction, and owning narrow `to_string()`. | Pinned empty and 64-bit-word layouts within existing record and array limits. Position-taking members require an in-range proof from the constant value, mask, modulus, or unsigned source type. Unsigned conversions require a fitting width or a proved zero high part in a newly constructed temporary or a const local. A checked text constructor contributes the exact selected words to this proof. Text construction requires a checked character range from a literal, its directly initialized constexpr pointer, or a checked owning-string temporary. The owning result uses the admitted narrow string layout. |

Every selected declaration and used implementation body retains SDK-origin and
source-owned macro/redeclaration checks. The allocator uses the existing checked
heap lowering; bitset operations use typed word storage and the existing IR
operations. Neither surface introduces a runtime libc++ dependency.

Six permanent GTests cover two native-matched runtime programs at O0 and O2 and
four source-origin rejection programs. The bitset runtime case exercises a
70-bit object across two words. Source admission and rejection checks run for
the six existing 64-bit target descriptors. The whole-value, bitwise and shift
suites add 36 GTests and 36 generated C23 executions against native C++ at
O0 and O2. Further STL coverage remains in progress. See the [detailed contract](cpp-core-v2.md#r19-checked-allocator-and-bitset-operations).

## R19 checked integer valarray operations

| Private `cpp-core-v2` surface | Admitted operations | Boundary |
| --- | --- | --- |
| `std::valarray<int>` | Default, count and scalar-fill construction; destruction; `size()`, mutable/const integer subscripting, scalar `operator+=` and `sum()`; copy/move construction and assignment; destructive `resize`; member/SDK swap. | Exact pinned two-pointer layout and integer specialization. Slices, expression templates, additional overloads and other element types require further work. |

Six native-matched programs execute as generated C23 at O0 and O2. They cover
zero initialization, scalar fill, live scalar aliases, owned argument effects,
empty/zero-count objects and selected global allocation/deallocation. Four
source-origin guards retain replaced constructor, method and storage rejection.
The source programs also retain checks across the six existing 64-bit target
descriptors. See the [detailed contract](cpp-core-v2.md#r19-checked-integer-valarray-operations).
This bounded increment does not establish complete STL support.

## R19 checked integer linked containers

| Private `cpp-core-v2` surface | Admitted operations | Boundary |
| --- | --- | --- |
| `std::forward_list<int>` | Default, allocator-only and initializer-list construction; destruction; `empty`, `front`, before/begin/end iterator access, front insertion/removal, single-position `insert_after`/`erase_after` and `clear`. | Exact default allocator and pinned owner/node layouts. Mutable/const SDK iterators admit copying, conversion, dereference, arrow, increment and equality forms. |
| `std::list<int>` | Default, allocator-only and initializer-list construction; destruction; `empty`, `size`, front/back access, begin/end iterators, front/back insertion/removal, single-position `insert`/`erase` and `clear`; copy/move construction and assignment; member/SDK swap. | Exact default allocator and pinned sentinel/node layouts. Mutable/const SDK iterators additionally admit decrement. |

Each family has six exact native-reference programs and generated C23 executions
at O0 and O2, plus four source-origin guards. These execution results are distinct
from six-target source admission. See the
[linked-container contract](cpp-core-v2.md#r19-checked-integer-linked-containers).
Owner copying/moving and assignment, range overloads, emplacing, resizing,
custom allocators and other element specializations require further work.
This increment does not establish complete STL support.

## R19 checked integer deque and container adapters

| Private `cpp-core-v2` surface | Admitted operations | Boundary |
| --- | --- | --- |
| `std::deque<int>` | Default, count, count/value, raw pointer range, initializer-list, copy and move construction; explicit default allocator count, count/value, raw pointer range, copy and move constructors; copy/move and integer initializer-list assignment; single and range erase; single-element, counted, raw-pointer-range and initializer-list insert; zero/one-integer positional `emplace`; `resize(n)`, `resize(n, value)`, `assign(n, value)` and raw pointer `assign(first, last)`; member and SDK `swap`; destruction; `empty`, `size`, front/back access, integer subscripting, front/back insertion/removal, `emplace_front`, `emplace_back` and `clear`; checked begin/end iterator operations. | Exact default allocator, pinned segmented owner and mutable/const iterator layouts. |
| `std::stack<int>` | Default, copy and move construction, copy/move assignment, member and SDK `swap`, destruction, `empty`, `size`, `top`, `push`, zero/one-integer `emplace` and `pop`. | Exact default `std::deque<int>` container; mutable/const access retains live element references. |
| `std::queue<int>` | Default, copy and move construction, copy/move assignment, member and SDK `swap`, destruction, `empty`, `size`, `front`, `back`, `push`, zero/one-integer `emplace` and `pop`. | Exact default `std::deque<int>` container; pushes append and pops remove the front element. |
| `std::priority_queue<int>` | Default/copy/move and comparator/vector/pointer-range construction, including pinned default-allocator overloads; destruction, copy/move assignment, `empty`, `size`, `top`, integer `push`, `pop`, member/SDK swap and zero/one-int `emplace`; generated C23 heap operations. | Exact pinned default vector and allocator, with `std::less<int>`, `std::greater<int>` or transparent `std::less<void>` / `std::greater<void>`; `int*`/`const int*` ranges; six approved 64-bit targets. [Scope and execution evidence](cpp-core-v2.md#r19-checked-integer-priority-queues). |

Each of the deque and adapter families has six native-reference programs,
generated C23 executions at O0 and O2, and four source-origin guards. The execution
fixtures cover segmented block boundaries, surviving element references,
allocation-time changes through live argument references, and receiver/argument
effects. Six-target source admission is checked separately from Linux x86-64
execution. See the [detailed contract](cpp-core-v2.md#r19-checked-integer-deque-and-container-adapters).
Custom allocators or adapter containers, other element types, additional
other allocator and iterator range overloads, other emplacement argument forms
require further work. This increment does not establish complete
STL support.

## R19 `<variant>` type and layout metadata

The verified queries include the variant size constant, alternative type aliases,
the sentinel value and type-form size and alignment. Verification on six 64-bit
targets covers 120 source requests. On Linux x86-64, 20 formal tests cover the
queries and rejected forms. Eleven generated C23 programs match their native
C++ references at O0 and O2.

The combined bitset and variant replay passes 630 source requests across
the six 64-bit targets and 230 formal tests. On Linux x86-64, 102 generated
C23 programs match their native C++ references at O0 and O2.

## R19 monostate, any, and associative layout queries

The combined bitset, variant and layout suite passes 858 source requests
across the six 64-bit targets. The 266 formal tests include 122 generated
C23 programs matched against native C++ at O0 and O2 on Linux x86-64.
The original 750 requests pass with the same private frontend source.

## R19 integrated layout and in-place variant execution

The combined suite passes 1,116 source requests on six 64-bit targets and
309 Linux x86-64 formal tests. All 151 generated C23 programs match their
native C++ counterparts at O0 and O2. The original 750 requests pass against
the same compiler source.

## R19 combined variant and empty any operations

The combined compiler passes 1,326 source requests across six 64-bit
targets and 343 Linux x86-64 formal tests. All 176 generated C23 programs
match native C++ at O0 and O2. The original 750 requests pass against
the same compiler source.

## R19 Duplicate-key queries and deque adapter construction

The combined compiler passes 1,548 source requests across six 64-bit targets
and 370 formal tests on Linux x86-64. All 192 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Single-variant integral visitation

The combined compiler passes 1,674 source requests across six 64-bit targets
and 391 formal tests on Linux x86-64. All 205 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Inline integer any construction and lifetime

The combined compiler passes 1,710 source requests across six 64-bit targets
and 397 formal tests on Linux x86-64. All 210 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Two-variant integral visitation with inline integer any

The combined compiler passes 1,746 source requests across six 64-bit targets
and 403 formal tests on Linux x86-64. All 213 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Deep tuple swaps and deferred bind source evidence

The combined compiler passes 1,800 source requests across six 64-bit targets
and 405 formal tests on Linux x86-64. All 215 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Named variant visitors and integer Any emplacement

The combined compiler passes 1,878 source requests across six 64-bit targets
and 418 formal tests on Linux x86-64. All 222 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer Any, scoped allocator transfer and three-variant visitation

The combined compiler passes 2,016 source requests across six 64-bit targets
and 440 formal tests on Linux x86-64. All 235 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integral variant equality

The combined compiler passes 2,052 source requests across six 64-bit targets
and 446 formal tests on Linux x86-64. All 238 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integral variant ordering

The combined compiler passes 2,088 source requests across six 64-bit targets
and 452 formal tests on Linux x86-64. All 241 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Variant monostate comparisons

The combined compiler passes 2,112 source requests across six 64-bit targets
and 456 formal tests on Linux x86-64. All 243 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Direct monostate hashing

The combined compiler passes 2,136 source requests across six 64-bit targets
and 460 formal tests on Linux x86-64. All 245 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Default ordered-container observer signatures

The combined compiler passes 2,226 source requests across six 64-bit targets
and 475 formal tests on Linux x86-64. All 253 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Monostate hashing through invocation adapters

The combined compiler passes 2,268 source requests across six 64-bit targets
and 482 formal tests on Linux x86-64. All 257 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Default empty ordered containers

The combined compiler passes 2,460 source requests across six 64-bit targets
and 514 formal tests on Linux x86-64. All 274 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Ordered maximum size

The combined compiler passes 2,508 source requests across six 64-bit targets
and 522 formal tests on Linux x86-64. All 278 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Boolean any payloads

The combined compiler passes 2,556 source requests across six 64-bit targets
and 530 formal tests on Linux x86-64. All 282 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Default empty unordered sets

The combined compiler passes 2,604 source requests across six 64-bit targets
and 538 formal tests on Linux x86-64. All 286 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Float any payloads

The combined compiler passes 2,652 source requests across six 64-bit targets
and 546 formal tests on Linux x86-64. All 290 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Unordered set load factor

The combined compiler passes 2,700 source requests across six 64-bit targets
and 554 formal tests on Linux x86-64. All 294 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Unordered set capacity

The combined compiler passes 2,748 source requests across six 64-bit targets
and 562 formal tests on Linux x86-64. All 298 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Unordered lookup policies

The combined compiler passes 2,796 source requests across six 64-bit targets
and 570 formal tests on Linux x86-64. All 302 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Unordered load limits

The combined compiler passes 2,844 source requests across six 64-bit targets
and 578 formal tests on Linux x86-64. All 307 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Wide inline any payloads

The combined compiler passes 2,904 source requests across six 64-bit targets
and 588 formal tests on Linux x86-64. All 313 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Default ordered comparators

The combined compiler passes 2,952 source requests across six 64-bit targets
and 596 formal tests on Linux x86-64. All 317 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Unordered bucket storage

The combined compiler passes 3,000 source requests across six 64-bit targets
and 604 formal tests on Linux x86-64. All 322 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered-set values

The combined compiler passes 3,048 source requests across six 64-bit targets
and 612 formal tests on Linux x86-64. All 326 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered-set modifiers

The combined compiler passes 3,096 source requests across six 64-bit targets
and 620 formal tests on Linux x86-64. All 330 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Inline char and short any payloads

The combined compiler passes 3,144 source requests across six 64-bit targets
and 628 formal tests on Linux x86-64. All 334 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Inline long any payloads

The combined compiler passes 3,192 source requests across six 64-bit targets
and 636 formal tests on Linux x86-64. All 339 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Nonempty integer unordered multisets

The combined compiler passes 3,240 source requests across six 64-bit targets
and 644 formal tests on Linux x86-64. All 348 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Inline wide-character any payloads

The combined compiler passes 3,288 source requests across six 64-bit targets
and 652 formal tests on Linux x86-64. All 353 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered multiset modifiers

The combined compiler passes 3,336 source requests across six 64-bit targets
and 660 formal tests on Linux x86-64. All 359 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set forward traversal

The combined compiler passes 3,384 source requests across six 64-bit targets
and 668 formal tests on Linux x86-64. All 363 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set scalar insertion

The combined compiler passes 3,432 source requests across six 64-bit targets
and 676 formal tests on Linux x86-64. All 369 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set iterator erase

The combined compiler passes 3,480 source requests across six 64-bit targets
and 684 formal tests on Linux x86-64. All 373 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set equal_range

The combined compiler passes 3,528 source requests across six 64-bit targets
and 692 formal tests on Linux x86-64. All 377 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set bucket iterators

The combined compiler passes 3,576 source requests across six 64-bit targets
and 700 formal tests on Linux x86-64. All 382 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set emplacement and hints

The combined compiler passes 3,624 source requests across six 64-bit targets
and 708 formal tests on Linux x86-64. All 387 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set equality and swap

The combined compiler passes 3,672 source requests across six 64-bit targets
and 716 formal tests on Linux x86-64. All 391 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set pointer-range insertion

The combined compiler passes 3,720 source requests across six 64-bit targets
and 724 formal tests on Linux x86-64. All 395 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set pointer-range construction

The combined compiler passes 3,768 source requests across six 64-bit targets
and 732 formal tests on Linux x86-64. All 399 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set ownership moves

The combined compiler passes 3,816 source requests across six 64-bit targets
and 740 formal tests on Linux x86-64. All 403 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set copy construction

The combined compiler passes 3,864 source requests across six 64-bit targets
and 748 formal tests on Linux x86-64. All 408 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set copy assignment

The combined compiler passes 3,912 source requests across six 64-bit targets
and 756 formal tests on Linux x86-64. All 412 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set initializer-list assignment

The combined compiler passes 3,960 source requests across six 64-bit targets
and 764 formal tests on Linux x86-64. All 416 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set iterator ranges

The combined compiler passes 4,020 source requests across six 64-bit targets
and 774 formal tests on Linux x86-64. All 422 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set merge

The combined compiler passes 4,068 source requests across six 64-bit targets
and 782 formal tests on Linux x86-64. All 426 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set allocator and policy observers

The combined compiler passes 4,116 source requests across six 64-bit targets
and 790 formal tests on Linux x86-64. All 431 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set bucket and allocator constructors

The combined compiler passes 4,176 source requests across six 64-bit targets
and 800 formal tests on Linux x86-64. All 441 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered set node handles

The combined compiler passes 4,266 source requests across six 64-bit targets
and 815 formal tests on Linux x86-64. All 451 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Pointer receivers for integer unordered bucket operations

The combined compiler passes 4,314 source requests across six 64-bit targets
and 823 formal tests on Linux x86-64. All 460 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Integer unordered member receivers and input constructors

The combined compiler passes 4,392 source requests across six 64-bit targets
and 836 formal tests on Linux x86-64. All 482 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Default integer unordered_multimap ownership

The combined compiler passes 4,434 source requests across six 64-bit targets
and 843 formal tests on Linux x86-64. All 487 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Default integer unordered_multimap iteration and merge

The combined compiler passes 4,506 source requests across six 64-bit targets
and 855 formal tests on Linux x86-64. All 496 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Mapped node handles and ordered pointer observers

The combined compiler passes 4,554 source requests across six 64-bit targets
and 863 formal tests on Linux x86-64. All 503 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Default unordered set unsigned keys

The combined compiler passes 4,578 source requests across six 64-bit targets
and 867 formal tests on Linux x86-64. All 512 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Default integer ordered set and map operations

The combined compiler passes 5,052 source requests across six 64-bit targets
and 946 formal tests on Linux x86-64. All 573 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Default integer ordered ownership and input ranges

The combined compiler passes 5,136 source requests across six 64-bit targets
and 960 formal tests on Linux x86-64. All 583 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Default integer ordered list assignment and set emplacement

The combined compiler passes 5,190 source requests across six 64-bit targets
and 969 formal tests on Linux x86-64. All 590 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Default integer ordered node handles and value comparison

The combined compiler passes 5,472 source requests across six 64-bit targets
and 1016 formal tests on Linux x86-64. All 626 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Hinted ordered insertion and allocator-extended construction

The combined compiler passes 5,568 source requests across six 64-bit targets
and 1032 formal tests on Linux x86-64. All 640 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Reverse iterators and ranges for ordered containers

The combined compiler passes 5,670 source requests across six 64-bit targets
and 1049 formal tests on Linux x86-64. All 653 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Pair pointer ranges and integral ordered emplacement

The combined compiler passes 5,718 source requests across six 64-bit targets
and 1057 formal tests on Linux x86-64. All 660 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Ordered map emplacement and iterator navigation

The combined compiler passes 6,006 source requests across six 64-bit targets
and 1105 formal tests on Linux x86-64. All 692 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Scalar mapped values and guarded lookup

The combined compiler passes 6,174 source requests across six 64-bit targets
and 1133 formal tests on Linux x86-64. All 721 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Signed ordered lookup and wide unordered values

The combined compiler passes 6,348 source requests across six 64-bit targets
and 1162 formal tests on Linux x86-64. All 762 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Ordered cursor ranges and scalar unordered values

The combined compiler passes 6,420 source requests across six 64-bit targets
and 1174 formal tests on Linux x86-64. All 774 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Variant comparisons and monostate forwarding

The combined compiler passes 6,486 source requests across six 64-bit targets
and 1185 formal tests on Linux x86-64. All 783 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Variant assignment and pointer equality

The combined compiler passes 6,540 source requests across six 64-bit targets
and 1194 formal tests on Linux x86-64. All 791 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Variant swap, multi-operand visitation and inline any pointer values

The combined compiler passes 6,636 source requests across six 64-bit targets
and 1210 formal tests on Linux x86-64. All 802 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Variant and any operations on typed pointers

The combined compiler passes 6,696 source requests across six 64-bit targets
and 1220 formal tests on Linux x86-64. All 809 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Variant temporaries and mutable any references

The combined compiler passes 6,762 source requests across six 64-bit targets
and 1231 formal tests on Linux x86-64. All 820 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Variant aggregates and reference visitors

The combined compiler passes 6,906 source requests across six 64-bit targets
and 1255 formal tests on Linux x86-64. All 835 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Variant forwarding and any value categories

The combined compiler passes 6,996 source requests across six 64-bit targets
and 1270 formal tests on Linux x86-64. All 849 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Bitset receivers and borrowed variant xvalues

The combined compiler passes 7,032 source requests across six 64-bit targets
and 1276 formal tests on Linux x86-64. All 856 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Automatic and static bitset initialization

The combined compiler passes 7,080 source requests across six 64-bit targets
and 1284 formal tests on Linux x86-64. All 863 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Const bitset data members

The combined compiler passes 7,104 source requests across six 64-bit targets
and 1288 formal tests on Linux x86-64. All 866 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Temporary variant visitors

The combined compiler passes 7,128 source requests across six 64-bit targets
and 1292 formal tests on Linux x86-64. All 869 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Named templated variant visitors

The combined compiler passes 7,146 source requests across six 64-bit targets
and 1295 formal tests on Linux x86-64. All 872 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Captureless variant visitors

The combined compiler passes 7,170 source requests across six 64-bit targets
and 1299 formal tests on Linux x86-64. All 874 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Variant reference forwarding and forward_list move construction

The combined compiler passes 7,236 source requests across six 64-bit targets
and 1310 formal tests on Linux x86-64. All 880 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Forward list move assignment and copy construction

The combined compiler passes 7,302 source requests across six 64-bit targets
and 1321 formal tests on Linux x86-64. All 886 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Forward list splices, range erasure, and emplacement

The combined compiler passes 7,494 source requests across six 64-bit targets
and 1353 formal tests on Linux x86-64. All 909 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Stable forward list merge and sort

The combined compiler passes 7,734 source requests across six 64-bit targets
and 1393 formal tests on Linux x86-64. All 931 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Forward list count and pointer-range construction

The combined compiler passes 7,800 source requests across six 64-bit targets
and 1404 formal tests on Linux x86-64. All 938 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Forward list comparisons, allocator and iterator operations

The combined compiler passes 7,980 source requests across six 64-bit targets
and 1434 formal tests on Linux x86-64. All 960 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Forward list function comparisons and predicates

The combined compiler passes 8,022 source requests across six 64-bit targets
and 1441 formal tests on Linux x86-64. All 968 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Forward list operations for signed long elements

The combined compiler passes 8,064 source requests across six 64-bit targets
and 1448 formal tests on Linux x86-64. All 995 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Forward list callbacks for signed long elements

The combined compiler passes 8,100 source requests across six 64-bit targets
and 1454 formal tests on Linux x86-64. All 999 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Forward list input ranges with signed element conversion

The combined compiler passes 8,130 source requests across six 64-bit targets
and 1459 formal tests on Linux x86-64. All 1006 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Forward list emplacement with signed element conversion

The combined compiler passes 8,154 source requests across six 64-bit targets
and 1463 formal tests on Linux x86-64. All 1010 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Forward list sorting and merging with empty comparator objects

The combined compiler passes 8,178 source requests across six 64-bit targets
and 1467 formal tests on Linux x86-64. All 1013 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Forward list unsigned elements and conversions

The combined compiler passes 8,208 source requests across six 64-bit targets
and 1472 formal tests on Linux x86-64. All 1018 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Scalar std::list operations and iterators

The combined compiler passes 8,838 source requests across six 64-bit targets
and 1577 formal tests on Linux x86-64. All 1101 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Extended scalar linked-list elements and comparators

The combined compiler passes 8,928 source requests across six 64-bit targets
and 1592 formal tests on Linux x86-64. All 1113 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Floating-point linked-list elements and converting emplacement

The combined compiler passes 8,988 source requests across six 64-bit targets
and 1602 formal tests on Linux x86-64. All 1123 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Wide character and enum linked-list elements

The combined compiler passes 9,072 source requests across six 64-bit targets
and 1616 formal tests on Linux x86-64. All 1134 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Linked-list object pointer elements

The combined compiler passes 9,108 source requests across six 64-bit targets
and 1622 formal tests on Linux x86-64. All 1138 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Trivial linked-list record layouts

The combined compiler passes 9,282 source requests across six 64-bit targets
and 1651 formal tests on Linux x86-64. All 1157 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Linked-list record filtering and stable ordering

The combined compiler passes 9,384 source requests across six 64-bit targets
and 1668 formal tests on Linux x86-64. All 1169 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Linked-list record equality and lexicographic comparisons

The combined compiler passes 9,492 source requests across six 64-bit targets
and 1686 formal tests on Linux x86-64. All 1181 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Linked-list record value initialization

The combined compiler passes 9,528 source requests across six 64-bit targets
and 1692 formal tests on Linux x86-64. All 1185 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Const record member operators in linked lists

The combined compiler passes 9,588 source requests across six 64-bit targets
and 1702 formal tests on Linux x86-64. All 1194 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Compound and by-value record comparisons in linked lists

The combined compiler passes 9,630 source requests across six 64-bit targets
and 1709 formal tests on Linux x86-64. All 1204 generated C23 programs
match native C++ at O0 and O2. The original 750 source requests pass with
the same compiler source.

## R19 Checked linked-list record initialization and destruction

The cumulative suite covers 9,870 source requests across six 64-bit targets.
The original 750-request regression also passes. On Linux x86-64, all
1,749 formal tests pass and 1,236 generated C23 programs match native C++ at
both O0 and O2.

## R19 Checked scalar default arguments in linked-list node initialization

The cumulative source suite covers 9,900 requests across six 64-bit targets.
The original 750-request regression passes. On Linux x86-64, both execution
partitions pass all 1,754 formal tests, and 1,240 generated C23 programs
match native C++ at both O0 and O2.

## R19 Nested aggregate defaults in linked-list nodes

The cumulative source suite covers 9,930 requests across six 64-bit targets.
The original 750-request regression passes. On Linux x86-64, the two execution
partitions pass all 1,759 formal tests, and 1,244 generated C23 programs
match native C++ at both O0 and O2.

## R19 Linked-list constructors and two-argument emplacement

The current compiler passes all 10,032 cumulative source requests and
750 original requests across six 64-bit targets. On Linux x86-64 the
full selected suite passes 1,776 tests and 1,256 generated C23 programs
match the native C++ results at each of O0 and O2.

## R19 Scalar forwarding in linked-list nodes

The cumulative and original regressions passed 10,056 and 750 source
checks across six 64-bit targets. On Linux x86-64 all 1,780 formal
tests passed, and 1,261 generated C23 programs matched their native
C++ references at each of O0 and O2.

## R19 Linked-list default construction

The cumulative source suite passed 10,140 requests across six 64-bit
targets, and the original 750 requests also passed. The Linux x86-64
execution suite passed 1,794 formal tests, with 1,273 generated C23
programs matching native C++ results at each of O0 and O2.

## R19 Linked-list move emplacement

The cumulative and original regressions passed 10,200 and 750 source
requests across six 64-bit targets. Linux x86-64 passed 1,804 formal
tests with 1,281 generated C23 programs matching their native C++
references at each of O0 and O2.

## R19 Linked-list move and copy insertion

The cumulative and original regressions passed 10,260 and 750 source
requests across six 64-bit targets. Linux x86-64 passed 1,814 formal
tests with 1,289 generated C23 programs matching their native C++
references at each of O0 and O2.

## R19 Linked-list fill resize

The cumulative and original regressions passed 10,290 and 750 source
requests across six 64-bit targets. Linux x86-64 passed 1,819 formal
tests with 1,293 generated C23 programs matching their native C++
references at each of O0 and O2.

## R19 Linked-list count insertion

The cumulative and original regressions passed 10,320 and 750 source
requests across six 64-bit targets. Linux x86-64 passed 1,824 formal
tests with 1,297 generated C23 programs matching their native C++
references at each of O0 and O2.

## R19 Linked-list pointer-range insertion

The cumulative and original suites verified 10,350 and 750 source
requests across six 64-bit targets. With the upstream x64 changes
included, Linux x86-64 verified 1,829 formal tests and 1,301 native
and generated C23 comparisons at each of O0 and O2.

## R19 Linked-list ranges and initializer lists

The source proofs qualified 10,380, 10,410 and 10,440 requests across
six 64-bit targets. Each scope also passed its 750-request original
source regression. Linux x86-64 verified the combined result through
1,844 formal tests and 1,313 native and generated C23 comparisons at
each of O0 and O2.

## R19 Linked-list fill and range construction

The two source proofs passed 10,470 and 10,506 requests across six
64-bit targets. The 750-request original regression passed for each
scope. Linux x86-64 passed 1,855 formal tests with 1,321 matching
generated C23 and native C++ executions at each of O0 and O2.

## R19 Linked-list counted assignment

The cumulative and original regressions passed 10,542 and 750 source
requests across six 64-bit targets. Linux x86-64 passed 1,861 formal
tests with 1,325 generated C23 programs matching their native C++
references at each of O0 and O2.

## R19 Linked-list range and copy assignment

The cumulative and original regressions passed 10,578 and 750 source
requests across six 64-bit targets. Linux x86-64 passed 1,867 formal
tests with 1,329 generated C23 programs matching their native C++
references at each of O0 and O2.

## R19 Selected linked-list assignment

The source proofs passed 10,614, 10,644, 10,680 and 10,716 requests
across six 64-bit targets. Each scope also passed its 750-request
original regression. Linux x86-64 passed 1,890 formal tests, with
1,346 matching generated C23 and native executions at each of O0 and O2.

## R19 Linked-list checked copy construction and assignment

The cumulative and original regressions passed 10,752 and 750 source
requests across six 64-bit targets. Linux x86-64 passed 1,896 formal
tests with 1,351 generated C23 programs matching their native C++
references at each of O0 and O2.

## R19 Linked-list checked copy construction, assignment and destruction

The cumulative and original regressions passed 10,788 and 750 source
requests across six 64-bit targets. Linux x86-64 passed 1,902 formal
tests with 1,355 generated C23 programs matching their native C++
references at each of O0 and O2.

## R19 Linked-list record assignment and construction

The source proofs passed 10,824, 10,860, 10,896 and 10,932 requests
across six 64-bit targets. Each scope also passed its 750-request
original regression. Linux x86-64 passed 1,926 formal tests, with
1,371 matching generated C23 and native executions at each of O0 and O2.

## R19 Linked-list record construction

The two cumulative source checks covered 10,968 and 11,004 requests across six 64-bit targets. Each also passed the 750-request original regression. Linux x86-64 passed 1,938 tests, with 1,379 comparisons between generated C23 and native C++ at each of O0 and O2.

## R19 Valarray pointer iterators, extrema, and shifts

The cumulative and original regressions passed 11,904 and 750 source
requests across six 64-bit targets. Linux x86-64 passed 2,088 formal
tests with 1,479 generated C23 programs matching their native C++
references at each of O0 and O2.

## R19 Integer valarray binary operations

The cumulative and original regressions passed 12,012 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,106 tests with 1,491 generated C23 programs matching their native C++ references at each of O0 and O2.

## R19 Integer valarray magnitudes and temporary operands

The cumulative and retained regressions passed 12,120 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,124 tests with 1,505 generated C23 programs matching native C++ at each of O0 and O2. The retained original bodies for temporary binary and absolute-value assignment returned 252 and 3.

## R19 Chained integer valarray expressions

The cumulative and retained regressions passed 12,192 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,136 tests with 1,513 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Integer valarray expression observers

The cumulative and retained regressions passed 12,228 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,142 tests with 1,517 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Valarray index and mask selection

The cumulative and retained regressions passed 12,588 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,202 tests with 1,557 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Typed valarray slice construction and writes

The cumulative and original regressions passed 12,804 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,238 tests with 1,581 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Typed valarray storage and expressions

The cumulative and original regressions passed 13,164 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,298 tests with 1,621 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Valarray expressions and generalized slices

The cumulative and original regressions passed 13,812 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,406 tests with 1,693 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Named valarray selectors and proxy assignments

The cumulative and original regressions passed 14,160 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,464 tests with 1,739 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Explicit valarray proxy assignments

The cumulative and original regressions passed 14,196 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,470 tests with 1,743 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Binary-expression writes through valarray selections

The cumulative and original regressions passed 14,256 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,480 tests with 1,751 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Unary writes and const slice compound assignments

The cumulative and original regressions passed 14,316 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,490 tests with 1,761 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Const slice writes through valarray selections

The cumulative and original regressions passed 14,358 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,497 tests with 1,766 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Const indexed writes through valarray selections

The cumulative and original regressions passed 14,412 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,506 tests with 1,773 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Owning valarray compound assignments with const index selections

The cumulative and original regressions passed 14,460 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,514 tests with 1,779 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Floating valarray math

The cumulative and original regressions passed 14,508 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,522 tests with 1,784 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Valarray unary expression writes

The cumulative and original regressions passed 14,556 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,530 tests with 1,790 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Expanded valarray unary math

The cumulative and original regressions passed 14,604 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,538 tests with 1,796 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Valarray binary math

The cumulative and original regressions passed 14,652 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,546 tests with 1,802 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Integral unary valarray math

The cumulative and original regressions passed 14,700 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,554 tests with 1,808 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Integral binary valarray math

The cumulative and original regressions passed 14,748 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,562 tests with 1,814 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Nested unary valarray math

The cumulative and original regressions passed 14,796 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,570 tests with 1,820 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Valarray math masks

The cumulative and original regressions passed 17,154 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,963 tests with 2,117 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Valarray masks over temporary owners

The cumulative and original regressions passed 17,202 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,971 tests with 2,123 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Logical-not masks over temporary valarray owners

The cumulative and original regressions passed 17,250 and 750 source requests across six 64-bit targets. Linux x86-64 passed 2,979 tests with 2,129 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Valarray masks and string argument effects

The cumulative and original regressions passed 17,538 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,027 tests with 2,165 generated C23 programs matching native C++ at each of O0 and O2.

## R19 String searches, assignments and allocator overloads

The cumulative and original regressions passed 17,826 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,075 tests with 2,201 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Iterator-range string replacement from views

The cumulative and original regressions passed 17,874 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,083 tests with 2,207 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Allocator callbacks, vector records and local unwinding

The cumulative and original regressions passed 17,922 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,091 tests with 2,213 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Allocator callbacks, vector records and local unwinding

The cumulative and original regressions passed 17,970 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,099 tests with 2,219 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Allocator callbacks, vector records and local unwinding

The cumulative and original regressions passed 18,552 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,196 tests with 2,299 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Allocator unwind and callback elements

The cumulative and original regressions passed 18,684 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,218 tests with 2,326 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Stateful vector allocators, callback tuples and temporary unwinding

The cumulative and original regressions passed 18,702 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,221 tests with 2,331 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Bounded vector allocation and custom deleter elements

The cumulative and original regressions passed 18,732 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,226 tests with 2,336 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Bounded vector reserve with stateful allocators

The cumulative and original regressions passed 18,744 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,228 tests with 2,338 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Vector allocator relocation and exception cleanup

The cumulative and original regressions passed 19,008 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,260 tests with 2,370 generated C23 programs matching native C++ at each of O0 and O2. The execution suite retains the 19 historical nonzero exits.

## R19 Checked STL lifetimes and bounds

The cumulative and original regressions passed 19,080 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,272 tests with 2,382 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Allocation failure with fancy vector allocator pointers

The cumulative and original regressions passed 19,188 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,290 tests with 2,400 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Fancy allocator pointers for vector strings and unique owners

The cumulative and original regressions passed 19,212 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,294 tests with 2,404 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Vector count construction with fancy allocator pointers

The cumulative and original regressions passed 19,224 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,296 tests with 2,406 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Vector fill construction with fancy allocator pointers

The cumulative and original regressions passed 19,236 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,298 tests with 2,408 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Vector range and initializer list construction with fancy allocator pointers

The cumulative and original regressions passed 19,248 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,300 tests with 2,410 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Vector move construction with fancy allocator pointers

The cumulative and original regressions passed 19,260 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,302 tests with 2,412 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Scalar deque storage and fancy allocator vector copies

The cumulative and original regressions passed 19,296 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,308 tests with 2,418 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Iterators for scalars in deque

The cumulative and original regressions passed 19,308 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,310 tests with 2,420 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Strings in deque

The cumulative and original regressions passed 19,320 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,312 tests with 2,422 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Deque owners and fancy allocator vector move assignment

The cumulative source proof checked 19,332 requests for deque owners and 19,344 requests with vector move assignment. Each also passed the original 750 source requests across six 64-bit targets. Linux x86-64 passed 3,316 tests with 2,426 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Allocator lifetime hooks during vector move assignment

The cumulative and original regressions passed 19,494 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,341 tests with 2,451 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Allocator lifetime hooks during vector copy assignment

The cumulative and original regressions passed 19,506 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,343 tests with 2,453 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Allocator hooks in nonpropagating vector copy assignment

The cumulative and original regressions passed 19,518 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,345 tests with 2,455 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Unwinding a throwing allocator copy hook

The cumulative and original regressions passed 19,530 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,347 tests with 2,457 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Allocator copy hooks for trivial vector elements

The cumulative and original regressions passed 19,554 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,351 tests with 2,461 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Checked vector allocator assignment lifetimes

The cumulative and original regressions passed 19,698 and 750 source requests across six 64-bit targets. Linux x86-64 passed 3,375 tests with 2,480 generated C23 programs matching native C++ at each of O0 and O2.

## R19 Fixed-array container and allocator lifetimes

The six 64-bit targets passed 19,896 checked source requests and the original 750-request source regression. The Linux x86-64 stage-1 run passed 3,408 formal tests and matched 2,505 generated C23 programs with native C++ at each of O0 and O2. Coverage is limited to the checked cpp-core-v2 profile.

## R19 Zero-extent array and scalar optional lifetimes

The six 64-bit targets passed 20,064 checked source requests and the original 750-request source regression. The Linux x86-64 stage-1 run passed 3,436 formal tests and matched 2,522 generated C23 programs with native C++ at each of O0 and O2. This is coverage of the checked cpp-core-v2 profile, not full STL support.

## R19 Allocator fallbacks and scalar optional containers

The six 64-bit targets passed 20,370 checked source requests and the original 750-request source regression. Linux x86-64 stage-1 passed 3,487 formal tests and matched 2,559 generated C23 programs with native C++ at each of O0 and O2. This is coverage of the checked cpp-core-v2 profile, not full STL support.

## R19 Optional arrays, deque iterators and allocator rollback

The six 64-bit targets passed 20,460 checked source requests and the original 750-request source regression. Linux x86-64 stage-1 passed 3,502 formal tests and matched 2,568 generated C23 programs with native C++ at each of O0 and O2. These guarantees are for the checked cpp-core-v2 profile, not full STL support.

## R19 Checked integer optional arrays and allocator unwind

The six 64-bit targets passed 20,526 checked source requests and the original 750-request source regression. Linux x86-64 stage-1 passed 3,513 formal tests and matched 2,578 generated C23 programs with native C++ at each of O0 and O2. These guarantees are limited to checked cpp-core-v2 coverage, not full STL support.

## R19 Checked typed optional arrays and allocator destruction

The six 64-bit targets passed 20,682 checked source requests and the original 750-request source regression. Three Linux x86-64 stage-1 shards passed 3,539 formal tests and matched 2,597 generated C23 programs with native C++ at each of O0 and O2. This verifies the documented cpp-core-v2 cases, not the entire C++ standard library.

## R19 Optional record arrays and linked emplacement rollback

Six 64-bit targets passed 20,970 source requests plus the original 750-request regression. Three Linux x86-64 stage-1 shards passed 3,587 formal tests and matched 2,630 C23 programs against native C++ at each of O0 and O2. These figures describe the checked cpp-core-v2 subset, not general ISO C++ library support.

## R19 Checked heap vector cleanup, node construction and optional fields

Across the six 64-bit targets, the 21,078 cumulative source checks and original 750 checks passed. Three Linux x86-64 stage-1 groups ran 3,605 formal tests; at each of O0 and O2, 2,640 generated C23 executions matched the corresponding native C++ executions. This result covers the checked cpp-core-v2 subset, not all STL operations.

## R19 Scalar allocator state and direct optional records

The six 64-bit targets passed 21,210 cumulative source checks and the original 750 checks. Three Linux x86-64 stage-1 groups ran 3,627 formal tests, with 2,656 generated C23 programs matching their C++ references at each of O0 and O2. These counts describe the checked cpp-core-v2 subset, not the entire C++ standard library.

## R19 Bounded vector counts and linked constructor arguments

The six 64-bit targets passed 21,336 source requests plus the original 750-request regression. Three Linux x86-64 stage-1 groups passed 3,648 formal tests. At each of O0 and O2, 2,670 generated C23 executions matched their native C++ counterparts. This verifies the listed cpp-core-v2 cases, not the entire ISO C++ library.

## R19 Conditional allocator rollback and linked arrays of record pointers

The six 64-bit source targets passed 21,492 requests and the separate 750-request original regression. Three Linux x86-64 groups passed 3,674 registered tests. Each of O0 and O2 matched 2,686 generated C23 executions to the native C++ references. This covers the checked cpp-core-v2 cases, not the entire ISO C++ library.

## R19 Bounded growth, nested record fields and vector cleanup

Six 64-bit targets passed 21,648 source checks and a separate 750-check original regression. Three Linux x86-64 groups passed 3,700 registered tests, with 2,702 C23 versus native C++ execution comparisons at each of O0 and O2. These results cover the checked cpp-core-v2 cases, not the entire ISO C++ library.

## R19 Nested optional aggregates and vector allocation rollback

Six 64-bit targets passed 21,804 source checks and a separate 750-check original regression. The Linux x86-64 suite passed 3,726 registered tests in three groups and compared generated C23 with native C++ in 2,718 executions at each of O0 and O2. These results cover the registered cases, not the entire ISO C++ library.

## R19 Linked allocators, record transfers and emplacement rollback

Across six 64-bit targets, 21,960 source checks passed (16,440 translations and 5,520 expected rejections), plus the original 750 checks. The focused suite includes 21 unchanged inputs that now translate instead of being rejected. On Linux x86-64, three shards passed 3,752 registered tests and compared generated C23 against native C++ for 2,753 programs at both -O0 and -O2. These counts apply to the registered cases, not the full ISO C++ library.

## R19 Allocator copy hooks, typed node payloads and vector construction cleanup

The six 64-bit source targets passed 22,950 checks (17,220 translations and 5,730 expected rejections), plus the 750 original requests. The focused checks cover 130 programs and 40 negative guards. On Linux x86-64 the three test partitions passed 3,921 registered tests. One of the 3,752 earlier tests now requires execution instead of rejection of the same input. Native C++ and generated C23 were compared for 2,883 programs at both -O0 and -O2. These are the covered cases, not a claim about all ISO C++ library facilities.

## R19 String and node allocators, array elements and unwind paths

The six 64-bit source targets passed 25,200 checks (18,906 translations and 6,294 expected rejections), plus the 750 original requests. The focused checks cover 281 programs and 127 negative guards. On Linux x86-64 the three test partitions passed 4,296 registered tests. Of the 3,921 previous tests, 33 now require execution rather than rejection of the same input. Generated C23 and native C++ were compared for 3,164 programs at both -O0 and -O2. These counts describe the tested cases, not all ISO C++ library facilities.

## R19 Moving owned storage and unwinding partial construction

The six 64-bit source targets passed 42,186 checks (29,760 translations and 12,426 expected rejections), plus the 750 original requests. The focused checks cover 1,809 programs and 1,131 negative guards. On Linux x86-64 the six test partitions passed 7,128 registered tests. Of the 4,296 previous tests, 108 now require execution rather than rejection of the same input. The forwarding-constructor fixture also gains its first registered execution. Generated C23 and native C++ were compared for 4,973 programs at both -O0 and -O2. These counts describe the tested cases, not all ISO C++ library facilities.

## R19 Allocator state, moved elements and scoped cleanup

The six 64-bit source targets passed 48,252 checks (33,612 translations and 14,640 expected rejections), plus the 750 original requests. The focused checks cover 642 programs and 409 negative guards. On Linux x86-64 the six test partitions passed 8,139 registered tests. Of the 7,128 previous tests, 40 now require execution rather than rejection of the same input. Generated C23 and native C++ were compared for 5,615 programs at both -O0 and -O2. These counts describe the tested cases, not all ISO C++ library facilities.

## R19 Empty optional emplacement, signed allocator state and guard cleanup

Nine previously rejected inputs now translate and run. Another 51 cases
cover empty deque endpoints, signed allocator updates and cleanup of
aggregate arrays, including 15 cases that must still be rejected.

Across six 64-bit targets, the cumulative checks passed 48,558 requests:
33,882 translations and 14,676 expected rejections. The separate 750
original checks also passed. On Linux x86-64, 8,190 registered tests
passed in six partitions. The results of 5,660 generated C23 programs
matched native C++ at both `-O0` and `-O2` (11,320 comparisons), including
62 programs with nonzero exit codes. The other five targets were checked
for translation, not runtime equivalence.
