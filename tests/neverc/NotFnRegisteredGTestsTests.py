"""Pure Python source-boundary regressions; no C++ compiler or program is invoked."""
from pathlib import Path
import hashlib
import importlib.util
import json
import re
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]


def module(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def restore_previous_maintenance(source, manifest, extractor):
    assert hashlib.sha256(source).hexdigest() == manifest['maintained_original_sha256']
    for owner in manifest['test_owners']:
        fixture, name = owner['owner'].split('.')
        pattern = rb'(?m)^TEST_F\(\s*' + fixture.encode() + rb'\s*,\s*' + name.encode() + rb'\s*\)\s*\{'
        match, = list(re.finditer(pattern, source))
        end = extractor.body_end(source, match.end()-1)
        body = source[match.start():end]
        assert hashlib.sha256(body).hexdigest() == owner['maintained_body_sha256']
        for row in owner['programs']:
            before, after = row['before'].encode(), row['after'].encode()
            assert hashlib.sha256(before).hexdigest() == row['before_sha256']
            assert hashlib.sha256(after).hexdigest() == row['after_sha256']
            assert body.count(after) == 1
            body = body.replace(after, before, 1)
        assert hashlib.sha256(body).hexdigest() == owner['archived_body_sha256']
        source = source[:match.start()] + body + source[end:]
    assert hashlib.sha256(source).hexdigest() == manifest['previous_maintained_original_sha256']
    return source


class RegisteredNotFnGTestsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.adapter = module('registered_not_fn', 'utils/ci/not_fn_registered_gtests.py')
        cls.extractor = module('original_cpp_gtests', 'utils/ci/extract_cpp_gtests.py')
        cls.registered = (ROOT / 'tests/neverc/TranslateTests.cpp').read_bytes()
        cls.segment_member_registered = cls.registered
        cls.segment_member_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.segment_member_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.segment_member_suffix)
        cls.segment_member_predecessor = cls.adapter.restore_segment_member_predecessor(
            cls.registered, cls.segment_member_suffix)
        cls.registered = cls.segment_member_predecessor
        cls.relocation_node_registered = cls.registered
        cls.relocation_node_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.relocation_node_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.relocation_node_suffix)
        cls.relocation_node_predecessor = cls.adapter.restore_relocation_node_predecessor(
            cls.registered, cls.relocation_node_suffix)
        cls.registered = cls.relocation_node_predecessor
        cls.linked_rebind_registered = cls.registered
        cls.linked_rebind_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.linked_rebind_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.linked_rebind_suffix)
        cls.linked_rebind_predecessor = cls.adapter.restore_linked_rebind_predecessor(
            cls.registered, cls.linked_rebind_suffix)
        cls.registered = cls.linked_rebind_predecessor
        cls.aggregate_ownership_registered = cls.registered
        cls.aggregate_ownership_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.aggregate_ownership_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.aggregate_ownership_suffix)
        cls.aggregate_ownership_predecessor = cls.adapter.restore_aggregate_ownership_predecessor(
            cls.registered, cls.aggregate_ownership_suffix)
        cls.registered = cls.aggregate_ownership_predecessor
        cls.growth_nested_owners_registered = cls.registered
        cls.growth_nested_owners_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.growth_nested_owners_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.growth_nested_owners_suffix)
        cls.growth_nested_owners_predecessor = cls.adapter.restore_growth_nested_owners_predecessor(
            cls.registered, cls.growth_nested_owners_suffix)
        cls.registered = cls.growth_nested_owners_predecessor
        cls.conditional_owner_addresses_registered = cls.registered
        cls.conditional_owner_addresses_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.conditional_owner_addresses_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.conditional_owner_addresses_suffix)
        cls.conditional_owner_addresses_predecessor = cls.adapter.restore_conditional_owner_addresses_predecessor(
            cls.registered, cls.conditional_owner_addresses_suffix)
        cls.registered = cls.conditional_owner_addresses_predecessor
        cls.bounded_linked_arguments_registered = cls.registered
        cls.bounded_linked_arguments_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.bounded_linked_arguments_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.bounded_linked_arguments_suffix)
        cls.bounded_linked_arguments_predecessor = cls.adapter.restore_bounded_linked_arguments_predecessor(
            cls.registered, cls.bounded_linked_arguments_suffix)
        cls.registered = cls.bounded_linked_arguments_predecessor
        cls.typed_allocator_state_registered = cls.registered
        cls.typed_allocator_state_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.typed_allocator_state_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.typed_allocator_state_suffix)
        cls.typed_allocator_state_predecessor = cls.adapter.restore_typed_allocator_state_predecessor(
            cls.registered, cls.typed_allocator_state_suffix)
        cls.registered = cls.typed_allocator_state_predecessor
        cls.heap_owner_operands_registered = cls.registered
        cls.heap_owner_operands_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.heap_owner_operands_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.heap_owner_operands_suffix)
        cls.heap_owner_operands_predecessor = cls.adapter.restore_heap_owner_operands_predecessor(
            cls.registered, cls.heap_owner_operands_suffix)
        cls.registered = cls.heap_owner_operands_predecessor
        cls.record_pointer_positional_registered = cls.registered
        cls.record_pointer_positional_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.record_pointer_positional_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.record_pointer_positional_suffix)
        cls.record_pointer_positional_predecessor = cls.adapter.restore_record_pointer_positional_predecessor(
            cls.registered, cls.record_pointer_positional_suffix)
        cls.registered = cls.record_pointer_positional_predecessor
        cls.padded_optionals_registered = cls.registered
        cls.padded_optionals_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.padded_optionals_maintained = cls.adapter.restore_original_gtests(cls.registered, cls.padded_optionals_suffix)
        cls.padded_optionals_predecessor = cls.adapter.restore_counted_hooks_padded_optionals_history(cls.registered, cls.padded_optionals_suffix)
        cls.registered = cls.padded_optionals_predecessor
        cls.checked_optional_lifetimes_registered = cls.registered
        cls.checked_optional_lifetimes_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.checked_optional_lifetimes_maintained = cls.adapter.restore_original_gtests(cls.registered, cls.checked_optional_lifetimes_suffix)
        cls.checked_optional_lifetimes_predecessor = cls.adapter.restore_checked_optional_lifetimes_optionals_history(cls.registered, cls.checked_optional_lifetimes_suffix)
        cls.registered = cls.checked_optional_lifetimes_predecessor
        cls.bounded_width_registered = cls.registered
        cls.bounded_width_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.bounded_width_maintained = cls.adapter.restore_original_gtests(cls.registered, cls.bounded_width_suffix)
        cls.bounded_width_predecessor = cls.adapter.restore_bounded_width_optional_containers_history(
            cls.registered, cls.bounded_width_suffix)
        cls.registered = cls.bounded_width_predecessor
        cls.typed_optional_array_allocator_registered = cls.registered
        cls.typed_optional_array_allocator_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.typed_optional_array_allocator_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.typed_optional_array_allocator_suffix)
        cls.typed_optional_array_allocator_predecessor = cls.adapter.restore_typed_optional_array_allocator_history(
            cls.registered, cls.typed_optional_array_allocator_suffix)
        cls.registered = cls.typed_optional_array_allocator_predecessor
        cls.vector_fancy_traits_scalar_deque_registered = cls.registered
        cls.vector_fancy_traits_scalar_deque_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_fancy_traits_scalar_deque_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_fancy_traits_scalar_deque_suffix)
        cls.vector_fancy_traits_scalar_deque_predecessor = cls.adapter.restore_vector_fancy_traits_scalar_deque_history(
            cls.registered, cls.vector_fancy_traits_scalar_deque_suffix)
        cls.registered = cls.vector_fancy_traits_scalar_deque_predecessor
        cls.array_optional_lifetimes_registered = cls.registered
        cls.array_optional_lifetimes_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.array_optional_lifetimes_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.array_optional_lifetimes_suffix)
        cls.array_optional_lifetimes_predecessor = cls.adapter.restore_array_optional_lifetimes_history(
            cls.registered, cls.array_optional_lifetimes_suffix)
        cls.registered = cls.array_optional_lifetimes_predecessor
        cls.fixed_array_stl_lifetimes_registered = cls.registered
        cls.fixed_array_stl_lifetimes_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.fixed_array_stl_lifetimes_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.fixed_array_stl_lifetimes_suffix)
        cls.fixed_array_stl_lifetimes_predecessor = cls.adapter.restore_fixed_array_stl_lifetimes_history(
            cls.registered, cls.fixed_array_stl_lifetimes_suffix)
        cls.registered = cls.fixed_array_stl_lifetimes_predecessor
        cls.vector_allocator_construction_and_assignment_registered = cls.registered
        cls.vector_allocator_construction_and_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_allocator_construction_and_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_allocator_construction_and_assignment_suffix)
        cls.vector_allocator_construction_and_assignment_predecessor = cls.adapter.restore_vector_allocator_construction_and_assignment_history(
            cls.registered, cls.vector_allocator_construction_and_assignment_suffix)
        cls.registered = cls.vector_allocator_construction_and_assignment_predecessor
        cls.vector_record_and_implicit_destroy_copy_hooks_registered = cls.registered
        cls.vector_record_and_implicit_destroy_copy_hooks_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_record_and_implicit_destroy_copy_hooks_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_record_and_implicit_destroy_copy_hooks_suffix)
        cls.vector_record_and_implicit_destroy_copy_hooks_predecessor = cls.adapter.restore_vector_record_and_implicit_destroy_copy_hooks_history(
            cls.registered, cls.vector_record_and_implicit_destroy_copy_hooks_suffix)
        cls.registered = cls.vector_record_and_implicit_destroy_copy_hooks_predecessor
        cls.vector_throwing_copy_hooks_registered = cls.registered
        cls.vector_throwing_copy_hooks_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_throwing_copy_hooks_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_throwing_copy_hooks_suffix)
        cls.vector_throwing_copy_hooks_predecessor = cls.adapter.restore_vector_throwing_copy_hooks_history(
            cls.registered, cls.vector_throwing_copy_hooks_suffix)
        cls.registered = cls.vector_throwing_copy_hooks_predecessor
        cls.vector_allocator_nonpropagating_copy_hooks_registered = cls.registered
        cls.vector_allocator_nonpropagating_copy_hooks_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_allocator_nonpropagating_copy_hooks_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_allocator_nonpropagating_copy_hooks_suffix)
        cls.vector_allocator_nonpropagating_copy_hooks_predecessor = cls.adapter.restore_vector_allocator_nonpropagating_copy_hooks_history(
            cls.registered, cls.vector_allocator_nonpropagating_copy_hooks_suffix)
        cls.registered = cls.vector_allocator_nonpropagating_copy_hooks_predecessor
        cls.vector_allocator_propagating_copy_hooks_registered = cls.registered
        cls.vector_allocator_propagating_copy_hooks_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_allocator_propagating_copy_hooks_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_allocator_propagating_copy_hooks_suffix)
        cls.vector_allocator_propagating_copy_hooks_predecessor = cls.adapter.restore_vector_allocator_propagating_copy_hooks_history(
            cls.registered, cls.vector_allocator_propagating_copy_hooks_suffix)
        cls.registered = cls.vector_allocator_propagating_copy_hooks_predecessor
        cls.vector_allocator_propagating_hook_move_registered = cls.registered
        cls.vector_allocator_propagating_hook_move_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_allocator_propagating_hook_move_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_allocator_propagating_hook_move_suffix)
        cls.vector_allocator_propagating_hook_move_predecessor = cls.adapter.restore_vector_allocator_propagating_hook_move_history(
            cls.registered, cls.vector_allocator_propagating_hook_move_suffix)
        cls.registered = cls.vector_allocator_propagating_hook_move_predecessor
        cls.fancy_vector_record_move_assignment_registered = cls.registered
        cls.fancy_vector_record_move_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.fancy_vector_record_move_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.fancy_vector_record_move_assignment_suffix)
        cls.fancy_vector_record_move_assignment_predecessor = cls.adapter.restore_fancy_vector_record_move_assignment_history(
            cls.registered, cls.fancy_vector_record_move_assignment_suffix)
        cls.registered = cls.fancy_vector_record_move_assignment_predecessor
        cls.fancy_vector_record_copy_assignment_registered = cls.registered
        cls.fancy_vector_record_copy_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.fancy_vector_record_copy_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.fancy_vector_record_copy_assignment_suffix)
        cls.fancy_vector_record_copy_assignment_predecessor = cls.adapter.restore_explicit_exceptions_and_typed_containers_history(
            cls.registered, cls.fancy_vector_record_copy_assignment_suffix)
        cls.registered = cls.fancy_vector_record_copy_assignment_predecessor
        cls.deque_owning_pair_tuple_copy_registered = cls.registered
        cls.deque_owning_pair_tuple_copy_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_owning_pair_tuple_copy_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.deque_owning_pair_tuple_copy_suffix)
        cls.deque_owning_pair_tuple_copy_predecessor = cls.adapter.restore_deque_owning_pair_tuple_copy_history(
            cls.registered, cls.deque_owning_pair_tuple_copy_suffix)
        cls.registered = cls.deque_owning_pair_tuple_copy_predecessor
        cls.fancy_vector_copy_assignment_registered = cls.registered
        cls.fancy_vector_copy_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.fancy_vector_copy_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.fancy_vector_copy_assignment_suffix)
        cls.fancy_vector_copy_assignment_predecessor = cls.adapter.restore_fancy_vector_copy_assignment_history(
            cls.registered, cls.fancy_vector_copy_assignment_suffix)
        cls.registered = cls.fancy_vector_copy_assignment_predecessor
        cls.deque_owning_pair_tuple_registered = cls.registered
        cls.deque_owning_pair_tuple_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_owning_pair_tuple_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.deque_owning_pair_tuple_suffix)
        cls.deque_owning_pair_tuple_predecessor = cls.adapter.restore_deque_owning_pair_tuple_history(
            cls.registered, cls.deque_owning_pair_tuple_suffix)
        cls.registered = cls.deque_owning_pair_tuple_predecessor
        cls.standard_bad_alloc_unwind_registered = cls.registered
        cls.standard_bad_alloc_unwind_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.standard_bad_alloc_unwind_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.standard_bad_alloc_unwind_suffix)
        cls.standard_bad_alloc_unwind_predecessor = cls.adapter.restore_standard_bad_alloc_unwind_history(
            cls.registered, cls.standard_bad_alloc_unwind_suffix)
        cls.registered = cls.standard_bad_alloc_unwind_predecessor
        cls.fancy_vector_nonpropagating_move_assignment_registered = cls.registered
        cls.fancy_vector_nonpropagating_move_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.fancy_vector_nonpropagating_move_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.fancy_vector_nonpropagating_move_assignment_suffix)
        cls.fancy_vector_nonpropagating_move_assignment_predecessor = cls.adapter.restore_fancy_vector_nonpropagating_move_assignment_history(
            cls.registered, cls.fancy_vector_nonpropagating_move_assignment_suffix)
        cls.registered = cls.fancy_vector_nonpropagating_move_assignment_predecessor
        cls.deque_scalar_pointer_enum_registered = cls.registered
        cls.deque_scalar_pointer_enum_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_scalar_pointer_enum_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.deque_scalar_pointer_enum_suffix)
        cls.deque_scalar_pointer_enum_predecessor = cls.adapter.restore_deque_scalar_pointer_enum_history(
            cls.registered, cls.deque_scalar_pointer_enum_suffix)
        cls.registered = cls.deque_scalar_pointer_enum_predecessor
        cls.deque_owning_move_swap_registered = cls.registered
        cls.deque_owning_move_swap_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_owning_move_swap_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.deque_owning_move_swap_suffix)
        cls.deque_owning_move_swap_predecessor = cls.adapter.restore_deque_owning_move_swap_history(
            cls.registered, cls.deque_owning_move_swap_suffix)
        cls.registered = cls.deque_owning_move_swap_predecessor
        cls.fancy_vector_move_assignment_registered = cls.registered
        cls.fancy_vector_move_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.fancy_vector_move_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.fancy_vector_move_assignment_suffix)
        cls.fancy_vector_move_assignment_predecessor = cls.adapter.restore_fancy_vector_move_assignment_history(
            cls.registered, cls.fancy_vector_move_assignment_suffix)
        cls.registered = cls.fancy_vector_move_assignment_predecessor
        cls.deque_unique_ptr_registered = cls.registered
        cls.deque_unique_ptr_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_unique_ptr_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.deque_unique_ptr_suffix)
        cls.deque_unique_ptr_predecessor = cls.adapter.restore_deque_unique_ptr_history(
            cls.registered, cls.deque_unique_ptr_suffix)
        cls.registered = cls.deque_unique_ptr_predecessor
        cls.deque_string_endpoints_registered = cls.registered
        cls.deque_string_endpoints_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_string_endpoints_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.deque_string_endpoints_suffix)
        cls.deque_string_endpoints_predecessor = cls.adapter.restore_deque_string_endpoints_history(
            cls.registered, cls.deque_string_endpoints_suffix)
        cls.registered = cls.deque_string_endpoints_predecessor
        cls.deque_scalar_iterators_registered = cls.registered
        cls.deque_scalar_iterators_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_scalar_iterators_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.deque_scalar_iterators_suffix)
        cls.deque_scalar_iterators_predecessor = cls.adapter.restore_deque_scalar_iterators_history(
            cls.registered, cls.deque_scalar_iterators_suffix)
        cls.registered = cls.deque_scalar_iterators_predecessor
        cls.vector_fancy_allocator_vector_copy_registered = cls.registered
        cls.vector_fancy_allocator_vector_copy_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_fancy_allocator_vector_copy_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_fancy_allocator_vector_copy_suffix)
        cls.vector_fancy_allocator_vector_copy_predecessor = cls.adapter.restore_vector_fancy_allocator_vector_copy_history(
            cls.registered, cls.vector_fancy_allocator_vector_copy_suffix)
        cls.registered = cls.vector_fancy_allocator_vector_copy_predecessor
        cls.deque_unsigned_elements_registered = cls.registered
        cls.deque_unsigned_elements_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_unsigned_elements_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.deque_unsigned_elements_suffix)
        cls.deque_unsigned_elements_predecessor = cls.adapter.restore_deque_unsigned_elements_history(
            cls.registered, cls.deque_unsigned_elements_suffix)
        cls.registered = cls.deque_unsigned_elements_predecessor
        cls.vector_fancy_allocator_vector_move_registered = cls.registered
        cls.vector_fancy_allocator_vector_move_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_fancy_allocator_vector_move_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_fancy_allocator_vector_move_suffix)
        cls.vector_fancy_allocator_vector_move_predecessor = cls.adapter.restore_vector_fancy_allocator_vector_move_history(
            cls.registered, cls.vector_fancy_allocator_vector_move_suffix)
        cls.registered = cls.vector_fancy_allocator_vector_move_predecessor
        cls.vector_fancy_allocator_range_registered = cls.registered
        cls.vector_fancy_allocator_range_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_fancy_allocator_range_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_fancy_allocator_range_suffix)
        cls.vector_fancy_allocator_range_predecessor = cls.adapter.restore_vector_fancy_allocator_range_history(
            cls.registered, cls.vector_fancy_allocator_range_suffix)
        cls.registered = cls.vector_fancy_allocator_range_predecessor
        cls.vector_fancy_allocator_fill_registered = cls.registered
        cls.vector_fancy_allocator_fill_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_fancy_allocator_fill_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_fancy_allocator_fill_suffix)
        cls.vector_fancy_allocator_fill_predecessor = cls.adapter.restore_vector_fancy_allocator_fill_history(
            cls.registered, cls.vector_fancy_allocator_fill_suffix)
        cls.registered = cls.vector_fancy_allocator_fill_predecessor
        cls.vector_fancy_allocator_count_registered = cls.registered
        cls.vector_fancy_allocator_count_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_fancy_allocator_count_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_fancy_allocator_count_suffix)
        cls.vector_fancy_allocator_count_predecessor = cls.adapter.restore_vector_fancy_allocator_count_history(
            cls.registered, cls.vector_fancy_allocator_count_suffix)
        cls.registered = cls.vector_fancy_allocator_count_predecessor
        cls.vector_fancy_owning_elements_registered = cls.registered
        cls.vector_fancy_owning_elements_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_fancy_owning_elements_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_fancy_owning_elements_suffix)
        cls.vector_fancy_owning_elements_predecessor = cls.adapter.restore_vector_fancy_owning_elements_history(
            cls.registered, cls.vector_fancy_owning_elements_suffix)
        cls.registered = cls.vector_fancy_owning_elements_predecessor
        cls.vector_fancy_owning_pair_registered = cls.registered
        cls.vector_fancy_owning_pair_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_fancy_owning_pair_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_fancy_owning_pair_suffix)
        cls.vector_fancy_owning_pair_predecessor = cls.adapter.restore_vector_fancy_owning_pair_history(
            cls.registered, cls.vector_fancy_owning_pair_suffix)
        cls.registered = cls.vector_fancy_owning_pair_predecessor
        cls.vector_throwing_fancy_allocator_registered = cls.registered
        cls.vector_throwing_fancy_allocator_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_throwing_fancy_allocator_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_throwing_fancy_allocator_suffix)
        cls.vector_throwing_fancy_allocator_predecessor = cls.adapter.restore_vector_throwing_fancy_allocator_history(
            cls.registered, cls.vector_throwing_fancy_allocator_suffix)
        cls.registered = cls.vector_throwing_fancy_allocator_predecessor
        cls.vector_fancy_owning_tuple_registered = cls.registered
        cls.vector_fancy_owning_tuple_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_fancy_owning_tuple_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_fancy_owning_tuple_suffix)
        cls.vector_fancy_owning_tuple_predecessor = cls.adapter.restore_vector_fancy_owning_tuple_history(
            cls.registered, cls.vector_fancy_owning_tuple_suffix)
        cls.registered = cls.vector_fancy_owning_tuple_predecessor
        cls.vector_owning_iterators_registered = cls.registered
        cls.vector_owning_iterators_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_owning_iterators_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_owning_iterators_suffix)
        cls.vector_owning_iterators_predecessor = cls.adapter.restore_vector_owning_iterators_history(
            cls.registered, cls.vector_owning_iterators_suffix)
        cls.registered = cls.vector_owning_iterators_predecessor
        cls.vector_stateless_allocator_callbacks_registered = cls.registered
        cls.vector_stateless_allocator_callbacks_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_stateless_allocator_callbacks_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_stateless_allocator_callbacks_suffix)
        cls.vector_stateless_allocator_callbacks_predecessor = cls.adapter.restore_vector_stateless_allocator_callbacks_history(
            cls.registered, cls.vector_stateless_allocator_callbacks_suffix)
        cls.registered = cls.vector_stateless_allocator_callbacks_predecessor
        cls.vector_scalar_owning_pair_registered = cls.registered
        cls.vector_scalar_owning_pair_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_scalar_owning_pair_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_scalar_owning_pair_suffix)
        cls.vector_scalar_owning_pair_predecessor = cls.adapter.restore_vector_scalar_owning_pair_history(
            cls.registered, cls.vector_scalar_owning_pair_suffix)
        cls.registered = cls.vector_scalar_owning_pair_predecessor
        cls.vector_owning_allocator_observer_registered = cls.registered
        cls.vector_owning_allocator_observer_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_owning_allocator_observer_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_owning_allocator_observer_suffix)
        cls.vector_owning_allocator_observer_predecessor = cls.adapter.restore_vector_owning_allocator_observer_history(
            cls.registered, cls.vector_owning_allocator_observer_suffix)
        cls.registered = cls.vector_owning_allocator_observer_predecessor
        cls.vector_stateless_allocator_registered = cls.registered
        cls.vector_stateless_allocator_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_stateless_allocator_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_stateless_allocator_suffix)
        cls.vector_stateless_allocator_predecessor = cls.adapter.restore_vector_stateless_allocator_history(
            cls.registered, cls.vector_stateless_allocator_suffix)
        cls.registered = cls.vector_stateless_allocator_predecessor
        cls.deque_at_bounds_exception_registered = cls.registered
        cls.deque_at_bounds_exception_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_at_bounds_exception_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.deque_at_bounds_exception_suffix)
        cls.deque_at_bounds_exception_predecessor = cls.adapter.restore_deque_at_bounds_exception_history(
            cls.registered, cls.deque_at_bounds_exception_suffix)
        cls.registered = cls.deque_at_bounds_exception_predecessor
        cls.vector_source_allocator_owning_pair_unwind_registered = cls.registered
        cls.vector_source_allocator_owning_pair_unwind_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_source_allocator_owning_pair_unwind_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_source_allocator_owning_pair_unwind_suffix)
        cls.vector_source_allocator_owning_pair_unwind_predecessor = cls.adapter.restore_vector_source_allocator_owning_pair_unwind_history(
            cls.registered, cls.vector_source_allocator_owning_pair_unwind_suffix)
        cls.registered = cls.vector_source_allocator_owning_pair_unwind_predecessor
        cls.vector_copy_only_elements_registered = cls.registered
        cls.vector_copy_only_elements_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_copy_only_elements_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_copy_only_elements_suffix)
        cls.vector_copy_only_elements_predecessor = cls.adapter.restore_vector_copy_only_elements_history(
            cls.registered, cls.vector_copy_only_elements_suffix)
        cls.registered = cls.vector_copy_only_elements_predecessor
        cls.vector_reference_wrapper_tuple_elements_registered = cls.registered
        cls.vector_reference_wrapper_tuple_elements_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_reference_wrapper_tuple_elements_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_reference_wrapper_tuple_elements_suffix)
        cls.vector_reference_wrapper_tuple_elements_predecessor = cls.adapter.restore_vector_reference_wrapper_tuple_elements_history(
            cls.registered, cls.vector_reference_wrapper_tuple_elements_suffix)
        cls.registered = cls.vector_reference_wrapper_tuple_elements_predecessor
        cls.vector_stateful_allocator_bounded_resize_registered = cls.registered
        cls.vector_stateful_allocator_bounded_resize_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_stateful_allocator_bounded_resize_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_stateful_allocator_bounded_resize_suffix)
        cls.vector_stateful_allocator_bounded_resize_predecessor = cls.adapter.restore_vector_stateful_allocator_bounded_resize_history(
            cls.registered, cls.vector_stateful_allocator_bounded_resize_suffix)
        cls.registered = cls.vector_stateful_allocator_bounded_resize_predecessor
        cls.vector_stateful_allocator_bounded_reserve_registered = cls.registered
        cls.vector_stateful_allocator_bounded_reserve_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_stateful_allocator_bounded_reserve_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_stateful_allocator_bounded_reserve_suffix)
        cls.vector_stateful_allocator_bounded_reserve_predecessor = cls.adapter.restore_vector_stateful_allocator_bounded_reserve_history(
            cls.registered, cls.vector_stateful_allocator_bounded_reserve_suffix)
        cls.registered = cls.vector_stateful_allocator_bounded_reserve_predecessor
        cls.vector_allocator_custom_deleter_elements_registered = cls.registered
        cls.vector_allocator_custom_deleter_elements_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_allocator_custom_deleter_elements_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_allocator_custom_deleter_elements_suffix)
        cls.vector_allocator_custom_deleter_elements_predecessor = cls.adapter.restore_vector_allocator_custom_deleter_elements_history(
            cls.registered, cls.vector_allocator_custom_deleter_elements_suffix)
        cls.registered = cls.vector_allocator_custom_deleter_elements_predecessor
        cls.vector_temporary_unwind_and_callback_tuples_registered = cls.registered
        cls.vector_temporary_unwind_and_callback_tuples_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_temporary_unwind_and_callback_tuples_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_temporary_unwind_and_callback_tuples_suffix)
        cls.vector_temporary_unwind_and_callback_tuples_predecessor = cls.adapter.restore_vector_temporary_unwind_and_callback_tuples_history(
            cls.registered, cls.vector_temporary_unwind_and_callback_tuples_suffix)
        cls.registered = cls.vector_temporary_unwind_and_callback_tuples_predecessor
        cls.vector_allocator_move_assignment_unwind_registered = cls.registered
        cls.vector_allocator_move_assignment_unwind_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.vector_allocator_move_assignment_unwind_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.vector_allocator_move_assignment_unwind_suffix)
        cls.vector_allocator_move_assignment_unwind_predecessor = cls.adapter.restore_vector_allocator_move_assignment_unwind_history(
            cls.registered, cls.vector_allocator_move_assignment_unwind_suffix)
        cls.registered = cls.vector_allocator_move_assignment_unwind_predecessor
        cls.allocator_elements_unwind_batch_registered = cls.registered
        cls.allocator_elements_unwind_batch_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.allocator_elements_unwind_batch_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.allocator_elements_unwind_batch_suffix)
        cls.allocator_elements_unwind_batch_predecessor = cls.adapter.restore_allocator_elements_unwind_batch_history(
            cls.registered, cls.allocator_elements_unwind_batch_suffix)
        cls.registered = cls.allocator_elements_unwind_batch_predecessor
        cls.allocator_pointer_elements_escape_registered = cls.registered
        cls.allocator_pointer_elements_escape_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.allocator_pointer_elements_escape_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.allocator_pointer_elements_escape_suffix)
        cls.allocator_pointer_elements_escape_predecessor = cls.adapter.restore_allocator_pointer_elements_escape_history(
            cls.registered, cls.allocator_pointer_elements_escape_suffix)
        cls.registered = cls.allocator_pointer_elements_escape_predecessor
        cls.allocator_elements_local_unwind_registered = cls.registered
        cls.allocator_elements_local_unwind_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.allocator_elements_local_unwind_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.allocator_elements_local_unwind_suffix)
        cls.allocator_elements_local_unwind_predecessor = cls.adapter.restore_allocator_elements_local_unwind_history(
            cls.registered, cls.allocator_elements_local_unwind_suffix)
        cls.registered = cls.allocator_elements_local_unwind_predecessor
        cls.string_iterator_view_replacement_registered = cls.registered
        cls.string_iterator_view_replacement_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.string_iterator_view_replacement_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.string_iterator_view_replacement_suffix)
        cls.string_iterator_view_replacement_predecessor = cls.adapter.restore_string_iterator_view_replacement_history(
            cls.registered, cls.string_iterator_view_replacement_suffix)
        cls.registered = cls.string_iterator_view_replacement_predecessor
        cls.string_owner_assignment_registered = cls.registered
        cls.string_owner_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.string_owner_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.string_owner_assignment_suffix)
        cls.string_owner_assignment_predecessor = cls.adapter.restore_string_owner_assignment_history(
            cls.registered, cls.string_owner_assignment_suffix)
        cls.registered = cls.string_owner_assignment_predecessor
        cls.mask_and_string_repairs_registered = cls.registered
        cls.mask_and_string_repairs_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.mask_and_string_repairs_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.mask_and_string_repairs_suffix)
        cls.mask_and_string_repairs_predecessor = cls.adapter.restore_mask_and_string_repairs_history(
            cls.registered, cls.mask_and_string_repairs_suffix)
        cls.registered = cls.mask_and_string_repairs_predecessor
        cls.valarray_temporary_logical_not_registered = cls.registered
        cls.valarray_temporary_logical_not_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_temporary_logical_not_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_temporary_logical_not_suffix)
        cls.valarray_temporary_logical_not_predecessor = cls.adapter.restore_valarray_temporary_logical_not_history(
            cls.registered, cls.valarray_temporary_logical_not_suffix)
        cls.registered = cls.valarray_temporary_logical_not_predecessor
        cls.valarray_temporary_owner_masks_registered = cls.registered
        cls.valarray_temporary_owner_masks_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_temporary_owner_masks_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_temporary_owner_masks_suffix)
        cls.valarray_temporary_owner_masks_predecessor = cls.adapter.restore_valarray_temporary_owner_masks_history(
            cls.registered, cls.valarray_temporary_owner_masks_suffix)
        cls.registered = cls.valarray_temporary_owner_masks_predecessor
        cls.valarray_math_masks_registered = cls.registered
        cls.valarray_math_masks_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_math_masks_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_math_masks_suffix)
        cls.valarray_math_masks_predecessor = cls.adapter.restore_valarray_math_masks_history(
            cls.registered, cls.valarray_math_masks_suffix)
        cls.registered = cls.valarray_math_masks_predecessor
        cls.valarray_verified_masks_registered = cls.registered
        cls.valarray_verified_masks_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_verified_masks_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_verified_masks_suffix)
        cls.valarray_verified_masks_predecessor = cls.adapter.restore_valarray_verified_masks_history(
            cls.registered, cls.valarray_verified_masks_suffix)
        cls.registered = cls.valarray_verified_masks_predecessor
        cls.valarray_plain_char_registered = cls.registered
        cls.valarray_plain_char_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_plain_char_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_plain_char_suffix)
        cls.valarray_plain_char_predecessor = cls.adapter.restore_valarray_plain_char_history(
            cls.registered, cls.valarray_plain_char_suffix)
        cls.registered = cls.valarray_plain_char_predecessor
        cls.valarray_short_integers_registered = cls.registered
        cls.valarray_short_integers_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_short_integers_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_short_integers_suffix)
        cls.valarray_short_integers_predecessor = cls.adapter.restore_valarray_short_integers_history(
            cls.registered, cls.valarray_short_integers_suffix)
        cls.registered = cls.valarray_short_integers_predecessor
        cls.valarray_byte_integer_promotions_registered = cls.registered
        cls.valarray_byte_integer_promotions_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_byte_integer_promotions_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_byte_integer_promotions_suffix)
        cls.valarray_byte_integer_promotions_predecessor = cls.adapter.restore_valarray_byte_integer_promotions_history(
            cls.registered, cls.valarray_byte_integer_promotions_suffix)
        cls.registered = cls.valarray_byte_integer_promotions_predecessor
        cls.valarray_unsigned_int_registered = cls.registered
        cls.valarray_unsigned_int_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_unsigned_int_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_unsigned_int_suffix)
        cls.valarray_unsigned_int_predecessor = cls.adapter.restore_valarray_unsigned_int_history(
            cls.registered, cls.valarray_unsigned_int_suffix)
        cls.registered = cls.valarray_unsigned_int_predecessor
        cls.valarray_ptrdiff_storage_registered = cls.registered
        cls.valarray_ptrdiff_storage_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_ptrdiff_storage_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_ptrdiff_storage_suffix)
        cls.valarray_ptrdiff_storage_predecessor = cls.adapter.restore_valarray_ptrdiff_storage_history(
            cls.registered, cls.valarray_ptrdiff_storage_suffix)
        cls.registered = cls.valarray_ptrdiff_storage_predecessor
        cls.valarray_unsigned_wide_storage_registered = cls.registered
        cls.valarray_unsigned_wide_storage_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_unsigned_wide_storage_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_unsigned_wide_storage_suffix)
        cls.valarray_unsigned_wide_storage_predecessor = cls.adapter.restore_valarray_unsigned_wide_storage_history(
            cls.registered, cls.valarray_unsigned_wide_storage_suffix)
        cls.registered = cls.valarray_unsigned_wide_storage_predecessor
        cls.valarray_signed_wide_abs_registered = cls.registered
        cls.valarray_signed_wide_abs_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_signed_wide_abs_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_signed_wide_abs_suffix)
        cls.valarray_signed_wide_abs_predecessor = cls.adapter.restore_valarray_signed_wide_abs_history(
            cls.registered, cls.valarray_signed_wide_abs_suffix)
        cls.registered = cls.valarray_signed_wide_abs_predecessor
        cls.valarray_signed_wide_storage_registered = cls.registered
        cls.valarray_signed_wide_storage_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_signed_wide_storage_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_signed_wide_storage_suffix)
        cls.valarray_signed_wide_storage_predecessor = cls.adapter.restore_valarray_signed_wide_storage_history(
            cls.registered, cls.valarray_signed_wide_storage_suffix)
        cls.registered = cls.valarray_signed_wide_storage_predecessor
        cls.valarray_composed_lazy_size_registered = cls.registered
        cls.valarray_composed_lazy_size_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_composed_lazy_size_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_composed_lazy_size_suffix)
        cls.valarray_composed_lazy_size_predecessor = cls.adapter.restore_valarray_composed_lazy_size_history(
            cls.registered, cls.valarray_composed_lazy_size_suffix)
        cls.registered = cls.valarray_composed_lazy_size_predecessor
        cls.valarray_unary_proxy_composition_registered = cls.registered
        cls.valarray_unary_proxy_composition_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_unary_proxy_composition_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_unary_proxy_composition_suffix)
        cls.valarray_unary_proxy_composition_predecessor = cls.adapter.restore_valarray_unary_proxy_composition_history(
            cls.registered, cls.valarray_unary_proxy_composition_suffix)
        cls.registered = cls.valarray_unary_proxy_composition_predecessor
        cls.valarray_temporary_unary_receiver_registered = cls.registered
        cls.valarray_temporary_unary_receiver_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_temporary_unary_receiver_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_temporary_unary_receiver_suffix)
        cls.valarray_temporary_unary_receiver_predecessor = cls.adapter.restore_valarray_temporary_unary_receiver_history(
            cls.registered, cls.valarray_temporary_unary_receiver_suffix)
        cls.registered = cls.valarray_temporary_unary_receiver_predecessor
        cls.valarray_math_over_operator_registered = cls.registered
        cls.valarray_math_over_operator_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_math_over_operator_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_math_over_operator_suffix)
        cls.valarray_math_over_operator_predecessor = cls.adapter.restore_valarray_math_over_operator_history(
            cls.registered, cls.valarray_math_over_operator_suffix)
        cls.registered = cls.valarray_math_over_operator_predecessor
        cls.valarray_operator_operands_in_binary_registered = cls.registered
        cls.valarray_operator_operands_in_binary_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_operator_operands_in_binary_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_operator_operands_in_binary_suffix)
        cls.valarray_operator_operands_in_binary_predecessor = cls.adapter.restore_valarray_operator_operands_in_binary_history(
            cls.registered, cls.valarray_operator_operands_in_binary_suffix)
        cls.registered = cls.valarray_operator_operands_in_binary_predecessor
        cls.valarray_boolean_abs_registered = cls.registered
        cls.valarray_boolean_abs_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_boolean_abs_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_boolean_abs_suffix)
        cls.valarray_boolean_abs_predecessor = cls.adapter.restore_valarray_boolean_abs_history(
            cls.registered, cls.valarray_boolean_abs_suffix)
        cls.registered = cls.valarray_boolean_abs_predecessor
        cls.valarray_math_operands_in_binary_registered = cls.registered
        cls.valarray_math_operands_in_binary_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_math_operands_in_binary_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_math_operands_in_binary_suffix)
        cls.valarray_math_operands_in_binary_predecessor = cls.adapter.restore_valarray_math_operands_in_binary_history(
            cls.registered, cls.valarray_math_operands_in_binary_suffix)
        cls.registered = cls.valarray_math_operands_in_binary_predecessor
        cls.valarray_nested_unary_math_registered = cls.registered
        cls.valarray_nested_unary_math_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_nested_unary_math_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_nested_unary_math_suffix)
        cls.valarray_nested_unary_math_predecessor = cls.adapter.restore_valarray_nested_unary_math_history(
            cls.registered, cls.valarray_nested_unary_math_suffix)
        cls.registered = cls.valarray_nested_unary_math_predecessor
        cls.valarray_integral_binary_math_registered = cls.registered
        cls.valarray_integral_binary_math_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_integral_binary_math_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_integral_binary_math_suffix)
        cls.valarray_integral_binary_math_predecessor = cls.adapter.restore_valarray_integral_binary_math_history(
            cls.registered, cls.valarray_integral_binary_math_suffix)
        cls.registered = cls.valarray_integral_binary_math_predecessor
        cls.valarray_integral_unary_math_registered = cls.registered
        cls.valarray_integral_unary_math_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_integral_unary_math_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_integral_unary_math_suffix)
        cls.valarray_integral_unary_math_predecessor = cls.adapter.restore_valarray_integral_unary_math_history(
            cls.registered, cls.valarray_integral_unary_math_suffix)
        cls.registered = cls.valarray_integral_unary_math_predecessor
        cls.valarray_binary_math_registered = cls.registered
        cls.valarray_binary_math_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_binary_math_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_binary_math_suffix)
        cls.valarray_binary_math_predecessor = cls.adapter.restore_valarray_binary_math_history(
            cls.registered, cls.valarray_binary_math_suffix)
        cls.registered = cls.valarray_binary_math_predecessor
        cls.valarray_unary_math_suite_registered = cls.registered
        cls.valarray_unary_math_suite_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_unary_math_suite_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_unary_math_suite_suffix)
        cls.valarray_unary_math_suite_predecessor = cls.adapter.restore_valarray_unary_math_suite_history(
            cls.registered, cls.valarray_unary_math_suite_suffix)
        cls.registered = cls.valarray_unary_math_suite_predecessor
        cls.valarray_math_and_unary_writes_registered = cls.registered
        cls.valarray_math_and_unary_writes_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_math_and_unary_writes_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_math_and_unary_writes_suffix)
        cls.valarray_math_and_unary_writes_predecessor = cls.adapter.restore_valarray_math_and_unary_writes_history(
            cls.registered, cls.valarray_math_and_unary_writes_suffix)
        cls.registered = cls.valarray_math_and_unary_writes_predecessor
        cls.valarray_floating_math_registered = cls.registered
        cls.valarray_floating_math_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_floating_math_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_floating_math_suffix)
        cls.valarray_floating_math_predecessor = cls.adapter.restore_valarray_floating_math_history(
            cls.registered, cls.valarray_floating_math_suffix)
        cls.registered = cls.valarray_floating_math_predecessor
        cls.valarray_owner_const_indexed_compound_registered = cls.registered
        cls.valarray_owner_const_indexed_compound_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_owner_const_indexed_compound_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_owner_const_indexed_compound_suffix)
        cls.valarray_owner_const_indexed_compound_predecessor = cls.adapter.restore_valarray_owner_const_indexed_compound_history(
            cls.registered, cls.valarray_owner_const_indexed_compound_suffix)
        cls.registered = cls.valarray_owner_const_indexed_compound_predecessor
        cls.valarray_selection_const_indexed_rhs_registered = cls.registered
        cls.valarray_selection_const_indexed_rhs_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_selection_const_indexed_rhs_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_selection_const_indexed_rhs_suffix)
        cls.valarray_selection_const_indexed_rhs_predecessor = cls.adapter.restore_valarray_selection_const_indexed_rhs_history(
            cls.registered, cls.valarray_selection_const_indexed_rhs_suffix)
        cls.registered = cls.valarray_selection_const_indexed_rhs_predecessor
        cls.valarray_selection_const_slice_rhs_registered = cls.registered
        cls.valarray_selection_const_slice_rhs_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_selection_const_slice_rhs_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_selection_const_slice_rhs_suffix)
        cls.valarray_selection_const_slice_rhs_predecessor = cls.adapter.restore_valarray_selection_const_slice_rhs_history(
            cls.registered, cls.valarray_selection_const_slice_rhs_suffix)
        cls.registered = cls.valarray_selection_const_slice_rhs_predecessor
        cls.valarray_unary_and_const_slice_compound_registered = cls.registered
        cls.valarray_unary_and_const_slice_compound_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_unary_and_const_slice_compound_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_unary_and_const_slice_compound_suffix)
        cls.valarray_unary_and_const_slice_compound_predecessor = cls.adapter.restore_valarray_unary_and_const_slice_compound_history(
            cls.registered, cls.valarray_unary_and_const_slice_compound_suffix)
        cls.registered = cls.valarray_unary_and_const_slice_compound_predecessor
        cls.valarray_selection_binary_rhs_registered = cls.registered
        cls.valarray_selection_binary_rhs_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_selection_binary_rhs_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_selection_binary_rhs_suffix)
        cls.valarray_selection_binary_rhs_predecessor = cls.adapter.restore_valarray_selection_binary_rhs_history(
            cls.registered, cls.valarray_selection_binary_rhs_suffix)
        cls.registered = cls.valarray_selection_binary_rhs_predecessor
        cls.valarray_explicit_proxy_write_registered = cls.registered
        cls.valarray_explicit_proxy_write_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_explicit_proxy_write_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_explicit_proxy_write_suffix)
        cls.valarray_explicit_proxy_write_predecessor = cls.adapter.restore_valarray_explicit_proxy_write_history(
            cls.registered, cls.valarray_explicit_proxy_write_suffix)
        cls.registered = cls.valarray_explicit_proxy_write_predecessor
        cls.valarray_named_selectors_and_proxies_registered = cls.registered
        cls.valarray_named_selectors_and_proxies_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_named_selectors_and_proxies_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_named_selectors_and_proxies_suffix)
        cls.valarray_named_selectors_and_proxies_predecessor = cls.adapter.restore_valarray_named_selectors_and_proxies_history(
            cls.registered, cls.valarray_named_selectors_and_proxies_suffix)
        cls.registered = cls.valarray_named_selectors_and_proxies_predecessor
        cls.valarray_gslice_operations_and_dimensions_registered = cls.registered
        cls.valarray_gslice_operations_and_dimensions_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_gslice_operations_and_dimensions_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_gslice_operations_and_dimensions_suffix)
        cls.valarray_gslice_operations_and_dimensions_predecessor = cls.adapter.restore_valarray_gslice_operations_and_dimensions_history(
            cls.registered, cls.valarray_gslice_operations_and_dimensions_suffix)
        cls.registered = cls.valarray_gslice_operations_and_dimensions_predecessor
        cls.valarray_shaped_gslice_registered = cls.registered
        cls.valarray_shaped_gslice_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_shaped_gslice_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_shaped_gslice_suffix)
        cls.valarray_shaped_gslice_predecessor = cls.adapter.restore_valarray_shaped_gslice_history(
            cls.registered, cls.valarray_shaped_gslice_suffix)
        cls.registered = cls.valarray_shaped_gslice_predecessor
        cls.valarray_gslice_observers_registered = cls.registered
        cls.valarray_gslice_observers_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_gslice_observers_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_gslice_observers_suffix)
        cls.valarray_gslice_observers_predecessor = cls.adapter.restore_valarray_gslice_observers_history(
            cls.registered, cls.valarray_gslice_observers_suffix)
        cls.registered = cls.valarray_gslice_observers_predecessor
        cls.valarray_composed_expressions_registered = cls.registered
        cls.valarray_composed_expressions_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_composed_expressions_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_composed_expressions_suffix)
        cls.valarray_composed_expressions_predecessor = cls.adapter.restore_valarray_composed_expressions_history(
            cls.registered, cls.valarray_composed_expressions_suffix)
        cls.registered = cls.valarray_composed_expressions_predecessor
        cls.valarray_unary_expressions_registered = cls.registered
        cls.valarray_unary_expressions_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_unary_expressions_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_unary_expressions_suffix)
        cls.valarray_unary_expressions_predecessor = cls.adapter.restore_valarray_unary_expressions_history(
            cls.registered, cls.valarray_unary_expressions_suffix)
        cls.registered = cls.valarray_unary_expressions_predecessor
        cls.valarray_typed_expressions_registered = cls.registered
        cls.valarray_typed_expressions_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_typed_expressions_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_typed_expressions_suffix)
        cls.valarray_typed_expressions_predecessor = cls.adapter.restore_valarray_typed_expressions_history(
            cls.registered, cls.valarray_typed_expressions_suffix)
        cls.registered = cls.valarray_typed_expressions_predecessor
        cls.valarray_typed_owner_operations_registered = cls.registered
        cls.valarray_typed_owner_operations_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_typed_owner_operations_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_typed_owner_operations_suffix)
        cls.valarray_typed_owner_operations_predecessor = cls.adapter.restore_valarray_typed_owner_operations_history(
            cls.registered, cls.valarray_typed_owner_operations_suffix)
        cls.registered = cls.valarray_typed_owner_operations_predecessor
        cls.valarray_slice_operations_registered = cls.registered
        cls.valarray_slice_operations_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_slice_operations_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_slice_operations_suffix)
        cls.valarray_slice_operations_predecessor = cls.adapter.restore_valarray_slice_operations_history(
            cls.registered, cls.valarray_slice_operations_suffix)
        cls.registered = cls.valarray_slice_operations_predecessor
        cls.valarray_typed_slices_registered = cls.registered
        cls.valarray_typed_slices_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_typed_slices_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_typed_slices_suffix)
        cls.valarray_typed_slices_predecessor = cls.adapter.restore_valarray_typed_slices_history(
            cls.registered, cls.valarray_typed_slices_suffix)
        cls.registered = cls.valarray_typed_slices_predecessor
        cls.valarray_indexed_owner_assignment_registered = cls.registered
        cls.valarray_indexed_owner_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_indexed_owner_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_indexed_owner_assignment_suffix)
        cls.valarray_indexed_owner_assignment_predecessor = cls.adapter.restore_valarray_indexed_owner_assignment_history(
            cls.registered, cls.valarray_indexed_owner_assignment_suffix)
        cls.registered = cls.valarray_indexed_owner_assignment_predecessor
        cls.valarray_selector_extensions_registered = cls.registered
        cls.valarray_selector_extensions_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_selector_extensions_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_selector_extensions_suffix)
        cls.valarray_selector_extensions_predecessor = cls.adapter.restore_valarray_selector_extensions_history(
            cls.registered, cls.valarray_selector_extensions_suffix)
        cls.registered = cls.valarray_selector_extensions_predecessor
        cls.valarray_index_selectors_registered = cls.registered
        cls.valarray_index_selectors_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_index_selectors_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_index_selectors_suffix)
        cls.valarray_index_selectors_predecessor = cls.adapter.restore_valarray_index_selectors_history(
            cls.registered, cls.valarray_index_selectors_suffix)
        cls.registered = cls.valarray_index_selectors_predecessor
        cls.valarray_boolean_owners_registered = cls.registered
        cls.valarray_boolean_owners_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_boolean_owners_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_boolean_owners_suffix)
        cls.valarray_boolean_owners_predecessor = cls.adapter.restore_valarray_boolean_owners_history(
            cls.registered, cls.valarray_boolean_owners_suffix)
        cls.registered = cls.valarray_boolean_owners_predecessor
        cls.valarray_index_and_predicate_observers_registered = cls.registered
        cls.valarray_index_and_predicate_observers_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_index_and_predicate_observers_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_index_and_predicate_observers_suffix)
        cls.valarray_index_and_predicate_observers_predecessor = cls.adapter.restore_valarray_index_and_predicate_observers_history(
            cls.registered, cls.valarray_index_and_predicate_observers_suffix)
        cls.registered = cls.valarray_index_and_predicate_observers_predecessor
        cls.valarray_expression_observers_registered = cls.registered
        cls.valarray_expression_observers_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_expression_observers_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_expression_observers_suffix)
        cls.valarray_expression_observers_predecessor = cls.adapter.restore_valarray_expression_observers_history(
            cls.registered, cls.valarray_expression_observers_suffix)
        cls.registered = cls.valarray_expression_observers_predecessor
        cls.valarray_chained_expressions_registered = cls.registered
        cls.valarray_chained_expressions_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_chained_expressions_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_chained_expressions_suffix)
        cls.valarray_chained_expressions_predecessor = cls.adapter.restore_valarray_chained_expressions_history(
            cls.registered, cls.valarray_chained_expressions_suffix)
        cls.registered = cls.valarray_chained_expressions_predecessor
        cls.valarray_magnitudes_and_temporaries_registered = cls.registered
        cls.valarray_magnitudes_and_temporaries_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_magnitudes_and_temporaries_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_magnitudes_and_temporaries_suffix)
        cls.valarray_magnitudes_and_temporaries_predecessor = cls.adapter.restore_valarray_magnitudes_and_temporaries_history(
            cls.registered, cls.valarray_magnitudes_and_temporaries_suffix)
        cls.registered = cls.valarray_magnitudes_and_temporaries_predecessor
        cls.valarray_binary_and_scalar_registered = cls.registered
        cls.valarray_binary_and_scalar_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_binary_and_scalar_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.valarray_binary_and_scalar_suffix)
        cls.valarray_binary_and_scalar_predecessor = cls.adapter.restore_valarray_binary_and_scalar_history(
            cls.registered, cls.valarray_binary_and_scalar_suffix)
        cls.registered = cls.valarray_binary_and_scalar_predecessor
        cls.list_and_valarray_repaired_registered = cls.registered
        cls.list_and_valarray_repaired_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_and_valarray_repaired_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.list_and_valarray_repaired_suffix)
        cls.list_and_valarray_repaired_predecessor = cls.adapter.restore_list_and_valarray_repaired_history(
            cls.registered, cls.list_and_valarray_repaired_suffix)
        cls.registered = cls.list_and_valarray_repaired_predecessor
        cls.copyable_list_without_default_registered = cls.registered
        cls.copyable_list_without_default_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.copyable_list_without_default_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.copyable_list_without_default_suffix)
        cls.copyable_list_without_default_predecessor = cls.adapter.restore_copyable_list_without_default_history(
            cls.registered, cls.copyable_list_without_default_suffix)
        cls.registered = cls.copyable_list_without_default_predecessor
        cls.out_of_line_defaulted_list_move_assignment_registered = cls.registered
        cls.out_of_line_defaulted_list_move_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.out_of_line_defaulted_list_move_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.out_of_line_defaulted_list_move_assignment_suffix)
        cls.out_of_line_defaulted_list_move_assignment_predecessor = cls.adapter.restore_out_of_line_defaulted_list_move_assignment_history(
            cls.registered, cls.out_of_line_defaulted_list_move_assignment_suffix)
        cls.registered = cls.out_of_line_defaulted_list_move_assignment_predecessor
        cls.out_of_line_defaulted_list_copy_registered = cls.registered
        cls.out_of_line_defaulted_list_copy_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.out_of_line_defaulted_list_copy_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.out_of_line_defaulted_list_copy_suffix)
        cls.out_of_line_defaulted_list_copy_predecessor = cls.adapter.restore_out_of_line_defaulted_list_copy_history(
            cls.registered, cls.out_of_line_defaulted_list_copy_suffix)
        cls.registered = cls.out_of_line_defaulted_list_copy_predecessor
        cls.out_of_line_defaulted_list_move_registered = cls.registered
        cls.out_of_line_defaulted_list_move_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.out_of_line_defaulted_list_move_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.out_of_line_defaulted_list_move_suffix)
        cls.out_of_line_defaulted_list_move_predecessor = cls.adapter.restore_out_of_line_defaulted_list_move_history(
            cls.registered, cls.out_of_line_defaulted_list_move_suffix)
        cls.registered = cls.out_of_line_defaulted_list_move_predecessor
        cls.trivial_defaulted_list_move_registered = cls.registered
        cls.trivial_defaulted_list_move_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.trivial_defaulted_list_move_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.trivial_defaulted_list_move_suffix)
        cls.trivial_defaulted_list_move_predecessor = cls.adapter.restore_trivial_defaulted_list_move_history(
            cls.registered, cls.trivial_defaulted_list_move_suffix)
        cls.registered = cls.trivial_defaulted_list_move_predecessor
        cls.immovable_list_record_registered = cls.registered
        cls.immovable_list_record_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.immovable_list_record_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.immovable_list_record_suffix)
        cls.immovable_list_record_predecessor = cls.adapter.restore_immovable_list_record_history(
            cls.registered, cls.immovable_list_record_suffix)
        cls.registered = cls.immovable_list_record_predecessor
        cls.move_only_no_default_registered = cls.registered
        cls.move_only_no_default_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.move_only_no_default_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.move_only_no_default_suffix)
        cls.move_only_no_default_predecessor = cls.adapter.restore_move_only_no_default_history(
            cls.registered, cls.move_only_no_default_suffix)
        cls.registered = cls.move_only_no_default_predecessor
        cls.move_only_list_record_registered = cls.registered
        cls.move_only_list_record_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.move_only_list_record_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.move_only_list_record_suffix)
        cls.move_only_list_record_predecessor = cls.adapter.restore_move_only_list_record_history(
            cls.registered, cls.move_only_list_record_suffix)
        cls.registered = cls.move_only_list_record_predecessor
        cls.defaulted_list_record_registered = cls.registered
        cls.defaulted_list_record_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.defaulted_list_record_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.defaulted_list_record_suffix)
        cls.defaulted_list_record_predecessor = cls.adapter.restore_defaulted_list_record_history(
            cls.registered, cls.defaulted_list_record_suffix)
        cls.registered = cls.defaulted_list_record_predecessor
        cls.move_assignment_registered = cls.registered
        cls.move_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.move_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.move_assignment_suffix)
        cls.move_assignment_predecessor = cls.adapter.restore_checked_checked_move_assignment_history(
            cls.registered, cls.move_assignment_suffix)
        cls.registered = cls.move_assignment_predecessor
        cls.copy_destruction_registered = cls.registered
        cls.copy_destruction_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.copy_destruction_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.copy_destruction_suffix)
        cls.copy_destruction_predecessor = cls.adapter.restore_checked_checked_copy_destruction_history(
            cls.registered, cls.copy_destruction_suffix)
        cls.registered = cls.copy_destruction_predecessor
        cls.copy_and_assignment_registered = cls.registered
        cls.copy_and_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.copy_and_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.copy_and_assignment_suffix)
        cls.copy_and_assignment_predecessor = cls.adapter.restore_checked_checked_copy_and_assignment_history(
            cls.registered, cls.copy_and_assignment_suffix)
        cls.registered = cls.copy_and_assignment_predecessor
        cls.wrapper_assignment_registered = cls.registered
        cls.wrapper_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.wrapper_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.wrapper_assignment_suffix)
        cls.wrapper_assignment_predecessor = cls.adapter.restore_checked_selected_wrapper_assignment_history(
            cls.registered, cls.wrapper_assignment_suffix)
        cls.registered = cls.wrapper_assignment_predecessor
        cls.iterator_assignment_registered = cls.registered
        cls.iterator_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.iterator_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.iterator_assignment_suffix)
        cls.iterator_assignment_predecessor = cls.adapter.restore_checked_selected_iterator_assignment_history(
            cls.registered, cls.iterator_assignment_suffix)
        cls.registered = cls.iterator_assignment_predecessor
        cls.pointer_assignment_registered = cls.registered
        cls.pointer_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.pointer_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.pointer_assignment_suffix)
        cls.pointer_assignment_predecessor = cls.adapter.restore_checked_selected_pointer_assignment_history(
            cls.registered, cls.pointer_assignment_suffix)
        cls.registered = cls.pointer_assignment_predecessor
        cls.selected_assignment_registered = cls.registered
        cls.selected_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.selected_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.selected_assignment_suffix)
        cls.selected_assignment_predecessor = cls.adapter.restore_checked_selected_count_assignment_history(
            cls.registered, cls.selected_assignment_suffix)
        cls.registered = cls.selected_assignment_predecessor
        cls.range_assignment_registered = cls.registered
        cls.range_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.range_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.range_assignment_suffix)
        cls.range_assignment_predecessor = cls.adapter.restore_checked_copy_range_assignment_history(
            cls.registered, cls.range_assignment_suffix)
        cls.registered = cls.range_assignment_predecessor
        cls.count_assignment_registered = cls.registered
        cls.count_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.count_assignment_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.count_assignment_suffix)
        cls.count_assignment_predecessor = cls.adapter.restore_checked_copy_count_assignment_history(
            cls.registered, cls.count_assignment_suffix)
        cls.registered = cls.count_assignment_predecessor
        cls.range_construction_registered = cls.registered
        cls.range_construction_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.range_construction_maintained = cls.adapter.restore_original_gtests(
            cls.registered, cls.range_construction_suffix)
        cls.range_construction_predecessor = cls.adapter.restore_checked_copy_range_construction_history(
            cls.registered, cls.range_construction_suffix)
        cls.registered = cls.range_construction_predecessor
        cls.checked_copy_count_construction_registered = cls.registered
        cls.checked_copy_count_construction_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.checked_copy_count_construction_active = cls.adapter.restore_original_gtests(cls.registered, cls.checked_copy_count_construction_suffix)
        cls.checked_copy_count_construction_predecessor = cls.adapter.restore_checked_copy_count_construction_history(
            cls.registered, cls.checked_copy_count_construction_suffix)
        cls.registered = cls.checked_copy_count_construction_predecessor
        cls.checked_copy_initializer_construction_registered = cls.registered
        cls.checked_copy_initializer_construction_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.checked_copy_initializer_construction_active = cls.adapter.restore_original_gtests(cls.registered, cls.checked_copy_initializer_construction_suffix)
        cls.checked_copy_initializer_construction_predecessor = cls.adapter.restore_checked_copy_initializer_construction_history(
            cls.registered, cls.checked_copy_initializer_construction_suffix)
        cls.registered = cls.checked_copy_initializer_construction_predecessor
        cls.checked_copy_initializer_insert_registered = cls.registered
        cls.checked_copy_initializer_insert_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.checked_copy_initializer_insert_active = cls.adapter.restore_original_gtests(cls.registered, cls.checked_copy_initializer_insert_suffix)
        cls.checked_copy_initializer_insert_predecessor = cls.adapter.restore_checked_copy_initializer_insert_history(
            cls.registered, cls.checked_copy_initializer_insert_suffix)
        cls.registered = cls.checked_copy_initializer_insert_predecessor
        cls.checked_copy_iterator_insert_registered = cls.registered
        cls.checked_copy_iterator_insert_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.checked_copy_iterator_insert_active = cls.adapter.restore_original_gtests(cls.registered, cls.checked_copy_iterator_insert_suffix)
        cls.checked_copy_iterator_insert_predecessor = cls.adapter.restore_checked_copy_iterator_insert_history(
            cls.registered, cls.checked_copy_iterator_insert_suffix)
        cls.registered = cls.checked_copy_iterator_insert_predecessor
        cls.checked_copy_pointer_insert_registered = cls.registered
        cls.checked_copy_pointer_insert_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.checked_copy_pointer_insert_active = cls.adapter.restore_original_gtests(cls.registered, cls.checked_copy_pointer_insert_suffix)
        cls.checked_copy_pointer_insert_predecessor = cls.adapter.restore_checked_copy_pointer_insert_history(
            cls.registered, cls.checked_copy_pointer_insert_suffix)
        cls.registered = cls.checked_copy_pointer_insert_predecessor
        cls.checked_copy_count_insert_registered = cls.registered
        cls.checked_copy_count_insert_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.checked_copy_count_insert_active = cls.adapter.restore_original_gtests(cls.registered, cls.checked_copy_count_insert_suffix)
        cls.checked_copy_count_insert_predecessor = cls.adapter.restore_checked_copy_count_insert_history(
            cls.registered, cls.checked_copy_count_insert_suffix)
        cls.registered = cls.checked_copy_count_insert_predecessor
        cls.checked_copy_resize_registered = cls.registered
        cls.checked_copy_resize_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.checked_copy_resize_active = cls.adapter.restore_original_gtests(cls.registered, cls.checked_copy_resize_suffix)
        cls.checked_copy_resize_predecessor = cls.adapter.restore_checked_copy_resize_history(
            cls.registered, cls.checked_copy_resize_suffix)
        cls.registered = cls.checked_copy_resize_predecessor
        cls.checked_copy_insert_registered = cls.registered
        cls.checked_copy_insert_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.checked_copy_insert_active = cls.adapter.restore_original_gtests(cls.registered, cls.checked_copy_insert_suffix)
        cls.checked_copy_insert_predecessor = cls.adapter.restore_checked_copy_insert_history(
            cls.registered, cls.checked_copy_insert_suffix)
        cls.registered = cls.checked_copy_insert_predecessor
        cls.checked_move_insert_registered = cls.registered
        cls.checked_move_insert_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.checked_move_insert_active = cls.adapter.restore_original_gtests(cls.registered, cls.checked_move_insert_suffix)
        cls.checked_move_insert_predecessor = cls.adapter.restore_checked_move_insert_history(
            cls.registered, cls.checked_move_insert_suffix)
        cls.registered = cls.checked_move_insert_predecessor
        cls.checked_move_emplace_registered = cls.registered
        cls.checked_move_emplace_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.checked_move_emplace_active = cls.adapter.restore_original_gtests(cls.registered, cls.checked_move_emplace_suffix)
        cls.checked_move_emplace_predecessor = cls.adapter.restore_checked_move_emplace_history(
            cls.registered, cls.checked_move_emplace_suffix)
        cls.registered = cls.checked_move_emplace_predecessor
        cls.default_constructor_calls_registered = cls.registered
        cls.default_constructor_calls_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.default_constructor_calls_active = cls.adapter.restore_original_gtests(cls.registered, cls.default_constructor_calls_suffix)
        cls.default_constructor_calls_predecessor = cls.adapter.restore_default_constructor_calls_history(
            cls.registered, cls.default_constructor_calls_suffix)
        cls.registered = cls.default_constructor_calls_predecessor
        cls.default_constructor_references_registered = cls.registered
        cls.default_constructor_references_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.default_constructor_references_active = cls.adapter.restore_original_gtests(cls.registered, cls.default_constructor_references_suffix)
        cls.default_constructor_references_predecessor = cls.adapter.restore_default_constructor_references_history(
            cls.registered, cls.default_constructor_references_suffix)
        cls.registered = cls.default_constructor_references_predecessor
        cls.default_constructor_arguments_registered = cls.registered
        cls.default_constructor_arguments_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.default_constructor_arguments_active = cls.adapter.restore_original_gtests(cls.registered, cls.default_constructor_arguments_suffix)
        cls.default_constructor_arguments_predecessor = cls.adapter.restore_default_constructor_arguments_history(
            cls.registered, cls.default_constructor_arguments_suffix)
        cls.registered = cls.default_constructor_arguments_predecessor
        cls.closed_constructor_registered = cls.registered
        cls.closed_constructor_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.closed_constructor_active = cls.adapter.restore_original_gtests(cls.registered, cls.closed_constructor_suffix)
        cls.closed_constructor_predecessor = cls.adapter.restore_closed_constructor_history(
            cls.registered, cls.closed_constructor_suffix)
        cls.registered = cls.closed_constructor_predecessor
        cls.scalar_pack_registered = cls.registered
        cls.scalar_pack_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.scalar_pack_active = cls.adapter.restore_original_gtests(cls.registered, cls.scalar_pack_suffix)
        cls.scalar_pack_predecessor = cls.adapter.restore_scalar_emplacement_pack_history(
            cls.registered, cls.scalar_pack_suffix)
        cls.registered = cls.scalar_pack_predecessor
        suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        current = cls.adapter.restore_original_gtests(cls.registered, suffix)
        assert current + suffix == cls.registered
        assert cls.adapter.hashlib.sha256(current).hexdigest() == '8e853c05697faec8f0b357f9d2ac23d57a4d09872dab52b4bdc26d55c8db9b03'
        cls.rebased_registered = cls.registered
        cls.registered = cls.adapter.restore_rebased_stl_registry_history(cls.registered)
        cls.list_two_argument_emplacement_registered = cls.registered
        cls.list_two_argument_emplacement_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_two_argument_emplacement_original = cls.adapter.restore_original_gtests(cls.list_two_argument_emplacement_registered,
                                                                        cls.list_two_argument_emplacement_suffix)
        cls.registered = cls.adapter.restore_list_two_argument_emplacement_history(cls.list_two_argument_emplacement_registered)
        cls.list_scalar_constructor_defaults_registered = cls.registered
        cls.list_scalar_constructor_defaults_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_scalar_constructor_defaults_original = cls.adapter.restore_original_gtests(cls.list_scalar_constructor_defaults_registered,
                                                                        cls.list_scalar_constructor_defaults_suffix)
        cls.registered = cls.adapter.restore_list_scalar_constructor_defaults_history(cls.list_scalar_constructor_defaults_registered)
        cls.list_explicit_default_constructors_registered = cls.registered
        cls.list_explicit_default_constructors_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_explicit_default_constructors_original = cls.adapter.restore_original_gtests(cls.list_explicit_default_constructors_registered,
                                                                        cls.list_explicit_default_constructors_suffix)
        cls.registered = cls.adapter.restore_list_explicit_default_constructors_history(cls.list_explicit_default_constructors_registered)
        cls.list_record_nested_defaults_registered = cls.registered
        cls.list_record_nested_defaults_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_record_nested_defaults_original = cls.adapter.restore_original_gtests(cls.list_record_nested_defaults_registered,
                                                                        cls.list_record_nested_defaults_suffix)
        cls.registered = cls.adapter.restore_list_record_nested_defaults_history(cls.list_record_nested_defaults_registered)
        cls.list_record_default_arguments_registered = cls.registered
        cls.list_record_default_arguments_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_record_default_arguments_original = cls.adapter.restore_original_gtests(cls.list_record_default_arguments_registered,
                                                                        cls.list_record_default_arguments_suffix)
        cls.registered = cls.adapter.restore_list_record_default_arguments_history(cls.list_record_default_arguments_registered)
        cls.list_record_scalar_default_calls_registered = cls.registered
        cls.list_record_scalar_default_calls_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_record_scalar_default_calls_original = cls.adapter.restore_original_gtests(cls.list_record_scalar_default_calls_registered,
                                                                        cls.list_record_scalar_default_calls_suffix)
        cls.registered = cls.adapter.restore_list_record_scalar_default_calls_history(cls.list_record_scalar_default_calls_registered)
        cls.list_default_node_initialization_registered = cls.registered
        cls.list_default_node_initialization_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_default_node_initialization_original = cls.adapter.restore_original_gtests(cls.list_default_node_initialization_registered,
                                                                        cls.list_default_node_initialization_suffix)
        cls.registered = cls.adapter.restore_list_default_node_initialization_history(cls.list_default_node_initialization_registered)
        cls.list_record_lifetime_and_floating_registered = cls.registered
        cls.list_record_lifetime_and_floating_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_record_lifetime_and_floating_original = cls.adapter.restore_original_gtests(cls.list_record_lifetime_and_floating_registered,
                                                                        cls.list_record_lifetime_and_floating_suffix)
        cls.registered = cls.adapter.restore_list_record_lifetime_and_floating_history(cls.list_record_lifetime_and_floating_registered)
        cls.list_record_direct_default_calls_registered = cls.registered
        cls.list_record_direct_default_calls_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_record_direct_default_calls_original = cls.adapter.restore_original_gtests(cls.list_record_direct_default_calls_registered,
                                                                        cls.list_record_direct_default_calls_suffix)
        cls.registered = cls.adapter.restore_list_record_direct_default_calls_history(cls.list_record_direct_default_calls_registered)
        cls.list_record_defaults_and_integral_registered = cls.registered
        cls.list_record_defaults_and_integral_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_record_defaults_and_integral_original = cls.adapter.restore_original_gtests(cls.list_record_defaults_and_integral_registered,
                                                                        cls.list_record_defaults_and_integral_suffix)
        cls.registered = cls.adapter.restore_list_record_defaults_and_integral_history(cls.list_record_defaults_and_integral_registered)
        cls.list_record_destruction_registered = cls.registered
        cls.list_record_destruction_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_record_destruction_original = cls.adapter.restore_original_gtests(cls.list_record_destruction_registered,
                                                                        cls.list_record_destruction_suffix)
        cls.registered = cls.adapter.restore_list_record_destruction_history(cls.list_record_destruction_registered)
        cls.list_record_extended_comparisons_registered = cls.registered
        cls.list_record_extended_comparisons_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_record_extended_comparisons_original = cls.adapter.restore_original_gtests(cls.list_record_extended_comparisons_registered,
                                                                        cls.list_record_extended_comparisons_suffix)
        cls.registered = cls.adapter.restore_list_record_extended_comparisons_history(cls.list_record_extended_comparisons_registered)
        cls.list_record_member_operators_registered = cls.registered
        cls.list_record_member_operators_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_record_member_operators_original = cls.adapter.restore_original_gtests(cls.list_record_member_operators_registered,
                                                                        cls.list_record_member_operators_suffix)
        cls.registered = cls.adapter.restore_list_record_member_operators_history(cls.list_record_member_operators_registered)
        cls.list_record_defaults_registered = cls.registered
        cls.list_record_defaults_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_record_defaults_original = cls.adapter.restore_original_gtests(cls.list_record_defaults_registered,
                                                                        cls.list_record_defaults_suffix)
        cls.registered = cls.adapter.restore_list_record_defaults_history(cls.list_record_defaults_registered)
        cls.list_record_comparisons_registered = cls.registered
        cls.list_record_comparisons_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_record_comparisons_original = cls.adapter.restore_original_gtests(cls.list_record_comparisons_registered,
                                                                        cls.list_record_comparisons_suffix)
        cls.registered = cls.adapter.restore_list_record_comparisons_history(cls.list_record_comparisons_registered)
        cls.list_record_algorithms_registered = cls.registered
        cls.list_record_algorithms_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_record_algorithms_original = cls.adapter.restore_original_gtests(cls.list_record_algorithms_registered,
                                                                        cls.list_record_algorithms_suffix)
        cls.registered = cls.adapter.restore_list_record_algorithms_history(cls.list_record_algorithms_registered)
        cls.list_trivial_records_registered = cls.registered
        cls.list_trivial_records_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_trivial_records_original = cls.adapter.restore_original_gtests(cls.list_trivial_records_registered,
                                                                        cls.list_trivial_records_suffix)
        cls.registered = cls.adapter.restore_list_trivial_records_history(cls.list_trivial_records_registered)
        cls.list_object_pointers_registered = cls.registered
        cls.list_object_pointers_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_object_pointers_original = cls.adapter.restore_original_gtests(cls.list_object_pointers_registered,
                                                                        cls.list_object_pointers_suffix)
        cls.registered = cls.adapter.restore_list_object_pointers_history(cls.list_object_pointers_registered)
        cls.list_characters_and_enum_registered = cls.registered
        cls.list_characters_and_enum_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_characters_and_enum_original = cls.adapter.restore_original_gtests(cls.list_characters_and_enum_registered,
                                                                        cls.list_characters_and_enum_suffix)
        cls.registered = cls.adapter.restore_list_characters_and_enum_history(cls.list_characters_and_enum_registered)
        cls.list_floating_and_converting_registered = cls.registered
        cls.list_floating_and_converting_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_floating_and_converting_original = cls.adapter.restore_original_gtests(cls.list_floating_and_converting_registered,
                                                                        cls.list_floating_and_converting_suffix)
        cls.registered = cls.adapter.restore_list_floating_and_converting_history(cls.list_floating_and_converting_registered)
        cls.list_extended_scalar_registered = cls.registered
        cls.list_extended_scalar_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_extended_scalar_original = cls.adapter.restore_original_gtests(cls.list_extended_scalar_registered,
                                                                        cls.list_extended_scalar_suffix)
        cls.registered = cls.adapter.restore_list_extended_scalar_history(cls.list_extended_scalar_registered)
        cls.list_scalar_access_and_comparators_registered = cls.registered
        cls.list_scalar_access_and_comparators_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_scalar_access_and_comparators_original = cls.adapter.restore_original_gtests(cls.list_scalar_access_and_comparators_registered,
                                                                        cls.list_scalar_access_and_comparators_suffix)
        cls.registered = cls.adapter.restore_list_scalar_access_and_comparators_history(cls.list_scalar_access_and_comparators_registered)
        cls.forward_list_unsigned_elements_registered = cls.registered
        cls.forward_list_unsigned_elements_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_unsigned_elements_original = cls.adapter.restore_original_gtests(cls.forward_list_unsigned_elements_registered,
                                                                        cls.forward_list_unsigned_elements_suffix)
        cls.registered = cls.adapter.restore_forward_list_unsigned_elements_history(cls.forward_list_unsigned_elements_registered)
        cls.forward_list_empty_order_objects_registered = cls.registered
        cls.forward_list_empty_order_objects_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_empty_order_objects_original = cls.adapter.restore_original_gtests(cls.forward_list_empty_order_objects_registered,
                                                                        cls.forward_list_empty_order_objects_suffix)
        cls.registered = cls.adapter.restore_forward_list_empty_order_objects_history(cls.forward_list_empty_order_objects_registered)
        cls.forward_list_converting_emplace_registered = cls.registered
        cls.forward_list_converting_emplace_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_converting_emplace_original = cls.adapter.restore_original_gtests(cls.forward_list_converting_emplace_registered,
                                                                        cls.forward_list_converting_emplace_suffix)
        cls.registered = cls.adapter.restore_forward_list_converting_emplace_history(cls.forward_list_converting_emplace_registered)
        cls.forward_list_converting_ranges_registered = cls.registered
        cls.forward_list_converting_ranges_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_converting_ranges_original = cls.adapter.restore_original_gtests(cls.forward_list_converting_ranges_registered,
                                                                        cls.forward_list_converting_ranges_suffix)
        cls.registered = cls.adapter.restore_forward_list_converting_ranges_history(cls.forward_list_converting_ranges_registered)
        cls.forward_list_element_callbacks_registered = cls.registered
        cls.forward_list_element_callbacks_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_element_callbacks_original = cls.adapter.restore_original_gtests(cls.forward_list_element_callbacks_registered,
                                                                        cls.forward_list_element_callbacks_suffix)
        cls.registered = cls.adapter.restore_forward_list_element_callbacks_history(cls.forward_list_element_callbacks_registered)
        cls.forward_list_long_element_operations_registered = cls.registered
        cls.forward_list_long_element_operations_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_long_element_operations_original = cls.adapter.restore_original_gtests(cls.forward_list_long_element_operations_registered,
                                                                        cls.forward_list_long_element_operations_suffix)
        cls.registered = cls.adapter.restore_forward_list_long_element_operations_history(cls.forward_list_long_element_operations_registered)
        cls.forward_list_function_comparisons_and_predicates_registered = cls.registered
        cls.forward_list_function_comparisons_and_predicates_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_function_comparisons_and_predicates_original = cls.adapter.restore_original_gtests(cls.forward_list_function_comparisons_and_predicates_registered,
                                                                        cls.forward_list_function_comparisons_and_predicates_suffix)
        cls.registered = cls.adapter.restore_forward_list_function_comparisons_and_predicates_history(cls.forward_list_function_comparisons_and_predicates_registered)
        cls.forward_list_comparisons_observers_and_iterators_registered = cls.registered
        cls.forward_list_comparisons_observers_and_iterators_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_comparisons_observers_and_iterators_original = cls.adapter.restore_original_gtests(cls.forward_list_comparisons_observers_and_iterators_registered,
                                                                        cls.forward_list_comparisons_observers_and_iterators_suffix)
        cls.registered = cls.adapter.restore_forward_list_comparisons_observers_and_iterators_history(cls.forward_list_comparisons_observers_and_iterators_registered)
        cls.forward_list_count_and_pointer_construction_registered = cls.registered
        cls.forward_list_count_and_pointer_construction_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_count_and_pointer_construction_original = cls.adapter.restore_original_gtests(cls.forward_list_count_and_pointer_construction_registered,
                                                                        cls.forward_list_count_and_pointer_construction_suffix)
        cls.registered = cls.adapter.restore_forward_list_count_and_pointer_construction_history(cls.forward_list_count_and_pointer_construction_registered)
        cls.forward_list_merge_and_sort_registered = cls.registered
        cls.forward_list_merge_and_sort_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_merge_and_sort_original = cls.adapter.restore_original_gtests(cls.forward_list_merge_and_sort_registered,
                                                                        cls.forward_list_merge_and_sort_suffix)
        cls.registered = cls.adapter.restore_forward_list_merge_and_sort_history(cls.forward_list_merge_and_sort_registered)
        cls.forward_list_assignment_insert_resize_remove_registered = cls.registered
        cls.forward_list_assignment_insert_resize_remove_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_assignment_insert_resize_remove_original = cls.adapter.restore_original_gtests(cls.forward_list_assignment_insert_resize_remove_registered,
                                                                        cls.forward_list_assignment_insert_resize_remove_suffix)
        cls.registered = cls.adapter.restore_forward_list_assignment_insert_resize_remove_history(cls.forward_list_assignment_insert_resize_remove_registered)
        cls.forward_list_splice_erase_and_emplace_registered = cls.registered
        cls.forward_list_splice_erase_and_emplace_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_splice_erase_and_emplace_original = cls.adapter.restore_original_gtests(cls.forward_list_splice_erase_and_emplace_registered,
                                                                        cls.forward_list_splice_erase_and_emplace_suffix)
        cls.registered = cls.adapter.restore_forward_list_splice_erase_and_emplace_history(cls.forward_list_splice_erase_and_emplace_registered)
        cls.forward_list_copy_assignment_reverse_and_swap_registered = cls.registered
        cls.forward_list_copy_assignment_reverse_and_swap_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_copy_assignment_reverse_and_swap_original = cls.adapter.restore_original_gtests(cls.forward_list_copy_assignment_reverse_and_swap_registered,
                                                                        cls.forward_list_copy_assignment_reverse_and_swap_suffix)
        cls.registered = cls.adapter.restore_forward_list_copy_assignment_reverse_and_swap_history(cls.forward_list_copy_assignment_reverse_and_swap_registered)
        cls.forward_list_owner_assignment_and_copy_registered = cls.registered
        cls.forward_list_owner_assignment_and_copy_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_owner_assignment_and_copy_original = cls.adapter.restore_original_gtests(cls.forward_list_owner_assignment_and_copy_registered,
                                                                        cls.forward_list_owner_assignment_and_copy_suffix)
        cls.registered = cls.adapter.restore_forward_list_owner_assignment_and_copy_history(cls.forward_list_owner_assignment_and_copy_registered)
        cls.variant_forwarding_and_forward_list_registered = cls.registered
        cls.variant_forwarding_and_forward_list_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_forwarding_and_forward_list_original = cls.adapter.restore_original_gtests(cls.variant_forwarding_and_forward_list_registered,
                                                                        cls.variant_forwarding_and_forward_list_suffix)
        cls.registered = cls.adapter.restore_variant_forwarding_and_forward_list_history(cls.variant_forwarding_and_forward_list_registered)
        cls.variant_captureless_visit_registered = cls.registered
        cls.variant_captureless_visit_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_captureless_visit_original = cls.adapter.restore_original_gtests(cls.variant_captureless_visit_registered,
                                                                        cls.variant_captureless_visit_suffix)
        cls.registered = cls.adapter.restore_variant_captureless_visit_history(cls.variant_captureless_visit_registered)
        cls.variant_templated_visitor_registered = cls.registered
        cls.variant_templated_visitor_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_templated_visitor_original = cls.adapter.restore_original_gtests(cls.variant_templated_visitor_registered,
                                                                        cls.variant_templated_visitor_suffix)
        cls.registered = cls.adapter.restore_variant_templated_visitor_history(cls.variant_templated_visitor_registered)
        cls.variant_temporary_visitor_binding_registered = cls.registered
        cls.variant_temporary_visitor_binding_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_temporary_visitor_binding_original = cls.adapter.restore_original_gtests(cls.variant_temporary_visitor_binding_registered,
                                                                        cls.variant_temporary_visitor_binding_suffix)
        cls.registered = cls.adapter.restore_variant_temporary_visitor_binding_history(cls.variant_temporary_visitor_binding_registered)
        cls.bitset_const_member_registered = cls.registered
        cls.bitset_const_member_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.bitset_const_member_original = cls.adapter.restore_original_gtests(cls.bitset_const_member_registered,
                                                                        cls.bitset_const_member_suffix)
        cls.registered = cls.adapter.restore_bitset_const_member_history(cls.bitset_const_member_registered)
        cls.bitset_local_owners_registered = cls.registered
        cls.bitset_local_owners_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.bitset_local_owners_original = cls.adapter.restore_original_gtests(cls.bitset_local_owners_registered,
                                                                        cls.bitset_local_owners_suffix)
        cls.registered = cls.adapter.restore_bitset_local_owners_history(cls.bitset_local_owners_registered)
        cls.variant_and_bitset_receivers_registered = cls.registered
        cls.variant_and_bitset_receivers_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_and_bitset_receivers_original = cls.adapter.restore_original_gtests(cls.variant_and_bitset_receivers_registered,
                                                                        cls.variant_and_bitset_receivers_suffix)
        cls.registered = cls.adapter.restore_variant_and_bitset_receivers_history(cls.variant_and_bitset_receivers_registered)
        cls.variant_and_any_value_categories_registered = cls.registered
        cls.variant_and_any_value_categories_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_and_any_value_categories_original = cls.adapter.restore_original_gtests(cls.variant_and_any_value_categories_registered,
                                                                        cls.variant_and_any_value_categories_suffix)
        cls.registered = cls.adapter.restore_variant_and_any_value_categories_history(cls.variant_and_any_value_categories_registered)
        cls.variant_and_any_objects_registered = cls.registered
        cls.variant_and_any_objects_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_and_any_objects_original = cls.adapter.restore_original_gtests(cls.variant_and_any_objects_registered,
                                                                        cls.variant_and_any_objects_suffix)
        cls.registered = cls.adapter.restore_variant_and_any_objects_history(cls.variant_and_any_objects_registered)
        cls.variant_temporaries_and_any_references_registered = cls.registered
        cls.variant_temporaries_and_any_references_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_temporaries_and_any_references_original = cls.adapter.restore_original_gtests(cls.variant_temporaries_and_any_references_registered,
                                                                        cls.variant_temporaries_and_any_references_suffix)
        cls.registered = cls.adapter.restore_variant_temporaries_and_any_references_history(cls.variant_temporaries_and_any_references_registered)
        cls.variant_swap_and_any_typed_pointers_registered = cls.registered
        cls.variant_swap_and_any_typed_pointers_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_swap_and_any_typed_pointers_original = cls.adapter.restore_original_gtests(cls.variant_swap_and_any_typed_pointers_registered,
                                                                        cls.variant_swap_and_any_typed_pointers_suffix)
        cls.registered = cls.adapter.restore_variant_swap_and_any_typed_pointers_history(cls.variant_swap_and_any_typed_pointers_registered)
        cls.variant_swap_visit_and_any_registered = cls.registered
        cls.variant_swap_visit_and_any_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_swap_visit_and_any_original = cls.adapter.restore_original_gtests(cls.variant_swap_visit_and_any_registered,
                                                                        cls.variant_swap_visit_and_any_suffix)
        cls.registered = cls.adapter.restore_variant_swap_visit_and_any_history(cls.variant_swap_visit_and_any_registered)
        cls.variant_assignment_and_pointer_registered = cls.registered
        cls.variant_assignment_and_pointer_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_assignment_and_pointer_original = cls.adapter.restore_original_gtests(cls.variant_assignment_and_pointer_registered,
                                                                        cls.variant_assignment_and_pointer_suffix)
        cls.registered = cls.adapter.restore_variant_assignment_and_pointer_history(cls.variant_assignment_and_pointer_registered)
        cls.variant_comparisons_registered = cls.registered
        cls.variant_comparisons_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_comparisons_original = cls.adapter.restore_original_gtests(cls.variant_comparisons_registered,
                                                                        cls.variant_comparisons_suffix)
        cls.registered = cls.adapter.restore_variant_comparisons_history(cls.variant_comparisons_registered)
        cls.associative_cursor_and_value_registered = cls.registered
        cls.associative_cursor_and_value_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.associative_cursor_and_value_original = cls.adapter.restore_original_gtests(cls.associative_cursor_and_value_registered,
                                                                        cls.associative_cursor_and_value_suffix)
        cls.registered = cls.adapter.restore_associative_cursor_and_value_history(cls.associative_cursor_and_value_registered)
        cls.associative_signed_wide_registered = cls.registered
        cls.associative_signed_wide_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.associative_signed_wide_original = cls.adapter.restore_original_gtests(cls.associative_signed_wide_registered,
                                                                        cls.associative_signed_wide_suffix)
        cls.registered = cls.adapter.restore_associative_signed_wide_history(cls.associative_signed_wide_registered)
        cls.ordered_map_scalar_and_checked_at_registered = cls.registered
        cls.ordered_map_scalar_and_checked_at_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_map_scalar_and_checked_at_original = cls.adapter.restore_original_gtests(cls.ordered_map_scalar_and_checked_at_registered,
                                                                        cls.ordered_map_scalar_and_checked_at_suffix)
        cls.registered = cls.adapter.restore_ordered_map_scalar_and_checked_at_history(cls.ordered_map_scalar_and_checked_at_registered)
        cls.ordered_map_and_iteration_registered = cls.registered
        cls.ordered_map_and_iteration_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_map_and_iteration_original = cls.adapter.restore_original_gtests(cls.ordered_map_and_iteration_registered,
                                                                        cls.ordered_map_and_iteration_suffix)
        cls.registered = cls.adapter.restore_ordered_map_and_iteration_history(cls.ordered_map_and_iteration_registered)
        cls.ordered_value_input_registered = cls.registered
        cls.ordered_value_input_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_value_input_original = cls.adapter.restore_original_gtests(cls.ordered_value_input_registered,
                                                                        cls.ordered_value_input_suffix)
        cls.registered = cls.adapter.restore_ordered_value_input_history(cls.ordered_value_input_registered)
        cls.ordered_reverse_registered = cls.registered
        cls.ordered_reverse_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_reverse_original = cls.adapter.restore_original_gtests(cls.ordered_reverse_registered,
                                                                        cls.ordered_reverse_suffix)
        cls.registered = cls.adapter.restore_ordered_reverse_history(cls.ordered_reverse_registered)
        cls.ordered_hints_allocator_ownership_registered = cls.registered
        cls.ordered_hints_allocator_ownership_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_hints_allocator_ownership_original = cls.adapter.restore_original_gtests(cls.ordered_hints_allocator_ownership_registered,
                                                                        cls.ordered_hints_allocator_ownership_suffix)
        cls.registered = cls.adapter.restore_ordered_hints_allocator_ownership_history(cls.ordered_hints_allocator_ownership_registered)
        cls.ordered_node_and_value_compare_registered = cls.registered
        cls.ordered_node_and_value_compare_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_node_and_value_compare_original = cls.adapter.restore_original_gtests(cls.ordered_node_and_value_compare_registered,
                                                                        cls.ordered_node_and_value_compare_suffix)
        cls.registered = cls.adapter.restore_ordered_node_and_value_compare_history(cls.ordered_node_and_value_compare_registered)
        cls.ordered_policies_and_iterator_ranges_registered = cls.registered
        cls.ordered_policies_and_iterator_ranges_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_policies_and_iterator_ranges_original = cls.adapter.restore_original_gtests(cls.ordered_policies_and_iterator_ranges_registered,
                                                                        cls.ordered_policies_and_iterator_ranges_suffix)
        cls.registered = cls.adapter.restore_ordered_policies_and_iterator_ranges_history(cls.ordered_policies_and_iterator_ranges_registered)
        cls.ordered_merge_comparison_and_map_emplace_registered = cls.registered
        cls.ordered_merge_comparison_and_map_emplace_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_merge_comparison_and_map_emplace_original = cls.adapter.restore_original_gtests(cls.ordered_merge_comparison_and_map_emplace_registered,
                                                                        cls.ordered_merge_comparison_and_map_emplace_suffix)
        cls.registered = cls.adapter.restore_ordered_merge_comparison_and_map_emplace_history(cls.ordered_merge_comparison_and_map_emplace_registered)
        cls.ordered_list_assignment_and_emplace_registered = cls.registered
        cls.ordered_list_assignment_and_emplace_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_list_assignment_and_emplace_original = cls.adapter.restore_original_gtests(cls.ordered_list_assignment_and_emplace_registered,
                                                                        cls.ordered_list_assignment_and_emplace_suffix)
        cls.registered = cls.adapter.restore_ordered_list_assignment_and_emplace_history(cls.ordered_list_assignment_and_emplace_registered)
        cls.ordered_move_list_range_registered = cls.registered
        cls.ordered_move_list_range_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_move_list_range_original = cls.adapter.restore_original_gtests(cls.ordered_move_list_range_registered,
                                                                        cls.ordered_move_list_range_suffix)
        cls.registered = cls.adapter.restore_ordered_move_list_range_history(cls.ordered_move_list_range_registered)
        cls.ordered_maps_with_mixed_cursors_registered = cls.registered
        cls.ordered_maps_with_mixed_cursors_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_maps_with_mixed_cursors_original = cls.adapter.restore_original_gtests(cls.ordered_maps_with_mixed_cursors_registered,
                                                                        cls.ordered_maps_with_mixed_cursors_suffix)
        cls.registered = cls.adapter.restore_ordered_maps_with_mixed_cursors_history(cls.ordered_maps_with_mixed_cursors_registered)
        cls.ordered_owner_operations_registered = cls.registered
        cls.ordered_owner_operations_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_owner_operations_original = cls.adapter.restore_original_gtests(cls.ordered_owner_operations_registered,
                                                                        cls.ordered_owner_operations_suffix)
        cls.registered = cls.adapter.restore_ordered_owner_operations_history(cls.ordered_owner_operations_registered)
        cls.ordered_set_core_registered = cls.registered
        cls.ordered_set_core_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_set_core_original = cls.adapter.restore_original_gtests(cls.ordered_set_core_registered,
                                                                        cls.ordered_set_core_suffix)
        cls.registered = cls.adapter.restore_ordered_set_core_history(cls.ordered_set_core_registered)
        cls.unordered_set_unsigned_key_registered = cls.registered
        cls.unordered_set_unsigned_key_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_unsigned_key_original = cls.adapter.restore_original_gtests(cls.unordered_set_unsigned_key_registered,
                                                                        cls.unordered_set_unsigned_key_suffix)
        cls.registered = cls.adapter.restore_unordered_set_unsigned_key_history(cls.unordered_set_unsigned_key_registered)
        cls.associative_node_and_observer_registered = cls.registered
        cls.associative_node_and_observer_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.associative_node_and_observer_original = cls.adapter.restore_original_gtests(cls.associative_node_and_observer_registered,
                                                                        cls.associative_node_and_observer_suffix)
        cls.registered = cls.adapter.restore_associative_node_and_observer_history(cls.associative_node_and_observer_registered)
        cls.unordered_multimap_iteration_and_transfer_registered = cls.registered
        cls.unordered_multimap_iteration_and_transfer_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_multimap_iteration_and_transfer_original = cls.adapter.restore_original_gtests(cls.unordered_multimap_iteration_and_transfer_registered,
                                                                        cls.unordered_multimap_iteration_and_transfer_suffix)
        cls.registered = cls.adapter.restore_unordered_multimap_iteration_and_transfer_history(cls.unordered_multimap_iteration_and_transfer_registered)
        cls.unordered_multimap_owners_registered = cls.registered
        cls.unordered_multimap_owners_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_multimap_owners_original = cls.adapter.restore_original_gtests(cls.unordered_multimap_owners_registered,
                                                                        cls.unordered_multimap_owners_suffix)
        cls.registered = cls.adapter.restore_unordered_multimap_owners_history(cls.unordered_multimap_owners_registered)
        cls.unordered_set_member_receivers_registered = cls.registered
        cls.unordered_set_member_receivers_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_member_receivers_original = cls.adapter.restore_original_gtests(cls.unordered_set_member_receivers_registered,
                                                                        cls.unordered_set_member_receivers_suffix)
        cls.registered = cls.adapter.restore_unordered_set_member_receivers_history(cls.unordered_set_member_receivers_registered)
        cls.unordered_set_bucket_receivers_registered = cls.registered
        cls.unordered_set_bucket_receivers_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_bucket_receivers_original = cls.adapter.restore_original_gtests(cls.unordered_set_bucket_receivers_registered,
                                                                        cls.unordered_set_bucket_receivers_suffix)
        cls.registered = cls.adapter.restore_unordered_set_bucket_receivers_history(cls.unordered_set_bucket_receivers_registered)
        cls.unordered_set_node_handles_registered = cls.registered
        cls.unordered_set_node_handles_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_node_handles_original = cls.adapter.restore_original_gtests(cls.unordered_set_node_handles_registered,
                                                                        cls.unordered_set_node_handles_suffix)
        cls.registered = cls.adapter.restore_unordered_set_node_handles_history(cls.unordered_set_node_handles_registered)
        cls.unordered_set_storage_construction_registered = cls.registered
        cls.unordered_set_storage_construction_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_storage_construction_original = cls.adapter.restore_original_gtests(cls.unordered_set_storage_construction_registered,
                                                                        cls.unordered_set_storage_construction_suffix)
        cls.registered = cls.adapter.restore_unordered_set_storage_construction_history(cls.unordered_set_storage_construction_registered)
        cls.unordered_set_observers_registered = cls.registered
        cls.unordered_set_observers_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_observers_original = cls.adapter.restore_original_gtests(cls.unordered_set_observers_registered,
                                                                        cls.unordered_set_observers_suffix)
        cls.registered = cls.adapter.restore_unordered_set_observers_history(cls.unordered_set_observers_registered)
        cls.unordered_set_merge_registered = cls.registered
        cls.unordered_set_merge_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_merge_original = cls.adapter.restore_original_gtests(cls.unordered_set_merge_registered,
                                                                        cls.unordered_set_merge_suffix)
        cls.registered = cls.adapter.restore_unordered_set_merge_history(cls.unordered_set_merge_registered)
        cls.unordered_set_iterator_range_registered = cls.registered
        cls.unordered_set_iterator_range_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_iterator_range_original = cls.adapter.restore_original_gtests(cls.unordered_set_iterator_range_registered,
                                                                        cls.unordered_set_iterator_range_suffix)
        cls.registered = cls.adapter.restore_unordered_set_iterator_range_history(cls.unordered_set_iterator_range_registered)
        cls.unordered_set_list_assignment_registered = cls.registered
        cls.unordered_set_list_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_list_assignment_original = cls.adapter.restore_original_gtests(cls.unordered_set_list_assignment_registered,
                                                                        cls.unordered_set_list_assignment_suffix)
        cls.registered = cls.adapter.restore_unordered_set_list_assignment_history(cls.unordered_set_list_assignment_registered)
        cls.unordered_set_copy_assignment_registered = cls.registered
        cls.unordered_set_copy_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_copy_assignment_original = cls.adapter.restore_original_gtests(cls.unordered_set_copy_assignment_registered,
                                                                        cls.unordered_set_copy_assignment_suffix)
        cls.registered = cls.adapter.restore_unordered_set_copy_assignment_history(cls.unordered_set_copy_assignment_registered)
        cls.unordered_set_owner_copy_registered = cls.registered
        cls.unordered_set_owner_copy_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_owner_copy_original = cls.adapter.restore_original_gtests(cls.unordered_set_owner_copy_registered,
                                                                        cls.unordered_set_owner_copy_suffix)
        cls.registered = cls.adapter.restore_unordered_set_owner_copy_history(cls.unordered_set_owner_copy_registered)
        cls.unordered_set_owner_move_registered = cls.registered
        cls.unordered_set_owner_move_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_owner_move_original = cls.adapter.restore_original_gtests(cls.unordered_set_owner_move_registered,
                                                                        cls.unordered_set_owner_move_suffix)
        cls.registered = cls.adapter.restore_unordered_set_owner_move_history(cls.unordered_set_owner_move_registered)
        cls.unordered_set_pointer_construction_registered = cls.registered
        cls.unordered_set_pointer_construction_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_pointer_construction_original = cls.adapter.restore_original_gtests(cls.unordered_set_pointer_construction_registered,
                                                                        cls.unordered_set_pointer_construction_suffix)
        cls.registered = cls.adapter.restore_unordered_set_pointer_construction_history(cls.unordered_set_pointer_construction_registered)
        cls.unordered_set_pointer_range_registered = cls.registered
        cls.unordered_set_pointer_range_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_pointer_range_original = cls.adapter.restore_original_gtests(cls.unordered_set_pointer_range_registered,
                                                                        cls.unordered_set_pointer_range_suffix)
        cls.registered = cls.adapter.restore_unordered_set_pointer_range_history(cls.unordered_set_pointer_range_registered)
        cls.unordered_set_equality_swap_registered = cls.registered
        cls.unordered_set_equality_swap_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_equality_swap_original = cls.adapter.restore_original_gtests(cls.unordered_set_equality_swap_registered,
                                                                        cls.unordered_set_equality_swap_suffix)
        cls.registered = cls.adapter.restore_unordered_set_equality_swap_history(cls.unordered_set_equality_swap_registered)
        cls.unordered_set_emplacement_registered = cls.registered
        cls.unordered_set_emplacement_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_emplacement_original = cls.adapter.restore_original_gtests(cls.unordered_set_emplacement_registered,
                                                                        cls.unordered_set_emplacement_suffix)
        cls.registered = cls.adapter.restore_unordered_set_emplacement_history(cls.unordered_set_emplacement_registered)
        cls.unordered_set_local_iterators_registered = cls.registered
        cls.unordered_set_local_iterators_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_local_iterators_original = cls.adapter.restore_original_gtests(cls.unordered_set_local_iterators_registered,
                                                                        cls.unordered_set_local_iterators_suffix)
        cls.registered = cls.adapter.restore_unordered_set_local_iterators_history(cls.unordered_set_local_iterators_registered)
        cls.unordered_set_equal_range_registered = cls.registered
        cls.unordered_set_equal_range_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_equal_range_original = cls.adapter.restore_original_gtests(cls.unordered_set_equal_range_registered,
                                                                        cls.unordered_set_equal_range_suffix)
        cls.registered = cls.adapter.restore_unordered_set_equal_range_history(cls.unordered_set_equal_range_registered)
        cls.unordered_set_iterator_erase_registered = cls.registered
        cls.unordered_set_iterator_erase_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_iterator_erase_original = cls.adapter.restore_original_gtests(cls.unordered_set_iterator_erase_registered,
                                                                        cls.unordered_set_iterator_erase_suffix)
        cls.registered = cls.adapter.restore_unordered_set_iterator_erase_history(cls.unordered_set_iterator_erase_registered)
        cls.unordered_set_scalar_insertion_registered = cls.registered
        cls.unordered_set_scalar_insertion_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_scalar_insertion_original = cls.adapter.restore_original_gtests(cls.unordered_set_scalar_insertion_registered,
                                                                        cls.unordered_set_scalar_insertion_suffix)
        cls.registered = cls.adapter.restore_unordered_set_scalar_insertion_history(cls.unordered_set_scalar_insertion_registered)
        cls.unordered_set_global_iterators_registered = cls.registered
        cls.unordered_set_global_iterators_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_global_iterators_original = cls.adapter.restore_original_gtests(cls.unordered_set_global_iterators_registered,
                                                                        cls.unordered_set_global_iterators_suffix)
        cls.registered = cls.adapter.restore_unordered_set_global_iterators_history(cls.unordered_set_global_iterators_registered)
        cls.unordered_multiset_modifiers_registered = cls.registered
        cls.unordered_multiset_modifiers_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_multiset_modifiers_original = cls.adapter.restore_original_gtests(cls.unordered_multiset_modifiers_registered,
                                                                        cls.unordered_multiset_modifiers_suffix)
        cls.registered = cls.adapter.restore_unordered_multiset_modifiers_history(cls.unordered_multiset_modifiers_registered)
        cls.any_character_inline_registered = cls.registered
        cls.any_character_inline_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.any_character_inline_original = cls.adapter.restore_original_gtests(cls.any_character_inline_registered,
                                                                        cls.any_character_inline_suffix)
        cls.registered = cls.adapter.restore_any_character_inline_history(cls.any_character_inline_registered)
        cls.unordered_multiset_values_registered = cls.registered
        cls.unordered_multiset_values_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_multiset_values_original = cls.adapter.restore_original_gtests(cls.unordered_multiset_values_registered,
                                                                        cls.unordered_multiset_values_suffix)
        cls.registered = cls.adapter.restore_unordered_multiset_values_history(cls.unordered_multiset_values_registered)
        cls.any_long_inline_registered = cls.registered
        cls.any_long_inline_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.any_long_inline_original = cls.adapter.restore_original_gtests(cls.any_long_inline_registered,
                                                                        cls.any_long_inline_suffix)
        cls.registered = cls.adapter.restore_any_long_inline_history(cls.any_long_inline_registered)
        cls.any_narrow_inline_registered = cls.registered
        cls.any_narrow_inline_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.any_narrow_inline_original = cls.adapter.restore_original_gtests(cls.any_narrow_inline_registered,
                                                                        cls.any_narrow_inline_suffix)
        cls.registered = cls.adapter.restore_any_narrow_inline_history(cls.any_narrow_inline_registered)
        cls.unordered_set_modifiers_registered = cls.registered
        cls.unordered_set_modifiers_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_modifiers_original = cls.adapter.restore_original_gtests(cls.unordered_set_modifiers_registered,
                                                                        cls.unordered_set_modifiers_suffix)
        cls.registered = cls.adapter.restore_unordered_set_modifiers_history(cls.unordered_set_modifiers_registered)
        cls.unordered_set_values_registered = cls.registered
        cls.unordered_set_values_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_set_values_original = cls.adapter.restore_original_gtests(cls.unordered_set_values_registered,
                                                                        cls.unordered_set_values_suffix)
        cls.registered = cls.adapter.restore_unordered_set_values_history(cls.unordered_set_values_registered)
        cls.unordered_bucket_storage_registered = cls.registered
        cls.unordered_bucket_storage_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_bucket_storage_original = cls.adapter.restore_original_gtests(cls.unordered_bucket_storage_registered,
                                                                        cls.unordered_bucket_storage_suffix)
        cls.registered = cls.adapter.restore_unordered_bucket_storage_history(cls.unordered_bucket_storage_registered)
        cls.ordered_comparator_registered = cls.registered
        cls.ordered_comparator_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_comparator_original = cls.adapter.restore_original_gtests(cls.ordered_comparator_registered,
                                                                        cls.ordered_comparator_suffix)
        cls.registered = cls.adapter.restore_ordered_comparator_history(cls.ordered_comparator_registered)
        cls.any_wide_inline_registered = cls.registered
        cls.any_wide_inline_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.any_wide_inline_original = cls.adapter.restore_original_gtests(cls.any_wide_inline_registered,
                                                                        cls.any_wide_inline_suffix)
        cls.registered = cls.adapter.restore_any_wide_inline_history(cls.any_wide_inline_registered)
        cls.unordered_load_limit_registered = cls.registered
        cls.unordered_load_limit_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_load_limit_original = cls.adapter.restore_original_gtests(cls.unordered_load_limit_registered,
                                                                        cls.unordered_load_limit_suffix)
        cls.registered = cls.adapter.restore_unordered_load_limit_history(cls.unordered_load_limit_registered)
        cls.unordered_lookup_policies_registered = cls.registered
        cls.unordered_lookup_policies_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_lookup_policies_original = cls.adapter.restore_original_gtests(cls.unordered_lookup_policies_registered,
                                                                        cls.unordered_lookup_policies_suffix)
        cls.registered = cls.adapter.restore_unordered_lookup_policies_history(cls.unordered_lookup_policies_registered)
        cls.unordered_empty_capacity_registered = cls.registered
        cls.unordered_empty_capacity_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_empty_capacity_original = cls.adapter.restore_original_gtests(cls.unordered_empty_capacity_registered,
                                                                        cls.unordered_empty_capacity_suffix)
        cls.registered = cls.adapter.restore_unordered_empty_capacity_history(cls.unordered_empty_capacity_registered)
        cls.unordered_empty_load_factor_registered = cls.registered
        cls.unordered_empty_load_factor_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.unordered_empty_load_factor_original = cls.adapter.restore_original_gtests(cls.unordered_empty_load_factor_registered,
                                                                        cls.unordered_empty_load_factor_suffix)
        cls.registered = cls.adapter.restore_unordered_empty_load_factor_history(cls.unordered_empty_load_factor_registered)
        cls.any_float_inline_registered = cls.registered
        cls.any_float_inline_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.any_float_inline_original = cls.adapter.restore_original_gtests(cls.any_float_inline_registered,
                                                                        cls.any_float_inline_suffix)
        cls.registered = cls.adapter.restore_any_float_inline_history(cls.any_float_inline_registered)
        cls.empty_hash_set_registered = cls.registered
        cls.empty_hash_set_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.empty_hash_set_original = cls.adapter.restore_original_gtests(cls.empty_hash_set_registered,
                                                                        cls.empty_hash_set_suffix)
        cls.registered = cls.adapter.restore_empty_hash_set_history(cls.empty_hash_set_registered)
        cls.any_bool_inline_registered = cls.registered
        cls.any_bool_inline_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.any_bool_inline_original = cls.adapter.restore_original_gtests(cls.any_bool_inline_registered,
                                                                        cls.any_bool_inline_suffix)
        cls.registered = cls.adapter.restore_any_bool_inline_history(cls.any_bool_inline_registered)
        cls.ordered_max_size_registered = cls.registered
        cls.ordered_max_size_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_max_size_original = cls.adapter.restore_original_gtests(cls.ordered_max_size_registered,
                                                                        cls.ordered_max_size_suffix)
        cls.registered = cls.adapter.restore_ordered_max_size_history(cls.ordered_max_size_registered)
        cls.ordered_empty_owner_registered = cls.registered
        cls.ordered_empty_owner_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_empty_owner_original = cls.adapter.restore_original_gtests(cls.ordered_empty_owner_registered,
                                                                        cls.ordered_empty_owner_suffix)
        cls.registered = cls.adapter.restore_ordered_empty_owner_history(cls.ordered_empty_owner_registered)
        cls.variant_get_early_return_registered = cls.registered
        cls.variant_get_early_return_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_get_early_return_original = cls.adapter.restore_original_gtests(cls.variant_get_early_return_registered,
                                                                        cls.variant_get_early_return_suffix)
        cls.registered = cls.adapter.restore_variant_get_early_return_history(cls.variant_get_early_return_registered)
        cls.any_unsigned_inline_registered = cls.registered
        cls.any_unsigned_inline_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.any_unsigned_inline_original = cls.adapter.restore_original_gtests(cls.any_unsigned_inline_registered,
                                                                        cls.any_unsigned_inline_suffix)
        cls.registered = cls.adapter.restore_any_unsigned_inline_history(cls.any_unsigned_inline_registered)
        cls.variant_guarded_get_registered = cls.registered
        cls.variant_guarded_get_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_guarded_get_original = cls.adapter.restore_original_gtests(cls.variant_guarded_get_registered,
                                                                        cls.variant_guarded_get_suffix)
        cls.registered = cls.adapter.restore_variant_guarded_get_history(cls.variant_guarded_get_registered)
        cls.monostate_adapter_hash_registered = cls.registered
        cls.monostate_adapter_hash_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.monostate_adapter_hash_original = cls.adapter.restore_original_gtests(cls.monostate_adapter_hash_registered,
                                                                        cls.monostate_adapter_hash_suffix)
        cls.registered = cls.adapter.restore_monostate_adapter_hash_history(cls.monostate_adapter_hash_registered)
        cls.ordered_observer_query_registered = cls.registered
        cls.ordered_observer_query_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.ordered_observer_query_original = cls.adapter.restore_original_gtests(cls.ordered_observer_query_registered,
                                                                        cls.ordered_observer_query_suffix)
        cls.registered = cls.adapter.restore_ordered_observer_query_history(cls.ordered_observer_query_registered)
        cls.layout_variant_visit_alternatives_registered = cls.registered
        cls.layout_variant_visit_alternatives_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_variant_visit_alternatives_original = cls.adapter.restore_original_gtests(cls.layout_variant_visit_alternatives_registered,
                                                                        cls.layout_variant_visit_alternatives_suffix)
        cls.registered = cls.adapter.restore_layout_variant_visit_alternatives_history(cls.layout_variant_visit_alternatives_registered)
        cls.layout_variant_monostate_hash_registered = cls.registered
        cls.layout_variant_monostate_hash_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_variant_monostate_hash_original = cls.adapter.restore_original_gtests(cls.layout_variant_monostate_hash_registered,
                                                                        cls.layout_variant_monostate_hash_suffix)
        cls.registered = cls.adapter.restore_layout_variant_monostate_hash_history(cls.layout_variant_monostate_hash_registered)
        cls.layout_variant_monostate_registered = cls.registered
        cls.layout_variant_monostate_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_variant_monostate_original = cls.adapter.restore_original_gtests(cls.layout_variant_monostate_registered,
                                                                        cls.layout_variant_monostate_suffix)
        cls.registered = cls.adapter.restore_layout_variant_monostate_history(cls.layout_variant_monostate_registered)
        cls.layout_variant_ordering_registered = cls.registered
        cls.layout_variant_ordering_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_variant_ordering_original = cls.adapter.restore_original_gtests(cls.layout_variant_ordering_registered,
                                                                        cls.layout_variant_ordering_suffix)
        cls.registered = cls.adapter.restore_layout_variant_ordering_history(cls.layout_variant_ordering_registered)
        cls.layout_variant_any_allocator_equality_registered = cls.registered
        cls.layout_variant_any_allocator_equality_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_variant_any_allocator_equality_original = cls.adapter.restore_original_gtests(cls.layout_variant_any_allocator_equality_registered,
                                                                        cls.layout_variant_any_allocator_equality_suffix)
        cls.registered = cls.adapter.restore_layout_variant_any_allocator_equality_history(cls.layout_variant_any_allocator_equality_registered)
        cls.layout_variant_any_allocator_registered = cls.registered
        cls.layout_variant_any_allocator_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_variant_any_allocator_original = cls.adapter.restore_original_gtests(cls.layout_variant_any_allocator_registered,
                                                                        cls.layout_variant_any_allocator_suffix)
        cls.registered = cls.adapter.restore_layout_variant_any_allocator_history(cls.layout_variant_any_allocator_registered)
        cls.layout_variant_any_tuple_visitor_registered = cls.registered
        cls.layout_variant_any_tuple_visitor_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_variant_any_tuple_visitor_original = cls.adapter.restore_original_gtests(cls.layout_variant_any_tuple_visitor_registered,
                                                                        cls.layout_variant_any_tuple_visitor_suffix)
        cls.registered = cls.adapter.restore_layout_variant_any_tuple_visitor_history(cls.layout_variant_any_tuple_visitor_registered)
        cls.layout_two_variant_any_tuple_registered = cls.registered
        cls.layout_two_variant_any_tuple_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_two_variant_any_tuple_original = cls.adapter.restore_original_gtests(cls.layout_two_variant_any_tuple_registered,
                                                                        cls.layout_two_variant_any_tuple_suffix)
        cls.registered = cls.adapter.restore_layout_two_variant_any_tuple_history(cls.layout_two_variant_any_tuple_registered)
        cls.layout_two_variant_any_registered = cls.registered
        cls.layout_two_variant_any_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_two_variant_any_original = cls.adapter.restore_original_gtests(cls.layout_two_variant_any_registered,
                                                                        cls.layout_two_variant_any_suffix)
        cls.registered = cls.adapter.restore_layout_two_variant_any_history(cls.layout_two_variant_any_registered)
        cls.layout_any_integer_registered = cls.registered
        cls.layout_any_integer_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_any_integer_original = cls.adapter.restore_original_gtests(cls.layout_any_integer_registered,
                                                                        cls.layout_any_integer_suffix)
        cls.registered = cls.adapter.restore_layout_any_integer_history(cls.layout_any_integer_registered)
        cls.layout_integral_visit_registered = cls.registered
        cls.layout_integral_visit_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_integral_visit_original = cls.adapter.restore_original_gtests(cls.layout_integral_visit_registered,
                                                                        cls.layout_integral_visit_suffix)
        cls.registered = cls.adapter.restore_layout_integral_visit_history(cls.layout_integral_visit_registered)
        cls.layout_assignment_visit_registered = cls.registered
        cls.layout_assignment_visit_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_assignment_visit_original = cls.adapter.restore_original_gtests(cls.layout_assignment_visit_registered,
                                                                        cls.layout_assignment_visit_suffix)
        cls.registered = cls.adapter.restore_layout_assignment_visit_history(cls.layout_assignment_visit_registered)
        cls.layout_adapter_registered = cls.registered
        cls.layout_adapter_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_adapter_original = cls.adapter.restore_original_gtests(cls.layout_adapter_registered,
                                                                        cls.layout_adapter_suffix)
        cls.registered = cls.adapter.restore_layout_adapter_history(cls.layout_adapter_registered)
        cls.layout_variant_operations_registered = cls.registered
        cls.layout_variant_operations_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_variant_operations_original = cls.adapter.restore_original_gtests(
            cls.layout_variant_operations_registered, cls.layout_variant_operations_suffix)
        cls.registered = cls.adapter.restore_layout_variant_operations_history(cls.layout_variant_operations_registered)
        cls.layout_in_place_any_registered = cls.registered
        cls.layout_in_place_any_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_in_place_any_original = cls.adapter.restore_original_gtests(
            cls.layout_in_place_any_registered, cls.layout_in_place_any_suffix)
        cls.registered = cls.adapter.restore_layout_in_place_any_history(cls.layout_in_place_any_registered)
        cls.layout_in_place_registered = cls.registered
        cls.layout_in_place_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.layout_in_place_original = cls.adapter.restore_original_gtests(
            cls.layout_in_place_registered, cls.layout_in_place_suffix)
        cls.registered = cls.adapter.restore_layout_in_place_history(cls.layout_in_place_registered)
        cls.variant_scalar_registered = cls.registered
        cls.variant_scalar_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_scalar_original = cls.adapter.restore_original_gtests(cls.variant_scalar_registered,cls.variant_scalar_suffix)
        cls.registered = cls.adapter.restore_variant_scalar_history(cls.variant_scalar_registered)
        cls.variant_metadata_layout_registered = cls.registered
        cls.variant_metadata_layout_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.variant_metadata_layout_original = cls.adapter.restore_original_gtests(cls.variant_metadata_layout_registered,cls.variant_metadata_layout_suffix)
        cls.registered = cls.adapter.restore_variant_metadata_layout_history(cls.variant_metadata_layout_registered)
        cls.bitset_text_wide_conversion_registered = cls.registered
        cls.bitset_text_wide_conversion_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.bitset_text_wide_conversion_original = cls.adapter.restore_original_gtests(cls.bitset_text_wide_conversion_registered,cls.bitset_text_wide_conversion_suffix)
        cls.registered = cls.adapter.restore_bitset_text_wide_conversion_history(cls.bitset_text_wide_conversion_registered)
        cls.bitset_composed_text_index_registered = cls.registered
        cls.bitset_composed_text_index_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.bitset_composed_text_index_original = cls.adapter.restore_original_gtests(cls.bitset_composed_text_index_registered,cls.bitset_composed_text_index_suffix)
        cls.registered = cls.adapter.restore_bitset_composed_text_index_history(cls.bitset_composed_text_index_registered)
        cls.bitset_wide_and_value_swap_registered = cls.registered
        cls.bitset_wide_and_value_swap_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.bitset_wide_and_value_swap_original = cls.adapter.restore_original_gtests(cls.bitset_wide_and_value_swap_registered,cls.bitset_wide_and_value_swap_suffix)
        cls.registered = cls.adapter.restore_bitset_wide_and_value_swap_history(cls.bitset_wide_and_value_swap_registered)
        cls.bitset_text_hash_swap_registered = cls.registered
        cls.bitset_text_hash_swap_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.bitset_text_hash_swap_original = cls.adapter.restore_original_gtests(cls.bitset_text_hash_swap_registered,cls.bitset_text_hash_swap_suffix)
        cls.registered = cls.adapter.restore_bitset_text_hash_swap_history(cls.bitset_text_hash_swap_registered)
        cls.bitset_checked_operations_registered = cls.registered
        cls.bitset_checked_operations_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.bitset_checked_operations_original = cls.adapter.restore_original_gtests(cls.bitset_checked_operations_registered,cls.bitset_checked_operations_suffix)
        cls.registered = cls.adapter.restore_bitset_checked_operations_history(cls.bitset_checked_operations_registered)
        cls.bitset_shift_registered = cls.registered
        cls.bitset_shift_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.bitset_shift_original = cls.adapter.restore_original_gtests(cls.bitset_shift_registered,cls.bitset_shift_suffix)
        cls.registered = cls.adapter.restore_bitset_shift_history(cls.bitset_shift_registered)
        cls.bitset_bitwise_registered = cls.registered
        cls.bitset_bitwise_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.bitset_bitwise_original = cls.adapter.restore_original_gtests(cls.bitset_bitwise_registered,cls.bitset_bitwise_suffix)
        cls.registered = cls.adapter.restore_bitset_bitwise_history(cls.bitset_bitwise_registered)
        cls.bitset_zero_whole_registered = cls.registered
        cls.bitset_zero_whole_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.bitset_zero_whole_original = cls.adapter.restore_original_gtests(cls.bitset_zero_whole_registered,cls.bitset_zero_whole_suffix)
        cls.registered = cls.adapter.restore_bitset_zero_whole_history(cls.bitset_zero_whole_registered)
        cls.valarray_value_registered = cls.registered
        cls.valarray_value_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_value_original = cls.adapter.restore_original_gtests(cls.valarray_value_registered,cls.valarray_value_suffix)
        cls.registered = cls.adapter.restore_valarray_value_history(cls.valarray_value_registered)
        cls.list_value_registered = cls.registered
        cls.list_value_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_value_original = cls.adapter.restore_original_gtests(cls.list_value_registered,cls.list_value_suffix)
        cls.registered = cls.adapter.restore_list_value_history(cls.list_value_registered)
        cls.deque_positional_emplace_registered = cls.registered
        cls.deque_positional_emplace_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_positional_emplace_original = cls.adapter.restore_original_gtests(cls.deque_positional_emplace_registered,cls.deque_positional_emplace_suffix)
        cls.registered = cls.adapter.restore_deque_positional_emplace_history(cls.deque_positional_emplace_registered)
        cls.deque_range_insert_registered = cls.registered
        cls.deque_range_insert_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_range_insert_original = cls.adapter.restore_original_gtests(cls.deque_range_insert_registered,cls.deque_range_insert_suffix)
        cls.registered = cls.adapter.restore_deque_range_insert_history(cls.deque_range_insert_registered)
        cls.deque_count_insert_registered = cls.registered
        cls.deque_count_insert_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_count_insert_original = cls.adapter.restore_original_gtests(cls.deque_count_insert_registered,cls.deque_count_insert_suffix)
        cls.registered = cls.adapter.restore_deque_count_insert_history(cls.deque_count_insert_registered)
        cls.deque_insert_registered = cls.registered
        cls.deque_insert_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_insert_original = cls.adapter.restore_original_gtests(cls.deque_insert_registered,cls.deque_insert_suffix)
        cls.registered = cls.adapter.restore_deque_insert_history(cls.deque_insert_registered)
        cls.deque_erase_registered = cls.registered
        cls.deque_erase_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_erase_original = cls.adapter.restore_original_gtests(cls.deque_erase_registered,cls.deque_erase_suffix)
        cls.registered = cls.adapter.restore_deque_erase_history(cls.deque_erase_registered)
        cls.deque_initializer_assignment_registered = cls.registered
        cls.deque_initializer_assignment_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_initializer_assignment_original = cls.adapter.restore_original_gtests(cls.deque_initializer_assignment_registered,cls.deque_initializer_assignment_suffix)
        cls.registered = cls.adapter.restore_deque_initializer_assignment_history(cls.deque_initializer_assignment_registered)
        cls.deque_explicit_allocator_registered = cls.registered
        cls.deque_explicit_allocator_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_explicit_allocator_original = cls.adapter.restore_original_gtests(cls.deque_explicit_allocator_registered,cls.deque_explicit_allocator_suffix)
        cls.registered = cls.adapter.restore_deque_explicit_allocator_history(cls.deque_explicit_allocator_registered)
        cls.deque_range_registered = cls.registered
        cls.deque_range_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_range_original = cls.adapter.restore_original_gtests(cls.deque_range_registered,cls.deque_range_suffix)
        cls.registered = cls.adapter.restore_deque_range_history(cls.deque_range_registered)
        cls.deque_count_registered = cls.registered
        cls.deque_count_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_count_original = cls.adapter.restore_original_gtests(cls.deque_count_registered,cls.deque_count_suffix)
        cls.registered = cls.adapter.restore_deque_count_history(cls.deque_count_registered)
        cls.deque_value_registered = cls.registered
        cls.deque_value_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_value_original = cls.adapter.restore_original_gtests(cls.deque_value_registered,cls.deque_value_suffix)
        cls.registered = cls.adapter.restore_deque_value_history(cls.deque_value_registered)
        cls.deque_emplace_registered = cls.registered
        cls.deque_emplace_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_emplace_original = cls.adapter.restore_original_gtests(cls.deque_emplace_registered,cls.deque_emplace_suffix)
        cls.registered = cls.adapter.restore_deque_emplace_history(cls.deque_emplace_registered)
        cls.priority_lessvoid_registered = cls.registered
        cls.priority_lessvoid_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.priority_lessvoid_original = cls.adapter.restore_original_gtests(cls.priority_lessvoid_registered,cls.priority_lessvoid_suffix)
        cls.registered = cls.adapter.restore_priority_lessvoid_history(cls.priority_lessvoid_registered)
        cls.priority_greatervoid_registered = cls.registered
        cls.priority_greatervoid_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.priority_greatervoid_original = cls.adapter.restore_original_gtests(cls.priority_greatervoid_registered,cls.priority_greatervoid_suffix)
        cls.registered = cls.adapter.restore_priority_greatervoid_history(cls.priority_greatervoid_registered)
        cls.priority_greater_registered = cls.registered
        cls.priority_greater_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.priority_greater_original = cls.adapter.restore_original_gtests(cls.priority_greater_registered,cls.priority_greater_suffix)
        cls.registered = cls.adapter.restore_priority_greater_history(cls.priority_greater_registered)
        cls.priority_alloc_registered = cls.registered
        cls.priority_alloc_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.priority_alloc_original = cls.adapter.restore_original_gtests(cls.priority_alloc_registered,cls.priority_alloc_suffix)
        cls.registered = cls.adapter.restore_priority_allocator_history(cls.priority_alloc_registered)
        cls.priority_ctor_registered = cls.registered
        cls.priority_ctor_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.priority_ctor_original = cls.adapter.restore_original_gtests(cls.priority_ctor_registered,cls.priority_ctor_suffix)
        cls.registered = cls.adapter.restore_priority_constructor_history(cls.priority_ctor_registered)
        cls.priority_value_registered = cls.registered
        cls.priority_value_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.priority_value_original = cls.adapter.restore_original_gtests(cls.priority_value_registered,cls.priority_value_suffix)
        cls.registered = cls.adapter.restore_priority_value_history(cls.priority_value_registered)
        cls.priority_registered = cls.registered
        cls.priority_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.priority_original = cls.adapter.restore_original_gtests(cls.priority_registered,cls.priority_suffix)
        cls.registered = cls.adapter.restore_priority_queue_history(cls.priority_registered)
        cls.definition_registered = cls.registered
        cls.definition_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.definition_original = cls.adapter.restore_original_gtests(cls.definition_registered, cls.definition_suffix)
        cls.registered = cls.adapter.restore_definition_fixture_history(cls.definition_registered)
        cls.deque_registered = cls.registered
        cls.deque_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_original = cls.adapter.restore_original_gtests(cls.deque_registered, cls.deque_suffix)
        cls.deque_manifest = json.loads((ROOT / 'utils/ci/r19-deque-gtests.json').read_text())
        assert hashlib.sha256(cls.deque_registered).hexdigest() == cls.adapter.R19_DEQUE_REGISTERED_SHA256
        assert hashlib.sha256(cls.deque_original).hexdigest() == cls.adapter.R19_DEQUE_MAINTAINED_SHA256
        first = cls.deque_manifest['new_gtest_names'][0].split('.')[1].encode()
        match, = re.finditer(rb'(?m)^TEST_F\(TranslateTest, ' + re.escape(first) + rb'\) \{', cls.deque_original)
        cls.deque_additions = cls.deque_original[match.start():]
        assert cls.deque_additions.count(b'TEST_F(') == 10
        cls.registered = cls.deque_original[:match.start()] + cls.deque_suffix
        cls.deque_adapter_registered = cls.registered
        cls.deque_adapter_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.deque_adapter_original = cls.adapter.restore_original_gtests(cls.deque_adapter_registered, cls.deque_adapter_suffix)
        cls.deque_adapter_manifest = json.loads((ROOT / 'utils/ci/r19-deque-adapter-gtests.json').read_text())
        assert hashlib.sha256(cls.deque_adapter_registered).hexdigest() == cls.adapter.R19_DEQUE_ADAPTER_REGISTERED_SHA256
        assert hashlib.sha256(cls.deque_adapter_original).hexdigest() == cls.adapter.R19_DEQUE_ADAPTER_MAINTAINED_SHA256
        first = cls.deque_adapter_manifest['new_gtest_names'][0].split('.')[1].encode()
        match, = re.finditer(rb'(?m)^TEST_F\(TranslateTest, ' + re.escape(first) + rb'\) \{', cls.deque_adapter_original)
        cls.deque_adapter_additions = cls.deque_adapter_original[match.start():]
        assert cls.deque_adapter_additions.count(b'TEST_F(') == 10
        cls.registered = cls.deque_adapter_original[:match.start()] + cls.deque_adapter_suffix
        cls.list_registered = cls.registered
        cls.list_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.list_original = cls.adapter.restore_original_gtests(cls.list_registered, cls.list_suffix)
        cls.list_manifest = json.loads((ROOT / 'utils/ci/r19-list-gtests.json').read_text())
        assert hashlib.sha256(cls.list_registered).hexdigest() == cls.adapter.R19_LIST_REGISTERED_SHA256
        assert hashlib.sha256(cls.list_original).hexdigest() == cls.adapter.R19_LIST_MAINTAINED_SHA256
        first = cls.list_manifest['new_gtest_names'][0].split('.')[1].encode()
        match, = re.finditer(rb'(?m)^TEST_F\(TranslateTest, ' + re.escape(first) + rb'\) \{', cls.list_original)
        cls.list_additions = cls.list_original[match.start():]
        assert cls.list_additions.count(b'TEST_F(') == 10
        cls.registered = cls.list_original[:match.start()] + cls.list_suffix
        cls.forward_list_registered = cls.registered
        cls.forward_list_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.forward_list_original = cls.adapter.restore_original_gtests(cls.forward_list_registered, cls.forward_list_suffix)
        cls.forward_list_manifest = json.loads((ROOT / 'utils/ci/r19-forward-list-gtests.json').read_text())
        assert hashlib.sha256(cls.forward_list_registered).hexdigest() == cls.adapter.R19_FORWARD_LIST_REGISTERED_SHA256
        assert hashlib.sha256(cls.forward_list_original).hexdigest() == cls.adapter.R19_FORWARD_LIST_MAINTAINED_SHA256
        first = cls.forward_list_manifest['new_gtest_names'][0].split('.')[1].encode()
        match, = re.finditer(rb'(?m)^TEST_F\(TranslateTest, ' + re.escape(first) + rb'\) \{', cls.forward_list_original)
        cls.forward_list_additions = cls.forward_list_original[match.start():]
        assert cls.forward_list_additions.count(b'TEST_F(') == 10
        cls.registered = cls.forward_list_original[:match.start()] + cls.forward_list_suffix
        cls.valarray_registered = cls.registered
        cls.valarray_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.valarray_original = cls.adapter.restore_original_gtests(cls.valarray_registered, cls.valarray_suffix)
        cls.valarray_manifest = json.loads((ROOT / 'utils/ci/r19-valarray-gtests.json').read_text())
        assert hashlib.sha256(cls.valarray_registered).hexdigest() == cls.adapter.R19_VALARRAY_REGISTERED_SHA256
        assert hashlib.sha256(cls.valarray_original).hexdigest() == cls.adapter.R19_VALARRAY_MAINTAINED_SHA256
        first = cls.valarray_manifest['new_gtest_names'][0].split('.')[1].encode()
        match, = re.finditer(rb'(?m)^TEST_F\(TranslateTest, ' + re.escape(first) + rb'\) \{', cls.valarray_original)
        cls.valarray_additions = cls.valarray_original[match.start():]
        assert cls.valarray_additions.count(b'TEST_F(') == 10
        cls.registered = cls.valarray_original[:match.start()] + cls.valarray_suffix
        cls.r19_registered = cls.registered
        cls.r19_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.r19_original = cls.adapter.restore_original_gtests(cls.r19_registered, cls.r19_suffix)
        cls.r19_manifest = json.loads((ROOT / 'utils/ci/r19-scoped-bitset-gtests.json').read_text())
        assert hashlib.sha256(cls.r19_registered).hexdigest() == cls.adapter.R19_POPCOUNT_REGISTERED_SHA256
        assert hashlib.sha256(cls.r19_original).hexdigest() == cls.adapter.R19_POPCOUNT_MAINTAINED_SHA256
        first = cls.r19_manifest['new_gtest_names'][0].split('.')[1].encode()
        match, = re.finditer(rb'(?m)^TEST_F\(TranslateTest, ' + re.escape(first) + rb'\) \{', cls.r19_original)
        cls.r19_additions = cls.r19_original[match.start():]
        assert cls.r19_additions.count(b'TEST_F(') == 6
        cls.registered = cls.r19_original[:match.start()] + cls.r19_suffix
        cls.previous48 = (ROOT / 'utils/ci/bind-forty-eight-formal-additions.cpp').read_bytes()
        cls.previous61 = (ROOT / 'utils/ci/bind-sixty-one-formal-additions.cpp').read_bytes()
        cls.previous71 = (ROOT / 'utils/ci/bind-seventy-one-formal-additions.cpp').read_bytes()
        cls.previous74 = (ROOT / 'utils/ci/bind-seventy-four-formal-additions.cpp').read_bytes()
        cls.previous77 = (ROOT / 'utils/ci/bind-seventy-seven-formal-additions.cpp').read_bytes()
        cls.previous84 = (ROOT / 'utils/ci/bind-eighty-four-formal-additions.cpp').read_bytes()
        cls.additions = (ROOT / 'utils/ci/stl-ninety-seven-formal-additions.cpp').read_bytes()
        cls.latest_registered = cls.registered
        cls.latest_suffix = (ROOT / 'utils/ci/stl-one-hundred-nine-formal-additions.cpp').read_bytes()
        cls.latest_twelve = (ROOT / 'utils/ci/bind-explicit-result-twelve-formal-additions.cpp').read_bytes()
        cls.latest_original = cls.adapter.restore_original_gtests(cls.latest_registered, cls.latest_suffix)
        cls.maintenance = json.loads((ROOT / 'utils/ci/stl-source-maintenance.json').read_text())
        cls.query_registered, cls.query_original = cls.latest_registered, cls.latest_original
        cls.query_additions = (ROOT / 'utils/ci/query-constructor-three-formal-additions.cpp').read_bytes()
        assert hashlib.sha256(cls.query_additions).hexdigest() == 'e9a94886790c6ad8987c21522a67f899953f167205f26155bb2d08b418553005'
        assert hashlib.sha256(cls.query_original).hexdigest() == cls.adapter.QUERY_CONSTRUCTOR_CHECKED_MAINTAINED_ORIGINAL_SHA256
        assert hashlib.sha256(cls.query_registered).hexdigest() == cls.adapter.QUERY_CONSTRUCTOR_CHECKED_REGISTERED_BIND109_SHA256
        assert cls.query_original.count(cls.query_additions) == 1
        assert cls.query_registered.count(cls.query_additions) == 1
        cls.latest_original = cls.query_original.replace(cls.query_additions, b'', 1)
        cls.latest_registered = cls.query_registered.replace(cls.query_additions, b'', 1)
        assert hashlib.sha256(cls.latest_original).hexdigest() == cls.maintenance['maintained_original_sha256']
        assert hashlib.sha256(cls.latest_registered).hexdigest() == cls.adapter.BIND109_REGISTERED_SOURCE_SHA256
        cls.previous_maintained_original = restore_previous_maintenance(
            cls.latest_original, cls.maintenance, cls.extractor)
        cls.registered = cls.previous_maintained_original + cls.additions
        cls.original = cls.adapter.restore_original_gtests(cls.registered, cls.additions)
        cls.current_registered, cls.current_original = cls.registered, cls.original
        fixed = b'extern "C" void* user_word_copy(void* destination, const void*, __SIZE_TYPE__ size) { auto* bytes=static_cast<unsigned char*>(destination); for(__SIZE_TYPE__ i=0;i<size;++i) bytes[i]=0; return destination; }'
        archived = b'extern "C" void* user_word_copy(void* destination, const void*, unsigned long size) { auto* bytes=static_cast<unsigned char*>(destination); for(unsigned long i=0;i<size;++i) bytes[i]=0; return destination; }'
        cls.target_size_helper_current, cls.target_size_helper_archived = fixed, archived
        assert cls.original.count(fixed) == 12
        cls.original = cls.original.replace(fixed, archived)
        assert hashlib.sha256(cls.original).hexdigest() == cls.adapter.ORIGINAL_SOURCE_SHA256
        cls.registered = cls.original + cls.additions
        assert hashlib.sha256(cls.registered).hexdigest() == cls.adapter.BIND97_REGISTERED_SOURCE_SHA256

    def test_restores_the_exact_original_7493_source(self):
        self.assertEqual(hashlib.sha256(self.original).hexdigest(), self.adapter.ORIGINAL_SOURCE_SHA256)
        self.assertEqual(self.original + self.additions, self.registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.original, self.additions), self.original)

    def test_original_extractor_and_124_selected_bodies_are_identical(self):
        manifest = json.loads((ROOT / 'utils/ci/cpp-pair-piecewise-formal-tests.json').read_text())
        selected = manifest['new'] + manifest['regression']
        self.assertEqual(len(selected), 124)
        expected, proof = self.extractor.extract(self.original, selected)
        restored = self.adapter.restore_original_gtests(self.registered, self.additions)
        actual, actual_proof = self.extractor.extract(restored, selected)
        self.assertEqual(actual, expected)
        self.assertEqual(actual_proof, proof)
        self.assertEqual(proof['original_test_names'], 7493)
        self.assertEqual(proof['selected_count'], 124)
        self.assertEqual((actual + self.additions).count(b'TEST_F('), 221)
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.registered, selected)

    def test_preserves_archived_four_test_replay(self):
        four = (ROOT / 'utils/ci/not-fn-pointer-four-formal-additions.cpp').read_bytes()
        self.assertTrue(self.additions.startswith(four + b'\n'))
        registered_four = self.original + four
        self.assertEqual(hashlib.sha256(registered_four).hexdigest(),
                         self.adapter.FOUR_REGISTERED_SOURCE_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(registered_four, four), self.original)

    def test_preserves_archived_five_test_replay(self):
        five = (ROOT / 'utils/ci/not-fn-pointer-five-formal-additions.cpp').read_bytes()
        self.assertTrue(self.additions.startswith(five + b'\n'))
        registered_five = self.original + five
        self.assertEqual(hashlib.sha256(registered_five).hexdigest(),
                         self.adapter.FIVE_REGISTERED_SOURCE_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(registered_five, five), self.original)

    def test_preserves_archived_six_test_replay(self):
        six = (ROOT / 'utils/ci/not-fn-pointer-six-formal-additions.cpp').read_bytes()
        self.assertTrue(self.additions.startswith(six + b'\n'))
        registered_six = self.original + six
        self.assertEqual(hashlib.sha256(registered_six).hexdigest(),
                         self.adapter.SIX_REGISTERED_SOURCE_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(registered_six, six), self.original)

    def test_preserves_archived_ten_test_replay(self):
        ten = (ROOT / 'utils/ci/not-fn-pointer-ten-formal-additions.cpp').read_bytes()
        self.assertTrue(self.additions.startswith(ten + b'\n'))
        self.assertEqual(hashlib.sha256(self.original + ten).hexdigest(), self.adapter.TEN_REGISTERED_SOURCE_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(self.original + ten, ten), self.original)

    def test_preserves_archived_twelve_test_replay(self):
        twelve = (ROOT / 'utils/ci/not-fn-pointer-twelve-formal-additions.cpp').read_bytes()
        self.assertTrue(self.additions.startswith(twelve))
        registered_twelve = self.original + twelve
        self.assertEqual(hashlib.sha256(registered_twelve).hexdigest(),
                         self.adapter.TWELVE_REGISTERED_SOURCE_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(registered_twelve, twelve), self.original)

    def test_preserves_archived_twenty_one_test_replay(self):
        twenty_one = (ROOT / 'utils/ci/bind-twenty-one-formal-additions.cpp').read_bytes()
        self.assertTrue(self.additions.startswith(twenty_one))
        self.assertEqual(hashlib.sha256(self.original + twenty_one).hexdigest(),
                         self.adapter.BIND21_REGISTERED_SOURCE_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(self.original + twenty_one, twenty_one), self.original)

    def test_bind_call_eleven_follow_the_exact_original_twenty_one_goldens(self):
        twenty_one = (ROOT / 'utils/ci/bind-twenty-one-formal-additions.cpp').read_bytes()
        eleven = (ROOT / 'utils/ci/bind-call-arguments-eleven-formal-additions.cpp').read_bytes()
        self.assertEqual(eleven.count(b'TEST_F('), 11)
        thirty_two = (ROOT / 'utils/ci/bind-thirty-two-formal-additions.cpp').read_bytes()
        self.assertEqual(twenty_one + eleven, thirty_two)
        self.assertTrue(self.additions.startswith(thirty_two))
        self.assertTrue(self.registered.startswith(self.original + thirty_two))

    def test_bind_nine_follow_the_exact_original_twelve_goldens(self):
        twelve = (ROOT / 'utils/ci/not-fn-pointer-twelve-formal-additions.cpp').read_bytes()
        bind_nine = (ROOT / 'utils/ci/bind-fully-bound-nine-formal-additions.cpp').read_bytes()
        self.assertEqual(bind_nine.count(b'TEST_F('), 9)
        twenty_one = (ROOT / 'utils/ci/bind-twenty-one-formal-additions.cpp').read_bytes()
        self.assertEqual(twelve + bind_nine, twenty_one)
        self.assertEqual(self.original + twelve + bind_nine, self.original + twenty_one)

    def test_preserves_archived_thirty_two_test_replay(self):
        thirty_two = (ROOT / 'utils/ci/bind-thirty-two-formal-additions.cpp').read_bytes()
        self.assertTrue(self.additions.startswith(thirty_two))
        self.assertEqual(hashlib.sha256(self.original + thirty_two).hexdigest(),
                         self.adapter.BIND32_REGISTERED_SOURCE_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(self.original + thirty_two, thirty_two), self.original)

    def test_zero_bound_eight_follow_the_exact_previous_thirty_two_goldens(self):
        thirty_two = (ROOT / 'utils/ci/bind-thirty-two-formal-additions.cpp').read_bytes()
        eight = (ROOT / 'utils/ci/bind-zero-bound-eight-formal-additions.cpp').read_bytes()
        self.assertEqual(eight.count(b'TEST_F('), 8)
        forty = (ROOT / 'utils/ci/bind-forty-formal-additions.cpp').read_bytes()
        self.assertEqual(thirty_two + eight, forty)
        self.assertEqual(self.original + self.additions, self.registered)

    def test_preserves_archived_forty_test_replay(self):
        forty = (ROOT / 'utils/ci/bind-forty-formal-additions.cpp').read_bytes()
        self.assertTrue(self.additions.startswith(forty))
        self.assertEqual(hashlib.sha256(self.original + forty).hexdigest(),
                         self.adapter.BIND40_REGISTERED_SOURCE_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(self.original + forty, forty), self.original)

    def test_expanded_bound_eight_follow_the_exact_previous_forty_goldens(self):
        forty = (ROOT / 'utils/ci/bind-forty-formal-additions.cpp').read_bytes()
        eight = (ROOT / 'utils/ci/bind-expanded-bound-eight-formal-additions.cpp').read_bytes()
        self.assertEqual(eight.count(b'TEST_F('), 8)
        self.assertEqual(forty + eight, self.previous48)
        self.assertEqual(self.original + self.additions, self.registered)

    def test_preserves_archived_forty_eight_test_replay(self):
        self.assertTrue(self.additions.startswith(self.previous48))
        self.assertEqual(hashlib.sha256(self.original + self.previous48).hexdigest(),
                         self.adapter.BIND48_REGISTERED_SOURCE_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.original + self.previous48, self.previous48), self.original)

    def test_placeholder_thirteen_extend_the_exact_previous_forty_eight(self):
        thirteen = (ROOT / 'utils/ci/bind-placeholder-thirteen-formal-additions.cpp').read_bytes()
        self.assertEqual(thirteen.count(b'TEST_F('), 13)
        self.assertEqual(self.previous48 + thirteen, self.previous61)
        self.assertEqual(hashlib.sha256(self.original + self.previous61).hexdigest(),
                         self.adapter.BIND61_REGISTERED_SOURCE_SHA256)
        self.assertEqual(self.original + self.additions, self.registered)

    def test_preserves_archived_sixty_one_and_appends_exact_nested_ten(self):
        ten = (ROOT / 'utils/ci/bind-nested-ten-formal-additions.cpp').read_bytes()
        self.assertEqual(self.previous61 + ten, self.previous71)
        self.assertEqual(ten.count(b'TEST_F('), 10)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.original + self.previous61, self.previous61), self.original)
        self.assertEqual(hashlib.sha256(self.original + self.previous71).hexdigest(),
                         self.adapter.BIND71_REGISTERED_SOURCE_SHA256)

    def test_preserves_seventy_one_and_appends_exact_owned_three(self):
        three = (ROOT / 'utils/ci/bind-owned-three-formal-additions.cpp').read_bytes()
        self.assertEqual(self.previous71 + three, self.previous74)
        self.assertEqual(three.count(b'TEST_F('), 3)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.original + self.previous71, self.previous71), self.original)
        self.assertEqual(hashlib.sha256(self.original + self.previous74).hexdigest(),
                         self.adapter.BIND74_REGISTERED_SOURCE_SHA256)

    def test_preserves_seventy_four_and_appends_exact_borrowed_three(self):
        three = (ROOT / 'utils/ci/bind-reference-three-formal-additions.cpp').read_bytes()
        self.assertEqual(self.previous74 + three, self.previous77)
        self.assertEqual(three.count(b'TEST_F('), 3)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.original + self.previous74, self.previous74), self.original)
        self.assertEqual(hashlib.sha256(self.original + self.previous77).hexdigest(),
                         self.adapter.BIND77_REGISTERED_SOURCE_SHA256)

    def test_preserves_seventy_seven_and_appends_exact_standard_seven(self):
        seven = (ROOT / 'utils/ci/bind-standard-seven-formal-additions.cpp').read_bytes()
        self.assertEqual(self.previous77 + seven, self.previous84)
        self.assertEqual(seven.count(b'TEST_F('), 7)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.original + self.previous77, self.previous77), self.original)
        self.assertEqual(hashlib.sha256(self.original + self.previous84).hexdigest(),
                         self.adapter.BIND84_REGISTERED_SOURCE_SHA256)

    def test_preserves_eighty_four_and_appends_exact_member_thirteen(self):
        member = (ROOT / 'utils/ci/bind-member-thirteen-formal-additions.cpp').read_bytes()
        self.assertEqual(self.previous84 + member, self.additions)
        self.assertEqual(member.count(b'TEST_F('), 13)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.original + self.previous84, self.previous84), self.original)
        self.assertEqual(hashlib.sha256(self.registered).hexdigest(),
                         self.adapter.BIND97_REGISTERED_SOURCE_SHA256)

    def test_rejects_mismatched_registered_suffix_versions(self):
        suffixes = [(ROOT / ('utils/ci/not-fn-pointer-' + version + '-formal-additions.cpp')).read_bytes()
                    for version in ['four', 'five', 'six', 'ten', 'eleven', 'twelve']] + [
                        (ROOT / 'utils/ci/bind-twenty-one-formal-additions.cpp').read_bytes(),
                        (ROOT / 'utils/ci/bind-thirty-two-formal-additions.cpp').read_bytes(),
                        (ROOT / 'utils/ci/bind-forty-formal-additions.cpp').read_bytes(),
                        self.previous48, self.previous61, self.previous71, self.previous74, self.previous77, self.previous84, self.additions]
        for source_suffix in suffixes:
            for supplied_suffix in suffixes:
                with self.subTest(source=hashlib.sha256(source_suffix).hexdigest(),
                                  supplied=hashlib.sha256(supplied_suffix).hexdigest()):
                    source = self.original + source_suffix
                    if source_suffix == supplied_suffix:
                        self.assertEqual(self.adapter.restore_original_gtests(source, supplied_suffix), self.original)
                    else:
                        with self.assertRaises(AssertionError):
                            self.adapter.restore_original_gtests(source, supplied_suffix)

    def test_rejects_changed_original_source(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(b' ' + self.original[1:] + self.additions, self.additions)

    def test_rejects_changed_golden_body(self):
        changed = self.additions.replace(b'TEST_F(', b'TEST_X(', 1)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.original + changed, self.additions)

    def test_rejects_truncated_registration(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.registered[:-1], self.additions)

    def test_rejects_duplicated_registration(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.registered + self.additions, self.additions)

    def test_rejects_mutated_reference_additions(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.registered, self.additions[:-1])


    def test_current_target_size_maintenance_has_exact_source_and_suffix(self):
        self.assertEqual(hashlib.sha256(self.current_registered).hexdigest(),
                         self.adapter.WINDOWS64_MAINTAINED_BIND97_SHA256)
        self.assertEqual(hashlib.sha256(self.current_original).hexdigest(),
                         self.adapter.WINDOWS64_MAINTAINED_ORIGINAL_SHA256)
        self.assertEqual(self.current_original + self.additions, self.current_registered)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.current_registered, self.additions), self.current_original)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.current_original, self.additions), self.current_original)

    def test_current_maintenance_preserves_124_cases_and_exact_target_size_repair(self):
        manifest = json.loads((ROOT / 'utils/ci/cpp-pair-piecewise-formal-tests.json').read_text())
        selected = manifest['new'] + manifest['regression']
        import re
        pattern = re.compile(rb'(?m)^TEST_F\(\s*(\w+)\s*,\s*(\w+)\s*\)\s*\{')
        def bodies(source):
            matches = list(pattern.finditer(source))
            self.assertEqual(len(matches), 7493)
            result = {}
            for match in matches:
                name = match[1].decode() + '.' + match[2].decode()
                if name in selected:
                    end = self.extractor.body_end(source, match.end() - 1)
                    result[name] = source[match.start():end]
            self.assertEqual(set(result), set(selected))
            self.assertEqual(len(result), 124)
            return result
        current, archived = bodies(self.current_original), bodies(self.original)
        changed = {name for name in current if current[name] != archived[name]}
        owner = 'TranslateTest.CoreV2StringHashAdaptersRejectSelectedSourcesAndConversions'
        self.assertEqual(changed, {owner})
        self.assertEqual(archived[owner].count(self.target_size_helper_archived), 12)
        self.assertEqual(current[owner].count(self.target_size_helper_current), 12)
        self.assertEqual(current[owner], archived[owner].replace(
            self.target_size_helper_archived, self.target_size_helper_current))

    def test_current_maintenance_rejects_changed_source_and_mismatched_suffixes(self):
        sources = [self.current_registered[:-1], self.current_registered + self.additions,
                   b' ' + self.current_registered[1:],
                   self.current_registered.replace(b'__SIZE_TYPE__ size', b'unsigned long size', 1)]
        for source in sources:
            with self.subTest(source=hashlib.sha256(source).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(source, self.additions)
        for suffix in [self.previous48, self.previous61, self.previous71,
                       self.previous74, self.previous77, self.previous84, self.additions[:-1]]:
            with self.subTest(suffix=hashlib.sha256(suffix).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(self.current_registered, suffix)


    def test_latest109_preserves_exact97_and_twelve_executed_bodies(self):
        self.assertEqual(self.additions + self.latest_twelve, self.latest_suffix)
        self.assertEqual(self.latest_twelve.count(b'TEST_F('), 12)
        self.assertEqual(self.latest_suffix.count(b'TEST_F('), 109)
        self.assertEqual(self.latest_original + self.latest_suffix, self.latest_registered)
        self.assertEqual(hashlib.sha256(self.latest_registered).hexdigest(),
                         self.adapter.BIND109_REGISTERED_SOURCE_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.latest_registered, self.latest_suffix), self.latest_original)

    def test_latest_maintenance_is_exactly_eighteen_programs_in_five_owners(self):
        self.assertEqual(self.maintenance['programs'], 18)
        self.assertEqual(len(self.maintenance['test_owners']), 5)
        self.assertEqual(sum(len(row['programs']) for row in self.maintenance['test_owners']), 18)
        self.assertEqual(hashlib.sha256(self.previous_maintained_original).hexdigest(),
                         self.adapter.WINDOWS64_MAINTAINED_ORIGINAL_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.latest_original, self.latest_suffix), self.latest_original)
        latest97 = self.latest_original + self.additions
        self.assertEqual(hashlib.sha256(latest97).hexdigest(), self.adapter.FIXTURE_MAINTAINED_BIND97_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(latest97, self.additions), self.latest_original)

    def test_latest_twelve_source_and_body_hashes_match_the_actual_execution_contract(self):
        mapping = json.loads((ROOT / 'utils/ci/bind-explicit-result-formal-tests.json').read_text())
        cases = mapping['cases']
        self.assertEqual(len(cases), 12)
        self.assertEqual(sum(row['expected'] == 'accept' for row in cases), 7)
        matches = list(re.finditer(rb'(?m)^TEST_F\(TranslateTest, (\w+)\) \{', self.latest_twelve))
        self.assertEqual(len(matches), 12)
        for match, case in zip(matches, cases):
            self.assertEqual('TranslateTest.' + match[1].decode(), case['formal_test_name'])
            end = self.extractor.body_end(self.latest_twelve, match.end()-1)
            body = self.latest_twelve[match.start():end+1]
            self.assertEqual(hashlib.sha256(body).hexdigest(), case['gtest_body_sha256'])
            begin = body.index(b'R"result_bind(') + len(b'R"result_bind(')
            finish = body.index(b')result_bind"', begin)
            self.assertEqual(hashlib.sha256(body[begin:finish]).hexdigest(), case['source_sha256'])

    def test_latest109_rejects_modified_source_and_mismatched_suffixes(self):
        sources = [self.latest_registered[:-1], self.latest_registered + self.latest_twelve,
                   b' ' + self.latest_registered[1:], self.latest_registered + b' ']
        for source in sources:
            with self.subTest(source=hashlib.sha256(source).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(source, self.latest_suffix)
        for suffix in [self.additions, self.previous84, self.latest_twelve, self.latest_suffix[:-1]]:
            with self.subTest(suffix=hashlib.sha256(suffix).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(self.latest_registered, suffix)


    def test_query_registry_restores_the_exact_new_source_and_keeps_all_history(self):
        self.assertEqual(self.query_original + self.latest_suffix, self.query_registered)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.query_registered, self.latest_suffix), self.query_original)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.query_original, self.latest_suffix), self.query_original)
        self.assertEqual(self.query_original, self.latest_original + self.query_additions)
        self.assertEqual(self.query_additions.count(b'TEST_F('), 3)

    def test_query_registry_extracts_all_three_permanent_guards(self):
        selected = ['TranslateTest.' + name for name in [
            'CoreV2QueryOnlyConstructorDeclarationsRunAtBothOptimizations',
            'CoreV2QueryOnlyConstructorDeclarationsRequireRuntimeDefinitions',
            'CoreV2QueryOnlyConstructorDeclarationsKeepDefaultSourceChecks']]
        generated, proof = self.extractor.extract(self.query_original, selected)
        self.assertEqual(proof['original_test_names'], 7496)
        self.assertEqual(proof['selected_count'], 3)
        self.assertEqual(generated.count(b'TEST_F('), 3)
        self.assertEqual(set(proof['selected_original_test_bodies']), set(selected))

    def test_query_registry_preserves_all_124_historical_selected_bodies(self):
        manifest = json.loads((ROOT / 'utils/ci/cpp-pair-piecewise-formal-tests.json').read_text())
        selected = manifest['new'] + manifest['regression']
        _, old = self.extractor.extract(self.latest_original, selected)
        _, current = self.extractor.extract(self.query_original, selected)
        self.assertEqual(old['original_test_names'], 7493)
        self.assertEqual(current['original_test_names'], 7496)
        self.assertEqual(old['selected_count'], 124)
        self.assertEqual(current['selected_count'], 124)
        self.assertEqual(old['selected_original_test_bodies'], current['selected_original_test_bodies'])

    def test_query_registry_rejects_modified_source_and_unknown_owner(self):
        selected = ['TranslateTest.CoreV2QueryOnlyConstructorDeclarationsRunAtBothOptimizations']
        for source in [self.query_original + b'\n',
                       self.query_original.replace(b'TEST_F(', b'NOT_TEST_F(', 1),
                       self.query_original.replace(b'return 0;', b'return 1;', 1)]:
            with self.subTest(source=hashlib.sha256(source).hexdigest()):
                self.assertNotEqual(source, self.query_original)
                with self.assertRaises(AssertionError):
                    self.extractor.extract(source, selected)
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.query_original, selected + ['TranslateTest.UnknownQueryOwner'])


    def test_r19_registry_keeps_exact_history_and_six_new_bodies(self):
        expected = ['TranslateTest.' + name for name in [
            'CoreV2ScopedAllocatorIntRunAtBothOptimizations',
            'CoreV2Bitset70RunAtBothOptimizations',
            'CoreV2ScopedAllocatorOwnedConstructorRejected',
            'CoreV2BitsetOwnedCountRejected',
            'CoreV2BitsetOwnedPopcountDeclarationRejected',
            'CoreV2BitsetOwnedPopcountMacroRejected']]
        self.assertEqual(self.r19_manifest['new_gtest_names'], expected)
        generated, proof = self.extractor.extract(self.r19_original, expected)
        self.assertEqual(proof['original_test_names'], 7502)
        self.assertEqual(proof['selected_count'], 6)
        self.assertEqual(generated.count(b'TEST_F('), 6)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.r19_registered, self.r19_suffix), self.r19_original)
        manifest = json.loads((ROOT / 'utils/ci/cpp-pair-piecewise-formal-tests.json').read_text())
        selected = manifest['new'] + manifest['regression']
        _, old = self.extractor.extract(self.query_original, selected)
        _, current = self.extractor.extract(self.r19_original, selected)
        self.assertEqual(old['original_test_names'], 7496)
        self.assertEqual(current['original_test_names'], 7502)
        self.assertEqual(old['selected_original_test_bodies'], current['selected_original_test_bodies'])
        first_extra = self.r19_manifest['new_gtest_names'][4].split('.')[1].encode()
        match, = re.finditer(rb'(?m)^TEST_F\(TranslateTest, ' + re.escape(first_extra) + rb'\) \{', self.r19_original)
        previous_r19 = self.r19_original[:match.start()]
        self.assertEqual(hashlib.sha256(previous_r19).hexdigest(), self.adapter.R19_SCOPED_BITSET_MAINTAINED_SHA256)
        self.assertEqual(self.adapter.restore_original_gtests(previous_r19 + self.r19_suffix, self.r19_suffix), previous_r19)
        _, previous = self.extractor.extract(previous_r19, expected[:4])
        self.assertEqual(previous['original_test_names'], 7500)
        _, current_four = self.extractor.extract(self.r19_original, expected[:4])
        self.assertEqual(previous['selected_original_test_bodies'], current_four['selected_original_test_bodies'])

    def test_r19_tests_keep_actual_programs_optimization_loops_and_check_mode(self):
        selected = [row for row in self.r19_manifest['source_cases']
                    if row['kind'] in ['runtime', 'source-body-guard']]
        self.assertEqual(len(selected), 6)
        for row in selected:
            with self.subTest(name=row['name']):
                program = row['source'].encode()
                self.assertEqual(hashlib.sha256(program).hexdigest(), row['source_sha256'])
                self.assertEqual(self.r19_additions.count(program), 1)
        self.assertEqual(self.r19_additions.count(b'compileGenerated('), 2)
        self.assertEqual(self.r19_additions.count(b'{"-O0", "-O2"}'), 2)
        self.assertEqual(self.r19_additions.count(b'"--check"'), 4)

    def test_r19_registry_rejects_changed_bodies_counts_and_suffixes(self):
        for source, suffix in [
                (self.r19_registered + b' ', self.r19_suffix),
                (self.r19_registered[:-1], self.r19_suffix),
                (self.r19_registered + self.r19_suffix, self.r19_suffix),
                (self.r19_registered, self.r19_suffix + b' ')]:
            with self.subTest(source=hashlib.sha256(source).hexdigest(), suffix=hashlib.sha256(suffix).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(source, suffix)
        selected = self.r19_manifest['new_gtest_names']
        for source in [self.r19_original + b' ',
                       self.r19_original.replace(b'TEST_F(', b'NOT_TEST_F(', 1),
                       self.r19_original.replace(b'return 0;', b'return 1;', 1)]:
            with self.subTest(source=hashlib.sha256(source).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.extractor.extract(source, selected)
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.r19_original, selected + ['TranslateTest.UnknownR19Owner'])



    def test_valarray_registry_preserves_all_previous_r19_bodies(self):
        selected = self.valarray_manifest['new_gtest_names']
        generated, proof = self.extractor.extract(self.valarray_original, selected)
        self.assertEqual(proof['original_test_names'], 7512)
        self.assertEqual(generated.count(b'TEST_F('), 10)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.valarray_registered, self.valarray_suffix), self.valarray_original)
        self.assertEqual(self.r19_registered,
                         self.valarray_original[:-len(self.valarray_additions)] + self.valarray_suffix)

    def test_valarray_tests_keep_the_exact_native_programs_and_all_guards(self):
        cases = self.valarray_manifest['source_cases']
        self.assertEqual(len(cases), 10)
        for case in cases:
            with self.subTest(case=case['name']):
                source = case['source'].encode()
                self.assertEqual(hashlib.sha256(source).hexdigest(), case['source_sha256'])
                self.assertEqual(self.valarray_additions.count(source), 1)
        self.assertEqual(self.valarray_additions.count(b'compileGenerated('), 6)
        self.assertEqual(self.valarray_additions.count(b'{"-O0", "-O2"}'), 6)
        self.assertEqual(self.valarray_additions.count(b'"--check"'), 4)

    def test_valarray_registry_rejects_changed_bodies_and_suffixes(self):
        for source, suffix in [
                (self.valarray_registered + b' ', self.valarray_suffix),
                (self.valarray_registered[:-1], self.valarray_suffix),
                (self.valarray_registered + self.valarray_suffix, self.valarray_suffix),
                (self.valarray_registered, self.valarray_suffix + b' ')]:
            with self.subTest(size=len(source)):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(source, suffix)
        for source in [self.valarray_original + b' ',
                       self.valarray_original.replace(b'TEST_F(', b'NOT_TEST_F(', 1),
                       self.valarray_original.replace(b'EXPECT_EQ(', b'EXPECT_NE(', 1)]:
            with self.assertRaises(AssertionError):
                self.extractor.extract(source, self.valarray_manifest['new_gtest_names'])



    def test_forward_list_registry_preserves_all_previous_r19_bodies(self):
        selected = self.forward_list_manifest['new_gtest_names']
        generated, proof = self.extractor.extract(self.forward_list_original, selected)
        self.assertEqual(proof['original_test_names'], 7522)
        self.assertEqual(generated.count(b'TEST_F('), 10)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.forward_list_registered, self.forward_list_suffix), self.forward_list_original)
        self.assertEqual(self.valarray_registered,
                         self.forward_list_original[:-len(self.forward_list_additions)] + self.forward_list_suffix)

    def test_forward_list_tests_keep_the_exact_native_programs_and_all_guards(self):
        cases = self.forward_list_manifest['source_cases']
        self.assertEqual(len(cases), 10)
        for case in cases:
            with self.subTest(case=case['name']):
                source = case['source'].encode()
                self.assertEqual(hashlib.sha256(source).hexdigest(), case['source_sha256'])
                self.assertEqual(self.forward_list_additions.count(source), 1)
        self.assertEqual(self.forward_list_additions.count(b'compileGenerated('), 6)
        self.assertEqual(self.forward_list_additions.count(b'{"-O0", "-O2"}'), 6)
        self.assertEqual(self.forward_list_additions.count(b'"--check"'), 4)

    def test_forward_list_registry_rejects_changed_bodies_and_suffixes(self):
        for source, suffix in [
                (self.forward_list_registered + b' ', self.forward_list_suffix),
                (self.forward_list_registered[:-1], self.forward_list_suffix),
                (self.forward_list_registered + self.forward_list_suffix, self.forward_list_suffix),
                (self.forward_list_registered, self.forward_list_suffix + b' ')]:
            with self.subTest(size=len(source)):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(source, suffix)
        for source in [self.forward_list_original + b' ',
                       self.forward_list_original.replace(b'TEST_F(', b'NOT_TEST_F(', 1),
                       self.forward_list_original.replace(b'EXPECT_EQ(', b'EXPECT_NE(', 1)]:
            with self.assertRaises(AssertionError):
                self.extractor.extract(source, self.forward_list_manifest['new_gtest_names'])



    def test_list_registry_preserves_all_previous_r19_bodies(self):
        selected = self.list_manifest['new_gtest_names']
        generated, proof = self.extractor.extract(self.list_original, selected)
        self.assertEqual(proof['original_test_names'], 7532)
        self.assertEqual(generated.count(b'TEST_F('), 10)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.list_registered, self.list_suffix), self.list_original)
        self.assertEqual(self.forward_list_registered,
                         self.list_original[:-len(self.list_additions)] + self.list_suffix)

    def test_list_tests_keep_the_exact_native_programs_and_all_guards(self):
        cases = self.list_manifest['source_cases']
        self.assertEqual(len(cases), 10)
        for case in cases:
            with self.subTest(case=case['name']):
                source = case['source'].encode()
                self.assertEqual(hashlib.sha256(source).hexdigest(), case['source_sha256'])
                self.assertEqual(self.list_additions.count(source), 1)
        self.assertEqual(self.list_additions.count(b'compileGenerated('), 6)
        self.assertEqual(self.list_additions.count(b'{"-O0", "-O2"}'), 6)
        self.assertEqual(self.list_additions.count(b'"--check"'), 4)

    def test_list_registry_rejects_changed_bodies_and_suffixes(self):
        for source, suffix in [
                (self.list_registered + b' ', self.list_suffix),
                (self.list_registered[:-1], self.list_suffix),
                (self.list_registered + self.list_suffix, self.list_suffix),
                (self.list_registered, self.list_suffix + b' ')]:
            with self.subTest(size=len(source)):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(source, suffix)
        for source in [self.list_original + b' ',
                       self.list_original.replace(b'TEST_F(', b'NOT_TEST_F(', 1),
                       self.list_original.replace(b'EXPECT_EQ(', b'EXPECT_NE(', 1)]:
            with self.assertRaises(AssertionError):
                self.extractor.extract(source, self.list_manifest['new_gtest_names'])



    def test_deque_adapter_registry_preserves_all_previous_r19_bodies(self):
        selected = self.deque_adapter_manifest['new_gtest_names']
        generated, proof = self.extractor.extract(self.deque_adapter_original, selected)
        self.assertEqual(proof['original_test_names'], 7542)
        self.assertEqual(generated.count(b'TEST_F('), 10)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.deque_adapter_registered, self.deque_adapter_suffix), self.deque_adapter_original)
        self.assertEqual(self.list_registered,
                         self.deque_adapter_original[:-len(self.deque_adapter_additions)] + self.deque_adapter_suffix)

    def test_deque_adapter_tests_keep_the_exact_native_programs_and_all_guards(self):
        cases = self.deque_adapter_manifest['source_cases']
        self.assertEqual(len(cases), 10)
        for case in cases:
            with self.subTest(case=case['name']):
                source = case['source'].encode()
                self.assertEqual(hashlib.sha256(source).hexdigest(), case['source_sha256'])
                self.assertEqual(self.deque_adapter_additions.count(source), 1)
        self.assertEqual(self.deque_adapter_additions.count(b'compileGenerated('), 6)
        self.assertEqual(self.deque_adapter_additions.count(b'{"-O0", "-O2"}'), 6)
        self.assertEqual(self.deque_adapter_additions.count(b'"--check"'), 4)

    def test_deque_adapter_registry_rejects_changed_bodies_and_suffixes(self):
        for source, suffix in [
                (self.deque_adapter_registered + b' ', self.deque_adapter_suffix),
                (self.deque_adapter_registered[:-1], self.deque_adapter_suffix),
                (self.deque_adapter_registered + self.deque_adapter_suffix, self.deque_adapter_suffix),
                (self.deque_adapter_registered, self.deque_adapter_suffix + b' ')]:
            with self.subTest(size=len(source)):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(source, suffix)
        for source in [self.deque_adapter_original + b' ',
                       self.deque_adapter_original.replace(b'TEST_F(', b'NOT_TEST_F(', 1),
                       self.deque_adapter_original.replace(b'EXPECT_EQ(', b'EXPECT_NE(', 1)]:
            with self.assertRaises(AssertionError):
                self.extractor.extract(source, self.deque_adapter_manifest['new_gtest_names'])



    def test_deque_registry_preserves_all_previous_r19_bodies(self):
        selected = self.deque_manifest['new_gtest_names']
        generated, proof = self.extractor.extract(self.deque_original, selected)
        self.assertEqual(proof['original_test_names'], 7552)
        self.assertEqual(generated.count(b'TEST_F('), 10)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.deque_registered, self.deque_suffix), self.deque_original)
        self.assertEqual(self.deque_adapter_registered,
                         self.deque_original[:-len(self.deque_additions)] + self.deque_suffix)

    def test_deque_tests_keep_the_exact_native_programs_and_all_guards(self):
        cases = self.deque_manifest['source_cases']
        self.assertEqual(len(cases), 10)
        for case in cases:
            with self.subTest(case=case['name']):
                source = case['source'].encode()
                self.assertEqual(hashlib.sha256(source).hexdigest(), case['source_sha256'])
                self.assertEqual(self.deque_additions.count(source), 1)
        self.assertEqual(self.deque_additions.count(b'compileGenerated('), 6)
        self.assertEqual(self.deque_additions.count(b'{"-O0", "-O2"}'), 6)
        self.assertEqual(self.deque_additions.count(b'"--check"'), 4)

    def test_deque_registry_rejects_changed_bodies_and_suffixes(self):
        for source, suffix in [
                (self.deque_registered + b' ', self.deque_suffix),
                (self.deque_registered[:-1], self.deque_suffix),
                (self.deque_registered + self.deque_suffix, self.deque_suffix),
                (self.deque_registered, self.deque_suffix + b' ')]:
            with self.subTest(size=len(source)):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(source, suffix)
        for source in [self.deque_original + b' ',
                       self.deque_original.replace(b'TEST_F(', b'NOT_TEST_F(', 1),
                       self.deque_original.replace(b'EXPECT_EQ(', b'EXPECT_NE(', 1)]:
            with self.assertRaises(AssertionError):
                self.extractor.extract(source, self.deque_manifest['new_gtest_names'])

    def test_selected_definition_fixture_keeps_exact_current_and_archived_registries(self):
        self.assertEqual(self.definition_original + self.definition_suffix, self.definition_registered)
        self.assertEqual(self.adapter.restore_original_gtests(
            self.definition_original, self.definition_suffix), self.definition_original)
        self.assertEqual(self.adapter.restore_definition_fixture_history(self.definition_registered), self.deque_registered)
        self.assertEqual(self.adapter.restore_definition_fixture_history(self.definition_original), self.deque_original)
        selected = ['TranslateTest.CoreV2QueryOnlyConstructorDeclarationsRunAtBothOptimizations']
        generated, proof = self.extractor.extract(self.definition_original, selected)
        self.assertEqual(proof['original_test_names'], 7552)
        self.assertEqual(proof['selected_count'], 1)
        self.assertIn(b'C::C(int) noexcept {}', generated)
        self.assertIn(b'static_assert(__is_constructible(C, int));', generated)
        self.assertFalse(proof['selected_bodies_modified'])

    def test_selected_definition_fixture_rejects_changed_current_registry_bytes(self):
        for altered in [self.definition_registered + b' ',
                        self.definition_registered.replace(b'C::C(int) noexcept {}', b'C::C(int) noexcept { }', 1),
                        self.definition_registered + self.definition_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered, self.definition_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_definition_fixture_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.definition_registered, self.definition_suffix + b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.definition_original + b' ',
                ['TranslateTest.CoreV2QueryOnlyConstructorDeclarationsRunAtBothOptimizations'])

    def test_priority_queue_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.priority_original+self.priority_suffix,self.priority_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.priority_original,self.priority_suffix),self.priority_original)
        self.assertEqual(self.adapter.restore_priority_queue_history(self.priority_registered),self.definition_registered)
        self.assertEqual(self.adapter.restore_priority_queue_history(self.priority_original),self.definition_original)
        selected = ['TranslateTest.CoreV2PriorityQueueIntEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntExtremesRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntAliasedGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntInterleavedRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntAllocationReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntArgumentEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueOwnedPushRejected', 'TranslateTest.CoreV2PriorityQueueOwnedTopMacroRejected', 'TranslateTest.CoreV2PriorityQueueOwnedComparatorFieldMacroRejected', 'TranslateTest.CoreV2PriorityQueueOwnedEmptyRejected']
        generated,proof = self.extractor.extract(self.priority_original,selected)
        self.assertEqual(proof['original_test_names'],7562)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7552)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'q.push(q.top())',generated)
        self.assertIn(b'*armed=19',generated)

    def test_priority_queue_rejects_modified_current_source_and_suffix(self):
        for altered in [self.priority_registered+b' ',
                        self.priority_registered.replace(b'q.push(q.top())',b'q.push(11)',1),
                        self.priority_registered+self.priority_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.priority_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_priority_queue_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.priority_registered,self.priority_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.priority_original+b' ',['TranslateTest.CoreV2PriorityQueueIntEmptyRunAtBothOptimizations'])

    def test_priority_value_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.priority_value_original+self.priority_value_suffix,self.priority_value_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.priority_value_original,self.priority_value_suffix),self.priority_value_original)
        self.assertEqual(self.adapter.restore_priority_value_history(self.priority_value_registered),self.priority_registered)
        self.assertEqual(self.adapter.restore_priority_value_history(self.priority_value_original),self.priority_original)
        selected = ['TranslateTest.CoreV2PriorityQueueIntCopyConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntCopyAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntMoveConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntMoveAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntSwapIdentitiesRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntEmplaceGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueOwnedCopyConstructorRejected', 'TranslateTest.CoreV2PriorityQueueOwnedCopyAssignmentRejected', 'TranslateTest.CoreV2PriorityQueueOwnedSwapRejected', 'TranslateTest.CoreV2PriorityQueueOwnedEmplaceMacroRejected']
        generated,proof = self.extractor.extract(self.priority_value_original,selected)
        self.assertEqual(proof['original_test_names'],7572)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7562)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'q.emplace(q.top())',generated)
        self.assertIn(b'other=other',generated)

    def test_priority_value_rejects_modified_current_source_and_suffix(self):
        for altered in [self.priority_value_registered+b' ',
                        self.priority_value_registered.replace(b'q.emplace(q.top())',b'q.push(11)',1),
                        self.priority_value_registered+self.priority_value_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.priority_value_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_priority_value_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.priority_value_registered,self.priority_value_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.priority_value_original+b' ',['TranslateTest.CoreV2PriorityQueueIntCopyConstructionRunAtBothOptimizations'])

    def test_priority_constructor_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.priority_ctor_original+self.priority_ctor_suffix,self.priority_ctor_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.priority_ctor_original,self.priority_ctor_suffix),self.priority_ctor_original)
        self.assertEqual(self.adapter.restore_priority_constructor_history(self.priority_ctor_registered),self.priority_value_registered)
        self.assertEqual(self.adapter.restore_priority_constructor_history(self.priority_ctor_original),self.priority_value_original)
        selected = ['TranslateTest.CoreV2PriorityQueueIntComparatorConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntCopyVectorConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntMoveVectorConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntPointerRangeConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntRangeCopyPrefixRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntRangeMovePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueOwnedComparatorConstructorRejected', 'TranslateTest.CoreV2PriorityQueueOwnedCopyVectorConstructorRejected', 'TranslateTest.CoreV2PriorityQueueOwnedMakeHeapRejected', 'TranslateTest.CoreV2PriorityQueueConstructorOwnedLengthErrorRejected']
        generated,proof = self.extractor.extract(self.priority_ctor_original,selected)
        self.assertEqual(proof['original_test_names'],7582)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7572)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'std::priority_queue<int> q(compare',generated)
        self.assertIn(b'std::move(values)',generated)

    def test_priority_constructor_rejects_modified_current_source_and_suffix(self):
        for altered in [self.priority_ctor_registered+b' ',
                        self.priority_ctor_registered.replace(b'std::priority_queue<int> q(compare',b'q.push(11)',1),
                        self.priority_ctor_registered+self.priority_ctor_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.priority_ctor_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_priority_constructor_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.priority_ctor_registered,self.priority_ctor_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.priority_ctor_original+b' ',['TranslateTest.CoreV2PriorityQueueIntComparatorConstructionRunAtBothOptimizations'])

    def test_priority_allocator_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.priority_alloc_original+self.priority_alloc_suffix,self.priority_alloc_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.priority_alloc_original,self.priority_alloc_suffix),self.priority_alloc_original)
        self.assertEqual(self.adapter.restore_priority_allocator_history(self.priority_alloc_registered),self.priority_ctor_registered)
        self.assertEqual(self.adapter.restore_priority_allocator_history(self.priority_alloc_original),self.priority_ctor_original)
        selected = ['TranslateTest.CoreV2PriorityQueueIntAllocatorEmptyComparatorRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntAllocatorCopyVectorRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntAllocatorMoveVectorRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntAllocatorCopyMoveQueueRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntAllocatorPointerRangeRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueIntAllocatorRangeCopyMovePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueOwnedAllocatorConstructorRejected', 'TranslateTest.CoreV2PriorityQueueAllocatorOwnedVectorCopyConstructorRejected', 'TranslateTest.CoreV2PriorityQueueAllocatorOwnedMakeHeapRejected', 'TranslateTest.CoreV2PriorityQueueAllocatorOwnedLengthErrorRejected']
        generated,proof = self.extractor.extract(self.priority_alloc_original,selected)
        self.assertEqual(proof['original_test_names'],7592)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7582)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'std::allocator<int> alloc',generated)
        self.assertIn(b'std::move(prefix)',generated)

    def test_priority_allocator_rejects_modified_current_source_and_suffix(self):
        for altered in [self.priority_alloc_registered+b' ',
                        self.priority_alloc_registered.replace(b'std::allocator<int> alloc',b'q.push(11)',1),
                        self.priority_alloc_registered+self.priority_alloc_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.priority_alloc_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_priority_allocator_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.priority_alloc_registered,self.priority_alloc_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.priority_alloc_original+b' ',['TranslateTest.CoreV2PriorityQueueIntAllocatorEmptyComparatorRunAtBothOptimizations'])

    def test_priority_greater_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.priority_greater_original+self.priority_greater_suffix,self.priority_greater_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.priority_greater_original,self.priority_greater_suffix),self.priority_greater_original)
        self.assertEqual(self.adapter.restore_priority_greater_history(self.priority_greater_registered),self.priority_alloc_registered)
        self.assertEqual(self.adapter.restore_priority_greater_history(self.priority_greater_original),self.priority_alloc_original)
        selected = ['TranslateTest.CoreV2PriorityQueueGreaterIntHeapRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueGreaterIntValuesRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueGreaterIntVectorsRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueGreaterIntPointerRangesRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueGreaterIntRangePrefixesRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueGreaterIntAllocatorsRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueGreaterOwnedComparatorRejected', 'TranslateTest.CoreV2PriorityQueueGreaterOwnedPushRejected', 'TranslateTest.CoreV2PriorityQueueGreaterOwnedMakeHeapRejected', 'TranslateTest.CoreV2PriorityQueueGreaterOwnedLengthErrorRejected']
        generated,proof = self.extractor.extract(self.priority_greater_original,selected)
        self.assertEqual(proof['original_test_names'],7602)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7592)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'using Minimum=',generated)
        self.assertIn(b'std::move(prefix)',generated)

    def test_priority_greater_rejects_modified_current_source_and_suffix(self):
        for altered in [self.priority_greater_registered+b' ',
                        self.priority_greater_registered.replace(b'using Minimum=',b'q.push(11)',1),
                        self.priority_greater_registered+self.priority_greater_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.priority_greater_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_priority_greater_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.priority_greater_registered,self.priority_greater_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.priority_greater_original+b' ',['TranslateTest.CoreV2PriorityQueueGreaterIntHeapRunAtBothOptimizations'])

    def test_priority_greatervoid_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.priority_greatervoid_original+self.priority_greatervoid_suffix,self.priority_greatervoid_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.priority_greatervoid_original,self.priority_greatervoid_suffix),self.priority_greatervoid_original)
        self.assertEqual(self.adapter.restore_priority_greatervoid_history(self.priority_greatervoid_registered),self.priority_greater_registered)
        self.assertEqual(self.adapter.restore_priority_greatervoid_history(self.priority_greatervoid_original),self.priority_greater_original)
        selected = ['TranslateTest.CoreV2PriorityQueueGreaterVoidHeapRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueGreaterVoidValuesRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueGreaterVoidVectorsRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueGreaterVoidPointerRangesRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueGreaterVoidRangePrefixesRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueGreaterVoidAllocatorsRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueGreaterVoidOwnedComparatorRejected', 'TranslateTest.CoreV2PriorityQueueGreaterVoidOwnedPushRejected', 'TranslateTest.CoreV2PriorityQueueGreaterVoidOwnedMakeHeapRejected', 'TranslateTest.CoreV2PriorityQueueGreaterVoidOwnedLengthErrorRejected']
        generated,proof = self.extractor.extract(self.priority_greatervoid_original,selected)
        self.assertEqual(proof['original_test_names'],7612)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7602)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'using Minimum=',generated)
        self.assertIn(b'std::move(prefix)',generated)

    def test_priority_greatervoid_rejects_modified_current_source_and_suffix(self):
        for altered in [self.priority_greatervoid_registered+b' ',
                        self.priority_greatervoid_registered.replace(b'using Minimum=',b'q.push(11)',1),
                        self.priority_greatervoid_registered+self.priority_greatervoid_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.priority_greatervoid_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_priority_greatervoid_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.priority_greatervoid_registered,self.priority_greatervoid_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.priority_greatervoid_original+b' ',['TranslateTest.CoreV2PriorityQueueGreaterVoidHeapRunAtBothOptimizations'])

    def test_priority_lessvoid_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.priority_lessvoid_original+self.priority_lessvoid_suffix,self.priority_lessvoid_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.priority_lessvoid_original,self.priority_lessvoid_suffix),self.priority_lessvoid_original)
        self.assertEqual(self.adapter.restore_priority_lessvoid_history(self.priority_lessvoid_registered),self.priority_greatervoid_registered)
        self.assertEqual(self.adapter.restore_priority_lessvoid_history(self.priority_lessvoid_original),self.priority_greatervoid_original)
        selected = ['TranslateTest.CoreV2PriorityQueueLessVoidAllocatorEmptyComparatorRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueLessVoidAllocatorCopyVectorRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueLessVoidAllocatorMoveVectorRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueLessVoidAllocatorCopyMoveQueueRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueLessVoidAllocatorPointerRangeRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueLessVoidAllocatorRangeCopyMovePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2PriorityQueueLessVoidOwnedComparatorRejected', 'TranslateTest.CoreV2PriorityQueueLessVoidOwnedVectorCopyRejected', 'TranslateTest.CoreV2PriorityQueueLessVoidOwnedMakeHeapRejected', 'TranslateTest.CoreV2PriorityQueueLessVoidOwnedLengthErrorRejected']
        generated,proof = self.extractor.extract(self.priority_lessvoid_original,selected)
        self.assertEqual(proof['original_test_names'],7622)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7612)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'std::less<void>',generated)
        self.assertIn(b'std::move(prefix)',generated)

    def test_priority_lessvoid_rejects_modified_current_source_and_suffix(self):
        for altered in [self.priority_lessvoid_registered+b' ',
                        self.priority_lessvoid_registered.replace(b'std::less<void>',b'q.push(11)',1),
                        self.priority_lessvoid_registered+self.priority_lessvoid_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.priority_lessvoid_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_priority_lessvoid_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.priority_lessvoid_registered,self.priority_lessvoid_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.priority_lessvoid_original+b' ',['TranslateTest.CoreV2PriorityQueueLessVoidAllocatorEmptyComparatorRunAtBothOptimizations'])

    def test_deque_emplace_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.deque_emplace_original+self.deque_emplace_suffix,self.deque_emplace_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.deque_emplace_original,self.deque_emplace_suffix),self.deque_emplace_original)
        self.assertEqual(self.adapter.restore_deque_emplace_history(self.deque_emplace_registered),self.priority_lessvoid_registered)
        self.assertEqual(self.adapter.restore_deque_emplace_history(self.deque_emplace_original),self.priority_lessvoid_original)
        selected = ['TranslateTest.CoreV2DequeEmplaceValueReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2DequeEmplaceBlockBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2StackEmplaceValueReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2QueueEmplaceValueReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2DequeEmplaceLiveAllocationReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2DequeEmplaceOwnedArgumentEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeEmplaceBackOwnedBodyRejected', 'TranslateTest.CoreV2DequeEmplaceFrontOwnedBodyRejected', 'TranslateTest.CoreV2StackEmplaceOwnedBodyRejected', 'TranslateTest.CoreV2QueueEmplaceOwnedBodyRejected']
        generated,proof = self.extractor.extract(self.deque_emplace_original,selected)
        self.assertEqual(proof['original_test_names'],7632)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7622)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19dqemplace',generated)
        self.assertIn(b'emplace_front',generated)

    def test_deque_emplace_rejects_modified_current_source_and_suffix(self):
        for altered in [self.deque_emplace_registered+b' ',
                        self.deque_emplace_registered.replace(b'r19dqemplace',b'q.push(11)',1),
                        self.deque_emplace_registered+self.deque_emplace_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.deque_emplace_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_deque_emplace_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.deque_emplace_registered,self.deque_emplace_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.deque_emplace_original+b' ',['TranslateTest.CoreV2DequeEmplaceValueReferenceRunAtBothOptimizations'])

    def test_deque_value_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.deque_value_original+self.deque_value_suffix,self.deque_value_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.deque_value_original,self.deque_value_suffix),self.deque_value_original)
        self.assertEqual(self.adapter.restore_deque_value_history(self.deque_value_registered),self.deque_emplace_registered)
        self.assertEqual(self.adapter.restore_deque_value_history(self.deque_value_original),self.deque_emplace_original)
        selected = ['TranslateTest.CoreV2DequeValueCopyConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2DequeValueCopyAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2DequeValueMoveConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2DequeValueMoveAssignmentAndSwapRunAtBothOptimizations', 'TranslateTest.CoreV2StackValueCopyMoveAndSwapRunAtBothOptimizations', 'TranslateTest.CoreV2QueueValueCopyMoveAndSwapRunAtBothOptimizations', 'TranslateTest.CoreV2DequeValueCopyConstructorOwnedBodyRejected', 'TranslateTest.CoreV2DequeValueCopyAssignmentOwnedBodyRejected', 'TranslateTest.CoreV2DequeValueMoveConstructorOwnedBodyRejected', 'TranslateTest.CoreV2DequeValueSwapOwnedBodyRejected']
        generated,proof = self.extractor.extract(self.deque_value_original,selected)
        self.assertEqual(proof['original_test_names'],7642)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7632)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19dqvalue',generated)
        self.assertIn(b'std::move',generated)

    def test_deque_value_rejects_modified_current_source_and_suffix(self):
        for altered in [self.deque_value_registered+b' ',
                        self.deque_value_registered.replace(b'r19dqvalue',b'q.push(11)',1),
                        self.deque_value_registered+self.deque_value_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.deque_value_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_deque_value_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.deque_value_registered,self.deque_value_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.deque_value_original+b' ',['TranslateTest.CoreV2DequeValueCopyConstructionRunAtBothOptimizations'])

    def test_deque_count_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.deque_count_original+self.deque_count_suffix,self.deque_count_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.deque_count_original,self.deque_count_suffix),self.deque_count_original)
        self.assertEqual(self.adapter.restore_deque_count_history(self.deque_count_registered),self.deque_value_registered)
        self.assertEqual(self.adapter.restore_deque_count_history(self.deque_count_original),self.deque_value_original)
        selected = ['TranslateTest.CoreV2DequeCountDefaultConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCountFillConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCountResizeDefaultRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCountResizeFillRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCountAssignFillRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCountCallSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCountConstructorOwnedBodyRejected', 'TranslateTest.CoreV2DequeCountFillConstructorOwnedBodyRejected', 'TranslateTest.CoreV2DequeCountResizeOwnedBodiesRejected', 'TranslateTest.CoreV2DequeCountAssignOwnedBodyRejected']
        generated,proof = self.extractor.extract(self.deque_count_original,selected)
        self.assertEqual(proof['original_test_names'],7652)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7642)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19dqcount',generated)
        self.assertIn(b'resize',generated)

    def test_deque_count_rejects_modified_current_source_and_suffix(self):
        for altered in [self.deque_count_registered+b' ',
                        self.deque_count_registered.replace(b'r19dqcount',b'q.push(11)',1),
                        self.deque_count_registered+self.deque_count_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.deque_count_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_deque_count_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.deque_count_registered,self.deque_count_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.deque_count_original+b' ',['TranslateTest.CoreV2DequeCountDefaultConstructionRunAtBothOptimizations'])

    def test_deque_range_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.deque_range_original+self.deque_range_suffix,self.deque_range_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.deque_range_original,self.deque_range_suffix),self.deque_range_original)
        self.assertEqual(self.adapter.restore_deque_range_history(self.deque_range_registered),self.deque_count_registered)
        self.assertEqual(self.adapter.restore_deque_range_history(self.deque_range_original),self.deque_count_original)
        selected = ['TranslateTest.CoreV2DequeRangeMutableConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2DequeRangeConstConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2DequeRangeAssignmentGrowRunAtBothOptimizations', 'TranslateTest.CoreV2DequeRangeAssignmentShrinkRunAtBothOptimizations', 'TranslateTest.CoreV2DequeRangeConstAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2DequeRangeCallSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2DequeRangeMutableConstructorOwnedBodyRejected', 'TranslateTest.CoreV2DequeRangeMutableAssignmentOwnedBodyRejected', 'TranslateTest.CoreV2DequeRangeConstConstructorOwnedBodyRejected', 'TranslateTest.CoreV2DequeRangeConstAssignmentOwnedBodyRejected']
        generated,proof = self.extractor.extract(self.deque_range_original,selected)
        self.assertEqual(proof['original_test_names'],7662)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7652)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19dqrange',generated)
        self.assertIn(b'assign',generated)

    def test_deque_range_rejects_modified_current_source_and_suffix(self):
        for altered in [self.deque_range_registered+b' ',
                        self.deque_range_registered.replace(b'r19dqrange',b'q.push(11)',1),
                        self.deque_range_registered+self.deque_range_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.deque_range_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_deque_range_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.deque_range_registered,self.deque_range_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.deque_range_original+b' ',['TranslateTest.CoreV2DequeRangeMutableConstructionRunAtBothOptimizations'])

    def test_deque_explicit_allocator_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.deque_explicit_allocator_original+self.deque_explicit_allocator_suffix,self.deque_explicit_allocator_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.deque_explicit_allocator_original,self.deque_explicit_allocator_suffix),self.deque_explicit_allocator_original)
        self.assertEqual(self.adapter.restore_deque_explicit_allocator_history(self.deque_explicit_allocator_registered),self.deque_range_registered)
        self.assertEqual(self.adapter.restore_deque_explicit_allocator_history(self.deque_explicit_allocator_original),self.deque_range_original)
        selected = ['TranslateTest.CoreV2DequeExplicitAllocatorCountRunAtBothOptimizations', 'TranslateTest.CoreV2DequeExplicitAllocatorFillEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeExplicitAllocatorPointerRangesRunAtBothOptimizations', 'TranslateTest.CoreV2DequeExplicitAllocatorCopyRunAtBothOptimizations', 'TranslateTest.CoreV2DequeExplicitAllocatorMoveRunAtBothOptimizations', 'TranslateTest.CoreV2DequeExplicitAllocatorCallSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2DequeExplicitAllocatorCountOwnedBodyRejected', 'TranslateTest.CoreV2DequeExplicitAllocatorFillOwnedBodyRejected', 'TranslateTest.CoreV2DequeExplicitAllocatorRangeOwnedBodiesRejected', 'TranslateTest.CoreV2DequeExplicitAllocatorCopyMoveOwnedBodiesRejected']
        generated,proof = self.extractor.extract(self.deque_explicit_allocator_original,selected)
        self.assertEqual(proof['original_test_names'],7672)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7662)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19dqalloc',generated)
        self.assertIn(b'allocator',generated)

    def test_deque_explicit_allocator_rejects_modified_current_source_and_suffix(self):
        for altered in [self.deque_explicit_allocator_registered+b' ',
                        self.deque_explicit_allocator_registered.replace(b'r19dqalloc',b'q.push(11)',1),
                        self.deque_explicit_allocator_registered+self.deque_explicit_allocator_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.deque_explicit_allocator_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_deque_explicit_allocator_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.deque_explicit_allocator_registered,self.deque_explicit_allocator_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.deque_explicit_allocator_original+b' ',['TranslateTest.CoreV2DequeExplicitAllocatorCountRunAtBothOptimizations'])

    def test_deque_initializer_assignment_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.deque_initializer_assignment_original+self.deque_initializer_assignment_suffix,self.deque_initializer_assignment_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.deque_initializer_assignment_original,self.deque_initializer_assignment_suffix),self.deque_initializer_assignment_original)
        self.assertEqual(self.adapter.restore_deque_initializer_assignment_history(self.deque_initializer_assignment_registered),self.deque_explicit_allocator_registered)
        self.assertEqual(self.adapter.restore_deque_initializer_assignment_history(self.deque_initializer_assignment_original),self.deque_explicit_allocator_original)
        selected = ['TranslateTest.CoreV2DequeInitializerAssignmentBasicRunAtBothOptimizations', 'TranslateTest.CoreV2DequeInitializerAssignmentGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2DequeInitializerAssignmentShrinkEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeInitializerAssignmentEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2DequeInitializerAssignmentPrefixAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2DequeInitializerAssignmentSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2DequeInitializerAssignOwnedEmptyBodyRejected', 'TranslateTest.CoreV2DequeInitializerAssignOwnedForwardingBodyRejected', 'TranslateTest.CoreV2DequeInitializerOperatorOwnedEmptyBodyRejected', 'TranslateTest.CoreV2DequeInitializerOperatorOwnedForwardingBodyRejected']
        generated,proof = self.extractor.extract(self.deque_initializer_assignment_original,selected)
        self.assertEqual(proof['original_test_names'],7682)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7672)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19dqinitassign',generated)
        self.assertIn(b'assign',generated)

    def test_deque_initializer_assignment_rejects_modified_current_source_and_suffix(self):
        for altered in [self.deque_initializer_assignment_registered+b' ',
                        self.deque_initializer_assignment_registered.replace(b'r19dqinitassign',b'q.push(11)',1),
                        self.deque_initializer_assignment_registered+self.deque_initializer_assignment_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.deque_initializer_assignment_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_deque_initializer_assignment_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.deque_initializer_assignment_registered,self.deque_initializer_assignment_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.deque_initializer_assignment_original+b' ',['TranslateTest.CoreV2DequeInitializerAssignmentBasicRunAtBothOptimizations'])

    def test_deque_erase_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.deque_erase_original+self.deque_erase_suffix,self.deque_erase_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.deque_erase_original,self.deque_erase_suffix),self.deque_erase_original)
        self.assertEqual(self.adapter.restore_deque_erase_history(self.deque_erase_registered),self.deque_initializer_assignment_registered)
        self.assertEqual(self.adapter.restore_deque_erase_history(self.deque_erase_original),self.deque_initializer_assignment_original)
        selected = ['TranslateTest.CoreV2DequeEraseSingleRunAtBothOptimizations', 'TranslateTest.CoreV2DequeEraseFrontRangeRunAtBothOptimizations', 'TranslateTest.CoreV2DequeEraseBackRangeRunAtBothOptimizations', 'TranslateTest.CoreV2DequeEraseEmptyAndReuseRunAtBothOptimizations', 'TranslateTest.CoreV2DequeEraseReleaseEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeEraseCallSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2DequeEraseSingleOwnedEmptyBodyRejected', 'TranslateTest.CoreV2DequeEraseSingleOwnedForwardingBodyRejected', 'TranslateTest.CoreV2DequeEraseRangeOwnedEmptyBodyRejected', 'TranslateTest.CoreV2DequeEraseRangeOwnedForwardingBodyRejected']
        generated,proof = self.extractor.extract(self.deque_erase_original,selected)
        self.assertEqual(proof['original_test_names'],7692)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7682)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19dqerase',generated)
        self.assertIn(b'erase',generated)

    def test_deque_erase_rejects_modified_current_source_and_suffix(self):
        for altered in [self.deque_erase_registered+b' ',
                        self.deque_erase_registered.replace(b'r19dqerase',b'q.push(11)',1),
                        self.deque_erase_registered+self.deque_erase_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.deque_erase_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_deque_erase_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.deque_erase_registered,self.deque_erase_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.deque_erase_original+b' ',['TranslateTest.CoreV2DequeEraseSingleRunAtBothOptimizations'])

    def test_deque_insert_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.deque_insert_original+self.deque_insert_suffix,self.deque_insert_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.deque_insert_original,self.deque_insert_suffix),self.deque_insert_original)
        self.assertEqual(self.adapter.restore_deque_insert_history(self.deque_insert_registered),self.deque_erase_registered)
        self.assertEqual(self.adapter.restore_deque_insert_history(self.deque_insert_original),self.deque_erase_original)
        selected = ['TranslateTest.CoreV2DequeInsertSingleRunAtBothOptimizations', 'TranslateTest.CoreV2DequeInsertFrontGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2DequeInsertBackGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2DequeInsertAliasesRunAtBothOptimizations', 'TranslateTest.CoreV2DequeInsertAllocationEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeInsertCallSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2DequeInsertCopyOwnedEmptyBodyRejected', 'TranslateTest.CoreV2DequeInsertCopyOwnedForwardingBodyRejected', 'TranslateTest.CoreV2DequeInsertMoveOwnedEmptyBodyRejected', 'TranslateTest.CoreV2DequeInsertMoveOwnedForwardingBodyRejected']
        generated,proof = self.extractor.extract(self.deque_insert_original,selected)
        self.assertEqual(proof['original_test_names'],7702)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7692)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19dqinsert',generated)
        self.assertIn(b'insert',generated)

    def test_deque_insert_rejects_modified_current_source_and_suffix(self):
        for altered in [self.deque_insert_registered+b' ',
                        self.deque_insert_registered.replace(b'r19dqinsert',b'q.push(11)',1),
                        self.deque_insert_registered+self.deque_insert_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.deque_insert_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_deque_insert_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.deque_insert_registered,self.deque_insert_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.deque_insert_original+b' ',['TranslateTest.CoreV2DequeInsertSingleRunAtBothOptimizations'])

    def test_deque_count_insert_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.deque_count_insert_original+self.deque_count_insert_suffix,self.deque_count_insert_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.deque_count_insert_original,self.deque_count_insert_suffix),self.deque_count_insert_original)
        self.assertEqual(self.adapter.restore_deque_count_insert_history(self.deque_count_insert_registered),self.deque_insert_registered)
        self.assertEqual(self.adapter.restore_deque_count_insert_history(self.deque_count_insert_original),self.deque_insert_original)
        selected = ['TranslateTest.CoreV2DequeCountInsertBasicRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCountInsertFrontGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCountInsertBackGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCountInsertAliasesRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCountInsertAllocationEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCountInsertCallSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCountInsertOwnedEmptyBodyRejected', 'TranslateTest.CoreV2DequeCountInsertOwnedForwardingBodyRejected', 'TranslateTest.CoreV2DequeCountInsertOwnedCountForwardingBodyRejected', 'TranslateTest.CoreV2DequeCountInsertOwnedConditionalForwardingBodyRejected']
        generated,proof = self.extractor.extract(self.deque_count_insert_original,selected)
        self.assertEqual(proof['original_test_names'],7712)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7702)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19dqcntinsert',generated)
        self.assertIn(b'deque-count-insert-',generated)
        self.assertIn(b'insert(',generated)

    def test_deque_count_insert_rejects_modified_current_source_and_suffix(self):
        for altered in [self.deque_count_insert_registered+b' ',
                        self.deque_count_insert_registered.replace(b'r19dqcntinsert',b'q.push(11)',1),
                        self.deque_count_insert_registered+self.deque_count_insert_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.deque_count_insert_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_deque_count_insert_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.deque_count_insert_registered,self.deque_count_insert_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.deque_count_insert_original+b' ',['TranslateTest.CoreV2DequeCountInsertBasicRunAtBothOptimizations'])

    def test_deque_range_insert_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.deque_range_insert_original+self.deque_range_insert_suffix,self.deque_range_insert_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.deque_range_insert_original,self.deque_range_insert_suffix),self.deque_range_insert_original)
        self.assertEqual(self.adapter.restore_deque_range_insert_history(self.deque_range_insert_registered),self.deque_count_insert_registered)
        self.assertEqual(self.adapter.restore_deque_range_insert_history(self.deque_range_insert_original),self.deque_count_insert_original)
        selected = ['TranslateTest.CoreV2DequeRangeInsertBasicRunAtBothOptimizations', 'TranslateTest.CoreV2DequeRangeInsertFrontGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2DequeRangeInsertBackGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2DequeRangeInsertReuseAndResultsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeRangeInsertAllocationEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeRangeInsertCallSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2DequeRangeInsertOwnedMutableBodyRejected', 'TranslateTest.CoreV2DequeRangeInsertOwnedConstBodyRejected', 'TranslateTest.CoreV2DequeRangeInsertOwnedListEmptyBodyRejected', 'TranslateTest.CoreV2DequeRangeInsertOwnedListForwardingBodyRejected']
        generated,proof = self.extractor.extract(self.deque_range_insert_original,selected)
        self.assertEqual(proof['original_test_names'],7722)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7712)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19dqrnginsert',generated)
        self.assertIn(b'deque-range-insert-',generated)
        self.assertIn(b'insert(',generated)

    def test_deque_range_insert_rejects_modified_current_source_and_suffix(self):
        for altered in [self.deque_range_insert_registered+b' ',
                        self.deque_range_insert_registered.replace(b'r19dqrnginsert',b'q.push(11)',1),
                        self.deque_range_insert_registered+self.deque_range_insert_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.deque_range_insert_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_deque_range_insert_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.deque_range_insert_registered,self.deque_range_insert_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.deque_range_insert_original+b' ',['TranslateTest.CoreV2DequeRangeInsertBasicRunAtBothOptimizations'])

    def test_deque_positional_emplace_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.deque_positional_emplace_original+self.deque_positional_emplace_suffix,self.deque_positional_emplace_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.deque_positional_emplace_original,self.deque_positional_emplace_suffix),self.deque_positional_emplace_original)
        self.assertEqual(self.adapter.restore_deque_positional_emplace_history(self.deque_positional_emplace_registered),self.deque_range_insert_registered)
        self.assertEqual(self.adapter.restore_deque_positional_emplace_history(self.deque_positional_emplace_original),self.deque_range_insert_original)
        selected = ['TranslateTest.CoreV2DequePositionalEmplaceSingleRunAtBothOptimizations', 'TranslateTest.CoreV2DequePositionalEmplaceFrontGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2DequePositionalEmplaceBackGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2DequePositionalEmplaceAliasesRunAtBothOptimizations', 'TranslateTest.CoreV2DequePositionalEmplaceAllocationEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2DequePositionalEmplaceCallSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2DequePositionalEmplaceOwnedZeroEmptyBodyRejected', 'TranslateTest.CoreV2DequePositionalEmplaceOwnedZeroForwardingBodyRejected', 'TranslateTest.CoreV2DequePositionalEmplaceOwnedLvalueEmptyBodyRejected', 'TranslateTest.CoreV2DequePositionalEmplaceOwnedRvalueForwardingBodyRejected']
        generated,proof = self.extractor.extract(self.deque_positional_emplace_original,selected)
        self.assertEqual(proof['original_test_names'],7732)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7722)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19dqposemplace',generated)
        self.assertIn(b'deque-positional-emplace-',generated)
        self.assertIn(b'emplace(',generated)

    def test_deque_positional_emplace_rejects_modified_current_source_and_suffix(self):
        for altered in [self.deque_positional_emplace_registered+b' ',
                        self.deque_positional_emplace_registered.replace(b'r19dqposemplace',b'q.push(11)',1),
                        self.deque_positional_emplace_registered+self.deque_positional_emplace_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.deque_positional_emplace_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_deque_positional_emplace_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.deque_positional_emplace_registered,self.deque_positional_emplace_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.deque_positional_emplace_original+b' ',['TranslateTest.CoreV2DequePositionalEmplaceSingleRunAtBothOptimizations'])

    def test_list_value_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.list_value_original+self.list_value_suffix,self.list_value_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.list_value_original,self.list_value_suffix),self.list_value_original)
        self.assertEqual(self.adapter.restore_list_value_history(self.list_value_registered),self.deque_positional_emplace_registered)
        self.assertEqual(self.adapter.restore_list_value_history(self.list_value_original),self.deque_positional_emplace_original)
        selected = ['TranslateTest.CoreV2ListValueConstructorsRunAtBothOptimizations', 'TranslateTest.CoreV2ListValueCopyAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ListValueMoveAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ListValueSwapRunAtBothOptimizations', 'TranslateTest.CoreV2ListValueAllocationEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2ListValueExplicitAllocatorSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2ListValueOwnedCopyConstructorRejected', 'TranslateTest.CoreV2ListValueOwnedMoveConstructorRejected', 'TranslateTest.CoreV2ListValueOwnedCopyAssignmentRejected', 'TranslateTest.CoreV2ListValueOwnedMoveAssignmentRejected']
        generated,proof = self.extractor.extract(self.list_value_original,selected)
        self.assertEqual(proof['original_test_names'],7742)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7732)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19listvalue',generated)
        self.assertIn(b'list-value-',generated)
        self.assertIn(b'std::list<int>',generated)

    def test_list_value_rejects_modified_current_source_and_suffix(self):
        for altered in [self.list_value_registered+b' ',
                        self.list_value_registered.replace(b'r19listvalue',b'q.push(11)',1),
                        self.list_value_registered+self.list_value_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.list_value_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_list_value_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_value_registered,self.list_value_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.list_value_original+b' ',['TranslateTest.CoreV2ListValueConstructorsRunAtBothOptimizations'])

    def test_valarray_value_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.valarray_value_original+self.valarray_value_suffix,self.valarray_value_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.valarray_value_original,self.valarray_value_suffix),self.valarray_value_original)
        self.assertEqual(self.adapter.restore_valarray_value_history(self.valarray_value_registered),self.list_value_registered)
        self.assertEqual(self.adapter.restore_valarray_value_history(self.valarray_value_original),self.list_value_original)
        selected = ['TranslateTest.CoreV2ValarrayValueConstructorsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayValueCopyAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayValueMoveAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayValueResizeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayValueSwapRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayValueAllocationAndSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayValueOwnedCopyConstructorRejected', 'TranslateTest.CoreV2ValarrayValueOwnedMoveAssignmentRejected', 'TranslateTest.CoreV2ValarrayValueOwnedResizeRejected', 'TranslateTest.CoreV2ValarrayValueOwnedSDKSwapRejected']
        generated,proof = self.extractor.extract(self.valarray_value_original,selected)
        self.assertEqual(proof['original_test_names'],7752)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7742)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19valvalue',generated)
        self.assertIn(b'valarray-value-',generated)
        self.assertIn(b'std::valarray<int>',generated)

    def test_valarray_value_rejects_modified_current_source_and_suffix(self):
        for altered in [self.valarray_value_registered+b' ',
                        self.valarray_value_registered.replace(b'r19valvalue',b'q.push(11)',1),
                        self.valarray_value_registered+self.valarray_value_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.valarray_value_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_valarray_value_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.valarray_value_registered,self.valarray_value_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.valarray_value_original+b' ',['TranslateTest.CoreV2ValarrayValueConstructorsRunAtBothOptimizations'])

    def test_bitset_zero_whole_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.bitset_zero_whole_original+self.bitset_zero_whole_suffix,self.bitset_zero_whole_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.bitset_zero_whole_original,self.bitset_zero_whole_suffix),self.bitset_zero_whole_original)
        self.assertEqual(self.adapter.restore_bitset_zero_whole_history(self.bitset_zero_whole_registered),self.valarray_value_registered)
        self.assertEqual(self.adapter.restore_bitset_zero_whole_history(self.bitset_zero_whole_original),self.valarray_value_original)
        selected = ['TranslateTest.CoreV2BitsetZeroLayoutRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetWholeMasksRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetWholeReturnAliasRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetWholeUnsignedMaskRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetWholeConstCopyRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetWholeReceiverEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetZeroOwnedSizeRejected', 'TranslateTest.CoreV2BitsetWholeOwnedSetRejected', 'TranslateTest.CoreV2BitsetWholeOwnedResetRejected', 'TranslateTest.CoreV2BitsetWholeOwnedFlipRejected']
        generated,proof = self.extractor.extract(self.bitset_zero_whole_original,selected)
        self.assertEqual(proof['original_test_names'],7762)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7752)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19bitzero',generated)
        self.assertIn(b'bitset-',generated)
        self.assertIn(b'std::bitset<',generated)

    def test_bitset_zero_whole_rejects_modified_current_source_and_suffix(self):
        for altered in [self.bitset_zero_whole_registered+b' ',
                        self.bitset_zero_whole_registered.replace(b'r19bitzero',b'q.push(11)',1),
                        self.bitset_zero_whole_registered+self.bitset_zero_whole_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.bitset_zero_whole_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_bitset_zero_whole_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.bitset_zero_whole_registered,self.bitset_zero_whole_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.bitset_zero_whole_original+b' ',['TranslateTest.CoreV2BitsetZeroLayoutRunAtBothOptimizations'])

    def test_bitset_bitwise_preserves_all_previous_registry_bytes_and_extracts_ten_tests(self):
        self.assertEqual(self.bitset_bitwise_original+self.bitset_bitwise_suffix,self.bitset_bitwise_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.bitset_bitwise_original,self.bitset_bitwise_suffix),self.bitset_bitwise_original)
        self.assertEqual(self.adapter.restore_bitset_bitwise_history(self.bitset_bitwise_registered),self.bitset_zero_whole_registered)
        self.assertEqual(self.adapter.restore_bitset_bitwise_history(self.bitset_bitwise_original),self.bitset_zero_whole_original)
        selected = ['TranslateTest.CoreV2BitsetBitwiseZeroRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBitwiseSingleWordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBitwiseMultiWordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBitwiseWordBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBitwiseAssignmentAliasRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBitwiseAssignmentSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBitwiseOwnedEqualRejected', 'TranslateTest.CoreV2BitsetBitwiseOwnedComplementRejected', 'TranslateTest.CoreV2BitsetBitwiseOwnedAndAssignmentRejected', 'TranslateTest.CoreV2BitsetBitwiseOwnedFreeOrRejected']
        generated,proof = self.extractor.extract(self.bitset_bitwise_original,selected)
        self.assertEqual(proof['original_test_names'],7772)
        self.assertEqual(proof['selected_count'],10)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7762)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19bitops',generated)
        self.assertIn(b'bitset-',generated)
        self.assertIn(b'std::bitset<',generated)

    def test_bitset_bitwise_rejects_modified_current_source_and_suffix(self):
        for altered in [self.bitset_bitwise_registered+b' ',
                        self.bitset_bitwise_registered.replace(b'r19bitops',b'q.push(11)',1),
                        self.bitset_bitwise_registered+self.bitset_bitwise_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.bitset_bitwise_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_bitset_bitwise_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.bitset_bitwise_registered,self.bitset_bitwise_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.bitset_bitwise_original+b' ',['TranslateTest.CoreV2BitsetBitwiseZeroRunAtBothOptimizations'])

    def test_bitset_shift_preserves_all_previous_registry_bytes_and_extracts_sixteen_tests(self):
        self.assertEqual(self.bitset_shift_original+self.bitset_shift_suffix,self.bitset_shift_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.bitset_shift_original,self.bitset_shift_suffix),self.bitset_shift_original)
        self.assertEqual(self.adapter.restore_bitset_shift_history(self.bitset_shift_registered),self.bitset_bitwise_registered)
        self.assertEqual(self.adapter.restore_bitset_shift_history(self.bitset_shift_original),self.bitset_bitwise_original)
        selected = ['TranslateTest.CoreV2BitsetShiftZeroRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetShiftSingleWordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetShiftWordBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetShiftDynamicAmountsRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetShiftAssignmentIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetShiftSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetShiftOwnedLeftRejected', 'TranslateTest.CoreV2BitsetShiftOwnedRightRejected', 'TranslateTest.CoreV2BitsetShiftOwnedLeftAssignmentRejected', 'TranslateTest.CoreV2BitsetShiftOwnedRightAssignmentRejected', 'TranslateTest.CoreV2BitsetShiftOwnedForwardSpecializationRejected', 'TranslateTest.CoreV2BitsetShiftOwnedForwardMacroRejected', 'TranslateTest.CoreV2BitsetShiftOwnedMemmoveRedeclarationRejected', 'TranslateTest.CoreV2BitsetShiftOwnedConstantQueryMacroRejected', 'TranslateTest.CoreV2BitsetShiftOwnedConstantEvaluationMacroRejected', 'TranslateTest.CoreV2BitsetShiftOwnedConstantEvaluationHelperMacroRejected']
        generated,proof = self.extractor.extract(self.bitset_shift_original,selected)
        self.assertEqual(proof['original_test_names'],7788)
        self.assertEqual(proof['selected_count'],16)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7772)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19bitshift',generated)
        self.assertIn(b'bitset-',generated)
        self.assertIn(b'std::bitset<',generated)

    def test_bitset_shift_rejects_modified_current_source_and_suffix(self):
        for altered in [self.bitset_shift_registered+b' ',
                        self.bitset_shift_registered.replace(b'r19bitshift',b'q.push(11)',1),
                        self.bitset_shift_registered+self.bitset_shift_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.bitset_shift_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_bitset_shift_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.bitset_shift_registered,self.bitset_shift_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.bitset_shift_original+b' ',['TranslateTest.CoreV2BitsetShiftZeroRunAtBothOptimizations'])

    def test_bitset_checked_operations_preserves_all_previous_registry_bytes_and_extracts_forty_two_tests(self):
        self.assertEqual(self.bitset_checked_operations_original+self.bitset_checked_operations_suffix,self.bitset_checked_operations_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.bitset_checked_operations_original,self.bitset_checked_operations_suffix),self.bitset_checked_operations_original)
        self.assertEqual(self.adapter.restore_bitset_checked_operations_history(self.bitset_checked_operations_registered),self.bitset_shift_registered)
        self.assertEqual(self.adapter.restore_bitset_checked_operations_history(self.bitset_checked_operations_original),self.bitset_shift_original)
        selected = ['TranslateTest.CoreV2BitsetReferenceMaskedWordsRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetReferenceProxyCopyAliasRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetReferenceAssignmentReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetReferenceConstAccessRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetReferenceSwapAliasesRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetReferenceAssignmentSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedEmptyReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedUnsignedLongLongFullWidthRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedUnsignedLongPortableWidthRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedPartialWordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedValueSnapshotRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedConstAndTemporaryRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBoundedModuloWordBoundaryRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBoundedMaskLastWordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBoundedWrappedSizeRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBoundedUnsignedIntPromotionRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBoundedSubexpressionOnceRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBoundedReceiverBeforeArgumentsRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetReferenceOwnedMutableSegmentFieldRejected', 'TranslateTest.CoreV2BitsetReferenceOwnedMutableMaskFieldRejected', 'TranslateTest.CoreV2BitsetReferenceOwnedReferenceConstructionRejected', 'TranslateTest.CoreV2BitsetReferenceOwnedMutableCarrierRejected', 'TranslateTest.CoreV2BitsetReferenceOwnedConstCarrierRejected', 'TranslateTest.CoreV2BitsetReferenceOwnedStorageBaseRejected', 'TranslateTest.CoreV2BitsetReferenceOwnedMutableSubscriptRejected', 'TranslateTest.CoreV2BitsetReferenceOwnedConstSubscriptRejected', 'TranslateTest.CoreV2BitsetUnsignedWideUlongRejected', 'TranslateTest.CoreV2BitsetUnsignedWideUllongRejected', 'TranslateTest.CoreV2BitsetUnsignedSpecializedUlongRejected', 'TranslateTest.CoreV2BitsetUnsignedSpecializedUllongRejected', 'TranslateTest.CoreV2BitsetUnsignedInterceptStorageRejected', 'TranslateTest.CoreV2BitsetUnsignedInterceptBaseRejected', 'TranslateTest.CoreV2BitsetUnsignedUnownedUlongRejected', 'TranslateTest.CoreV2BitsetUnsignedUnownedUllongRejected', 'TranslateTest.CoreV2BitsetBoundedPositionUnsignedWithoutProofRejected', 'TranslateTest.CoreV2BitsetBoundedPositionSignedRemainderRejected', 'TranslateTest.CoreV2BitsetBoundedPositionOversizedMaskRejected', 'TranslateTest.CoreV2BitsetBoundedPositionOversizedDivisorRejected', 'TranslateTest.CoreV2BitsetBoundedPositionVariableDivisorRejected', 'TranslateTest.CoreV2BitsetBoundedPositionEmptyBitsetRejected', 'TranslateTest.CoreV2BitsetBoundedPositionBoundaryLiteralRejected', 'TranslateTest.CoreV2BitsetBoundedPositionOwnedTestBodyRejected']
        generated,proof = self.extractor.extract(self.bitset_checked_operations_original,selected)
        self.assertEqual(proof['original_test_names'],7830)
        self.assertEqual(proof['selected_count'],42)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7788)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19bitref',generated)
        self.assertIn(b'bitset-',generated)
        self.assertIn(b'std::bitset<',generated)

    def test_bitset_checked_operations_rejects_modified_current_source_and_suffix(self):
        for altered in [self.bitset_checked_operations_registered+b' ',
                        self.bitset_checked_operations_registered.replace(b'r19bitref',b'q.push(11)',1),
                        self.bitset_checked_operations_registered+self.bitset_checked_operations_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.bitset_checked_operations_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_bitset_checked_operations_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.bitset_checked_operations_registered,self.bitset_checked_operations_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.bitset_checked_operations_original+b' ',['TranslateTest.CoreV2BitsetReferenceMaskedWordsRunAtBothOptimizations'])

    def test_bitset_text_hash_swap_preserves_all_previous_registry_bytes_and_extracts_fifty_six_tests(self):
        self.assertEqual(self.bitset_text_hash_swap_original+self.bitset_text_hash_swap_suffix,self.bitset_text_hash_swap_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.bitset_text_hash_swap_original,self.bitset_text_hash_swap_suffix),self.bitset_text_hash_swap_original)
        self.assertEqual(self.adapter.restore_bitset_text_hash_swap_history(self.bitset_text_hash_swap_registered),self.bitset_checked_operations_registered)
        self.assertEqual(self.adapter.restore_bitset_text_hash_swap_history(self.bitset_text_hash_swap_original),self.bitset_checked_operations_original)
        selected = ['TranslateTest.CoreV2BitsetHashZeroSizeRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetHashSingleWordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetHashXorCancellationRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetHashNonzeroTailRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetHashReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetHashCopiedCarrierRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetLiteralTextDefaultAndTruncationRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetLiteralTextCrossWordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetLiteralTextBoundedLengthAndNulRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetLiteralTextCustomCharactersRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetLiteralTextEqualCharactersRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetLiteralTextEmptyInputAndResultRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetToStringShortDefaultDigitsRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetToStringLongCrossWordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetToStringEmptyReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetToStringEmbeddedNulRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetToStringPersistentCopyRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetToStringDefaultReturnTemplateRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBoolSwapProxyFirstRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBoolSwapBoolFirstRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBoolSwapCopiedAliasRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBoolSwapUnchangedOtherWordsRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBoolSwapCaptureOnceRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetBoolSwapReadAfterCaptureRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetHashWordStorageRejected', 'TranslateTest.CoreV2BitsetHashBitsetBaseRejected', 'TranslateTest.CoreV2BitsetHashHashImplementationRejected', 'TranslateTest.CoreV2BitsetHashHashBaseRejected', 'TranslateTest.CoreV2BitsetHashHashCarrierRejected', 'TranslateTest.CoreV2BitsetHashLegacyBaseRejected', 'TranslateTest.CoreV2BitsetHashSpecializedOperatorRejected', 'TranslateTest.CoreV2BitsetHashSpecializedEmptyOperatorRejected', 'TranslateTest.CoreV2BitsetLiteralTextInvalidDigitRejected', 'TranslateTest.CoreV2BitsetLiteralTextInvalidBeyondWidthRejected', 'TranslateTest.CoreV2BitsetLiteralTextDynamicPointerRejected', 'TranslateTest.CoreV2BitsetLiteralTextDynamicLengthRejected', 'TranslateTest.CoreV2BitsetLiteralTextDynamicDigitRejected', 'TranslateTest.CoreV2BitsetLiteralTextWideCharacterRejected', 'TranslateTest.CoreV2BitsetLiteralTextOwnedDecoderRejected', 'TranslateTest.CoreV2BitsetLiteralTextOwnedLengthRejected', 'TranslateTest.CoreV2BitsetToStringWideCharacterRejected', 'TranslateTest.CoreV2BitsetToStringCustomTraitsRejected', 'TranslateTest.CoreV2BitsetToStringCustomAllocatorRejected', 'TranslateTest.CoreV2BitsetToStringExplicitUserImplementationRejected', 'TranslateTest.CoreV2BitsetToStringOwnedRootNameRejected', 'TranslateTest.CoreV2BitsetToStringOwnedBitsetStorageRejected', 'TranslateTest.CoreV2BitsetToStringOwnedBitReferenceRejected', 'TranslateTest.CoreV2BitsetToStringOwnedStringTypeRejected', 'TranslateTest.CoreV2BitsetBoolSwapGuardSegmentRejected', 'TranslateTest.CoreV2BitsetBoolSwapGuardMaskRejected', 'TranslateTest.CoreV2BitsetBoolSwapGuardMakeReferenceRejected', 'TranslateTest.CoreV2BitsetBoolSwapGuardReferenceCarrierRejected', 'TranslateTest.CoreV2BitsetBoolSwapGuardStorageBaseRejected', 'TranslateTest.CoreV2BitsetBoolSwapGuardStorageRejected', 'TranslateTest.CoreV2BitsetBoolSwapGuardOverloadNameRejected', 'TranslateTest.CoreV2BitsetBoolSwapGuardOwnedSubscriptRejected']
        generated,proof = self.extractor.extract(self.bitset_text_hash_swap_original,selected)
        self.assertEqual(proof['original_test_names'],7886)
        self.assertEqual(proof['selected_count'],56)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7830)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19bithash',generated)
        self.assertIn(b'bitset-',generated)
        self.assertIn(b'std::bitset<',generated)

    def test_bitset_text_hash_swap_rejects_modified_current_source_and_suffix(self):
        for altered in [self.bitset_text_hash_swap_registered+b' ',
                        self.bitset_text_hash_swap_registered.replace(b'r19bithash',b'q.push(11)',1),
                        self.bitset_text_hash_swap_registered+self.bitset_text_hash_swap_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.bitset_text_hash_swap_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_bitset_text_hash_swap_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.bitset_text_hash_swap_registered,self.bitset_text_hash_swap_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.bitset_text_hash_swap_original+b' ',['TranslateTest.CoreV2BitsetHashZeroSizeRunAtBothOptimizations'])

    def test_bitset_wide_and_value_swap_preserves_all_previous_registry_bytes_and_extracts_twenty_seven_tests(self):
        self.assertEqual(self.bitset_wide_and_value_swap_original+self.bitset_wide_and_value_swap_suffix,self.bitset_wide_and_value_swap_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.bitset_wide_and_value_swap_original,self.bitset_wide_and_value_swap_suffix),self.bitset_wide_and_value_swap_original)
        self.assertEqual(self.adapter.restore_bitset_wide_and_value_swap_history(self.bitset_wide_and_value_swap_registered),self.bitset_text_hash_swap_registered)
        self.assertEqual(self.adapter.restore_bitset_wide_and_value_swap_history(self.bitset_wide_and_value_swap_original),self.bitset_text_hash_swap_original)
        selected = ['TranslateTest.CoreV2BitsetWideTemporaryEmptyMultiwordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetWideTemporaryMaxUnsignedWordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetWideTemporaryKnownNarrowResultRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetWideTemporaryArgumentCalledOnceRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetWideTemporaryMaskFitRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetWideTemporaryModulusFitRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetValueSwapEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetValueSwapOneWordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetValueSwapMultiwordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetValueSwapExactTemplateRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetValueSwapSelfAliasAndEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetValueSwapExistingProxyRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetWideTemporaryGuardSavedObjectRejected', 'TranslateTest.CoreV2BitsetWideTemporaryGuardOverflowingWordRejected', 'TranslateTest.CoreV2BitsetWideTemporaryGuardFactoryValueRejected', 'TranslateTest.CoreV2BitsetWideTemporaryGuardIndirectReceiverRejected', 'TranslateTest.CoreV2BitsetWideTemporaryGuardCopyConstructionRejected', 'TranslateTest.CoreV2BitsetWideTemporaryGuardStorageRejected', 'TranslateTest.CoreV2BitsetWideTemporaryGuardRangeDependencyRejected', 'TranslateTest.CoreV2BitsetWideTemporaryGuardOverflowDeclarationRejected', 'TranslateTest.CoreV2BitsetWideTemporaryGuardCtzMacroRejected', 'TranslateTest.CoreV2BitsetWideTemporaryGuardCharBitRejected', 'TranslateTest.CoreV2BitsetWideTemporaryGuardCompilerCharBitRejected', 'TranslateTest.CoreV2BitsetValueSwapGuardSdkOperandRejected', 'TranslateTest.CoreV2BitsetValueSwapGuardSdkTemporaryRejected', 'TranslateTest.CoreV2BitsetValueSwapGuardIndirectCallRejected', 'TranslateTest.CoreV2BitsetValueSwapGuardCastCalleeRejected']
        generated,proof = self.extractor.extract(self.bitset_wide_and_value_swap_original,selected)
        self.assertEqual(proof['original_test_names'],7913)
        self.assertEqual(proof['selected_count'],27)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7886)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19bitwidechar',generated)
        self.assertIn(b'bitset-',generated)
        self.assertIn(b'std::bitset<',generated)

    def test_bitset_wide_and_value_swap_rejects_modified_current_source_and_suffix(self):
        for altered in [self.bitset_wide_and_value_swap_registered+b' ',
                        self.bitset_wide_and_value_swap_registered.replace(b'r19bitwidechar',b'q.push(11)',1),
                        self.bitset_wide_and_value_swap_registered+self.bitset_wide_and_value_swap_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.bitset_wide_and_value_swap_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_bitset_wide_and_value_swap_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.bitset_wide_and_value_swap_registered,self.bitset_wide_and_value_swap_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.bitset_wide_and_value_swap_original+b' ',['TranslateTest.CoreV2BitsetWideTemporaryEmptyMultiwordRunAtBothOptimizations'])

    def test_bitset_composed_text_index_preserves_all_previous_registry_bytes_and_extracts_seventy_three_tests(self):
        self.assertEqual(self.bitset_composed_text_index_original+self.bitset_composed_text_index_suffix,self.bitset_composed_text_index_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.bitset_composed_text_index_original,self.bitset_composed_text_index_suffix),self.bitset_composed_text_index_original)
        self.assertEqual(self.adapter.restore_bitset_composed_text_index_history(self.bitset_composed_text_index_registered),self.bitset_wide_and_value_swap_registered)
        self.assertEqual(self.adapter.restore_bitset_composed_text_index_history(self.bitset_composed_text_index_original),self.bitset_wide_and_value_swap_original)
        selected = ['TranslateTest.CoreV2BitsetConstLocalEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstLocalSingleWordFitRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstLocalWideUnsignedArgumentRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstLocalOneTimeInitializationRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstLocalLiveSourceIndependenceRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstLocalConstAliasTypeRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstantPositionNamespaceConstantRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstantPositionArithmeticRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstantPositionEnumIndexRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstantPositionTypeSizeIndexRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstantPositionConstexprFunctionRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstantPositionReceiverAndValueRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetIndexTypeLastByteIndexRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetIndexTypeWordBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetIndexTypeBooleanIndexRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetIndexTypeResetAndFlipRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetIndexTypeUnsignedPointerLoadRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetIndexTypeIndexCalledOnceRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetOwnedLiteralDefaultDigitsRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetOwnedLiteralOffsetAndCountRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetOwnedLiteralAllocatedStringCrossesWordRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetOwnedLiteralZeroAsADigitRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetOwnedLiteralEmptyInputRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetOwnedLiteralEqualDigitsRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstexprTextPointerLocalRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstexprTextPointerNamespaceRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstexprTextPointerFirstNullRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstexprTextPointerCustomDigitsRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstexprTextPointerPointerTypeAliasRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstexprTextPointerZeroCountRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetWideSwapAndCheckedPositionsRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetConstLocalGuardMutableLocalRejected', 'TranslateTest.CoreV2BitsetConstLocalGuardAliasToMutableRejected', 'TranslateTest.CoreV2BitsetConstLocalGuardConstReferenceRejected', 'TranslateTest.CoreV2BitsetConstLocalGuardStaticConstRejected', 'TranslateTest.CoreV2BitsetConstLocalGuardConstParameterRejected', 'TranslateTest.CoreV2BitsetConstLocalGuardCopyInitializedRejected', 'TranslateTest.CoreV2BitsetConstLocalGuardConstMemberRejected', 'TranslateTest.CoreV2BitsetConstLocalGuardConditionalReceiverRejected', 'TranslateTest.CoreV2BitsetConstantPositionGuardNegativeRejected', 'TranslateTest.CoreV2BitsetConstantPositionGuardOnePastRejected', 'TranslateTest.CoreV2BitsetConstantPositionGuardConvertedTooLargeRejected', 'TranslateTest.CoreV2BitsetConstantPositionGuardEmptyRejected', 'TranslateTest.CoreV2BitsetConstantPositionGuardConstantContextOnlyRejected', 'TranslateTest.CoreV2BitsetConstantPositionGuardIndexWithEffectRejected', 'TranslateTest.CoreV2BitsetConstantPositionGuardConstexprCallWithRuntimeInputRejected', 'TranslateTest.CoreV2BitsetConstantPositionGuardSourceBodyRejected', 'TranslateTest.CoreV2BitsetIndexTypeGuardSignedByteRejected', 'TranslateTest.CoreV2BitsetIndexTypeGuardTooShortForByteRejected', 'TranslateTest.CoreV2BitsetIndexTypeGuardTooShortForBoolRejected', 'TranslateTest.CoreV2BitsetIndexTypeGuardOffsetAfterPromotionRejected', 'TranslateTest.CoreV2BitsetIndexTypeGuardWideUnsignedRejected', 'TranslateTest.CoreV2BitsetIndexTypeGuardExplicitSizeConversionRejected', 'TranslateTest.CoreV2BitsetIndexTypeGuardEnumOperandRejected', 'TranslateTest.CoreV2BitsetIndexTypeGuardOwnedSdkBodyRejected', 'TranslateTest.CoreV2BitsetOwnedLiteralGuardNamedStringRejected', 'TranslateTest.CoreV2BitsetOwnedLiteralGuardFactoryStringRejected', 'TranslateTest.CoreV2BitsetOwnedLiteralGuardOutOfRangeOffsetRejected', 'TranslateTest.CoreV2BitsetOwnedLiteralGuardRuntimeOffsetRejected', 'TranslateTest.CoreV2BitsetOwnedLiteralGuardInvalidSelectedDigitRejected', 'TranslateTest.CoreV2BitsetOwnedLiteralGuardNonliteralConstructorInputRejected', 'TranslateTest.CoreV2BitsetOwnedLiteralGuardNonCharTraitsRejected', 'TranslateTest.CoreV2BitsetOwnedLiteralGuardSdkBodyRejected', 'TranslateTest.CoreV2BitsetOwnedLiteralGuardRepresentationQueryRejected', 'TranslateTest.CoreV2BitsetConstexprTextPointerGuardMutablePointerRejected', 'TranslateTest.CoreV2BitsetConstexprTextPointerGuardMutableGlobalRejected', 'TranslateTest.CoreV2BitsetConstexprTextPointerGuardPointerArithmeticRejected', 'TranslateTest.CoreV2BitsetConstexprTextPointerGuardNullRejected', 'TranslateTest.CoreV2BitsetConstexprTextPointerGuardIndirectInitializerRejected', 'TranslateTest.CoreV2BitsetConstexprTextPointerGuardQualifiedWithoutConstexprRejected', 'TranslateTest.CoreV2BitsetConstexprTextPointerGuardInvalidBeyondWidthRejected', 'TranslateTest.CoreV2BitsetConstexprTextPointerGuardOwnedDecoderRejected', 'TranslateTest.CoreV2BitsetWideSwapAndOutOfBoundsPositionRejected']
        generated,proof = self.extractor.extract(self.bitset_composed_text_index_original,selected)
        self.assertEqual(proof['original_test_names'],7986)
        self.assertEqual(proof['selected_count'],73)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7913)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19bitcomposed',generated)
        self.assertIn(b'bitset-',generated)
        self.assertIn(b'std::bitset<',generated)

    def test_bitset_composed_text_index_rejects_modified_current_source_and_suffix(self):
        for altered in [self.bitset_composed_text_index_registered+b' ',
                        self.bitset_composed_text_index_registered.replace(b'r19bitcomposed',b'q.push(11)',1),
                        self.bitset_composed_text_index_registered+self.bitset_composed_text_index_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.bitset_composed_text_index_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_bitset_composed_text_index_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.bitset_composed_text_index_registered,self.bitset_composed_text_index_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.bitset_composed_text_index_original+b' ',['TranslateTest.CoreV2BitsetConstLocalEmptyRunAtBothOptimizations'])

    def test_bitset_text_wide_conversion_preserves_all_previous_registry_bytes_and_extracts_twelve_tests(self):
        self.assertEqual(self.bitset_text_wide_conversion_original+self.bitset_text_wide_conversion_suffix,self.bitset_text_wide_conversion_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.bitset_text_wide_conversion_original,self.bitset_text_wide_conversion_suffix),self.bitset_text_wide_conversion_original)
        self.assertEqual(self.adapter.restore_bitset_text_wide_conversion_history(self.bitset_text_wide_conversion_registered),self.bitset_composed_text_index_registered)
        self.assertEqual(self.adapter.restore_bitset_text_wide_conversion_history(self.bitset_text_wide_conversion_original),self.bitset_composed_text_index_original)
        selected = ['TranslateTest.CoreV2BitsetTextWideConversionUnsignedLongWidthRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetTextWideConversionUnsignedLongLongWidthRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetTextWideConversionConstexprPointerRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetTextWideConversionOwningSubstringRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetTextWideConversionEmptyOwningRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetTextWideConversionZeroUpperStorageRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetTextWideConversionAboveUnsignedLongRejected', 'TranslateTest.CoreV2BitsetTextWideConversionAboveUnsignedLongLongRejected', 'TranslateTest.CoreV2BitsetTextWideConversionHighWordFromCustomDigitsRejected', 'TranslateTest.CoreV2BitsetTextWideConversionMutableObjectRejected', 'TranslateTest.CoreV2BitsetTextWideConversionRuntimeTextRejected', 'TranslateTest.CoreV2BitsetTextWideConversionInvalidDigitInSelectedRangeRejected']
        generated,proof = self.extractor.extract(self.bitset_text_wide_conversion_original,selected)
        self.assertEqual(proof['original_test_names'],7998)
        self.assertEqual(proof['selected_count'],12)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7986)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19bittextwide',generated)
        self.assertIn(b'bitset-',generated)
        self.assertIn(b'std::bitset<',generated)

    def test_bitset_text_wide_conversion_rejects_modified_current_source_and_suffix(self):
        for altered in [self.bitset_text_wide_conversion_registered+b' ',
                        self.bitset_text_wide_conversion_registered.replace(b'r19bittextwide',b'q.push(11)',1),
                        self.bitset_text_wide_conversion_registered+self.bitset_text_wide_conversion_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.bitset_text_wide_conversion_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_bitset_text_wide_conversion_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.bitset_text_wide_conversion_registered,self.bitset_text_wide_conversion_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.bitset_text_wide_conversion_original+b' ',['TranslateTest.CoreV2BitsetTextWideConversionUnsignedLongWidthRunAtBothOptimizations'])

    def test_variant_metadata_layout_preserves_all_previous_registry_bytes_and_extracts_twenty_tests(self):
        self.assertEqual(self.variant_metadata_layout_original+self.variant_metadata_layout_suffix,self.variant_metadata_layout_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.variant_metadata_layout_original,self.variant_metadata_layout_suffix),self.variant_metadata_layout_original)
        self.assertEqual(self.adapter.restore_variant_metadata_layout_history(self.variant_metadata_layout_registered),self.bitset_text_wide_conversion_registered)
        self.assertEqual(self.adapter.restore_variant_metadata_layout_history(self.variant_metadata_layout_original),self.bitset_text_wide_conversion_original)
        selected = ['TranslateTest.CoreV2VariantMetadataSizeAndSentinelRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMetadataAlternativeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMetadataConstAlternativeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMetadataNestedAlternativeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMetadataSizeQualificationRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMetadataWrittenIndexRunAtBothOptimizations', 'TranslateTest.CoreV2VariantLayoutMixedScalarRunAtBothOptimizations', 'TranslateTest.CoreV2VariantLayoutReferenceAndConstRunAtBothOptimizations', 'TranslateTest.CoreV2VariantLayoutPointerAlternativeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantLayoutDuplicateTypesRunAtBothOptimizations', 'TranslateTest.CoreV2VariantLayoutDeclarationIndexRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMetadataRuntimeValueRejected', 'TranslateTest.CoreV2VariantMetadataVariantSizeStorageRejected', 'TranslateTest.CoreV2VariantMetadataSentinelStorageRejected', 'TranslateTest.CoreV2VariantMetadataSourceSpecializationRejected', 'TranslateTest.CoreV2VariantMetadataVolatileAlternativeRejected', 'TranslateTest.CoreV2VariantMetadataDirectVolatileAlternativeRejected', 'TranslateTest.CoreV2VariantLayoutAlteredIndexMemberRejected', 'TranslateTest.CoreV2VariantLayoutUnsupportedLargeFloatRejected', 'TranslateTest.CoreV2VariantLayoutRuntimeRecordRejected']
        generated,proof = self.extractor.extract(self.variant_metadata_layout_original,selected)
        self.assertEqual(proof['original_test_names'],8018)
        self.assertEqual(proof['selected_count'],20)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),7998)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19variantlayout',generated)
        self.assertIn(b'variant-layout-',generated)
        self.assertIn(b'std::variant<',generated)

    def test_variant_metadata_layout_rejects_modified_current_source_and_suffix(self):
        for altered in [self.variant_metadata_layout_registered+b' ',
                        self.variant_metadata_layout_registered.replace(b'r19variantlayout',b'q.push(11)',1),
                        self.variant_metadata_layout_registered+self.variant_metadata_layout_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.variant_metadata_layout_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_variant_metadata_layout_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_metadata_layout_registered,self.variant_metadata_layout_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.variant_metadata_layout_original+b' ',['TranslateTest.CoreV2VariantMetadataSizeAndSentinelRunAtBothOptimizations'])

    def test_variant_scalar_preserves_all_previous_registry_bytes_and_extracts_twenty_five_tests(self):
        self.assertEqual(self.variant_scalar_original+self.variant_scalar_suffix,self.variant_scalar_registered)
        self.assertEqual(self.adapter.restore_original_gtests(self.variant_scalar_original,self.variant_scalar_suffix),self.variant_scalar_original)
        self.assertEqual(self.adapter.restore_variant_scalar_history(self.variant_scalar_registered),self.variant_metadata_layout_registered)
        self.assertEqual(self.adapter.restore_variant_scalar_history(self.variant_scalar_original),self.variant_metadata_layout_original)
        selected = ['TranslateTest.CoreV2VariantObjectsDefaultRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsSecondRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsThirdLvalueRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsCopyRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsDefaultPointerRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsRefAndSideEffectRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsTemporaryRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsGetIfAliasRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsGetIfConstRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsGetIfDuplicateRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsGetIfCopyAndEvaluateOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsHoldsConstRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsCopyChangingAlternativeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsMoveAndSelfAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsConstGetByIndexRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsConstGetByTypeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantObjectsClassAlternativeRejected', 'TranslateTest.CoreV2VariantObjectsConstAlternativeRejected', 'TranslateTest.CoreV2VariantObjectsAlteredDiscriminantRejected', 'TranslateTest.CoreV2VariantObjectsUnprovedConversionRejected', 'TranslateTest.CoreV2VariantObjectsUncheckedGetRejected', 'TranslateTest.CoreV2VariantObjectsConstGetInactiveRejected', 'TranslateTest.CoreV2VariantObjectsConstGetMutableAliasRejected', 'TranslateTest.CoreV2VariantObjectsConstGetAlteredHelperRejected', 'TranslateTest.CoreV2VariantObjectsGetIfReplacedAddressBodyRejected']
        generated,proof = self.extractor.extract(self.variant_scalar_original,selected)
        self.assertEqual(proof['original_test_names'],8043)
        self.assertEqual(proof['selected_count'],25)
        self.assertEqual(len(proof['nonselected_original_test_bodies']),8018)
        self.assertFalse(proof['selected_bodies_modified'])
        self.assertIn(b'r19variantsclr',generated)
        self.assertIn(b'variant-objects-',generated)
        self.assertIn(b'std::variant<',generated)

    def test_variant_scalar_rejects_modified_current_source_and_suffix(self):
        for altered in [self.variant_scalar_registered+b' ',
                        self.variant_scalar_registered.replace(b'r19variantsclr',b'q.push(11)',1),
                        self.variant_scalar_registered+self.variant_scalar_suffix]:
            with self.subTest(source=hashlib.sha256(altered).hexdigest()):
                with self.assertRaises(AssertionError):
                    self.adapter.restore_original_gtests(altered,self.variant_scalar_suffix)
                with self.assertRaises(AssertionError):
                    self.adapter.restore_variant_scalar_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_scalar_registered,self.variant_scalar_suffix+b' ')
        with self.assertRaises(AssertionError):
            self.extractor.extract(self.variant_scalar_original+b' ',['TranslateTest.CoreV2VariantObjectsDefaultRunAtBothOptimizations'])


    def test_layout_in_place_preserves_earlier_fixtures_and_extracts_added_cases(self):
        self.assertEqual(self.layout_in_place_original + self.layout_in_place_suffix,
                         self.layout_in_place_registered)
        self.assertEqual(self.adapter.restore_layout_in_place_history(self.layout_in_place_original),
                         self.variant_scalar_original)
        generated, proof = self.extractor.extract(self.layout_in_place_original, ['TranslateTest.CoreV2VariantMonostateIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateStandaloneLayoutRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateVariantLayoutRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateMonostateOnlyVariantRunAtBothOptimizations', 'TranslateTest.CoreV2AnyLayoutDirectSizeAlignRunAtBothOptimizations', 'TranslateTest.CoreV2AnyLayoutConstReferenceSizeRunAtBothOptimizations', 'TranslateTest.CoreV2AnyLayoutWrappedPointerTypeRunAtBothOptimizations', 'TranslateTest.CoreV2AnyLayoutConstantArrayBoundRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeMapIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeMapAliasesRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeMapSizeofRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeMapAlignofRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeSetIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeSetAliasesRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeSetSizeofRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeSetAlignofRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeUnorderedSetIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeUnorderedSetAliasesRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeUnorderedSetSizeofRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeUnorderedSetAlignofRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateValueActiveEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateValueConstAddressRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateValueCopyAndAssignRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateValueDuplicateEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2VariantIndexConstructionRepeatedTypeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantIndexConstructionZeroInitializedRunAtBothOptimizations', 'TranslateTest.CoreV2VariantIndexConstructionArgumentEffectRunAtBothOptimizations', 'TranslateTest.CoreV2VariantIndexConstructionEmptyNonfirstRunAtBothOptimizations', 'TranslateTest.CoreV2VariantTypeConstructionValueAndEffectRunAtBothOptimizations', 'TranslateTest.CoreV2VariantTypeConstructionValueInitializePointerRunAtBothOptimizations', 'TranslateTest.CoreV2VariantTypeConstructionEmptyAlternativeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantTypeConstructionZeroIndexRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateSourceRedeclarationRejected', 'TranslateTest.CoreV2VariantMonostateVolatileLayoutRejected', 'TranslateTest.CoreV2AnyLayoutVolatileTypeRejected', 'TranslateTest.CoreV2AnyLayoutRuntimeConstructionRejected', 'TranslateTest.CoreV2AnyLayoutUnevaluatedObjectRejected', 'TranslateTest.CoreV2AnyLayoutAlteredHandlerFieldRejected', 'TranslateTest.CoreV2AssociativeMapCustomTypeOrPolicyRejected', 'TranslateTest.CoreV2AssociativeMapRenamedContainerStorageRejected', 'TranslateTest.CoreV2AssociativeMapRuntimeStorageGuardRejected', 'TranslateTest.CoreV2AssociativeSetCustomTypeOrPolicyRejected', 'TranslateTest.CoreV2AssociativeSetRenamedContainerStorageRejected', 'TranslateTest.CoreV2AssociativeSetRuntimeStorageGuardRejected', 'TranslateTest.CoreV2AssociativeUnorderedSetCustomTypeOrPolicyRejected', 'TranslateTest.CoreV2AssociativeUnorderedSetRenamedContainerStorageRejected', 'TranslateTest.CoreV2AssociativeUnorderedSetRuntimeStorageGuardRejected', 'TranslateTest.CoreV2AssociativeUnorderedMapNonDefaultKeyRejected', 'TranslateTest.CoreV2VariantMonostateValueForeignEmptyRejected', 'TranslateTest.CoreV2VariantMonostateValueRuntimeRedeclarationRejected', 'TranslateTest.CoreV2VariantIndexConstructionWrittenTagObjectRejected', 'TranslateTest.CoreV2VariantIndexConstructionEscapingTagRejected', 'TranslateTest.CoreV2VariantTypeConstructionWrittenTagObjectRejected', 'TranslateTest.CoreV2VariantTypeConstructionEffectfulTagRejected'])
        self.assertEqual(proof['original_test_names'], 8097)
        self.assertEqual(proof['selected_count'], 54)
        self.assertTrue(proof['all_non_test_source_retained'])
        for name in (b'variant-monostate-', b'variant-index-construction-', b'any-layout-', b'associative-'):
            self.assertIn(name, generated)

    def test_layout_in_place_rejects_altered_fixture_source_and_suffix(self):
        for altered in (self.layout_in_place_registered + b' ', self.layout_in_place_registered[:-1]):
            with self.assertRaises(AssertionError):
                self.adapter.restore_original_gtests(altered, self.layout_in_place_suffix)
            with self.assertRaises(AssertionError):
                self.adapter.restore_layout_in_place_history(altered)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_in_place_registered,
                                                 self.layout_in_place_suffix + b' ')


    def test_layout_in_place_any_retains_previous_case_bodies(self):
        self.assertEqual(self.layout_in_place_any_original + self.layout_in_place_any_suffix,
                         self.layout_in_place_any_registered)
        self.assertEqual(self.adapter.restore_layout_in_place_any_history(self.layout_in_place_any_original),
                         self.layout_in_place_original)
        generated, proof = self.extractor.extract(self.layout_in_place_any_original, ['TranslateTest.CoreV2AnyEmptyDefaultLocalRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyReceiverEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyTemporaryRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyMemberLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyArrayLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyUnprovedCopyRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyPointerCastMutableRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyPointerCastConstRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyPointerCastNullAndEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyPointerCastPointerTypeRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyCopyMoveRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyCopyCopyEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyAssignmentCopyIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyAssignmentOperatorNotationOrderRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyAssignmentExplicitAssignmentOrderRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyAssignmentMoveAndSelfRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyAssignmentSwapSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmptyAlteredObserverRejected', 'TranslateTest.CoreV2AnyEmptyAlteredResetRejected', 'TranslateTest.CoreV2AnyEmptyPointerCastValueFormRejected', 'TranslateTest.CoreV2AnyEmptyPointerCastUserRedeclarationRejected', 'TranslateTest.CoreV2AnyEmptyAssignmentRenamedSwapRejected'])
        self.assertEqual(proof['original_test_names'], 8119)
        self.assertEqual(proof['selected_count'], 22)
        self.assertTrue(proof['all_non_test_source_retained'])
        for name in (b'any-empty-assignment-', b'any-empty-array-', b'any-empty-pointer-cast-'):
            self.assertIn(name, generated)

    def test_layout_in_place_any_rejects_edited_source_and_suffix(self):
        for changed in (self.layout_in_place_any_registered + b' ', self.layout_in_place_any_registered[:-1]):
            with self.assertRaises(AssertionError):
                self.adapter.restore_original_gtests(changed, self.layout_in_place_any_suffix)
            with self.assertRaises(AssertionError):
                self.adapter.restore_layout_in_place_any_history(changed)
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_in_place_any_registered,
                                                 self.layout_in_place_any_suffix + b' ')


    def test_layout_variant_operations_retains_prior_source(self):
        self.assertEqual(self.layout_variant_operations_original + self.layout_variant_operations_suffix,
                         self.layout_variant_operations_registered)
        self.assertEqual(self.adapter.restore_layout_variant_operations_history(self.layout_variant_operations_original),
                         self.layout_in_place_any_original)
        generated, proof = self.extractor.extract(self.layout_variant_operations_original, ['TranslateTest.CoreV2MonostateComparisonAllSixRunAtBothOptimizations', 'TranslateTest.CoreV2MonostateComparisonOperandEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2MonostateComparisonExplicitFunctionRunAtBothOptimizations', 'TranslateTest.CoreV2VariantEmplaceIndexAndReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantEmplaceTypeAndRepeatedValueRunAtBothOptimizations', 'TranslateTest.CoreV2VariantEmplacePointerZeroRunAtBothOptimizations', 'TranslateTest.CoreV2VariantEmplaceEmptyAlternativeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantEmplaceReceiverBeforeInputRunAtBothOptimizations', 'TranslateTest.CoreV2MonostateComparisonSdkAddressRejected', 'TranslateTest.CoreV2VariantEmplaceWideningOperandRejected', 'TranslateTest.CoreV2VariantEmplaceVolatileOperandRejected', 'TranslateTest.CoreV2VariantEmplaceSourceOwnedRecordRejected'])
        self.assertEqual(proof['original_test_names'], 8131)
        self.assertEqual(proof['selected_count'], 12)
        self.assertTrue(proof['all_non_test_source_retained'])
        self.assertIn(b'monostate', generated)
        self.assertIn(b'.emplace<', generated)

    def test_layout_variant_operations_rejects_edited_source_and_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_variant_operations_history(self.layout_variant_operations_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_variant_operations_registered,
                                                 self.layout_variant_operations_suffix + b' ')


    def test_layout_adapter_retains_published_bodies(self):
        self.assertEqual(self.layout_adapter_original + self.layout_adapter_suffix, self.layout_adapter_registered)
        self.assertEqual(self.adapter.restore_layout_adapter_history(self.layout_adapter_original),
                         self.layout_variant_operations_original)
        output, evidence = self.extractor.extract(self.layout_adapter_original, ['TranslateTest.CoreV2AssociativeMultimapIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeMultimapAliasesRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeMultimapSizeofRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeMultimapAlignofRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeMultisetIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeMultisetAliasesRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeMultisetSizeofRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeMultisetAlignofRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeUnorderedMultisetIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeUnorderedMultisetAliasesRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeUnorderedMultisetSizeofRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeUnorderedMultisetAlignofRunAtBothOptimizations', 'TranslateTest.CoreV2DequeAdapterConstructionStackCopyDequeRunAtBothOptimizations', 'TranslateTest.CoreV2DequeAdapterConstructionQueueCopyConstDequeRunAtBothOptimizations', 'TranslateTest.CoreV2DequeAdapterConstructionQueueMoveDequeReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2DequeAdapterConstructionStackMoveDequeOnceRunAtBothOptimizations', 'TranslateTest.CoreV2AssociativeMultimapCustomTypeOrPolicyRejected', 'TranslateTest.CoreV2AssociativeMultimapRenamedContainerStorageRejected', 'TranslateTest.CoreV2AssociativeMultimapRuntimeStorageGuardRejected', 'TranslateTest.CoreV2AssociativeMultisetCustomTypeOrPolicyRejected', 'TranslateTest.CoreV2AssociativeMultisetRenamedContainerStorageRejected', 'TranslateTest.CoreV2AssociativeMultisetRuntimeStorageGuardRejected', 'TranslateTest.CoreV2AssociativeUnorderedMultisetCustomTypeOrPolicyRejected', 'TranslateTest.CoreV2AssociativeUnorderedMultisetRenamedContainerStorageRejected', 'TranslateTest.CoreV2AssociativeUnorderedMultisetRuntimeStorageGuardRejected', 'TranslateTest.CoreV2DequeAdapterConstructionVectorBackedStackRejected', 'TranslateTest.CoreV2DequeAdapterConstructionNonIntDequeRejected'])
        self.assertEqual(evidence['original_test_names'], 8158)
        self.assertEqual(evidence['selected_count'], 27)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'associative-unordered_multiset-', output)
        self.assertIn(b'deque-adapter-construction-stack-copy-deque', output)

    def test_layout_adapter_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_adapter_history(self.layout_adapter_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_adapter_registered, self.layout_adapter_suffix + b' ')


    def test_layout_assignment_visit_retains_published_bodies(self):
        self.assertEqual(self.layout_assignment_visit_original + self.layout_assignment_visit_suffix, self.layout_assignment_visit_registered)
        self.assertEqual(self.adapter.restore_layout_assignment_visit_history(self.layout_assignment_visit_original),
                         self.layout_adapter_original)
        output, evidence = self.extractor.extract(self.layout_assignment_visit_original, ['TranslateTest.CoreV2VariantValueAssignmentSwitchAndChainedResultRunAtBothOptimizations', 'TranslateTest.CoreV2VariantValueAssignmentSameAlternativeReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantValueAssignmentAssignmentSyntaxBindingOrderRunAtBothOptimizations', 'TranslateTest.CoreV2VariantValueAssignmentExplicitMemberBindingOrderRunAtBothOptimizations', 'TranslateTest.CoreV2VariantValueAssignmentPointerAndResetSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2VariantZeroVisitFunctionRunAtBothOptimizations', 'TranslateTest.CoreV2VariantZeroVisitPointerReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantZeroVisitFactoryEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2VariantZeroVisitVoidResultRunAtBothOptimizations', 'TranslateTest.CoreV2VariantValueAssignmentVolatileOperandRejected', 'TranslateTest.CoreV2VariantValueAssignmentUserDefinedConversionRejected', 'TranslateTest.CoreV2VariantValueAssignmentNontrivialAlternativeRejected', 'TranslateTest.CoreV2VariantZeroVisitRenamedValueWrapperRejected', 'TranslateTest.CoreV2VariantZeroVisitRenamedTableProjectionRejected'])
        self.assertEqual(evidence['original_test_names'], 8172)
        self.assertEqual(evidence['selected_count'], 14)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-value-assignment-assignment-syntax-binding-order', output)
        self.assertIn(b'variant-zero-visit-void-result', output)

    def test_layout_assignment_visit_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_assignment_visit_history(self.layout_assignment_visit_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_assignment_visit_registered, self.layout_assignment_visit_suffix + b' ')


    def test_layout_integral_visit_retains_published_bodies(self):
        self.assertEqual(self.layout_integral_visit_original + self.layout_integral_visit_suffix, self.layout_integral_visit_registered)
        self.assertEqual(self.adapter.restore_layout_integral_visit_history(self.layout_integral_visit_original),
                         self.layout_assignment_visit_original)
        output, evidence = self.extractor.extract(self.layout_integral_visit_original, ['TranslateTest.CoreV2VariantIntegralVisitActiveIndexChangesRunAtBothOptimizations', 'TranslateTest.CoreV2VariantIntegralVisitConstAndIntegralConversionRunAtBothOptimizations', 'TranslateTest.CoreV2VariantIntegralVisitCallbackAndReceiverEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2VariantIntegralVisitVoidResultRunAtBothOptimizations', 'TranslateTest.CoreV2VariantIntegralVisitRenamedGuardRejected', 'TranslateTest.CoreV2VariantIntegralVisitRenamedBaseSelectionRejected', 'TranslateTest.CoreV2VariantIntegralVisitGenericVisitorRejected'])
        self.assertEqual(evidence['original_test_names'], 8179)
        self.assertEqual(evidence['selected_count'], 7)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-integral-visit-active-index-changes', output)
        self.assertIn(b'variant-integral-visit-void-result', output)

    def test_layout_integral_visit_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_integral_visit_history(self.layout_integral_visit_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_integral_visit_registered, self.layout_integral_visit_suffix + b' ')


    def test_layout_any_integer_retains_published_bodies(self):
        self.assertEqual(self.layout_any_integer_original + self.layout_any_integer_suffix, self.layout_any_integer_registered)
        self.assertEqual(self.adapter.restore_layout_any_integer_history(self.layout_any_integer_original),
                         self.layout_integral_visit_original)
        output, evidence = self.extractor.extract(self.layout_any_integer_original, ['TranslateTest.CoreV2AnyIntRuntimeReferenceAndMismatchRunAtBothOptimizations', 'TranslateTest.CoreV2AnyIntCopyValueFromLvalueRunAtBothOptimizations', 'TranslateTest.CoreV2AnyIntCopyAndMoveConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2AnyIntTransferSwapAndResetRunAtBothOptimizations', 'TranslateTest.CoreV2AnyIntUnsupportedFloatingValueRejected', 'TranslateTest.CoreV2AnyIntRenamedPinnedStorageHandlerRejected'])
        self.assertEqual(evidence['original_test_names'], 8185)
        self.assertEqual(evidence['selected_count'], 6)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'any-int-runtime-reference-and-mismatch', output)
        self.assertIn(b'any-int-transfer-swap-and-reset', output)

        promoted, _ = self.extractor.extract(self.layout_any_integer_original,
            ['TranslateTest.CoreV2AnyLayoutRuntimeConstructionRunAtBothOptimizations'])
        self.assertIn(b'std::any value{7};', promoted)
        self.assertIn(b'"-O0", "-O2"', promoted)
        self.assertNotIn(b'CoreV2AnyLayoutRuntimeConstructionRejected',
                         self.layout_any_integer_original)

    def test_layout_any_integer_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_any_integer_history(self.layout_any_integer_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_any_integer_registered, self.layout_any_integer_suffix + b' ')


    def test_layout_two_variant_any_retains_published_bodies(self):
        self.assertEqual(self.layout_two_variant_any_original + self.layout_two_variant_any_suffix, self.layout_two_variant_any_registered)
        self.assertEqual(self.adapter.restore_layout_two_variant_any_history(self.layout_two_variant_any_original),
                         self.layout_any_integer_original)
        output, evidence = self.extractor.extract(self.layout_two_variant_any_original, ['TranslateTest.CoreV2VariantTwoVisitMixedActiveIndicesRunAtBothOptimizations', 'TranslateTest.CoreV2VariantTwoVisitConstOperandAndMutationRunAtBothOptimizations', 'TranslateTest.CoreV2VariantTwoVisitAliasAndEffectsWithVoidResultRunAtBothOptimizations', 'TranslateTest.CoreV2VariantTwoVisitRenamedMatrixIndexRejected', 'TranslateTest.CoreV2VariantTwoVisitRenamedMatrixDispatchRejected', 'TranslateTest.CoreV2VariantTwoVisitGenericVisitorRejected'])
        self.assertEqual(evidence['original_test_names'], 8191)
        self.assertEqual(evidence['selected_count'], 6)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-two-visit-mixed-active-indices', output)
        self.assertIn(b'variant-two-visit-const-operand-and-mutation', output)

    def test_layout_two_variant_any_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_two_variant_any_history(self.layout_two_variant_any_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_two_variant_any_registered, self.layout_two_variant_any_suffix + b' ')


    def test_layout_two_variant_any_tuple_retains_published_bodies(self):
        self.assertEqual(self.layout_two_variant_any_tuple_original + self.layout_two_variant_any_tuple_suffix, self.layout_two_variant_any_tuple_registered)
        self.assertEqual(self.adapter.restore_layout_two_variant_any_tuple_history(self.layout_two_variant_any_tuple_original),
                         self.layout_two_variant_any_original)
        output, evidence = self.extractor.extract(self.layout_two_variant_any_tuple_original, ['TranslateTest.CoreV2TupleBudgetDeep15ExecutionRunAtBothOptimizations', 'TranslateTest.CoreV2TupleBudgetDeep16ExecutionRunAtBothOptimizations'])
        self.assertEqual(evidence['original_test_names'], 8193)
        self.assertEqual(evidence['selected_count'], 2)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'tuple-budget-deep-15-execution', output)
        self.assertIn(b'tuple-budget-deep-16-execution', output)

    def test_layout_two_variant_any_tuple_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_two_variant_any_tuple_history(self.layout_two_variant_any_tuple_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_two_variant_any_tuple_registered, self.layout_two_variant_any_tuple_suffix + b' ')


    def test_layout_variant_any_tuple_visitor_retains_published_bodies(self):
        self.assertEqual(self.layout_variant_any_tuple_visitor_original + self.layout_variant_any_tuple_visitor_suffix, self.layout_variant_any_tuple_visitor_registered)
        self.assertEqual(self.adapter.restore_layout_variant_any_tuple_visitor_history(self.layout_variant_any_tuple_visitor_original),
                         self.layout_two_variant_any_tuple_original)
        output, evidence = self.extractor.extract(self.layout_variant_any_tuple_visitor_original, ['TranslateTest.CoreV2AnyInPlaceValueInitRunAtBothOptimizations', 'TranslateTest.CoreV2AnyInPlaceEvaluatesArgumentOnceRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmplaceIntegerReplacesAndReturnsReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2AnyEmplaceIntegerEvaluatesArrowBeforeArgumentRunAtBothOptimizations', 'TranslateTest.CoreV2VariantOwnedVisitConstBorrowRunAtBothOptimizations', 'TranslateTest.CoreV2VariantOwnedVisitOverloadByActiveAlternativeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantOwnedVisitVoidBorrowEvaluatedOnceRunAtBothOptimizations', 'TranslateTest.CoreV2AnyInPlaceOtherPayloadGuardRejected', 'TranslateTest.CoreV2AnyEmplaceOtherPayloadGuardRejected', 'TranslateTest.CoreV2AnyInPlaceRenamedHandlerInstallationGuardRejected', 'TranslateTest.CoreV2VariantOwnedVisitRenamedInvokeRejected', 'TranslateTest.CoreV2VariantOwnedVisitRenamedDispatchRejected', 'TranslateTest.CoreV2VariantOwnedVisitRenamedIndexRejected'])
        self.assertEqual(evidence['original_test_names'], 8206)
        self.assertEqual(evidence['selected_count'], 13)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'any-in-place-value-init', output)
        self.assertIn(b'variant-owned-visit-void-borrow-evaluated-once', output)

    def test_layout_variant_any_tuple_visitor_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_variant_any_tuple_visitor_history(self.layout_variant_any_tuple_visitor_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_variant_any_tuple_visitor_registered, self.layout_variant_any_tuple_visitor_suffix + b' ')


    def test_layout_variant_any_allocator_retains_published_bodies(self):
        self.assertEqual(self.layout_variant_any_allocator_original + self.layout_variant_any_allocator_suffix, self.layout_variant_any_allocator_registered)
        self.assertEqual(self.adapter.restore_layout_variant_any_allocator_history(self.layout_variant_any_allocator_original),
                         self.layout_variant_any_tuple_visitor_original)
        output, evidence = self.extractor.extract(self.layout_variant_any_allocator_original, ['TranslateTest.CoreV2AnyIntAssignAndReturnReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2AnyIntAssignReadsReferenceAfterReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2AnyIntMakeZeroInDestinationRunAtBothOptimizations', 'TranslateTest.CoreV2AnyIntMakeAtReturnBoundaryRunAtBothOptimizations', 'TranslateTest.CoreV2AnyIntConstValueAndBorrowedReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2AnyIntConstValueFromInPlaceConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2AnyIntMakeAndAssignWithCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ScopedAllocatorSameTypeCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ScopedAllocatorSameTypeMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ScopedAllocatorCopyAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2VariantThreeVisitFunctionAndPointerRunAtBothOptimizations', 'TranslateTest.CoreV2VariantThreeVisitConstOverloadedVisitorRunAtBothOptimizations', 'TranslateTest.CoreV2VariantThreeVisitAliasedOperandsAndVoidRunAtBothOptimizations', 'TranslateTest.CoreV2AnyIntAssignOtherPayloadGuardRejected', 'TranslateTest.CoreV2AnyIntMakeRenamedInstallationGuardRejected', 'TranslateTest.CoreV2AnyIntCastWithoutActiveStateEvidenceRejected', 'TranslateTest.CoreV2ScopedAllocatorRenamedStorageCopyGuardRejected', 'TranslateTest.CoreV2ScopedAllocatorInnerPackCopyGuardRejected', 'TranslateTest.CoreV2VariantThreeVisitRenamedValuelessGuardRejected', 'TranslateTest.CoreV2VariantThreeVisitTemporaryOperandRejected', 'TranslateTest.CoreV2VariantThreeVisitMatrixCapacityRejected', 'TranslateTest.CoreV2VariantThreeVisitFourOperandsRejected'])
        self.assertEqual(evidence['original_test_names'], 8228)
        self.assertEqual(evidence['selected_count'], 22)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'any-int-make-and-assign-with-copy', output)
        self.assertIn(b'variant-three-visit-aliased-operands-and-void', output)

    def test_layout_variant_any_allocator_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_variant_any_allocator_history(self.layout_variant_any_allocator_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_variant_any_allocator_registered, self.layout_variant_any_allocator_suffix + b' ')


    def test_layout_variant_any_allocator_equality_retains_published_bodies(self):
        self.assertEqual(self.layout_variant_any_allocator_equality_original + self.layout_variant_any_allocator_equality_suffix, self.layout_variant_any_allocator_equality_registered)
        self.assertEqual(self.adapter.restore_layout_variant_any_allocator_equality_history(self.layout_variant_any_allocator_equality_original),
                         self.layout_variant_any_allocator_original)
        output, evidence = self.extractor.extract(self.layout_variant_any_allocator_equality_original, ['TranslateTest.CoreV2VariantEqualityMatchingAndDifferentLiveAlternativesRunAtBothOptimizations', 'TranslateTest.CoreV2VariantEqualityDuplicateTypesRetainIndexRunAtBothOptimizations', 'TranslateTest.CoreV2VariantEqualityAliasedOperandsEvaluateOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantEqualityRenamedDiagonalVisitorRejected', 'TranslateTest.CoreV2VariantEqualityRenamedConversionPolicyRejected', 'TranslateTest.CoreV2VariantEqualityFloatingAlternativeRejected'])
        self.assertEqual(evidence['original_test_names'], 8234)
        self.assertEqual(evidence['selected_count'], 6)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-equality-matching-and-different-live-alternatives', output)
        self.assertIn(b'variant-equality-aliased-operands-evaluate-once', output)

    def test_layout_variant_any_allocator_equality_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_variant_any_allocator_equality_history(self.layout_variant_any_allocator_equality_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_variant_any_allocator_equality_registered, self.layout_variant_any_allocator_equality_suffix + b' ')


    def test_layout_variant_ordering_retains_published_bodies(self):
        self.assertEqual(self.layout_variant_ordering_original + self.layout_variant_ordering_suffix, self.layout_variant_ordering_registered)
        self.assertEqual(self.adapter.restore_layout_variant_ordering_history(self.layout_variant_ordering_original),
                         self.layout_variant_any_allocator_equality_original)
        output, evidence = self.extractor.extract(self.layout_variant_ordering_original, ['TranslateTest.CoreV2VariantOrderingIndexBeforeValueRunAtBothOptimizations', 'TranslateTest.CoreV2VariantOrderingSignedValuesAndDuplicateTypesRunAtBothOptimizations', 'TranslateTest.CoreV2VariantOrderingOnceOnlyConstOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2VariantOrderingRenamedPolicyRejected', 'TranslateTest.CoreV2VariantOrderingTemporaryOperandRejected', 'TranslateTest.CoreV2VariantOrderingFloatingAlternativeRejected'])
        self.assertEqual(evidence['original_test_names'], 8240)
        self.assertEqual(evidence['selected_count'], 6)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-ordering-index-before-value', output)
        self.assertIn(b'variant-ordering-once-only-const-operands', output)

    def test_layout_variant_ordering_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_variant_ordering_history(self.layout_variant_ordering_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_variant_ordering_registered, self.layout_variant_ordering_suffix + b' ')


    def test_layout_variant_monostate_retains_published_bodies(self):
        self.assertEqual(self.layout_variant_monostate_original + self.layout_variant_monostate_suffix, self.layout_variant_monostate_registered)
        self.assertEqual(self.adapter.restore_layout_variant_monostate_history(self.layout_variant_monostate_original),
                         self.layout_variant_ordering_original)
        output, evidence = self.extractor.extract(self.layout_variant_monostate_original, ['TranslateTest.CoreV2VariantMonostateComparisonSameIndexHasNoPayloadOrderRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateComparisonDistinctEmptyAlternativeIndexesRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateComparisonReplacementEmptyClassRejected', 'TranslateTest.CoreV2VariantMonostateComparisonRenamedSdkMonostateRejected'])
        self.assertEqual(evidence['original_test_names'], 8244)
        self.assertEqual(evidence['selected_count'], 4)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-monostate-comparison-same-index-has-no-payload-order', output)
        self.assertIn(b'variant-monostate-comparison-distinct-empty-alternative-indexes', output)

    def test_layout_variant_monostate_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_variant_monostate_history(self.layout_variant_monostate_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_variant_monostate_registered, self.layout_variant_monostate_suffix + b' ')


    def test_layout_variant_monostate_hash_retains_published_bodies(self):
        self.assertEqual(self.layout_variant_monostate_hash_original + self.layout_variant_monostate_hash_suffix, self.layout_variant_monostate_hash_registered)
        self.assertEqual(self.adapter.restore_layout_variant_monostate_hash_history(self.layout_variant_monostate_hash_original),
                         self.layout_variant_monostate_original)
        output, evidence = self.extractor.extract(self.layout_variant_monostate_hash_original, ['TranslateTest.CoreV2VariantMonostateHashTemporaryRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateHashReceiverAndOperandOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateHashAlternateSdkSpellingRejected', 'TranslateTest.CoreV2VariantMonostateHashStandaloneMemberPointerRejected'])
        self.assertEqual(evidence['original_test_names'], 8248)
        self.assertEqual(evidence['selected_count'], 4)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-monostate-hash-temporary', output)
        self.assertIn(b'variant-monostate-hash-receiver-and-operand-once', output)

    def test_layout_variant_monostate_hash_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_variant_monostate_hash_history(self.layout_variant_monostate_hash_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_variant_monostate_hash_registered, self.layout_variant_monostate_hash_suffix + b' ')


    def test_layout_variant_visit_alternatives_retains_published_bodies(self):
        self.assertEqual(self.layout_variant_visit_alternatives_original + self.layout_variant_visit_alternatives_suffix, self.layout_variant_visit_alternatives_registered)
        self.assertEqual(self.adapter.restore_layout_variant_visit_alternatives_history(self.layout_variant_visit_alternatives_original),
                         self.layout_variant_monostate_hash_original)
        output, evidence = self.extractor.extract(self.layout_variant_visit_alternatives_original, ['TranslateTest.CoreV2VariantVisitAlternativesFunctionReferenceAliasRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitAlternativesMixedConstAndMutableBindingsRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitAlternativesMonostateValueCopyRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitAlternativesExactPointerAndFloatingAlternativesRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitAlternativesRenamedExhaustiveCheckRejected', 'TranslateTest.CoreV2VariantVisitAlternativesReferenceToConvertedTemporaryRejected', 'TranslateTest.CoreV2VariantVisitAlternativesVolatileReferenceRejected', 'TranslateTest.CoreV2VariantVisitAlternativesReferenceResultRejected'])
        self.assertEqual(evidence['original_test_names'], 8256)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-visit-alternatives-function-reference-alias', output)
        self.assertIn(b'variant-visit-alternatives-mixed-const-and-mutable-bindings', output)

    def test_layout_variant_visit_alternatives_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_layout_variant_visit_alternatives_history(self.layout_variant_visit_alternatives_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.layout_variant_visit_alternatives_registered, self.layout_variant_visit_alternatives_suffix + b' ')


    def test_ordered_observer_query_retains_published_bodies(self):
        self.assertEqual(self.ordered_observer_query_original + self.ordered_observer_query_suffix, self.ordered_observer_query_registered)
        self.assertEqual(self.adapter.restore_ordered_observer_query_history(self.ordered_observer_query_original),
                         self.layout_variant_visit_alternatives_original)
        output, evidence = self.extractor.extract(self.ordered_observer_query_original, ['TranslateTest.CoreV2OrderedObserverQueryMapObserverSignaturesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedObserverQuerySetObserverSignaturesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedObserverQueryMultimapObserverSignaturesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedObserverQueryMultisetObserverSignaturesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedObserverQueryOverriddenKeyTypeRejected', 'TranslateTest.CoreV2OrderedObserverQueryRenamedSdkMemberRejected', 'TranslateTest.CoreV2OrderedObserverQueryObserverDoesNotAdmitStorageRejected'])
        self.assertEqual(evidence['original_test_names'], 8263)
        self.assertEqual(evidence['selected_count'], 7)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-observer-query-map-observer-signatures', output)
        self.assertIn(b'ordered-observer-query-multiset-observer-signatures', output)

    def test_ordered_observer_query_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_observer_query_history(self.ordered_observer_query_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_observer_query_registered, self.ordered_observer_query_suffix + b' ')


    def test_monostate_adapter_hash_retains_published_bodies(self):
        self.assertEqual(self.monostate_adapter_hash_original + self.monostate_adapter_hash_suffix, self.monostate_adapter_hash_registered)
        self.assertEqual(self.adapter.restore_monostate_adapter_hash_history(self.monostate_adapter_hash_original),
                         self.ordered_observer_query_original)
        output, evidence = self.extractor.extract(self.monostate_adapter_hash_original, ['TranslateTest.CoreV2MonostateAdapterHashDirectInvokeRunAtBothOptimizations', 'TranslateTest.CoreV2MonostateAdapterHashTupleOfReferencesRunAtBothOptimizations', 'TranslateTest.CoreV2MonostateAdapterHashReferenceWrapperCallRunAtBothOptimizations', 'TranslateTest.CoreV2MonostateAdapterHashWrappedHasherThroughInvokeRunAtBothOptimizations', 'TranslateTest.CoreV2MonostateAdapterHashSourceConversionRejected', 'TranslateTest.CoreV2MonostateAdapterHashRenamedSdkMonostateRejected', 'TranslateTest.CoreV2MonostateAdapterHashMemberAddressThroughInvokeRejected'])
        self.assertEqual(evidence['original_test_names'], 8270)
        self.assertEqual(evidence['selected_count'], 7)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'monostate-adapter-hash-direct-invoke', output)
        self.assertIn(b'monostate-adapter-hash-tuple-of-references', output)

    def test_monostate_adapter_hash_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_monostate_adapter_hash_history(self.monostate_adapter_hash_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.monostate_adapter_hash_registered, self.monostate_adapter_hash_suffix + b' ')


    def test_variant_guarded_get_retains_published_bodies(self):
        self.assertEqual(self.variant_guarded_get_original + self.variant_guarded_get_suffix, self.variant_guarded_get_registered)
        self.assertEqual(self.adapter.restore_variant_guarded_get_history(self.variant_guarded_get_original),
                         self.monostate_adapter_hash_original)
        output, evidence = self.extractor.extract(self.variant_guarded_get_original, ['TranslateTest.CoreV2VariantGuardedGetMutableReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantGuardedGetConstReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantGuardedGetShortCircuitRunAtBothOptimizations', 'TranslateTest.CoreV2VariantGuardedGetRecheckAfterEmplaceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantGuardedGetGuardForOtherObjectRejected', 'TranslateTest.CoreV2VariantGuardedGetGuardForOtherAlternativeRejected', 'TranslateTest.CoreV2VariantGuardedGetChangedAfterGuardRejected', 'TranslateTest.CoreV2VariantGuardedGetFalsePathRejected'])
        self.assertEqual(evidence['original_test_names'], 8278)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-guarded-get-mutable-reference', output)
        self.assertIn(b'variant-guarded-get-const-reference', output)

    def test_variant_guarded_get_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_guarded_get_history(self.variant_guarded_get_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_guarded_get_registered, self.variant_guarded_get_suffix + b' ')


    def test_any_unsigned_inline_retains_published_bodies(self):
        self.assertEqual(self.any_unsigned_inline_original + self.any_unsigned_inline_suffix, self.any_unsigned_inline_registered)
        self.assertEqual(self.adapter.restore_any_unsigned_inline_history(self.any_unsigned_inline_original),
                         self.variant_guarded_get_original)
        output, evidence = self.extractor.extract(self.any_unsigned_inline_original, ['TranslateTest.CoreV2AnyUnsignedInlineConstructorAndTypedPointerRunAtBothOptimizations', 'TranslateTest.CoreV2AnyUnsignedInlineInPlaceAndConstValueRunAtBothOptimizations', 'TranslateTest.CoreV2AnyUnsignedInlineFactoryCopyMoveAndResetRunAtBothOptimizations', 'TranslateTest.CoreV2AnyUnsignedInlineChangeIntegerKindRunAtBothOptimizations', 'TranslateTest.CoreV2AnyUnsignedInlineUnprovedSignedValueCastRejected', 'TranslateTest.CoreV2AnyUnsignedInlineUnprovedUnsignedValueCastRejected', 'TranslateTest.CoreV2AnyUnsignedInlineRenamedUnsignedHandlerRejected', 'TranslateTest.CoreV2AnyUnsignedInlineUnsignedLongIsNotUnsignedIntRejected'])
        self.assertEqual(evidence['original_test_names'], 8286)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'any-unsigned-inline-constructor-and-typed-pointer', output)
        self.assertIn(b'any-unsigned-inline-change-integer-kind', output)

    def test_any_unsigned_inline_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_any_unsigned_inline_history(self.any_unsigned_inline_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.any_unsigned_inline_registered, self.any_unsigned_inline_suffix + b' ')


    def test_variant_get_early_return_retains_published_bodies(self):
        self.assertEqual(self.variant_get_early_return_original + self.variant_get_early_return_suffix, self.variant_get_early_return_registered)
        self.assertEqual(self.adapter.restore_variant_get_early_return_history(self.variant_get_early_return_original),
                         self.any_unsigned_inline_original)
        output, evidence = self.extractor.extract(self.variant_get_early_return_original, ['TranslateTest.CoreV2VariantGetEarlyReturnReturnsOnDifferentTypeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantGetEarlyReturnReturnsOnDifferentIndexRunAtBothOptimizations', 'TranslateTest.CoreV2VariantGetEarlyReturnCheckedElseBranchRunAtBothOptimizations', 'TranslateTest.CoreV2VariantGetEarlyReturnScopeLocalAfterReturnRunAtBothOptimizations', 'TranslateTest.CoreV2VariantGetEarlyReturnFailingBranchFallsThroughRejected', 'TranslateTest.CoreV2VariantGetEarlyReturnDestroyedIfInitializerRejected', 'TranslateTest.CoreV2VariantGetEarlyReturnInterveningMutationRejected', 'TranslateTest.CoreV2VariantGetEarlyReturnReturnGuardOnOtherObjectRejected'])
        self.assertEqual(evidence['original_test_names'], 8294)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-get-early-return-returns-on-different-type', output)
        self.assertIn(b'variant-get-early-return-checked-else-branch', output)

    def test_variant_get_early_return_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_get_early_return_history(self.variant_get_early_return_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_get_early_return_registered, self.variant_get_early_return_suffix + b' ')


    def test_ordered_empty_owner_retains_published_bodies(self):
        self.assertEqual(self.ordered_empty_owner_original + self.ordered_empty_owner_suffix, self.ordered_empty_owner_registered)
        self.assertEqual(self.adapter.restore_ordered_empty_owner_history(self.ordered_empty_owner_original),
                         self.variant_get_early_return_original)
        output, evidence = self.extractor.extract(self.ordered_empty_owner_original, ['TranslateTest.CoreV2OrderedEmptyOwnerMapObserversRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedEmptyOwnerConstMultimapRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedEmptyOwnerSetReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedEmptyOwnerMultisetScopedOwnersRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedEmptyOwnerCustomComparatorRejected', 'TranslateTest.CoreV2OrderedEmptyOwnerDifferentKeyRejected', 'TranslateTest.CoreV2OrderedEmptyOwnerSetInsertRejected', 'TranslateTest.CoreV2OrderedEmptyOwnerMapCopyRejected'])
        self.assertEqual(evidence['original_test_names'], 8302)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-empty-owner-map-observers', output)
        self.assertIn(b'ordered-empty-owner-multiset-scoped-owners', output)

        promoted, _ = self.extractor.extract(self.ordered_empty_owner_original,
            ['TranslateTest.CoreV2OrderedEmptyOwnerOriginalMapRunsAtBothOptimizations'])
        self.assertIn(b'return values.empty() ? 0 : 1;', promoted)
        self.assertIn(b'"-O0", "-O2"', promoted)
        self.assertNotIn(b'CoreV2OrderedObserverQueryObserverDoesNotAdmitStorageRejected',
                         self.ordered_empty_owner_original)

    def test_ordered_empty_owner_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_empty_owner_history(self.ordered_empty_owner_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_empty_owner_registered, self.ordered_empty_owner_suffix + b' ')


    def test_ordered_max_size_retains_published_bodies(self):
        self.assertEqual(self.ordered_max_size_original + self.ordered_max_size_suffix, self.ordered_max_size_registered)
        self.assertEqual(self.adapter.restore_ordered_max_size_history(self.ordered_max_size_original),
                         self.ordered_empty_owner_original)
        output, evidence = self.extractor.extract(self.ordered_max_size_original, ['TranslateTest.CoreV2OrderedMaxSizeMapRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMaxSizeConstMultimapRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMaxSizeSetReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMaxSizeMultisetRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMaxSizeDifferentElementRejected', 'TranslateTest.CoreV2OrderedMaxSizeMutableTreesRejected', 'TranslateTest.CoreV2OrderedMaxSizeCustomComparatorRejected', 'TranslateTest.CoreV2OrderedMaxSizeTemporaryRejected'])
        self.assertEqual(evidence['original_test_names'], 8310)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-max-size-const-multimap', output)
        self.assertIn(b'ordered-max-size-set-receiver-once', output)

    def test_ordered_max_size_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_max_size_history(self.ordered_max_size_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_max_size_registered, self.ordered_max_size_suffix + b' ')


    def test_any_bool_inline_retains_published_bodies(self):
        self.assertEqual(self.any_bool_inline_original + self.any_bool_inline_suffix, self.any_bool_inline_registered)
        self.assertEqual(self.adapter.restore_any_bool_inline_history(self.any_bool_inline_original),
                         self.ordered_max_size_original)
        output, evidence = self.extractor.extract(self.any_bool_inline_original, ['TranslateTest.CoreV2AnyBoolInlineTypedMutablePointerRunAtBothOptimizations', 'TranslateTest.CoreV2AnyBoolInlineFactoryEmplaceResetRunAtBothOptimizations', 'TranslateTest.CoreV2AnyBoolInlineCopyMoveAndAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2AnyBoolInlineConstantActiveValueRunAtBothOptimizations', 'TranslateTest.CoreV2AnyBoolInlineValueMismatchRejected', 'TranslateTest.CoreV2AnyBoolInlineDynamicValueTagRejected', 'TranslateTest.CoreV2AnyBoolInlinePointerPayloadRejected', 'TranslateTest.CoreV2AnyBoolInlineMutableReferenceCastRejected'])
        self.assertEqual(evidence['original_test_names'], 8318)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'any-bool-inline-constant-active-value', output)
        self.assertIn(b'any-bool-inline-typed-mutable-pointer', output)

    def test_any_bool_inline_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_any_bool_inline_history(self.any_bool_inline_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.any_bool_inline_registered, self.any_bool_inline_suffix + b' ')


    def test_empty_hash_set_retains_published_bodies(self):
        self.assertEqual(self.empty_hash_set_original + self.empty_hash_set_suffix, self.empty_hash_set_registered)
        self.assertEqual(self.adapter.restore_empty_hash_set_history(self.empty_hash_set_original),
                         self.any_bool_inline_original)
        output, evidence = self.extractor.extract(self.empty_hash_set_original, ['TranslateTest.CoreV2EmptyHashSetSetSizeRunAtBothOptimizations', 'TranslateTest.CoreV2EmptyHashSetConstMultisetRunAtBothOptimizations', 'TranslateTest.CoreV2EmptyHashSetReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2EmptyHashSetScopedMultisetRunAtBothOptimizations', 'TranslateTest.CoreV2EmptyHashSetCustomHashRejected', 'TranslateTest.CoreV2EmptyHashSetInsertRejected', 'TranslateTest.CoreV2EmptyHashSetCopyRejected', 'TranslateTest.CoreV2EmptyHashSetLoadFactorSetterRejected'])
        self.assertEqual(evidence['original_test_names'], 8326)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'empty-hash-set-set-size', output)
        self.assertIn(b'empty-hash-set-receiver-once', output)

    def test_empty_hash_set_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_empty_hash_set_history(self.empty_hash_set_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.empty_hash_set_registered, self.empty_hash_set_suffix + b' ')


    def test_any_float_inline_retains_published_bodies(self):
        self.assertEqual(self.any_float_inline_original + self.any_float_inline_suffix, self.any_float_inline_registered)
        self.assertEqual(self.adapter.restore_any_float_inline_history(self.any_float_inline_original),
                         self.empty_hash_set_original)
        output, evidence = self.extractor.extract(self.any_float_inline_original, ['TranslateTest.CoreV2AnyFloatInlinePointerWriteRunAtBothOptimizations', 'TranslateTest.CoreV2AnyFloatInlineImmutableValueRunAtBothOptimizations', 'TranslateTest.CoreV2AnyFloatInlineFactoryEmplaceResetRunAtBothOptimizations', 'TranslateTest.CoreV2AnyFloatInlineCopyMoveAndAssignRunAtBothOptimizations', 'TranslateTest.CoreV2AnyFloatInlineLongDoubleOwnerRejected', 'TranslateTest.CoreV2AnyFloatInlineMutableReferenceRejected', 'TranslateTest.CoreV2AnyFloatInlineUnknownActiveValueRejected', 'TranslateTest.CoreV2AnyFloatInlineMismatchedImmutableValueRejected'])
        self.assertEqual(evidence['original_test_names'], 8334)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'any-float-inline-immutable-value', output)
        self.assertIn(b'any-float-inline-pointer-write', output)

    def test_any_float_inline_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_any_float_inline_history(self.any_float_inline_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.any_float_inline_registered, self.any_float_inline_suffix + b' ')


    def test_unordered_empty_load_factor_retains_published_bodies(self):
        self.assertEqual(self.unordered_empty_load_factor_original + self.unordered_empty_load_factor_suffix, self.unordered_empty_load_factor_registered)
        self.assertEqual(self.adapter.restore_unordered_empty_load_factor_history(self.unordered_empty_load_factor_original),
                         self.any_float_inline_original)
        output, evidence = self.extractor.extract(self.unordered_empty_load_factor_original, ['TranslateTest.CoreV2UnorderedEmptyLoadFactorEmptySetRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedEmptyLoadFactorEmptyMultisetRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedEmptyLoadFactorSingleReceiverEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedEmptyLoadFactorNestedScopeRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedEmptyLoadFactorCustomHashRejected', 'TranslateTest.CoreV2UnorderedEmptyLoadFactorDifferentKeyRejected', 'TranslateTest.CoreV2UnorderedEmptyLoadFactorRehashRejected', 'TranslateTest.CoreV2UnorderedEmptyLoadFactorPointerReceiverRejected'])
        self.assertEqual(evidence['original_test_names'], 8342)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-empty-load-factor-empty-set', output)
        self.assertIn(b'unordered-empty-load-factor-single-receiver-evaluation', output)

    def test_unordered_empty_load_factor_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_empty_load_factor_history(self.unordered_empty_load_factor_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_empty_load_factor_registered, self.unordered_empty_load_factor_suffix + b' ')


    def test_unordered_empty_capacity_retains_published_bodies(self):
        self.assertEqual(self.unordered_empty_capacity_original + self.unordered_empty_capacity_suffix, self.unordered_empty_capacity_registered)
        self.assertEqual(self.adapter.restore_unordered_empty_capacity_history(self.unordered_empty_capacity_original),
                         self.unordered_empty_load_factor_original)
        output, evidence = self.extractor.extract(self.unordered_empty_capacity_original, ['TranslateTest.CoreV2UnorderedEmptyCapacitySetMaxSizeRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedEmptyCapacityMultisetMaxBucketsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedEmptyCapacitySingleReceiverEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedEmptyCapacityNestedMultisetRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedEmptyCapacityCustomHashRejected', 'TranslateTest.CoreV2UnorderedEmptyCapacityNonIntKeyRejected', 'TranslateTest.CoreV2UnorderedEmptyCapacityArrowReceiverRejected', 'TranslateTest.CoreV2UnorderedEmptyCapacityNonemptyOwnerRejected'])
        self.assertEqual(evidence['original_test_names'], 8350)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-empty-capacity-set-max-size', output)
        self.assertIn(b'unordered-empty-capacity-single-receiver-evaluation', output)

    def test_unordered_empty_capacity_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_empty_capacity_history(self.unordered_empty_capacity_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_empty_capacity_registered, self.unordered_empty_capacity_suffix + b' ')


    def test_unordered_lookup_policies_retains_published_bodies(self):
        self.assertEqual(self.unordered_lookup_policies_original + self.unordered_lookup_policies_suffix, self.unordered_lookup_policies_registered)
        self.assertEqual(self.adapter.restore_unordered_lookup_policies_history(self.unordered_lookup_policies_original),
                         self.unordered_empty_capacity_original)
        output, evidence = self.extractor.extract(self.unordered_lookup_policies_original, ['TranslateTest.CoreV2UnorderedLookupPoliciesSetHashValueRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedLookupPoliciesMultisetEqualityValueRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedLookupPoliciesHashReceiverEvaluatedOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedLookupPoliciesEquivalentCopiesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedLookupPoliciesCustomHashRejected', 'TranslateTest.CoreV2UnorderedLookupPoliciesCustomEqualityRejected', 'TranslateTest.CoreV2UnorderedLookupPoliciesArrowReceiverRejected', 'TranslateTest.CoreV2UnorderedLookupPoliciesNonemptyOwnerRejected'])
        self.assertEqual(evidence['original_test_names'], 8358)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-lookup-policies-set-hash-value', output)
        self.assertIn(b'unordered-lookup-policies-hash-receiver-evaluated-once', output)

    def test_unordered_lookup_policies_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_lookup_policies_history(self.unordered_lookup_policies_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_lookup_policies_registered, self.unordered_lookup_policies_suffix + b' ')


    def test_unordered_load_limit_retains_published_bodies(self):
        self.assertEqual(self.unordered_load_limit_original + self.unordered_load_limit_suffix, self.unordered_load_limit_registered)
        self.assertEqual(self.adapter.restore_unordered_load_limit_history(self.unordered_load_limit_original),
                         self.unordered_lookup_policies_original)
        output, evidence = self.extractor.extract(self.unordered_load_limit_original, ['TranslateTest.CoreV2UnorderedLoadLimitSetUpdateRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedLoadLimitMultisetUpdateRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedLoadLimitReceiverBeforeArgumentRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedLoadLimitIndependentEmptyOwnersRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedLoadLimitCustomHashRejected', 'TranslateTest.CoreV2UnorderedLoadLimitNonIntKeyRejected', 'TranslateTest.CoreV2UnorderedLoadLimitArrowReceiverRejected', 'TranslateTest.CoreV2UnorderedLoadLimitNonemptyOwnerRejected'])
        self.assertEqual(evidence['original_test_names'], 8366)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-load-limit-set-update', output)
        self.assertIn(b'unordered-load-limit-receiver-before-argument', output)

    def test_unordered_load_limit_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_load_limit_history(self.unordered_load_limit_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_load_limit_registered, self.unordered_load_limit_suffix + b' ')


    def test_any_wide_inline_retains_published_bodies(self):
        self.assertEqual(self.any_wide_inline_original + self.any_wide_inline_suffix, self.any_wide_inline_registered)
        self.assertEqual(self.adapter.restore_any_wide_inline_history(self.any_wide_inline_original),
                         self.unordered_load_limit_original)
        output, evidence = self.extractor.extract(self.any_wide_inline_original, ['TranslateTest.CoreV2AnyWideInlineDoublePointerPrecisionRunAtBothOptimizations', 'TranslateTest.CoreV2AnyWideInlineDoubleInPlaceDefaultRunAtBothOptimizations', 'TranslateTest.CoreV2AnyWideInlineWideSignedValueMoveRunAtBothOptimizations', 'TranslateTest.CoreV2AnyWideInlineWideUnsignedEmplaceRunAtBothOptimizations', 'TranslateTest.CoreV2AnyWideInlineWideTagsAndSwapRunAtBothOptimizations', 'TranslateTest.CoreV2AnyWideInlineWideInputOnceRunAtBothOptimizations', 'TranslateTest.CoreV2AnyWideInlineMutableWideReferenceRejected', 'TranslateTest.CoreV2AnyWideInlineUnknownWideValueRejected', 'TranslateTest.CoreV2AnyWideInlineMismatchedWideValueRejected', 'TranslateTest.CoreV2AnyWideInlineRecordConversionRejected'])
        self.assertEqual(evidence['original_test_names'], 8376)
        self.assertEqual(evidence['selected_count'], 10)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'any-wide-inline-double-pointer-precision', output)
        self.assertIn(b'any-wide-inline-wide-input-once', output)

    def test_any_wide_inline_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_any_wide_inline_history(self.any_wide_inline_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.any_wide_inline_registered, self.any_wide_inline_suffix + b' ')


    def test_ordered_comparator_retains_published_bodies(self):
        self.assertEqual(self.ordered_comparator_original + self.ordered_comparator_suffix, self.ordered_comparator_registered)
        self.assertEqual(self.adapter.restore_ordered_comparator_history(self.ordered_comparator_original),
                         self.any_wide_inline_original)
        output, evidence = self.extractor.extract(self.ordered_comparator_original, ['TranslateTest.CoreV2OrderedComparatorSetKeyAndValueRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedComparatorMultisetConstValueRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedComparatorMapKeyWrapperRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedComparatorMultimapKeyWrapperRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedComparatorCustomComparatorRejected', 'TranslateTest.CoreV2OrderedComparatorMapValueComparatorRejected', 'TranslateTest.CoreV2OrderedComparatorNonDefaultKeyRejected', 'TranslateTest.CoreV2OrderedComparatorArrowReceiverRejected'])
        self.assertEqual(evidence['original_test_names'], 8384)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-comparator-set-key-and-value', output)
        self.assertIn(b'ordered-comparator-map-key-wrapper', output)

    def test_ordered_comparator_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_comparator_history(self.ordered_comparator_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_comparator_registered, self.ordered_comparator_suffix + b' ')


    def test_unordered_bucket_storage_retains_published_bodies(self):
        self.assertEqual(self.unordered_bucket_storage_original + self.unordered_bucket_storage_suffix, self.unordered_bucket_storage_registered)
        self.assertEqual(self.adapter.restore_unordered_bucket_storage_history(self.unordered_bucket_storage_original),
                         self.ordered_comparator_original)
        output, evidence = self.extractor.extract(self.unordered_bucket_storage_original, ['TranslateTest.CoreV2UnorderedBucketStorageUniqueRehashRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedBucketStorageMultiReserveLimitRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedBucketStorageResizeArgumentsOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedBucketStorageBucketAllocationAndReleaseRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedBucketStorageCustomHasherRejected', 'TranslateTest.CoreV2UnorderedBucketStorageDifferentKeyRejected', 'TranslateTest.CoreV2UnorderedBucketStoragePointerReceiverRejected', 'TranslateTest.CoreV2UnorderedBucketStorageNonemptyOwnerRejected'])
        self.assertEqual(evidence['original_test_names'], 8392)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-bucket-storage-unique-rehash', output)
        self.assertIn(b'unordered-bucket-storage-bucket-allocation-and-release', output)

    def test_unordered_bucket_storage_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_bucket_storage_history(self.unordered_bucket_storage_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_bucket_storage_registered, self.unordered_bucket_storage_suffix + b' ')


    def test_unordered_set_values_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_values_original + self.unordered_set_values_suffix, self.unordered_set_values_registered)
        self.assertEqual(self.adapter.restore_unordered_set_values_history(self.unordered_set_values_original),
                         self.unordered_bucket_storage_original)
        output, evidence = self.extractor.extract(self.unordered_set_values_original, ['TranslateTest.CoreV2UnorderedSetValuesBracesDuplicatesAndCountRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetValuesListInputOrderRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetValuesNonemptyRehashAndBucketsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetValuesClearRetainsBucketCapacityRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetValuesDifferentKeyListRejected', 'TranslateTest.CoreV2UnorderedSetValuesCustomKeyEqualityRejected', 'TranslateTest.CoreV2UnorderedSetValuesMultipleKeyOwnerRejected', 'TranslateTest.CoreV2UnorderedSetValuesArrowCountRejected'])
        self.assertEqual(evidence['original_test_names'], 8400)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-values-braces-duplicates-and-count', output)
        self.assertIn(b'unordered-set-values-clear-retains-bucket-capacity', output)

    def test_unordered_set_values_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_values_history(self.unordered_set_values_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_values_registered, self.unordered_set_values_suffix + b' ')


    def test_unordered_set_modifiers_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_modifiers_original + self.unordered_set_modifiers_suffix, self.unordered_set_modifiers_registered)
        self.assertEqual(self.adapter.restore_unordered_set_modifiers_history(self.unordered_set_modifiers_original),
                         self.unordered_set_values_original)
        output, evidence = self.extractor.extract(self.unordered_set_modifiers_original, ['TranslateTest.CoreV2UnorderedSetModifiersEraseCollisionsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetModifiersReceiverBeforeModifierArgumentsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetModifiersInsertAfterClearRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetModifiersEraseReleasesOneNodeRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetModifiersDifferentKeyRejected', 'TranslateTest.CoreV2UnorderedSetModifiersAlternateHashRejected', 'TranslateTest.CoreV2UnorderedSetModifiersMultiKeyEraseRejected', 'TranslateTest.CoreV2UnorderedSetModifiersPointerReceiverRejected'])
        self.assertEqual(evidence['original_test_names'], 8408)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-modifiers-erase-collisions', output)
        self.assertIn(b'unordered-set-modifiers-erase-releases-one-node', output)

    def test_unordered_set_modifiers_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_modifiers_history(self.unordered_set_modifiers_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_modifiers_registered, self.unordered_set_modifiers_suffix + b' ')


    def test_any_narrow_inline_retains_published_bodies(self):
        self.assertEqual(self.any_narrow_inline_original + self.any_narrow_inline_suffix, self.any_narrow_inline_registered)
        self.assertEqual(self.adapter.restore_any_narrow_inline_history(self.any_narrow_inline_original),
                         self.unordered_set_modifiers_original)
        output, evidence = self.extractor.extract(self.any_narrow_inline_original, ['TranslateTest.CoreV2AnyNarrowInlineDistinctCharTagsRunAtBothOptimizations', 'TranslateTest.CoreV2AnyNarrowInlineShortLifecycleRunAtBothOptimizations', 'TranslateTest.CoreV2AnyNarrowInlineSignedNarrowValueCastsRunAtBothOptimizations', 'TranslateTest.CoreV2AnyNarrowInlineUnsignedNarrowReferenceAndResetRunAtBothOptimizations', 'TranslateTest.CoreV2AnyNarrowInlineUnicodePayloadRejected', 'TranslateTest.CoreV2AnyNarrowInlineDifferentSmallRecordRejected', 'TranslateTest.CoreV2AnyNarrowInlineMutableNarrowValueCastRejected', 'TranslateTest.CoreV2AnyNarrowInlineNarrowTagMismatchValueCastRejected'])
        self.assertEqual(evidence['original_test_names'], 8416)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'any-narrow-inline-distinct-char-tags', output)
        self.assertIn(b'any-narrow-inline-short-lifecycle', output)

    def test_any_narrow_inline_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_any_narrow_inline_history(self.any_narrow_inline_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.any_narrow_inline_registered, self.any_narrow_inline_suffix + b' ')


    def test_any_long_inline_retains_published_bodies(self):
        self.assertEqual(self.any_long_inline_original + self.any_long_inline_suffix, self.any_long_inline_registered)
        self.assertEqual(self.adapter.restore_any_long_inline_history(self.any_long_inline_original),
                         self.any_narrow_inline_original)
        output, evidence = self.extractor.extract(self.any_long_inline_original, ['TranslateTest.CoreV2AnyLongInlineDistinctNativeLongTagsRunAtBothOptimizations', 'TranslateTest.CoreV2AnyLongInlineMakeAndCopyNativeLongRunAtBothOptimizations', 'TranslateTest.CoreV2AnyLongInlineLongEmplaceAndMoveRunAtBothOptimizations', 'TranslateTest.CoreV2AnyLongInlineSwapNativeLongAndSignedWideRunAtBothOptimizations', 'TranslateTest.CoreV2AnyLongInlineSignedLongTagMismatchRejected', 'TranslateTest.CoreV2AnyLongInlineUnsignedLongTagMismatchRejected', 'TranslateTest.CoreV2AnyLongInlineMutableLongReferenceCastRejected', 'TranslateTest.CoreV2AnyLongInlineVolatileNativeLongAccessRejected'])
        self.assertEqual(evidence['original_test_names'], 8424)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'any-long-inline-distinct-native-long-tags', output)
        self.assertIn(b'any-long-inline-long-emplace-and-move', output)

    def test_any_long_inline_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_any_long_inline_history(self.any_long_inline_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.any_long_inline_registered, self.any_long_inline_suffix + b' ')


    def test_unordered_multiset_values_retains_published_bodies(self):
        self.assertEqual(self.unordered_multiset_values_original + self.unordered_multiset_values_suffix, self.unordered_multiset_values_registered)
        self.assertEqual(self.adapter.restore_unordered_multiset_values_history(self.unordered_multiset_values_original),
                         self.any_long_inline_original)
        output, evidence = self.extractor.extract(self.unordered_multiset_values_original, ['TranslateTest.CoreV2UnorderedMultisetValuesCollisionBucketsPreserveMultiplicityRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultisetValuesReservePreservesDuplicateKeysRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultisetValuesReleaseEachDuplicateNodeRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultisetValuesConstCountEvaluatesReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultisetValuesDifferentKeyRejected', 'TranslateTest.CoreV2UnorderedMultisetValuesAlternateHashRejected', 'TranslateTest.CoreV2UnorderedMultisetValuesScalarInsertRejected', 'TranslateTest.CoreV2UnorderedMultisetValuesArrowCountRejected'])
        self.assertEqual(evidence['original_test_names'], 8432)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-multiset-values-collision-buckets-preserve-multiplicity', output)
        self.assertIn(b'unordered-multiset-values-release-each-duplicate-node', output)

    def test_unordered_multiset_values_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_multiset_values_history(self.unordered_multiset_values_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_multiset_values_registered, self.unordered_multiset_values_suffix + b' ')


    def test_any_character_inline_retains_published_bodies(self):
        self.assertEqual(self.any_character_inline_original + self.any_character_inline_suffix, self.any_character_inline_registered)
        self.assertEqual(self.adapter.restore_any_character_inline_history(self.any_character_inline_original),
                         self.unordered_multiset_values_original)
        output, evidence = self.extractor.extract(self.any_character_inline_original, ['TranslateTest.CoreV2AnyCharacterInlineWideTagDistinctFromIntegersRunAtBothOptimizations', 'TranslateTest.CoreV2AnyCharacterInlineUtfTagTransitionRunAtBothOptimizations', 'TranslateTest.CoreV2AnyCharacterInlineUtfPayloadCopyAndSwapRunAtBothOptimizations', 'TranslateTest.CoreV2AnyCharacterInlineClosedWideAndUtfValueCastsRunAtBothOptimizations', 'TranslateTest.CoreV2AnyCharacterInlineMutableUtfReferenceRejected', 'TranslateTest.CoreV2AnyCharacterInlineWrongUtfValueKindRejected', 'TranslateTest.CoreV2AnyCharacterInlineAggregateWithUtfMemberRejected', 'TranslateTest.CoreV2AnyCharacterInlineVolatileUtfPointerRejected'])
        self.assertEqual(evidence['original_test_names'], 8440)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'any-character-inline-utf-tag-transition', output)
        self.assertIn(b'any-character-inline-wide-tag-distinct-from-integers', output)

    def test_any_character_inline_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_any_character_inline_history(self.any_character_inline_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.any_character_inline_registered, self.any_character_inline_suffix + b' ')


    def test_unordered_multiset_modifiers_retains_published_bodies(self):
        self.assertEqual(self.unordered_multiset_modifiers_original + self.unordered_multiset_modifiers_suffix, self.unordered_multiset_modifiers_registered)
        self.assertEqual(self.adapter.restore_unordered_multiset_modifiers_history(self.unordered_multiset_modifiers_original),
                         self.any_character_inline_original)
        output, evidence = self.extractor.extract(self.unordered_multiset_modifiers_original, ['TranslateTest.CoreV2UnorderedMultisetModifiersInsertListRetainsEachDuplicateRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultisetModifiersEraseRepairsCollidingBucketPredecessorsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultisetModifiersRehashAfterErasingGroupsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultisetModifiersReceiverAndListSequencedOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultisetModifiersEraseOneFreePerDuplicateRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultisetModifiersDifferentKeyListRejected', 'TranslateTest.CoreV2UnorderedMultisetModifiersCustomAllowsDifferentKeyEqualityRejected', 'TranslateTest.CoreV2UnorderedMultisetModifiersPointerReceiverRejected'])
        self.assertEqual(evidence['original_test_names'], 8448)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-multiset-modifiers-insert-list-retains-each-duplicate', output)
        self.assertIn(b'unordered-multiset-modifiers-erase-one-free-per-duplicate', output)

    def test_unordered_multiset_modifiers_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_multiset_modifiers_history(self.unordered_multiset_modifiers_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_multiset_modifiers_registered, self.unordered_multiset_modifiers_suffix + b' ')


    def test_unordered_set_global_iterators_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_global_iterators_original + self.unordered_set_global_iterators_suffix, self.unordered_set_global_iterators_registered)
        self.assertEqual(self.adapter.restore_unordered_set_global_iterators_history(self.unordered_set_global_iterators_original),
                         self.unordered_multiset_modifiers_original)
        output, evidence = self.extractor.extract(self.unordered_set_global_iterators_original, ['TranslateTest.CoreV2UnorderedSetGlobalIteratorsForwardWalkRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetGlobalIteratorsConstFindAndMissingRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetGlobalIteratorsDuplicateTraversalRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetGlobalIteratorsEndpointsEvaluateReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetGlobalIteratorsLocalBucketIteratorRejected', 'TranslateTest.CoreV2UnorderedSetGlobalIteratorsDifferentKeyIteratorRejected', 'TranslateTest.CoreV2UnorderedSetGlobalIteratorsCustomHashFindRejected', 'TranslateTest.CoreV2UnorderedSetGlobalIteratorsFindPointerReceiverRejected'])
        self.assertEqual(evidence['original_test_names'], 8456)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-global-iterators-forward-walk', output)
        self.assertIn(b'unordered-set-global-iterators-duplicate-traversal', output)

    def test_unordered_set_global_iterators_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_global_iterators_history(self.unordered_set_global_iterators_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_global_iterators_registered, self.unordered_set_global_iterators_suffix + b' ')


    def test_unordered_set_scalar_insertion_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_scalar_insertion_original + self.unordered_set_scalar_insertion_suffix, self.unordered_set_scalar_insertion_registered)
        self.assertEqual(self.adapter.restore_unordered_set_scalar_insertion_history(self.unordered_set_scalar_insertion_original),
                         self.unordered_set_global_iterators_original)
        output, evidence = self.extractor.extract(self.unordered_set_scalar_insertion_original, ['TranslateTest.CoreV2UnorderedSetScalarInsertionSetReturnsPositionAndInsertionFlagRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetScalarInsertionSetInsertionEvaluatesReceiverAndArgumentOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetScalarInsertionMultisetReturnsTheNewNodeRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetScalarInsertionMixedScalarAndListInsertRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetScalarInsertionInsertWithHintRejected', 'TranslateTest.CoreV2UnorderedSetScalarInsertionCustomHashRejected', 'TranslateTest.CoreV2UnorderedSetScalarInsertionDifferentKeyTypeRejected', 'TranslateTest.CoreV2UnorderedSetScalarInsertionPointerReceiverRejected'])
        self.assertEqual(evidence['original_test_names'], 8464)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-scalar-insertion-set-returns-position-and-insertion-flag', output)
        self.assertIn(b'unordered-set-scalar-insertion-multiset-returns-the-new-node', output)

    def test_unordered_set_scalar_insertion_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_scalar_insertion_history(self.unordered_set_scalar_insertion_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_scalar_insertion_registered, self.unordered_set_scalar_insertion_suffix + b' ')


    def test_unordered_set_iterator_erase_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_iterator_erase_original + self.unordered_set_iterator_erase_suffix, self.unordered_set_iterator_erase_registered)
        self.assertEqual(self.adapter.restore_unordered_set_iterator_erase_history(self.unordered_set_iterator_erase_original),
                         self.unordered_set_scalar_insertion_original)
        output, evidence = self.extractor.extract(self.unordered_set_iterator_erase_original, ['TranslateTest.CoreV2UnorderedSetIteratorErasePositionReturnsSuccessorRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetIteratorEraseMultisetErasesOnlyTheSelectedDuplicateRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetIteratorEraseHalfOpenRangeReturnsLastRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetIteratorEraseEmptyAndEntireMultisetRangesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetIteratorErasePointerReceiverRejected', 'TranslateTest.CoreV2UnorderedSetIteratorEraseDifferentKeyIteratorRejected', 'TranslateTest.CoreV2UnorderedSetIteratorEraseCustomHashRangeRejected', 'TranslateTest.CoreV2UnorderedSetIteratorEraseCustomEqualityPositionRejected'])
        self.assertEqual(evidence['original_test_names'], 8472)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-iterator-erase-position-returns-successor', output)
        self.assertIn(b'unordered-set-iterator-erase-multiset-erases-only-the-selected-duplicate', output)

    def test_unordered_set_iterator_erase_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_iterator_erase_history(self.unordered_set_iterator_erase_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_iterator_erase_registered, self.unordered_set_iterator_erase_suffix + b' ')


    def test_unordered_set_equal_range_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_equal_range_original + self.unordered_set_equal_range_suffix, self.unordered_set_equal_range_registered)
        self.assertEqual(self.adapter.restore_unordered_set_equal_range_history(self.unordered_set_equal_range_original),
                         self.unordered_set_iterator_erase_original)
        output, evidence = self.extractor.extract(self.unordered_set_equal_range_original, ['TranslateTest.CoreV2UnorderedSetEqualRangeUniqueRangeHasOneElementRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetEqualRangeAbsentKeyHasTwoEndpointsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetEqualRangeDuplicateRangePreservesCollidingGroupsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetEqualRangeReceiverAndKeyEvaluatedOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetEqualRangeDifferentKeyRejected', 'TranslateTest.CoreV2UnorderedSetEqualRangeCustomHashRejected', 'TranslateTest.CoreV2UnorderedSetEqualRangeCustomEqualityRejected', 'TranslateTest.CoreV2UnorderedSetEqualRangePointerReceiverRejected'])
        self.assertEqual(evidence['original_test_names'], 8480)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-equal-range-unique-range-has-one-element', output)
        self.assertIn(b'unordered-set-equal-range-duplicate-range-preserves-colliding-groups', output)

    def test_unordered_set_equal_range_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_equal_range_history(self.unordered_set_equal_range_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_equal_range_registered, self.unordered_set_equal_range_suffix + b' ')


    def test_unordered_set_local_iterators_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_local_iterators_original + self.unordered_set_local_iterators_suffix, self.unordered_set_local_iterators_registered)
        self.assertEqual(self.adapter.restore_unordered_set_local_iterators_history(self.unordered_set_local_iterators_original),
                         self.unordered_set_equal_range_original)
        output, evidence = self.extractor.extract(self.unordered_set_local_iterators_original, ['TranslateTest.CoreV2UnorderedSetLocalIteratorsBucketBoundaryKeepsCollisionsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetLocalIteratorsConstBucketIterationSeesDuplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetLocalIteratorsEmptyBucketAndCopiedLocalEndRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetLocalIteratorsReceiverAndBucketEvaluatedOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetLocalIteratorsPointerReceiverRejected', 'TranslateTest.CoreV2UnorderedSetLocalIteratorsDifferentKeyRejected', 'TranslateTest.CoreV2UnorderedSetLocalIteratorsCustomHashRejected', 'TranslateTest.CoreV2UnorderedSetLocalIteratorsCustomEqualityRejected'])
        self.assertEqual(evidence['original_test_names'], 8488)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-local-iterators-bucket-boundary-keeps-collisions', output)
        self.assertIn(b'unordered-set-local-iterators-const-bucket-iteration-sees-duplicates', output)

    def test_unordered_set_local_iterators_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_local_iterators_history(self.unordered_set_local_iterators_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_local_iterators_registered, self.unordered_set_local_iterators_suffix + b' ')


    def test_unordered_set_emplacement_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_emplacement_original + self.unordered_set_emplacement_suffix, self.unordered_set_emplacement_registered)
        self.assertEqual(self.adapter.restore_unordered_set_emplacement_history(self.unordered_set_emplacement_original),
                         self.unordered_set_local_iterators_original)
        output, evidence = self.extractor.extract(self.unordered_set_emplacement_original, ['TranslateTest.CoreV2UnorderedSetEmplacementUniqueEmplacementReturnsResultRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetEmplacementEquivalentHintBeforeExistingAfterGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetEmplacementHintedValueInitializationAndUnrelatedHintRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetEmplacementReceiverHintAndArgumentEvaluatedOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetEmplacementDifferentConstructorTypeRejected', 'TranslateTest.CoreV2UnorderedSetEmplacementDifferentKeyTypeRejected', 'TranslateTest.CoreV2UnorderedSetEmplacementCustomHashRejected', 'TranslateTest.CoreV2UnorderedSetEmplacementPointerReceiverRejected'])
        self.assertEqual(evidence['original_test_names'], 8496)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-emplacement-unique-emplacement-returns-result', output)
        self.assertIn(b'unordered-set-emplacement-equivalent-hint-before-existing-after-growth', output)

    def test_unordered_set_emplacement_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_emplacement_history(self.unordered_set_emplacement_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_emplacement_registered, self.unordered_set_emplacement_suffix + b' ')


    def test_unordered_set_equality_swap_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_equality_swap_original + self.unordered_set_equality_swap_suffix, self.unordered_set_equality_swap_registered)
        self.assertEqual(self.adapter.restore_unordered_set_equality_swap_history(self.unordered_set_equality_swap_original),
                         self.unordered_set_emplacement_original)
        output, evidence = self.extractor.extract(self.unordered_set_equality_swap_original, ['TranslateTest.CoreV2UnorderedSetEqualitySwapUniqueEqualityIgnoresBucketsAndOrderRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetEqualitySwapMultisetEqualityChecksEachMultiplicityRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetEqualitySwapMemberSwapPreservesStorageAndElementAddressesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetEqualitySwapQualifiedAndAdlMultisetSwapRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetEqualitySwapOtherKeyEqualityRejected', 'TranslateTest.CoreV2UnorderedSetEqualitySwapCustomPolicyEqualityRejected', 'TranslateTest.CoreV2UnorderedSetEqualitySwapPointerMemberSwapRejected', 'TranslateTest.CoreV2UnorderedSetEqualitySwapCustomPolicyFreeSwapRejected'])
        self.assertEqual(evidence['original_test_names'], 8504)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-equality-swap-unique-equality-ignores-buckets-and-order', output)
        self.assertIn(b'unordered-set-equality-swap-multiset-equality-checks-each-multiplicity', output)

    def test_unordered_set_equality_swap_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_equality_swap_history(self.unordered_set_equality_swap_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_equality_swap_registered, self.unordered_set_equality_swap_suffix + b' ')


    def test_unordered_set_pointer_range_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_pointer_range_original + self.unordered_set_pointer_range_suffix, self.unordered_set_pointer_range_registered)
        self.assertEqual(self.adapter.restore_unordered_set_pointer_range_history(self.unordered_set_pointer_range_original),
                         self.unordered_set_equality_swap_original)
        output, evidence = self.extractor.extract(self.unordered_set_pointer_range_original, ['TranslateTest.CoreV2UnorderedSetPointerRangeUniqueRangeInsertsDistinctKeysRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetPointerRangeMultisetConstRangeRetainsCountsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetPointerRangeEmptyRangeKeepsBucketsAndValuesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetPointerRangeReceiverAndBothEndpointsEvaluatedOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetPointerRangeConvertedLongRangeRejected', 'TranslateTest.CoreV2UnorderedSetPointerRangeClassIteratorRangeRejected', 'TranslateTest.CoreV2UnorderedSetPointerRangeCustomPolicyRangeRejected', 'TranslateTest.CoreV2UnorderedSetPointerRangePointerReceiverRejected'])
        self.assertEqual(evidence['original_test_names'], 8512)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-pointer-range-unique-range-inserts-distinct-keys', output)
        self.assertIn(b'unordered-set-pointer-range-multiset-const-range-retains-counts', output)

    def test_unordered_set_pointer_range_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_pointer_range_history(self.unordered_set_pointer_range_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_pointer_range_registered, self.unordered_set_pointer_range_suffix + b' ')


    def test_unordered_set_pointer_construction_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_pointer_construction_original + self.unordered_set_pointer_construction_suffix, self.unordered_set_pointer_construction_registered)
        self.assertEqual(self.adapter.restore_unordered_set_pointer_construction_history(self.unordered_set_pointer_construction_original),
                         self.unordered_set_pointer_range_original)
        output, evidence = self.extractor.extract(self.unordered_set_pointer_construction_original, ['TranslateTest.CoreV2UnorderedSetPointerConstructionUniqueRangeConstructionDeduplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetPointerConstructionMultisetConstructionRetainsDuplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetPointerConstructionEmptyRangeUsesEmptyDefaultStateRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetPointerConstructionRangeArgumentsAreEvaluatedOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetPointerConstructionExplicitBucketCountAndPoliciesRejected', 'TranslateTest.CoreV2UnorderedSetPointerConstructionConvertedShortRangeRejected', 'TranslateTest.CoreV2UnorderedSetPointerConstructionCustomHashRangeRejected', 'TranslateTest.CoreV2UnorderedSetPointerConstructionClassIteratorRangeRejected'])
        self.assertEqual(evidence['original_test_names'], 8520)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-pointer-construction-unique-range-construction-deduplicates', output)
        self.assertIn(b'unordered-set-pointer-construction-multiset-construction-retains-duplicates', output)

    def test_unordered_set_pointer_construction_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_pointer_construction_history(self.unordered_set_pointer_construction_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_pointer_construction_registered, self.unordered_set_pointer_construction_suffix + b' ')


    def test_unordered_set_owner_move_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_owner_move_original + self.unordered_set_owner_move_suffix, self.unordered_set_owner_move_registered)
        self.assertEqual(self.adapter.restore_unordered_set_owner_move_history(self.unordered_set_owner_move_original),
                         self.unordered_set_pointer_construction_original)
        output, evidence = self.extractor.extract(self.unordered_set_owner_move_original, ['TranslateTest.CoreV2UnorderedSetOwnerMoveUniqueConstructionTransfersNodesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetOwnerMoveEmptyMultisetConstructionKeepsReservationRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetOwnerMoveMultisetAssignmentTransfersDuplicatesAndReturnsReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetOwnerMoveQualifiedAssignmentKeepsEmptySourceBucketsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetOwnerMoveExplicitAllocatorConstructionRejected', 'TranslateTest.CoreV2UnorderedSetOwnerMoveOtherKeyConstructionRejected', 'TranslateTest.CoreV2UnorderedSetOwnerMoveCustomPolicyAssignmentRejected', 'TranslateTest.CoreV2UnorderedSetOwnerMoveMultisetMoveWithExplicitAllocatorRejected'])
        self.assertEqual(evidence['original_test_names'], 8528)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-owner-move-unique-construction-transfers-nodes', output)
        self.assertIn(b'unordered-set-owner-move-empty-multiset-construction-keeps-reservation', output)

    def test_unordered_set_owner_move_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_owner_move_history(self.unordered_set_owner_move_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_owner_move_registered, self.unordered_set_owner_move_suffix + b' ')


    def test_unordered_set_owner_copy_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_owner_copy_original + self.unordered_set_owner_copy_suffix, self.unordered_set_owner_copy_registered)
        self.assertEqual(self.adapter.restore_unordered_set_owner_copy_history(self.unordered_set_owner_copy_original),
                         self.unordered_set_owner_move_original)
        output, evidence = self.extractor.extract(self.unordered_set_owner_copy_original, ['TranslateTest.CoreV2UnorderedSetOwnerCopyUniqueConstSourceOwnsDistinctNodesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetOwnerCopyMultisetCopyPreservesCountsAndIndependentEraseRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetOwnerCopyReservedEmptyCopyKeepsBucketPolicyRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetOwnerCopyReferenceProducingSourceEvaluatedOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetOwnerCopyExplicitAllocatorCopyRejected', 'TranslateTest.CoreV2UnorderedSetOwnerCopyOtherKeyCopyRejected', 'TranslateTest.CoreV2UnorderedSetOwnerCopyCustomEqualityCopyRejected', 'TranslateTest.CoreV2UnorderedSetOwnerCopyExplicitAllocatorMultisetCopyRejected'])
        self.assertEqual(evidence['original_test_names'], 8536)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-owner-copy-unique-const-source-owns-distinct-nodes', output)
        self.assertIn(b'unordered-set-owner-copy-multiset-copy-preserves-counts-and-independent-erase', output)

    def test_unordered_set_owner_copy_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_owner_copy_history(self.unordered_set_owner_copy_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_owner_copy_registered, self.unordered_set_owner_copy_suffix + b' ')


    def test_unordered_set_copy_assignment_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_copy_assignment_original + self.unordered_set_copy_assignment_suffix, self.unordered_set_copy_assignment_registered)
        self.assertEqual(self.adapter.restore_unordered_set_copy_assignment_history(self.unordered_set_copy_assignment_original),
                         self.unordered_set_owner_copy_original)
        output, evidence = self.extractor.extract(self.unordered_set_copy_assignment_original, ['TranslateTest.CoreV2UnorderedSetCopyAssignmentUniqueCopyAssignmentReusesDestinationBucketsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetCopyAssignmentMultisetCopyAssignmentGroupsCollidingDuplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetCopyAssignmentExplicitCopyAssignmentEvaluatesReceiverBeforeSourceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetCopyAssignmentSelfCopyPreservesAddressesAndEquivalentRangesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetCopyAssignmentCustomHashCopyAssignmentRejected', 'TranslateTest.CoreV2UnorderedSetCopyAssignmentCustomEqualityMultisetCopyAssignmentRejected', 'TranslateTest.CoreV2UnorderedSetCopyAssignmentUnsignedKeyCopyAssignmentRejected', 'TranslateTest.CoreV2UnorderedSetCopyAssignmentLongKeyMultisetCopyAssignmentRejected'])
        self.assertEqual(evidence['original_test_names'], 8544)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-copy-assignment-unique-copy-assignment-reuses-destination-buckets', output)
        self.assertIn(b'unordered-set-copy-assignment-multiset-copy-assignment-groups-colliding-duplicates', output)

    def test_unordered_set_copy_assignment_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_copy_assignment_history(self.unordered_set_copy_assignment_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_copy_assignment_registered, self.unordered_set_copy_assignment_suffix + b' ')


    def test_unordered_set_list_assignment_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_list_assignment_original + self.unordered_set_list_assignment_suffix, self.unordered_set_list_assignment_registered)
        self.assertEqual(self.adapter.restore_unordered_set_list_assignment_history(self.unordered_set_list_assignment_original),
                         self.unordered_set_copy_assignment_original)
        output, evidence = self.extractor.extract(self.unordered_set_list_assignment_original, ['TranslateTest.CoreV2UnorderedSetListAssignmentUniqueListAssignmentKeepsBucketsAndLoadFactorRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetListAssignmentMultiListAssignmentGroupsCollidingDuplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetListAssignmentExplicitEmptyListAssignmentClearsReservedStorageRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetListAssignmentListAssignmentEvaluatesBracedInputBeforeReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetListAssignmentCustomHashListAssignmentRejected', 'TranslateTest.CoreV2UnorderedSetListAssignmentCustomEqualityMultiListAssignmentRejected', 'TranslateTest.CoreV2UnorderedSetListAssignmentLongKeyListAssignmentRejected', 'TranslateTest.CoreV2UnorderedSetListAssignmentShortKeyMultiListAssignmentRejected'])
        self.assertEqual(evidence['original_test_names'], 8552)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-list-assignment-unique-list-assignment-keeps-buckets-and-load-factor', output)
        self.assertIn(b'unordered-set-list-assignment-multi-list-assignment-groups-colliding-duplicates', output)

    def test_unordered_set_list_assignment_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_list_assignment_history(self.unordered_set_list_assignment_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_list_assignment_registered, self.unordered_set_list_assignment_suffix + b' ')


    def test_unordered_set_iterator_range_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_iterator_range_original + self.unordered_set_iterator_range_suffix, self.unordered_set_iterator_range_registered)
        self.assertEqual(self.adapter.restore_unordered_set_iterator_range_history(self.unordered_set_iterator_range_original),
                         self.unordered_set_list_assignment_original)
        output, evidence = self.extractor.extract(self.unordered_set_iterator_range_original, ['TranslateTest.CoreV2UnorderedSetIteratorRangeUniqueInsertsConstMultisetIteratorRangeRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetIteratorRangeMultiInsertsOneElementFromAGlobalIteratorRangeRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetIteratorRangeMultiInsertsOneLocalBucketWithDuplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetIteratorRangeUniqueConstructsFromMultisetGlobalIteratorsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetIteratorRangeMultiConstructsFromLocalIteratorsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetIteratorRangeEqualNonnullEndpointsFormAnEmptyIteratorRangeRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetIteratorRangeUnrelatedVectorIteratorInsertionRejected', 'TranslateTest.CoreV2UnorderedSetIteratorRangeUnrelatedListIteratorConstructionRejected', 'TranslateTest.CoreV2UnorderedSetIteratorRangeUnsignedKeyIteratorInsertionRejected', 'TranslateTest.CoreV2UnorderedSetIteratorRangeCustomHashIteratorConstructionRejected'])
        self.assertEqual(evidence['original_test_names'], 8562)
        self.assertEqual(evidence['selected_count'], 10)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-iterator-range-unique-inserts-const-multiset-iterator-range', output)
        self.assertIn(b'unordered-set-iterator-range-multi-constructs-from-local-iterators', output)

    def test_unordered_set_iterator_range_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_iterator_range_history(self.unordered_set_iterator_range_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_iterator_range_registered, self.unordered_set_iterator_range_suffix + b' ')


    def test_unordered_set_merge_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_merge_original + self.unordered_set_merge_suffix, self.unordered_set_merge_registered)
        self.assertEqual(self.adapter.restore_unordered_set_merge_history(self.unordered_set_merge_original),
                         self.unordered_set_iterator_range_original)
        output, evidence = self.extractor.extract(self.unordered_set_merge_original, ['TranslateTest.CoreV2UnorderedSetMergeUniqueMergePreservesNodeAndRejectedDuplicateAddressesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMergeUniqueMergesOneCopyFromEachNewMultisetKeyRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMergeMultiMergesRvalueUniqueOwnerWithoutReallocatingNodesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMergeMultiMergeGroupsEquivalentKeysInCollidingBucketRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMergeCustomHashMergeSourceRejected', 'TranslateTest.CoreV2UnorderedSetMergeCustomHashMergeDestinationRejected', 'TranslateTest.CoreV2UnorderedSetMergeCustomEqualityMergeDestinationRejected', 'TranslateTest.CoreV2UnorderedSetMergeLongKeyMergeRejected'])
        self.assertEqual(evidence['original_test_names'], 8570)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-merge-unique-merge-preserves-node-and-rejected-duplicate-addresses', output)
        self.assertIn(b'unordered-set-merge-multi-merge-groups-equivalent-keys-in-colliding-bucket', output)

    def test_unordered_set_merge_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_merge_history(self.unordered_set_merge_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_merge_registered, self.unordered_set_merge_suffix + b' ')


    def test_unordered_set_observers_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_observers_original + self.unordered_set_observers_suffix, self.unordered_set_observers_registered)
        self.assertEqual(self.adapter.restore_unordered_set_observers_history(self.unordered_set_observers_original),
                         self.unordered_set_merge_original)
        output, evidence = self.extractor.extract(self.unordered_set_observers_original, ['TranslateTest.CoreV2UnorderedSetObserversSetAllocatorAllocatesAndReleasesIntegerStorageRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetObserversMultisetAllocatorEvaluatesArrowReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetObserversHashFunctionOnArrowReceiverUsesPinnedSignedHashRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetObserversKeyEqualityOnArrowReceiverComparesDefaultIntegerKeysRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetObserversCustomHashArrowObserverRejected', 'TranslateTest.CoreV2UnorderedSetObserversCustomEqualityArrowObserverRejected', 'TranslateTest.CoreV2UnorderedSetObserversDifferentKeyAllocatorObserverRejected', 'TranslateTest.CoreV2UnorderedSetObserversCustomHashAllocatorObserverRejected'])
        self.assertEqual(evidence['original_test_names'], 8578)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-observers-set-allocator-allocates-and-releases-integer-storage', output)
        self.assertIn(b'unordered-set-observers-key-equality-on-arrow-receiver-compares-default-integer-keys', output)

    def test_unordered_set_observers_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_observers_history(self.unordered_set_observers_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_observers_registered, self.unordered_set_observers_suffix + b' ')


    def test_unordered_set_storage_construction_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_storage_construction_original + self.unordered_set_storage_construction_suffix, self.unordered_set_storage_construction_registered)
        self.assertEqual(self.adapter.restore_unordered_set_storage_construction_history(self.unordered_set_storage_construction_original),
                         self.unordered_set_observers_original)
        output, evidence = self.extractor.extract(self.unordered_set_storage_construction_original, ['TranslateTest.CoreV2UnorderedSetStorageConstructionSetBucketCountDefaultPoliciesEvaluateCountOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetStorageConstructionMultisetExplicitHashEqualAndAllocatorBucketConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetStorageConstructionSetBucketDelegationWithDefaultAllocatorEvaluatesArgumentOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetStorageConstructionMultisetAllocatorOnlyStartsEmptyAndOwnsInsertedKeysRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetStorageConstructionSetCopyWithDefaultAllocatorOwnsADistinctNodeRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetStorageConstructionMultisetMoveWithEqualDefaultAllocatorRetainsNodeAddressRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetStorageConstructionSetCustomHashBucketConstructionRejected', 'TranslateTest.CoreV2UnorderedSetStorageConstructionMultisetCustomEqualityBucketConstructionRejected', 'TranslateTest.CoreV2UnorderedSetStorageConstructionUnapprovedKeyAllocatorConstructionRejected', 'TranslateTest.CoreV2UnorderedSetStorageConstructionUnapprovedKeyBucketConstructionRejected'])
        self.assertEqual(evidence['original_test_names'], 8588)
        self.assertEqual(evidence['selected_count'], 10)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-storage-construction-set-bucket-count-default-policies-evaluate-count-once', output)
        self.assertIn(b'unordered-set-storage-construction-multiset-move-with-equal-default-allocator-retains-node-address', output)

    def test_unordered_set_storage_construction_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_storage_construction_history(self.unordered_set_storage_construction_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_storage_construction_registered, self.unordered_set_storage_construction_suffix + b' ')


    def test_unordered_set_node_handles_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_node_handles_original + self.unordered_set_node_handles_suffix, self.unordered_set_node_handles_registered)
        self.assertEqual(self.adapter.restore_unordered_set_node_handles_history(self.unordered_set_node_handles_original),
                         self.unordered_set_storage_construction_original)
        output, evidence = self.extractor.extract(self.unordered_set_node_handles_original, ['TranslateTest.CoreV2UnorderedSetNodeHandlesUniqueExtractsKeyAndMutatesDetachedValueRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetNodeHandlesMultisetExtractsOneNodeFromConstIteratorRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetNodeHandlesDefaultAndMissingKeyHandlesStayEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetNodeHandlesSetAndMultisetHandleMovesReleaseThePreviousNodeRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetNodeHandlesSwappedNodeRetainsAllocatorAndValueRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetNodeHandlesUniqueDuplicateReturnsOwningNodeForRetryRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetNodeHandlesUniqueHintedDuplicateRetainsTheSuppliedHandleRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetNodeHandlesMultisetInsertNodePreservesStorageAndRehashesMutatedKeyRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetNodeHandlesMultisetHintInsertsTheTransferredNodeWithItsEquivalentsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetNodeHandlesInsertingEmptyHandleReturnsEndInBothContainersRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetNodeHandlesOtherKeySetNodeExtractionRejected', 'TranslateTest.CoreV2UnorderedSetNodeHandlesCustomPolicyMultisetNodeExtractionRejected', 'TranslateTest.CoreV2UnorderedSetNodeHandlesOtherKeyDefaultNodeHandleRejected', 'TranslateTest.CoreV2UnorderedSetNodeHandlesCustomHashUniqueHandleInsertRejected', 'TranslateTest.CoreV2UnorderedSetNodeHandlesCustomEqualityMultisetHandleInsertRejected'])
        self.assertEqual(evidence['original_test_names'], 8603)
        self.assertEqual(evidence['selected_count'], 15)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-node-handles-unique-extracts-key-and-mutates-detached-value', output)
        self.assertIn(b'unordered-set-node-handles-multiset-insert-node-preserves-storage-and-rehashes-mutated-key', output)

    def test_unordered_set_node_handles_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_node_handles_history(self.unordered_set_node_handles_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_node_handles_registered, self.unordered_set_node_handles_suffix + b' ')


    def test_unordered_set_bucket_receivers_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_bucket_receivers_original + self.unordered_set_bucket_receivers_suffix, self.unordered_set_bucket_receivers_registered)
        self.assertEqual(self.adapter.restore_unordered_set_bucket_receivers_history(self.unordered_set_bucket_receivers_original),
                         self.unordered_set_node_handles_original)
        output, evidence = self.extractor.extract(self.unordered_set_bucket_receivers_original, ['TranslateTest.CoreV2UnorderedSetBucketReceiversCapacityConstantsEvaluateTheConstPointerReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetBucketReceiversPointerCapacityAndLoadObserversUseTheLiveTableRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetBucketReceiversPointerReserveAndRehashEvaluateTheReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetBucketReceiversPointerBucketAndSizeFindAnEquivalentKeyGroupRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetBucketReceiversPointerSetterPreservesTheLiveLoadLimitRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetBucketReceiversOtherKeyPointerCapacityObserverRejected', 'TranslateTest.CoreV2UnorderedSetBucketReceiversCustomHashPointerRehashRejected', 'TranslateTest.CoreV2UnorderedSetBucketReceiversCustomEqualityPointerLoadLimitRejected'])
        self.assertEqual(evidence['original_test_names'], 8611)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-bucket-receivers-capacity-constants-evaluate-the-const-pointer-receiver', output)
        self.assertIn(b'unordered-set-bucket-receivers-pointer-setter-preserves-the-live-load-limit', output)

    def test_unordered_set_bucket_receivers_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_bucket_receivers_history(self.unordered_set_bucket_receivers_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_bucket_receivers_registered, self.unordered_set_bucket_receivers_suffix + b' ')


    def test_unordered_set_member_receivers_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_member_receivers_original + self.unordered_set_member_receivers_suffix, self.unordered_set_member_receivers_registered)
        self.assertEqual(self.adapter.restore_unordered_set_member_receivers_history(self.unordered_set_member_receivers_original),
                         self.unordered_set_bucket_receivers_original)
        output, evidence = self.extractor.extract(self.unordered_set_member_receivers_original, ['TranslateTest.CoreV2UnorderedSetMemberReceiversPointerRangeEvaluatesBucketCountOnceBeforeInsertingRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMemberReceiversIteratorRangeWithPinnedPoliciesRetainsEquivalentKeysRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMemberReceiversListWithBucketCountAndAllocatorCoalescesDuplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMemberReceiversListWithAllPoliciesPreservesDuplicateKeyGroupRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMemberReceiversEmptyRangeKeepsExplicitBucketStorageRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMemberReceiversMemberPointerExpressionsEvaluateOnceRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMemberReceiversConstPointerGlobalAndLocalIterationRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMemberReceiversPointerRangeInsertionAndClearPreserveKeyMultiplicityRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMemberReceiversPointerSwapRetainsElementAddressAndLiveBucketsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetMemberReceiversRangeWithUserHashRejected', 'TranslateTest.CoreV2UnorderedSetMemberReceiversBucketedListWithUnapprovedKeyTypeRejected', 'TranslateTest.CoreV2UnorderedSetMemberReceiversUserHashPointerMemberRejected', 'TranslateTest.CoreV2UnorderedSetMemberReceiversUnapprovedKeyPointerMemberRejected'])
        self.assertEqual(evidence['original_test_names'], 8624)
        self.assertEqual(evidence['selected_count'], 13)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-member-receivers-pointer-range-evaluates-bucket-count-once-before-inserting', output)
        self.assertIn(b'unordered-set-member-receivers-member-pointer-expressions-evaluate-once', output)

    def test_unordered_set_member_receivers_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_member_receivers_history(self.unordered_set_member_receivers_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_member_receivers_registered, self.unordered_set_member_receivers_suffix + b' ')


    def test_unordered_multimap_owners_retains_published_bodies(self):
        self.assertEqual(self.unordered_multimap_owners_original + self.unordered_multimap_owners_suffix, self.unordered_multimap_owners_registered)
        self.assertEqual(self.adapter.restore_unordered_multimap_owners_history(self.unordered_multimap_owners_original),
                         self.unordered_set_member_receivers_original)
        output, evidence = self.extractor.extract(self.unordered_multimap_owners_original, ['TranslateTest.CoreV2UnorderedMultimapOwnersDefaultConstructionAndCapacityRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapOwnersListKeepsAllEquivalentKeysAndRemovesTheGroupRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapOwnersCopyOwnsDistinctNodesAfterSourceClearRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapOwnersBucketSizePreservesDuplicateMultiplicityAfterRehashRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapOwnersComparisonRequiresMappedValueMultiplicitiesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapOwnersCustomHashOwnerRejected', 'TranslateTest.CoreV2UnorderedMultimapOwnersUnapprovedMappedTypeRejected'])
        self.assertEqual(evidence['original_test_names'], 8631)
        self.assertEqual(evidence['selected_count'], 7)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-multimap-owners-default-construction-and-capacity', output)
        self.assertIn(b'unordered-multimap-owners-comparison-requires-mapped-value-multiplicities', output)

    def test_unordered_multimap_owners_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_multimap_owners_history(self.unordered_multimap_owners_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_multimap_owners_registered, self.unordered_multimap_owners_suffix + b' ')


    def test_unordered_multimap_iteration_and_transfer_retains_published_bodies(self):
        self.assertEqual(self.unordered_multimap_iteration_and_transfer_original + self.unordered_multimap_iteration_and_transfer_suffix, self.unordered_multimap_iteration_and_transfer_registered)
        self.assertEqual(self.adapter.restore_unordered_multimap_iteration_and_transfer_history(self.unordered_multimap_iteration_and_transfer_original),
                         self.unordered_multimap_owners_original)
        output, evidence = self.extractor.extract(self.unordered_multimap_iteration_and_transfer_original, ['TranslateTest.CoreV2UnorderedMultimapIterationAndTransferIteratorFindAndTraverseWithUniqueOwnerInSameTranslationRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapIterationAndTransferIteratorConstEqualRangeReachesTheEndOfTheGroupRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapIterationAndTransferIteratorErasePositionAndRangeUnlinkOnlySelectedNodesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapIterationAndTransferIteratorLocalConstIterationSeesTheMatchingBucketRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapIterationAndTransferModifierEmplaceAndInsertReturnTheNewEquivalentNodeRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapIterationAndTransferModifierHintedInsertionKeepsEquivalentKeysContiguousRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapIterationAndTransferModifierIteratorInputConvertsBetweenCompatibleMappedOwnersRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapIterationAndTransferModifierMergeIntoMultiPreservesPayloadAddressesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapIterationAndTransferModifierMergeIntoUniqueLeavesEquivalentUntransferredNodesRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapIterationAndTransferIteratorCustomPolicyIteratorRejected', 'TranslateTest.CoreV2UnorderedMultimapIterationAndTransferIteratorOtherMappedTypeIteratorRejected', 'TranslateTest.CoreV2UnorderedMultimapIterationAndTransferModifierMergeFromUserHashPolicyRejected'])
        self.assertEqual(evidence['original_test_names'], 8643)
        self.assertEqual(evidence['selected_count'], 12)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-multimap-iteration-and-transfer-iterator-find-and-traverse-with-unique-owner-in-same-translation', output)
        self.assertIn(b'unordered-multimap-iteration-and-transfer-modifier-merge-into-unique-leaves-equivalent-untransferred-nodes', output)

    def test_unordered_multimap_iteration_and_transfer_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_multimap_iteration_and_transfer_history(self.unordered_multimap_iteration_and_transfer_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_multimap_iteration_and_transfer_registered, self.unordered_multimap_iteration_and_transfer_suffix + b' ')


    def test_associative_node_and_observer_retains_published_bodies(self):
        self.assertEqual(self.associative_node_and_observer_original + self.associative_node_and_observer_suffix, self.associative_node_and_observer_registered)
        self.assertEqual(self.adapter.restore_associative_node_and_observer_history(self.associative_node_and_observer_original),
                         self.unordered_multimap_iteration_and_transfer_original)
        output, evidence = self.extractor.extract(self.associative_node_and_observer_original, ['TranslateTest.CoreV2UnorderedMultimapNodeHandlesExtractIteratorAndReinsertMutatedMappedValueRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapNodeHandlesRejectedUniqueInsertionReturnsHandleForMultimapRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapNodeHandlesEmptyExtractionAndInsertionReturnEndRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedPointerObserversMapSizeEmptyAndMaximumRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedPointerObserversMultimapPointerKeyComparatorEvaluatesReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedPointerObserversMultisetPointerValueComparatorRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapNodeHandlesMappedNodeWithUnapprovedValueTypeRejected', 'TranslateTest.CoreV2OrderedPointerObserversCustomOrderedComparePointerRejected'])
        self.assertEqual(evidence['original_test_names'], 8651)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-multimap-node-handles-extract-iterator-and-reinsert-mutated-mapped-value', output)
        self.assertIn(b'ordered-pointer-observers-multiset-pointer-value-comparator', output)

    def test_associative_node_and_observer_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_associative_node_and_observer_history(self.associative_node_and_observer_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.associative_node_and_observer_registered, self.associative_node_and_observer_suffix + b' ')


    def test_unordered_set_unsigned_key_retains_published_bodies(self):
        self.assertEqual(self.unordered_set_unsigned_key_original + self.unordered_set_unsigned_key_suffix, self.unordered_set_unsigned_key_registered)
        self.assertEqual(self.adapter.restore_unordered_set_unsigned_key_history(self.unordered_set_unsigned_key_original),
                         self.associative_node_and_observer_original)
        output, evidence = self.extractor.extract(self.unordered_set_unsigned_key_original, ['TranslateTest.CoreV2UnorderedSetUnsignedKeyLargeKeyBucketAndLocalIteratorRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetUnsignedKeyBucketedRangesAndCopyUseUnsignedKeyRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetUnsignedKeyNodeTransferRetainsUnsignedPayloadAndAddressRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetUnsignedKeyAlternateUnsignedHashRemainsUnsupportedRejected'])
        self.assertEqual(evidence['original_test_names'], 8655)
        self.assertEqual(evidence['selected_count'], 4)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-set-unsigned-key-large-key-bucket-and-local-iterator', output)
        self.assertIn(b'unordered-set-unsigned-key-node-transfer-retains-unsigned-payload-and-address', output)

    def test_unordered_set_unsigned_key_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_unordered_set_unsigned_key_history(self.unordered_set_unsigned_key_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.unordered_set_unsigned_key_registered, self.unordered_set_unsigned_key_suffix + b' ')


    def test_ordered_set_core_retains_published_bodies(self):
        self.assertEqual(self.ordered_set_core_original + self.ordered_set_core_suffix, self.ordered_set_core_registered)
        self.assertEqual(self.adapter.restore_ordered_set_core_history(self.ordered_set_core_original),
                         self.unordered_set_unsigned_key_original)
        output, evidence = self.extractor.extract(self.ordered_set_core_original, ['TranslateTest.CoreV2OrderedSetListAndLookupListBalancesSortedKeysAndDeduplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetListAndLookupPointerCountAfterLeftAndRightRotationsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetListAndLookupListDuplicatesReleaseEachOwnedNodeOnceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetInsertResultInsertionResultDistinguishesADuplicateKeyRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetInsertResultPointerInsertionUsesTheCheckedReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetIteratorOrderedRangeAndInsertionPreserveExistingPositionRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetIteratorPointerEndpointsAndPostfixTraversalRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetIteratorEmptyIteratorsUseTheSameOwnerSentinelRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetBoundsBoundsOnKeysAndGapsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetBoundsConstPointerLookupMatchesExtremeKeysRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetBoundsEmptyLookupEvaluatesReceiverAndKeyOnceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetListAndLookupCustomOrderKeepsExistingSourceGuardRejected', 'TranslateTest.CoreV2OrderedSetInsertResultUnapprovedCustomComparatorForScalarInsertionRejected', 'TranslateTest.CoreV2OrderedSetIteratorStatefulOrderingRemainsOutsideTheCheckedIteratorTypeRejected', 'TranslateTest.CoreV2OrderedSetBoundsCustomOrderingDoesNotUseIntegerBoundsRejected'])
        self.assertEqual(evidence['original_test_names'], 8670)
        self.assertEqual(evidence['selected_count'], 15)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-set-list-and-lookup-list-balances-sorted-keys-and-deduplicates', output)
        self.assertIn(b'ordered-set-bounds-bounds-on-keys-and-gaps', output)

    def test_ordered_set_core_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_set_core_history(self.ordered_set_core_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_set_core_registered, self.ordered_set_core_suffix + b' ')


    def test_ordered_owner_operations_retains_published_bodies(self):
        self.assertEqual(self.ordered_owner_operations_original + self.ordered_owner_operations_suffix, self.ordered_owner_operations_registered)
        self.assertEqual(self.adapter.restore_ordered_owner_operations_history(self.ordered_owner_operations_original),
                         self.ordered_set_core_original)
        output, evidence = self.extractor.extract(self.ordered_owner_operations_original, ['TranslateTest.CoreV2OrderedSetErasureKeyEraseKeepsOtherNodeAddressesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetErasurePointerPositionAndRangeReturnTheRetainedSuccessorRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetErasureClearResetsOwnershipForReinsertionRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetTransferMoveConstructionReparentsTheRootAndKeepsNodeAddressesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetTransferSwapThroughPointerRebindsEmptyAndNonemptySentinelsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetTransferSwapTwoLiveTreesPreservesTheirNodeOrderAndIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetEqualRangeFoundAndAbsentKeysUseTheSameTreeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetEqualRangeConstPointerEqualRangeEvaluatesTheKeyOnceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetEqualRangeEmptyEqualRangeUsesBothOwnerSentinelsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetEquivalentInsertionFollowsExistingNodesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetKeyErasureRemovesAllMatchesAndPreservesOtherNodesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetSwapWithASetIteratorInTheSameTranslationRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetCopyConstructionSetIndependentNodesAndSortedCopyRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetCopyConstructionMultisetDuplicatesAndIndependentLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetCopyConstructionEmptyOwnersGetDistinctSentinelsAndNoAllocationsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetCopyAssignmentSetReusesOldNodeAllocationsAndReleasesOnlySurplusRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetCopyAssignmentMultisetReplacesEmptyAndShorterInputsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetCopyAssignmentAssignmentNotationAndExplicitMemberSequenceBothSidesOnceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetErasureCustomOrderingDoesNotUseIntegerErasureRejected', 'TranslateTest.CoreV2OrderedSetTransferTransparentComparatorDoesNotUseTheDefaultTransferRejected', 'TranslateTest.CoreV2OrderedSetEqualRangeTransparentComparatorOverloadRemainsGuardedRejected', 'TranslateTest.CoreV2OrderedMultisetCustomOrderingRemainsGuardedRejected', 'TranslateTest.CoreV2OrderedSetCopyConstructionCustomComparatorRemainsOutsideCheckedCopyRejected', 'TranslateTest.CoreV2OrderedSetCopyAssignmentCustomComparatorRemainsOutsideCheckedAssignmentRejected'])
        self.assertEqual(evidence['original_test_names'], 8694)
        self.assertEqual(evidence['selected_count'], 24)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-set-erasure-key-erase-keeps-other-node-addresses', output)
        self.assertIn(b'ordered-set-copy-assignment-multiset-replaces-empty-and-shorter-inputs', output)

    def test_ordered_owner_operations_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_owner_operations_history(self.ordered_owner_operations_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_owner_operations_registered, self.ordered_owner_operations_suffix + b' ')


    def test_ordered_maps_with_mixed_cursors_retains_published_bodies(self):
        self.assertEqual(self.ordered_maps_with_mixed_cursors_original + self.ordered_maps_with_mixed_cursors_suffix, self.ordered_maps_with_mixed_cursors_registered)
        self.assertEqual(self.adapter.restore_ordered_maps_with_mixed_cursors_history(self.ordered_maps_with_mixed_cursors_original),
                         self.ordered_owner_operations_original)
        output, evidence = self.extractor.extract(self.ordered_maps_with_mixed_cursors_original, ['TranslateTest.CoreV2OrderedMapDefaultMappedValueAndStableReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapPointerReceiverAndKeyEvaluatedOnceInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapRepeatedSubscriptAllocatesAndDestroysOneNodePerKeyRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapContainsIntegerKeysAfterInsertionAndPreservesSizeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapConstPointerCountEvaluatesReceiverAndKeyOnceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapInitializerListConstructsOrderedMapWithFirstMappedValueRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapMultimapInitializerListKeepsDuplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapInitializerListDestroysEachMappedNodeOnlyOnceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapIteratorFindReturnsAMutableMappedLvalueRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapIteratorConstIteratorTraversesBoundsAndDecrementsEndRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapIteratorMultimapEqualRangePreservesMappedDuplicateOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapErasureKeyEraseKeepsTheMappedAddressOfAnotherNodeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapErasureEraseConstIteratorSpanReturnsMutableSuccessorRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapErasureMultimapErasesEveryDuplicateAndClearReseatsSentinelRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapInsertionMapInsertResultKeepsFirstValueOnADuplicateRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapInsertionMultimapInsertReturnsMappedNodeInDuplicateOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapInsertionMapPointerCallEvaluatesOwnerAndInputOnceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapScalarEmplacementTryEmplaceKeepsExistingValueAndDefaultsANewNodeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapScalarEmplacementInsertOrAssignReusesNodeAndReportsInsertionRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapScalarEmplacementTryEmplaceEvaluatesArgumentsOnADuplicateRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapTransferMapCopyCreatesIndependentMappedObjectsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapTransferMapMoveKeepsReferencesAndTraversesNewSentinelRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapTransferMultimapSwapPreservesEquivalentNodeOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapCopyAssignmentReplacesAndOwnsMappedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapCopyAssignmentMultimapRetainsDuplicatesAndClearsOldNodesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapCopyAssignmentPreservesOperandEvaluationOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAndSetCursorsKeepIndependentSentinelsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapIteratorConversionKeepsNodeAndConstViewRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapIteratorConversionMultimapMatchesDuplicatePositionRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapIteratorConversionMixedEqualitySeesOwnerEndRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapNonDefaultKeyOrderRemainsOutsideCheckedSubscriptRejected', 'TranslateTest.CoreV2OrderedMapUnsupportedMappedTypeDoesNotAdmitCountRejected', 'TranslateTest.CoreV2OrderedMapStatefulPolicyRemainsOutsideCheckedMappedOwnerRejected', 'TranslateTest.CoreV2OrderedMapIteratorCustomMapIteratorReceiverKeepsSourceGuardRejected', 'TranslateTest.CoreV2OrderedMapErasureUnsupportedMappedStorageKeepsMutationGuardRejected', 'TranslateTest.CoreV2OrderedMapInsertionStatefulComparatorInsertionRemainsOutsideCheckedLayoutRejected', 'TranslateTest.CoreV2OrderedMapScalarEmplacementMappedForwardingConversionsRequireTheirOwnProofRejected', 'TranslateTest.CoreV2OrderedMapTransferStatefulOrderedMapComparatorHasSeparateTransferSemanticsRejected', 'TranslateTest.CoreV2OrderedMapCopyAssignmentCustomComparatorRemainsUnsupportedRejected', 'TranslateTest.CoreV2OrderedMapIteratorConversionCustomComparatorRemainsUnsupportedRejected'])
        self.assertEqual(evidence['original_test_names'], 8734)
        self.assertEqual(evidence['selected_count'], 40)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-map-default-mapped-value-and-stable-reference', output)
        self.assertIn(b'ordered-map-iterator-conversion-mixed-equality-sees-owner-end', output)

    def test_ordered_maps_with_mixed_cursors_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_maps_with_mixed_cursors_history(self.ordered_maps_with_mixed_cursors_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_maps_with_mixed_cursors_registered, self.ordered_maps_with_mixed_cursors_suffix + b' ')


    def test_ordered_move_list_range_retains_published_bodies(self):
        self.assertEqual(self.ordered_move_list_range_original + self.ordered_move_list_range_suffix, self.ordered_move_list_range_registered)
        self.assertEqual(self.adapter.restore_ordered_move_list_range_history(self.ordered_move_list_range_original),
                         self.ordered_maps_with_mixed_cursors_original)
        output, evidence = self.extractor.extract(self.ordered_move_list_range_original, ['TranslateTest.CoreV2OrderedMapMoveAssignmentReleasesOldStorageAndKeepsIncomingNodeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapMoveAssignmentEmptyMultimapRebindsSentinelRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetMoveAssignmentKeepsIncomingKeyAddressRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapInsertListPreservesOldAndFirstNewMappedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapInsertListMultimapKeepsDuplicateInsertionOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetInsertListEvaluatesReceiverAndListOnceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetPointerRangeConstructionAndEmptyInsertRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetPointerRangeConstInputRetainsDuplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapPointerRangeUsesFirstValueAndCopiesStorageRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapPointerRangeEvaluatesEndpointsOnceAndKeepsOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapMoveAssignmentCustomComparatorRemainsUnsupportedRejected', 'TranslateTest.CoreV2OrderedMapInsertListCustomComparatorRemainsUnsupportedRejected', 'TranslateTest.CoreV2OrderedMapPointerRangeConvertingPairRemainsUnsupportedRejected', 'TranslateTest.CoreV2OrderedSetPointerRangeCustomComparatorRemainsUnsupportedRejected'])
        self.assertEqual(evidence['original_test_names'], 8748)
        self.assertEqual(evidence['selected_count'], 14)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-map-move-assignment-releases-old-storage-and-keeps-incoming-node', output)
        self.assertIn(b'ordered-set-pointer-range-custom-comparator-remains-unsupported', output)

    def test_ordered_move_list_range_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_move_list_range_history(self.ordered_move_list_range_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_move_list_range_registered, self.ordered_move_list_range_suffix + b' ')


    def test_ordered_list_assignment_and_emplace_retains_published_bodies(self):
        self.assertEqual(self.ordered_list_assignment_and_emplace_original + self.ordered_list_assignment_and_emplace_suffix, self.ordered_list_assignment_and_emplace_registered)
        self.assertEqual(self.adapter.restore_ordered_list_assignment_and_emplace_history(self.ordered_list_assignment_and_emplace_original),
                         self.ordered_move_list_range_original)
        output, evidence = self.extractor.extract(self.ordered_list_assignment_and_emplace_original, ['TranslateTest.CoreV2OrderedMapListAssignmentReusesOnlySuccessfulUniqueInsertionsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapListAssignmentKeepsTheNewEquivalentOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetListAssignmentPreservesOperatorAndMemberEvaluationOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetEmptyListAssignmentReusesAnEmptyOwnerAfterClearRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetEmplaceExactIntReusesTheExistingKeyWithoutAllocatingRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetEmplaceDefaultDestroysARejectedZeroNodeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetEmplaceDefaultAndRvaluePreserveEquivalentOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapListAssignmentCustomComparatorRemainsUnsupportedRejected', 'TranslateTest.CoreV2OrderedSetEmplaceConvertingKeyRemainsUnsupportedRejected'])
        self.assertEqual(evidence['original_test_names'], 8757)
        self.assertEqual(evidence['selected_count'], 9)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-map-list-assignment-reuses-only-successful-unique-insertions', output)
        self.assertIn(b'ordered-set-emplace-converting-key-remains-unsupported', output)

    def test_ordered_list_assignment_and_emplace_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_list_assignment_and_emplace_history(self.ordered_list_assignment_and_emplace_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_list_assignment_and_emplace_registered, self.ordered_list_assignment_and_emplace_suffix + b' ')


    def test_ordered_merge_comparison_and_map_emplace_retains_published_bodies(self):
        self.assertEqual(self.ordered_merge_comparison_and_map_emplace_original + self.ordered_merge_comparison_and_map_emplace_suffix, self.ordered_merge_comparison_and_map_emplace_registered)
        self.assertEqual(self.adapter.restore_ordered_merge_comparison_and_map_emplace_history(self.ordered_merge_comparison_and_map_emplace_original),
                         self.ordered_list_assignment_and_emplace_original)
        output, evidence = self.extractor.extract(self.ordered_merge_comparison_and_map_emplace_original, ['TranslateTest.CoreV2OrderedSetMergeTransfersOriginalAddressesWithoutAllocatingRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapMergeMultimapKeepsConflictsInTheSourceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapMergeRvalueMapAppendsEquivalentNodeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetSelfMergePreservesItsNodesAndSizeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetComparisonConstPrefixAndAllRelationsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapComparisonUsesMappedValuesAfterEqualKeysRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapComparisonRetainsEquivalentNodeOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetComparisonDistinguishesDuplicateCountsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapEmplaceIntDoesNotReplaceAnExistingValueRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapEmplaceIntKeepsEquivalentInsertionOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapMergeCustomComparatorRemainsUnsupportedRejected', 'TranslateTest.CoreV2OrderedComparisonCustomComparatorRemainsUnsupportedRejected', 'TranslateTest.CoreV2OrderedMapEmplaceConvertingMappedArgumentRemainsUnsupportedRejected'])
        self.assertEqual(evidence['original_test_names'], 8770)
        self.assertEqual(evidence['selected_count'], 13)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-set-merge-transfers-original-addresses-without-allocating', output)
        self.assertIn(b'ordered-map-emplace-converting-mapped-argument-remains-unsupported', output)

    def test_ordered_merge_comparison_and_map_emplace_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_merge_comparison_and_map_emplace_history(self.ordered_merge_comparison_and_map_emplace_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_merge_comparison_and_map_emplace_registered, self.ordered_merge_comparison_and_map_emplace_suffix + b' ')


    def test_ordered_policies_and_iterator_ranges_retains_published_bodies(self):
        self.assertEqual(self.ordered_policies_and_iterator_ranges_original + self.ordered_policies_and_iterator_ranges_suffix, self.ordered_policies_and_iterator_ranges_registered)
        self.assertEqual(self.adapter.restore_ordered_policies_and_iterator_ranges_history(self.ordered_policies_and_iterator_ranges_original),
                         self.ordered_merge_comparison_and_map_emplace_original)
        output, evidence = self.extractor.extract(self.ordered_policies_and_iterator_ranges_original, ['TranslateTest.CoreV2OrderedSetIteratorRangeCopiesASubrangeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetRangeFromSetAndDuplicateIteratorsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapMutableAndConstIteratorRangesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapIteratorRangeKeepsEquivalentOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetExplicitDefaultPoliciesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetExplicitDefaultPoliciesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapExplicitDefaultPoliciesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapExplicitDefaultPoliciesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetAllocatorObserverEvaluatesReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetAllocatorObserverOnEmptyOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAllocatorObserverRebindsToPublicValueRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapAllocatorObserverOnConstOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedRangeReverseIteratorGuardRejected', 'TranslateTest.CoreV2OrderedRangeForeignCursorGuardRejected', 'TranslateTest.CoreV2OrderedExplicitStatefulPolicyGuardRejected', 'TranslateTest.CoreV2OrderedAllocatorCopyConstructionGuardRejected', 'TranslateTest.CoreV2OrderedAllocatorObserverCustomPolicyGuardRejected', 'TranslateTest.CoreV2OrderedAllocatorObserverOtherMappedTypeGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 8788)
        self.assertEqual(evidence['selected_count'], 18)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-set-iterator-range-copies-a-subrange', output)
        self.assertIn(b'ordered-allocator-observer-custom-policy-guard', output)

    def test_ordered_policies_and_iterator_ranges_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_policies_and_iterator_ranges_history(self.ordered_policies_and_iterator_ranges_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_policies_and_iterator_ranges_registered, self.ordered_policies_and_iterator_ranges_suffix + b' ')


    def test_ordered_node_and_value_compare_retains_published_bodies(self):
        self.assertEqual(self.ordered_node_and_value_compare_original + self.ordered_node_and_value_compare_suffix, self.ordered_node_and_value_compare_registered)
        self.assertEqual(self.adapter.restore_ordered_node_and_value_compare_history(self.ordered_node_and_value_compare_original),
                         self.ordered_policies_and_iterator_ranges_original)
        output, evidence = self.extractor.extract(self.ordered_node_and_value_compare_original, ['TranslateTest.CoreV2OrderedSetExtractKeepsDetachedNodeUntilHandleDestructionRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetExtractPositionAndMissingKeyRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapExtractAllowsDetachedKeyAndValueChangesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapExtractKeepsEquivalentNodeOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetNodeInsertionKeepsAddressAndReturnsEndForEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapNodeConflictReturnsOwnerWithMutableKeyRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetNodeInsertionTransfersBetweenOwnerKindsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapNodeInsertAppendsAnEquivalentNodeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedNodeCaseRetainsReinsertionGuardRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedValueCompareIgnoresTheMappedValueRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapValueCompareCanBeCalledDirectlyRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedValueCompareConstObjectUsesLiveInputsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedExtractionCustomPolicyGuardRejected', 'TranslateTest.CoreV2OrderedNodeHintedInsertionGuardRejected', 'TranslateTest.CoreV2OrderedMapValueCompareCustomPolicyGuardRejected', 'TranslateTest.CoreV2OrderedMapValueCompareOtherMappedTypeGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 8804)
        self.assertEqual(evidence['selected_count'], 16)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-set-extract-keeps-detached-node-until-handle-destruction', output)
        self.assertIn(b'ordered-node-hinted-insertion-guard', output)

    def test_ordered_node_and_value_compare_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_node_and_value_compare_history(self.ordered_node_and_value_compare_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_node_and_value_compare_registered, self.ordered_node_and_value_compare_suffix + b' ')


    def test_ordered_hints_allocator_ownership_retains_published_bodies(self):
        self.assertEqual(self.ordered_hints_allocator_ownership_original + self.ordered_hints_allocator_ownership_suffix, self.ordered_hints_allocator_ownership_registered)
        self.assertEqual(self.adapter.restore_ordered_hints_allocator_ownership_history(self.ordered_hints_allocator_ownership_original),
                         self.ordered_node_and_value_compare_original)
        output, evidence = self.extractor.extract(self.ordered_hints_allocator_ownership_original, ['TranslateTest.CoreV2OrderedSetHintedNodeConflictLeavesTheHandleRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapHintedNodeUsesConstCursorConversionRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetHintedNodePrecedesAnEquivalentCursorRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapHintedFallbackPreservesEquivalentOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetHintedValueInsertionAndEmplacementRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetHintedValueInsertsBeforeEquivalentCursorRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapHintedTryEmplaceAndInsertOrAssignRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapHintedPairAndValuePreserveOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetAllocatorCopyEvaluatesAllocatorAndOwnsNewNodesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetAllocatorMoveTransfersExistingAddressesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAllocatorMoveKeepsPayloadAndNodeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapAllocatorCopyAndMoveRetainEquivalentSequenceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedHintedNodeCustomPolicyGuardRejected', 'TranslateTest.CoreV2OrderedMapHintedEmplaceConvertingValueGuardRejected', 'TranslateTest.CoreV2OrderedSetHintedInsertCustomPolicyGuardRejected', 'TranslateTest.CoreV2OrderedAllocatorExtendedConstructorCustomCompareGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 8820)
        self.assertEqual(evidence['selected_count'], 16)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-multimap-hinted-fallback-preserves-equivalent-order', output)
        self.assertIn(b'ordered-hinted-node-custom-policy-guard', output)

    def test_ordered_hints_allocator_ownership_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_hints_allocator_ownership_history(self.ordered_hints_allocator_ownership_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_hints_allocator_ownership_registered, self.ordered_hints_allocator_ownership_suffix + b' ')


    def test_ordered_reverse_retains_published_bodies(self):
        self.assertEqual(self.ordered_reverse_original + self.ordered_reverse_suffix, self.ordered_reverse_registered)
        self.assertEqual(self.adapter.restore_ordered_reverse_history(self.ordered_reverse_original),
                         self.ordered_hints_allocator_ownership_original)
        output, evidence = self.extractor.extract(self.ordered_reverse_original, ['TranslateTest.CoreV2OrderedSetReverseEndpointsAndPostfixStepRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetConstReverseTraversalCountsEquivalentsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapReverseArrowMutatesSelectedNodeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapReverseFactoryAndConstEndpointRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetReverseRangeUsesHalfOpenEndpointsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetReverseRangeInsertionKeepsEquivalentEntriesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapReverseRangeRetainsExistingMappedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapReverseRangePresentsEquivalentsInReverseOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapReverseCursorConvertsToConstRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapMixedReverseCursorsComparePositionsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapAssignsMutableReversePositionToConstRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapCopiesConstReverseEndFromMutableRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedReverseCursorCustomPolicyGuardRejected', 'TranslateTest.CoreV2OrderedMapReverseCursorDifferentMappedStorageGuardRejected', 'TranslateTest.CoreV2OrderedReverseRangeCustomPolicyGuardRejected', 'TranslateTest.CoreV2OrderedMappedReverseConversionCustomOrderGuardRejected', 'TranslateTest.CoreV2OrderedMappedReverseConversionOtherMappedStorageGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 8837)
        self.assertEqual(evidence['selected_count'], 17)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-set-reverse-range-uses-half-open-endpoints', output)
        self.assertIn(b'ordered-reverse-range-custom-policy-guard', output)

    def test_ordered_reverse_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_reverse_history(self.ordered_reverse_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_reverse_registered, self.ordered_reverse_suffix + b' ')


    def test_ordered_value_input_retains_published_bodies(self):
        self.assertEqual(self.ordered_value_input_original + self.ordered_value_input_suffix, self.ordered_value_input_registered)
        self.assertEqual(self.adapter.restore_ordered_value_input_history(self.ordered_value_input_original),
                         self.ordered_reverse_original)
        output, evidence = self.extractor.extract(self.ordered_value_input_original, ['TranslateTest.CoreV2OrderedMapConstructsFromMutablePairPointersRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapInsertsConstPairPointerSubrangeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapConstructsFromConstPairPointersRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapInsertsMutablePairPointersRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetEmplacementConvertsIntegerKeyBeforeLookupRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapEmplacementConvertsKeysAndMappedIntegersRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapPointerRangeDifferentMappedLeafGuardRejected', 'TranslateTest.CoreV2OrderedEmplacementUserDefinedKeyConversionGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 8845)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-map-constructs-from-mutable-pair-pointers', output)
        self.assertIn(b'ordered-map-pointer-range-different-mapped-leaf-guard', output)

    def test_ordered_value_input_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_value_input_history(self.ordered_value_input_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_value_input_registered, self.ordered_value_input_suffix + b' ')


    def test_ordered_map_and_iteration_retains_published_bodies(self):
        self.assertEqual(self.ordered_map_and_iteration_original + self.ordered_map_and_iteration_suffix, self.ordered_map_and_iteration_registered)
        self.assertEqual(self.adapter.restore_ordered_map_and_iteration_history(self.ordered_map_and_iteration_original),
                         self.ordered_value_input_original)
        output, evidence = self.extractor.extract(self.ordered_map_and_iteration_original, ['TranslateTest.CoreV2OrderedMapDefaultEmplacementInitializesBothFieldsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapEmplacementCopiesExactIntegerPairRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapEmplacementOfExactPairsKeepsOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapDefaultEmplacementPreservesExistingZeroKeyRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapPiecewiseEmplacementReadsLiveReferenceElementsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapPiecewiseEmptyKeyAndValueTuplesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapPiecewiseInsertsEquivalentValuesInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapPiecewiseConstructsBeforeUniqueConflictRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedIteratorAdvanceWalksInBothDirectionsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapDistanceCountsConstIteratorsAndEmptyRangesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedIteratorNextAndPrevCopyTheirInputRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapNextRetainsEquivalentPositionRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetFreeBeginEndAndEmptyFollowOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapFreeBeginKeepsMappedMutabilityRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetFreeReverseAccessRetainsEquivalentValuesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapFreeConstReverseAccessUsesOwnerEndpointsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedReverseAdvanceMutatesOnlyTheSelectedCursorRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapReverseDistanceKeepsEquivalentPositionsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapReverseNextPrevPreserveSourceAndMappedReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetReverseAdvanceCanReachAndLeaveEndRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapHintedDefaultEmplacementPreservesDuplicateValueRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapHintedExactPairPreservesExistingMappedValueRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapHintedExactPairInsertsBeforeEquivalentHintRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapHintedPiecewisePositionsValueAndKeepsEquivalentsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedWideMapSubscriptKeepsExistingValueAndZeroInitializesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedWideMultimapPiecewiseAndHintedPairKeep64BitValuesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedWideMapPointerRangeCopyAndNodeHandlePreserveLayoutRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedWideMapComparisonAndAssignmentUseFullSignedValueRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAtReadsExistingConstMappedReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAtProvesKeyInLaterInitializerEntryRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAtMappedReferenceRetainsWideTypeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAtDuplicateInitializerKeepsFirstValueRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapEmplacementPairWithDifferentMappedLeafGuardRejected', 'TranslateTest.CoreV2OrderedMapPairEmplacementCustomOrderGuardRejected', 'TranslateTest.CoreV2OrderedMapPiecewiseNarrowTupleLeafGuardRejected', 'TranslateTest.CoreV2OrderedMapPiecewiseCustomPolicyGuardRejected', 'TranslateTest.CoreV2OrderedIteratorNavigationCustomComparatorGuardRejected', 'TranslateTest.CoreV2OrderedIteratorNavigationDifferentMappedLayoutGuardRejected', 'TranslateTest.CoreV2OrderedFreeAccessCustomComparatorGuardRejected', 'TranslateTest.CoreV2OrderedFreeAccessOtherMappedStorageGuardRejected', 'TranslateTest.CoreV2OrderedReverseNavigationCustomComparatorGuardRejected', 'TranslateTest.CoreV2OrderedReverseNavigationDifferentMappedLayoutGuardRejected', 'TranslateTest.CoreV2OrderedMapHintedPairDifferentMappedLeafGuardRejected', 'TranslateTest.CoreV2OrderedMapHintedPiecewiseCustomPolicyGuardRejected', 'TranslateTest.CoreV2OrderedWideMappedFloatingStorageGuardRejected', 'TranslateTest.CoreV2OrderedWideMapOtherPairLeafGuardRejected', 'TranslateTest.CoreV2OrderedMapAtMissingStaticKeyRemainsThrowingRejected', 'TranslateTest.CoreV2OrderedMapAtReferenceReceiverDoesNotProvePresenceRejected'])
        self.assertEqual(evidence['original_test_names'], 8893)
        self.assertEqual(evidence['selected_count'], 48)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-map-default-emplacement-initializes-both-fields', output)
        self.assertIn(b'ordered-map-emplacement-pair-with-different-mapped-leaf-guard', output)

    def test_ordered_map_and_iteration_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_map_and_iteration_history(self.ordered_map_and_iteration_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_map_and_iteration_registered, self.ordered_map_and_iteration_suffix + b' ')


    def test_ordered_map_scalar_and_checked_at_retains_published_bodies(self):
        self.assertEqual(self.ordered_map_scalar_and_checked_at_original + self.ordered_map_scalar_and_checked_at_suffix, self.ordered_map_scalar_and_checked_at_registered)
        self.assertEqual(self.adapter.restore_ordered_map_scalar_and_checked_at_history(self.ordered_map_scalar_and_checked_at_original),
                         self.ordered_map_and_iteration_original)
        output, evidence = self.extractor.extract(self.ordered_map_scalar_and_checked_at_original, ['TranslateTest.CoreV2OrderedMapLongLayoutFollowsTargetWidthRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapUnsignedLongLongComparesAboveSignedMaximumRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapUintNodeAndComparisonRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapUlongAndSizeTRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapUshortAndMapShortRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapBoolAndCharacterValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ClimitsMatchesCxxIntegerLimitsRunAtBothOptimizations', 'TranslateTest.CoreV2ClimitsLongWidthFollowsTargetRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapLongStoresClimitsExtremesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapWideUnsignedUsesClimitsMaximumRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAtFindTernaryOnConstReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAtIfReturnsMutableReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAtIfPreservesWideMappedValueRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAtMutableTernaryDoesNotInsertRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapFloatSubscriptCopyAndNodeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapDoublePiecewiseAndEqualKeysRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapDoubleComparisonAdvancesPastUnorderedPairTypedInputRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapConstLongMappedStorageGuardRejected', 'TranslateTest.CoreV2OrderedMapUnsignedLongLongDifferentPairLeafGuardRejected', 'TranslateTest.CoreV2OrderedMapQualifiedUintValueGuardRejected', 'TranslateTest.CoreV2OrderedMapEnumMappedValueGuardRejected', 'TranslateTest.CoreV2ClimitsQuotedSourceIncludeIsRejectedRejected', 'TranslateTest.CoreV2LimitsResourceHeaderDirectSourceIncludeIsRejectedRejected', 'TranslateTest.CoreV2OrderedMapAtGuardDifferentKeyRejected', 'TranslateTest.CoreV2OrderedMapAtGuardDifferentOwnerRejected', 'TranslateTest.CoreV2OrderedMapDoubleComparisonAdvancesPastUnorderedPairRejected', 'TranslateTest.CoreV2OrderedMapLongDoubleStorageGuardRejected', 'TranslateTest.CoreV2OrderedMapConstDoubleStorageGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 8921)
        self.assertEqual(evidence['selected_count'], 28)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'ordered-map-uint-node-and-comparison', output)
        self.assertIn(b'ordered-map-qualified-uint-value-guard', output)

    def test_ordered_map_scalar_and_checked_at_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_ordered_map_scalar_and_checked_at_history(self.ordered_map_scalar_and_checked_at_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.ordered_map_scalar_and_checked_at_registered, self.ordered_map_scalar_and_checked_at_suffix + b' ')


    def test_associative_signed_wide_retains_published_bodies(self):
        self.assertEqual(self.associative_signed_wide_original + self.associative_signed_wide_suffix, self.associative_signed_wide_registered)
        self.assertEqual(self.adapter.restore_associative_signed_wide_history(self.associative_signed_wide_original),
                         self.ordered_map_scalar_and_checked_at_original)
        output, evidence = self.extractor.extract(self.associative_signed_wide_original, ['TranslateTest.CoreV2PairDeducedFromFloatingLiteralRunAtBothOptimizations', 'TranslateTest.CoreV2PairDeducedFromNumericLimitsResultRunAtBothOptimizations', 'TranslateTest.CoreV2PairExplicitTypeForNumericLimitsResultRunAtBothOptimizations', 'TranslateTest.CoreV2PairDeducedFromSourceFunctionResultRunAtBothOptimizations', 'TranslateTest.CoreV2PairDeducedFromFloatNumericLimitsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAtAfterAbsentKeyReturnRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAtAfterAbsentKeyReturnPreservesReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapAtPresentElseBranchRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetGreaterBoundariesAndIterationRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetGreaterHintsAndDuplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapGreaterCompareAndStorageRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMapLongSubscriptAssignAndCopyRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMapLongLongPairRangeAndNodeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetTransparentLessExactSearchRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapTransparentGreaterExactSearchRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultisetTransparentGreaterEqualRangeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetTransparentWideFindAndBoundsRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapTransparentWideDescendingRangeRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMultimapTransparentSignedProbeCountRunAtBothOptimizations', 'TranslateTest.CoreV2PairDeducedVolatileNumericLimitsGuardRejected', 'TranslateTest.CoreV2OrderedMapAtKeyChangesAfterGuardRejected', 'TranslateTest.CoreV2OrderedMapAtFallthroughIsAbsentRejected', 'TranslateTest.CoreV2OrderedMapAtAfterGuardOfOtherContainerRejected', 'TranslateTest.CoreV2OrderedMapGreaterOnDifferentKeyTypeGuardRejected', 'TranslateTest.CoreV2OrderedSetCallerComparatorGuardRejected', 'TranslateTest.CoreV2UnorderedMapQualifiedLongStorageGuardRejected', 'TranslateTest.CoreV2OrderedSetMismatchedLessSpecializationGuardRejected', 'TranslateTest.CoreV2OrderedSetTransparentUnsignedProbeGuardRejected', 'TranslateTest.CoreV2OrderedMapTransparentVolatileProbeGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 8950)
        self.assertEqual(evidence['selected_count'], 29)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-map-long-subscript-assign-and-copy', output)
        self.assertIn(b'unordered-map-qualified-long-storage-guard', output)

    def test_associative_signed_wide_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_associative_signed_wide_history(self.associative_signed_wide_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.associative_signed_wide_registered, self.associative_signed_wide_suffix + b' ')


    def test_associative_cursor_and_value_retains_published_bodies(self):
        self.assertEqual(self.associative_cursor_and_value_original + self.associative_cursor_and_value_suffix, self.associative_cursor_and_value_registered)
        self.assertEqual(self.adapter.restore_associative_cursor_and_value_history(self.associative_cursor_and_value_original),
                         self.associative_signed_wide_original)
        output, evidence = self.extractor.extract(self.associative_cursor_and_value_original, ['TranslateTest.CoreV2UnorderedMapFloatInsertionZeroAndCopyRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultimapDoubleMappedPermutationRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMapUnsignedLongLongNodeRoundTripRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMapShortAndBoolMappedStorageRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedSetForwardRangeBetweenStandardOrdersRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapReverseRangeBetweenStandardOrdersRunAtBothOptimizations', 'TranslateTest.CoreV2OrderedMapSharedCursorAcrossComparatorSpecializationsRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMultisetUnsignedFromSignedShortRangeRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedSetLongRangeInsertionWithDuplicateNegativeKeyRunAtBothOptimizations', 'TranslateTest.CoreV2UnorderedMapConstDoubleMappedPayloadGuardRejected', 'TranslateTest.CoreV2UnorderedMapLongDoubleMappedPayloadGuardRejected', 'TranslateTest.CoreV2UnorderedSetUncheckedFloatPointerRangeGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 8962)
        self.assertEqual(evidence['selected_count'], 12)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'unordered-map-float-insertion-zero-and-copy', output)
        self.assertIn(b'unordered-set-unchecked-float-pointer-range-guard', output)

    def test_associative_cursor_and_value_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_associative_cursor_and_value_history(self.associative_cursor_and_value_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.associative_cursor_and_value_registered, self.associative_cursor_and_value_suffix + b' ')


    def test_variant_comparisons_retains_published_bodies(self):
        self.assertEqual(self.variant_comparisons_original + self.variant_comparisons_suffix, self.variant_comparisons_registered)
        self.assertEqual(self.adapter.restore_variant_comparisons_history(self.variant_comparisons_original),
                         self.associative_cursor_and_value_original)
        output, evidence = self.extractor.extract(self.variant_comparisons_original, ['TranslateTest.CoreV2VariantFloatRelationsAndSignedZeroRunAtBothOptimizations', 'TranslateTest.CoreV2VariantDoubleRelationsQuietNanAndWidthRunAtBothOptimizations', 'TranslateTest.CoreV2VariantComparisonLiveAndTemporaryOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2VariantComparisonTemporaryOperandsEvaluateOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantComparisonTemporaryMonostateAndWidthRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateConvertingRvalueRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateCopyEvaluatesInputOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateInPlaceCopyByIndexAndTypeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateEmplaceReturnsActiveAlternativeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantComparisonLongDoubleRemainsUnsupportedRejected', 'TranslateTest.CoreV2VariantComparisonEscapingReferenceGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 8973)
        self.assertEqual(evidence['selected_count'], 11)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-double-relations-quiet-nan-and-width', output)
        self.assertIn(b'variant-comparison-escaping-reference-guard', output)

    def test_variant_comparisons_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_comparisons_history(self.variant_comparisons_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_comparisons_registered, self.variant_comparisons_suffix + b' ')


    def test_variant_assignment_and_pointer_retains_published_bodies(self):
        self.assertEqual(self.variant_assignment_and_pointer_original + self.variant_assignment_and_pointer_suffix, self.variant_assignment_and_pointer_registered)
        self.assertEqual(self.adapter.restore_variant_assignment_and_pointer_history(self.variant_assignment_and_pointer_original),
                         self.variant_comparisons_original)
        output, evidence = self.extractor.extract(self.variant_assignment_and_pointer_original, ['TranslateTest.CoreV2VariantMonostateAssignmentSelectsAlternativeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateAssignmentFromActiveAlternativeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateAssignmentObeysOperandSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2VariantMonostateAssignmentPointerReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2VariantPointerEqualityDistinctObjectsAndNullRunAtBothOptimizations', 'TranslateTest.CoreV2VariantPointerEqualityComparesTheActiveIndexRunAtBothOptimizations', 'TranslateTest.CoreV2VariantPointerAndFloatEqualityPreservesPayloadTypesRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVoidPointerEqualityRunAtBothOptimizations', 'TranslateTest.CoreV2VariantUncheckedPointerOrderingGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 8982)
        self.assertEqual(evidence['selected_count'], 9)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-pointer-equality-distinct-objects-and-null', output)
        self.assertIn(b'variant-unchecked-pointer-ordering-guard', output)

    def test_variant_assignment_and_pointer_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_assignment_and_pointer_history(self.variant_assignment_and_pointer_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_assignment_and_pointer_registered, self.variant_assignment_and_pointer_suffix + b' ')


    def test_variant_swap_visit_and_any_retains_published_bodies(self):
        self.assertEqual(self.variant_swap_visit_and_any_original + self.variant_swap_visit_and_any_suffix, self.variant_swap_visit_and_any_registered)
        self.assertEqual(self.adapter.restore_variant_swap_visit_and_any_history(self.variant_swap_visit_and_any_original),
                         self.variant_assignment_and_pointer_original)
        output, evidence = self.extractor.extract(self.variant_swap_visit_and_any_original, ['TranslateTest.CoreV2VariantSwapSameAlternativeKeepsObjectAddressesRunAtBothOptimizations', 'TranslateTest.CoreV2VariantSwapDifferentTagsAndWidthsRunAtBothOptimizations', 'TranslateTest.CoreV2VariantSwapSelfWithDuplicateAlternativesRunAtBothOptimizations', 'TranslateTest.CoreV2VariantSwapPointerReceiverEvaluatesOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitFourNonuniformAlternativesRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitFourReferenceArgumentsRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitSixAtMatrixEntryLimitRunAtBothOptimizations', 'TranslateTest.CoreV2AnyVoidPointerConstructionAndCopyRunAtBothOptimizations', 'TranslateTest.CoreV2AnyConstVoidPointerMutableSlotRunAtBothOptimizations', 'TranslateTest.CoreV2AnyNullptrPayloadAndNullVoidPointerRunAtBothOptimizations', 'TranslateTest.CoreV2AnyVoidPointerAssignmentAndSwapTypeRunAtBothOptimizations', 'TranslateTest.CoreV2VariantSwapUnsupportedCustomAlternativeGuardRejected', 'TranslateTest.CoreV2VariantSwapStandaloneSdkAddressGuardRejected', 'TranslateTest.CoreV2VariantVisitFourAboveMatrixEntryLimitRejected', 'TranslateTest.CoreV2AnyUncheckedObjectPointerPayloadGuardRejected', 'TranslateTest.CoreV2AnyUncheckedFunctionPointerPayloadGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 8998)
        self.assertEqual(evidence['selected_count'], 16)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-swap-different-tags-and-widths', output)
        self.assertIn(b'any-unchecked-function-pointer-payload-guard', output)

    def test_variant_swap_visit_and_any_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_swap_visit_and_any_history(self.variant_swap_visit_and_any_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_swap_visit_and_any_registered, self.variant_swap_visit_and_any_suffix + b' ')


    def test_variant_swap_and_any_typed_pointers_retains_published_bodies(self):
        self.assertEqual(self.variant_swap_and_any_typed_pointers_original + self.variant_swap_and_any_typed_pointers_suffix, self.variant_swap_and_any_typed_pointers_registered)
        self.assertEqual(self.adapter.restore_variant_swap_and_any_typed_pointers_history(self.variant_swap_and_any_typed_pointers_original),
                         self.variant_swap_visit_and_any_original)
        output, evidence = self.extractor.extract(self.variant_swap_and_any_typed_pointers_original, ['TranslateTest.CoreV2VariantSwapMonostateAndIntegerRunAtBothOptimizations', 'TranslateTest.CoreV2VariantSwapBuiltInPointerWithNullRunAtBothOptimizations', 'TranslateTest.CoreV2VariantSwapNullptrAndVoidPointerRunAtBothOptimizations', 'TranslateTest.CoreV2VariantSwapSelfWithDuplicateMonostateRunAtBothOptimizations', 'TranslateTest.CoreV2AnyIntPointerMutableSlotAndCvIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2AnyConstIntAndBoolPointersSwapRunAtBothOptimizations', 'TranslateTest.CoreV2VariantSwapUncheckedAssociatedPointerGuardRejected', 'TranslateTest.CoreV2VariantSwapUncheckedAssociatedEnumGuardRejected', 'TranslateTest.CoreV2AnyUncheckedRecordPointerPayloadGuardRejected', 'TranslateTest.CoreV2AnyUncheckedVolatileIntPointerPayloadGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9008)
        self.assertEqual(evidence['selected_count'], 10)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-swap-monostate-and-integer', output)
        self.assertIn(b'any-unchecked-volatile-int-pointer-payload-guard', output)

    def test_variant_swap_and_any_typed_pointers_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_swap_and_any_typed_pointers_history(self.variant_swap_and_any_typed_pointers_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_swap_and_any_typed_pointers_registered, self.variant_swap_and_any_typed_pointers_suffix + b' ')


    def test_variant_temporaries_and_any_references_retains_published_bodies(self):
        self.assertEqual(self.variant_temporaries_and_any_references_original + self.variant_temporaries_and_any_references_suffix, self.variant_temporaries_and_any_references_registered)
        self.assertEqual(self.adapter.restore_variant_temporaries_and_any_references_history(self.variant_temporaries_and_any_references_original),
                         self.variant_swap_and_any_typed_pointers_original)
        output, evidence = self.extractor.extract(self.variant_temporaries_and_any_references_original, ['TranslateTest.CoreV2VariantVisitTemporaryEvaluatesItsInitializerOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitTemporarySelectsOwnedVisitorCallRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitTemporaryWithMutableLiveOperandRunAtBothOptimizations', 'TranslateTest.CoreV2AnyActiveMutableReferenceWritesItsSlotRunAtBothOptimizations', 'TranslateTest.CoreV2AnyActiveFloatReferenceIncrementsPayloadRunAtBothOptimizations', 'TranslateTest.CoreV2AnyActiveWideReferenceIncrementsPayloadRunAtBothOptimizations', 'TranslateTest.CoreV2AnyActiveUtfReferenceWritesPayloadRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitTemporaryReferenceParameterGuardRejected', 'TranslateTest.CoreV2VariantVisitNonowningXvalueOperandGuardRejected', 'TranslateTest.CoreV2AnyActiveMutableReferenceWrongTypeGuardRejected', 'TranslateTest.CoreV2AnyActiveMutableReferenceAliasedResetGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9019)
        self.assertEqual(evidence['selected_count'], 11)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-visit-temporary-evaluates-its-initializer-once', output)
        self.assertIn(b'any-active-utf-reference-writes-payload', output)

    def test_variant_temporaries_and_any_references_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_temporaries_and_any_references_history(self.variant_temporaries_and_any_references_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_temporaries_and_any_references_registered, self.variant_temporaries_and_any_references_suffix + b' ')


    def test_variant_and_any_objects_retains_published_bodies(self):
        self.assertEqual(self.variant_and_any_objects_original + self.variant_and_any_objects_suffix, self.variant_and_any_objects_registered)
        self.assertEqual(self.adapter.restore_variant_and_any_objects_history(self.variant_and_any_objects_original),
                         self.variant_temporaries_and_any_references_original)
        output, evidence = self.extractor.extract(self.variant_and_any_objects_original, ['TranslateTest.CoreV2VariantVisitMutableReferenceResultAliasesPayloadRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitConstReferenceResultSelectsOverloadRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitRvalueReferenceResultPreservesIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2AnyRepeatedActiveValueAndReferenceCastsRunAtBothOptimizations', 'TranslateTest.CoreV2AnyRepeatedActiveCastsReferenceSameSlotRunAtBothOptimizations', 'TranslateTest.CoreV2AnyRepeatedActiveCastInLoopRunAtBothOptimizations', 'TranslateTest.CoreV2VariantTrivialAggregateDefaultInitializesMembersRunAtBothOptimizations', 'TranslateTest.CoreV2VariantTrivialAggregateInPlaceCopyPreservesMembersRunAtBothOptimizations', 'TranslateTest.CoreV2VariantTrivialAggregateCopyPreservesActivePayloadRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitAggregateMutablePayloadRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitConstAggregateSelectsOverloadRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitMultipleLiveAggregatePayloadsRunAtBothOptimizations', 'TranslateTest.CoreV2VariantAggregateEmplaceDefaultPayloadRunAtBothOptimizations', 'TranslateTest.CoreV2VariantAggregateEmplaceCopiesPayloadRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitReferenceResultBorrowsTemporaryGuardRejected', 'TranslateTest.CoreV2VariantVisitVolatileReferenceResultGuardRejected', 'TranslateTest.CoreV2AnyRepeatedActiveCastsWithResetGuardRejected', 'TranslateTest.CoreV2AnyRepeatedActiveCastsWithRetaggingGuardRejected', 'TranslateTest.CoreV2AnyRepeatedActiveCastsWithWrongSiblingGuardRejected', 'TranslateTest.CoreV2VariantUncheckedBitFieldRecordAlternativeGuardRejected', 'TranslateTest.CoreV2VariantNontrivialRecordInitializationGuardRejected', 'TranslateTest.CoreV2VariantVisitAggregateTemporaryReferenceGuardRejected', 'TranslateTest.CoreV2VariantVisitAggregateImplicitCopyGuardRejected', 'TranslateTest.CoreV2VariantVisitVolatileAggregateReferenceGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9043)
        self.assertEqual(evidence['selected_count'], 24)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-visit-mutable-reference-result-aliases-payload', output)
        self.assertIn(b'variant-aggregate-emplace-copies-payload', output)

    def test_variant_and_any_objects_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_and_any_objects_history(self.variant_and_any_objects_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_and_any_objects_registered, self.variant_and_any_objects_suffix + b' ')


    def test_variant_and_any_value_categories_retains_published_bodies(self):
        self.assertEqual(self.variant_and_any_value_categories_original + self.variant_and_any_value_categories_suffix, self.variant_and_any_value_categories_registered)
        self.assertEqual(self.adapter.restore_variant_and_any_value_categories_history(self.variant_and_any_value_categories_original),
                         self.variant_and_any_objects_original)
        output, evidence = self.extractor.extract(self.variant_and_any_value_categories_original, ['TranslateTest.CoreV2VariantEmplaceIntegerConversionReturnsSlotRunAtBothOptimizations', 'TranslateTest.CoreV2VariantInPlaceUnsignedToWiderSignedRunAtBothOptimizations', 'TranslateTest.CoreV2AnyMovedLocalCastPreservesScalarRunAtBothOptimizations', 'TranslateTest.CoreV2AnyRvalueReferenceCastAliasesPayloadRunAtBothOptimizations', 'TranslateTest.CoreV2AnyExplicitRvalueCastAliasesPointerPayloadRunAtBothOptimizations', 'TranslateTest.CoreV2VariantSizeofExpressionSkipsSideEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2AnySizeofExpressionSkipsPayloadConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2AnyFundamentalPointerCopyKeepsDoubleTypeRunAtBothOptimizations', 'TranslateTest.CoreV2AnyFundamentalPointerKeepsConstBoolRunAtBothOptimizations', 'TranslateTest.CoreV2AnyFundamentalPointerDistinguishesUtfAndIntegersRunAtBothOptimizations', 'TranslateTest.CoreV2AnyFundamentalPointerEmplaceDistinguishesLongRunAtBothOptimizations', 'TranslateTest.CoreV2VariantEmplaceLossyIntegerConversionGuardRejected', 'TranslateTest.CoreV2AnyMovedLocalAfterResetGuardRejected', 'TranslateTest.CoreV2AnyRvalueCastUnprovedCallerOwnedTypeGuardRejected', 'TranslateTest.CoreV2AnyRvalueCastTemporaryReferenceGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9058)
        self.assertEqual(evidence['selected_count'], 15)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-emplace-integer-conversion-returns-slot', output)
        self.assertIn(b'any-rvalue-cast-temporary-reference-guard', output)

    def test_variant_and_any_value_categories_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_and_any_value_categories_history(self.variant_and_any_value_categories_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_and_any_value_categories_registered, self.variant_and_any_value_categories_suffix + b' ')


    def test_variant_and_bitset_receivers_retains_published_bodies(self):
        self.assertEqual(self.variant_and_bitset_receivers_original + self.variant_and_bitset_receivers_suffix, self.variant_and_bitset_receivers_registered)
        self.assertEqual(self.adapter.restore_variant_and_bitset_receivers_history(self.variant_and_bitset_receivers_original),
                         self.variant_and_any_value_categories_original)
        output, evidence = self.extractor.extract(self.variant_and_bitset_receivers_original, ['TranslateTest.CoreV2BitsetUnsignedConversionThroughConstCopyAndAliasRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedConversionSelectsOneImmutableReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitNonowningStaticCastPreservesOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitNonowningMoveConstOperandRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitMixedBoundAndXvalueOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitUnverifiedXvalueReturningCallRejected'])
        self.assertEqual(evidence['original_test_names'], 9064)
        self.assertEqual(evidence['selected_count'], 6)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'bitset-unsigned-conversion-through-const-copy-and-alias', output)
        self.assertIn(b'variant-visit-unverified-xvalue-returning-call', output)

    def test_variant_and_bitset_receivers_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_and_bitset_receivers_history(self.variant_and_bitset_receivers_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_and_bitset_receivers_registered, self.variant_and_bitset_receivers_suffix + b' ')


    def test_bitset_local_owners_retains_published_bodies(self):
        self.assertEqual(self.bitset_local_owners_original + self.bitset_local_owners_suffix, self.bitset_local_owners_registered)
        self.assertEqual(self.adapter.restore_bitset_local_owners_history(self.bitset_local_owners_original),
                         self.variant_and_bitset_receivers_original)
        output, evidence = self.extractor.extract(self.bitset_local_owners_original, ['TranslateTest.CoreV2BitsetUnsignedConversionCopiesSingleUseLocalRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedConversionCopiesSingleUseDefaultRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedConversionStaticConstantFitsUnsignedLongRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedConversionSelectsStaticConstantRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedConversionCopyAfterMutationGuardRejected', 'TranslateTest.CoreV2BitsetUnsignedConversionCopyFromAliasedOwnerGuardRejected', 'TranslateTest.CoreV2BitsetUnsignedConversionDynamicStaticInitializationGuardRejected', 'TranslateTest.CoreV2BitsetUnsignedConversionMutableStaticBindingGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9072)
        self.assertEqual(evidence['selected_count'], 8)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'bitset-unsigned-conversion-copies-single-use-local', output)
        self.assertIn(b'bitset-unsigned-conversion-dynamic-static-initialization-guard', output)

    def test_bitset_local_owners_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_bitset_local_owners_history(self.bitset_local_owners_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.bitset_local_owners_registered, self.bitset_local_owners_suffix + b' ')


    def test_bitset_const_member_retains_published_bodies(self):
        self.assertEqual(self.bitset_const_member_original + self.bitset_const_member_suffix, self.bitset_const_member_registered)
        self.assertEqual(self.adapter.restore_bitset_const_member_history(self.bitset_const_member_original),
                         self.bitset_local_owners_original)
        output, evidence = self.extractor.extract(self.bitset_const_member_original, ['TranslateTest.CoreV2BitsetUnsignedConversionDefaultMemberInAggregateListRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedConversionConditionalConstMembersRunAtBothOptimizations', 'TranslateTest.CoreV2BitsetUnsignedConversionExplicitMemberInitializerGuardRejected', 'TranslateTest.CoreV2BitsetUnsignedConversionAliasedMemberOwnerGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9076)
        self.assertEqual(evidence['selected_count'], 4)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'bitset-unsigned-conversion-default-member-in-aggregate-list', output)
        self.assertIn(b'bitset-unsigned-conversion-aliased-member-owner-guard', output)

    def test_bitset_const_member_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_bitset_const_member_history(self.bitset_const_member_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.bitset_const_member_registered, self.bitset_const_member_suffix + b' ')


    def test_variant_temporary_visitor_binding_retains_published_bodies(self):
        self.assertEqual(self.variant_temporary_visitor_binding_original + self.variant_temporary_visitor_binding_suffix, self.variant_temporary_visitor_binding_registered)
        self.assertEqual(self.adapter.restore_variant_temporary_visitor_binding_history(self.variant_temporary_visitor_binding_original),
                         self.bitset_const_member_original)
        output, evidence = self.extractor.extract(self.variant_temporary_visitor_binding_original, ['TranslateTest.CoreV2VariantVisitConstructsTemporaryVisitorOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitMatrixUsesTemporaryVisitorRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitTemporaryVisitorVoidResultRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitReferenceResultFromTemporaryVisitorGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9080)
        self.assertEqual(evidence['selected_count'], 4)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-visit-constructs-temporary-visitor-once', output)
        self.assertIn(b'variant-visit-reference-result-from-temporary-visitor-guard', output)

    def test_variant_temporary_visitor_binding_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_temporary_visitor_binding_history(self.variant_temporary_visitor_binding_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_temporary_visitor_binding_registered, self.variant_temporary_visitor_binding_suffix + b' ')


    def test_variant_templated_visitor_retains_published_bodies(self):
        self.assertEqual(self.variant_templated_visitor_original + self.variant_templated_visitor_suffix, self.variant_templated_visitor_registered)
        self.assertEqual(self.adapter.restore_variant_templated_visitor_history(self.variant_templated_visitor_original),
                         self.variant_temporary_visitor_binding_original)
        output, evidence = self.extractor.extract(self.variant_templated_visitor_original, ['TranslateTest.CoreV2VariantVisitInstantiatesSelectedVisitorOperatorRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitInstantiatesTwoTemplateArgumentsRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitInstantiatesVoidVisitorOperatorRunAtBothOptimizations'])
        self.assertEqual(evidence['original_test_names'], 9083)
        self.assertEqual(evidence['selected_count'], 3)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-visit-instantiates-selected-visitor-operator', output)
        self.assertIn(b'variant-visit-instantiates-void-visitor-operator', output)

    def test_variant_templated_visitor_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_templated_visitor_history(self.variant_templated_visitor_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_templated_visitor_registered, self.variant_templated_visitor_suffix + b' ')


    def test_variant_captureless_visit_retains_published_bodies(self):
        self.assertEqual(self.variant_captureless_visit_original + self.variant_captureless_visit_suffix, self.variant_captureless_visit_registered)
        self.assertEqual(self.adapter.restore_variant_captureless_visit_history(self.variant_captureless_visit_original),
                         self.variant_templated_visitor_original)
        output, evidence = self.extractor.extract(self.variant_captureless_visit_original, ['TranslateTest.CoreV2VariantVisitCapturelessSelectedIntegralResultRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitCapturelessDispatchesTwoSelectedIndicesRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitCapturingLambdaGuardRejected', 'TranslateTest.CoreV2VariantVisitCapturelessNonparameterSourceGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9087)
        self.assertEqual(evidence['selected_count'], 4)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'variant-visit-captureless-selected-integral-result', output)
        self.assertIn(b'variant-visit-capturing-lambda-guard', output)

    def test_variant_captureless_visit_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_captureless_visit_history(self.variant_captureless_visit_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_captureless_visit_registered, self.variant_captureless_visit_suffix + b' ')


    def test_variant_forwarding_and_forward_list_retains_published_bodies(self):
        self.assertEqual(self.variant_forwarding_and_forward_list_original + self.variant_forwarding_and_forward_list_suffix, self.variant_forwarding_and_forward_list_registered)
        self.assertEqual(self.adapter.restore_variant_forwarding_and_forward_list_history(self.variant_forwarding_and_forward_list_original),
                         self.variant_captureless_visit_original)
        output, evidence = self.extractor.extract(self.variant_forwarding_and_forward_list_original, ['TranslateTest.CoreV2VariantVisitSourceCastPreservesLiveOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitSourceCastBorrowsConstOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitSourceCastAndPinnedMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMovePreservesNodeReferencesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMovedFromOwnerCanBeReusedRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMoveEmptyOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2VariantVisitSourceCastEffectfulBodyGuardRejected', 'TranslateTest.CoreV2VariantVisitSourceCastOtherOwnerGuardRejected', 'TranslateTest.CoreV2ForwardListCopyKeepsIndependentOwnerGuardRejected', 'TranslateTest.CoreV2ForwardListMoveAllocatorOverloadGuardRejected', 'TranslateTest.CoreV2ForwardListMoveOtherElementGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9098)
        self.assertEqual(evidence['selected_count'], 11)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-move-preserves-node-references', output)
        self.assertIn(b'variant-visit-source-cast-other-owner-guard', output)

    def test_variant_forwarding_and_forward_list_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_variant_forwarding_and_forward_list_history(self.variant_forwarding_and_forward_list_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.variant_forwarding_and_forward_list_registered, self.variant_forwarding_and_forward_list_suffix + b' ')


    def test_forward_list_owner_assignment_and_copy_retains_published_bodies(self):
        self.assertEqual(self.forward_list_owner_assignment_and_copy_original + self.forward_list_owner_assignment_and_copy_suffix, self.forward_list_owner_assignment_and_copy_registered)
        self.assertEqual(self.adapter.restore_forward_list_owner_assignment_and_copy_history(self.forward_list_owner_assignment_and_copy_original),
                         self.variant_forwarding_and_forward_list_original)
        output, evidence = self.extractor.extract(self.forward_list_owner_assignment_and_copy_original, ['TranslateTest.CoreV2ForwardListMoveAssignmentRetainsNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMoveAssignmentEvaluationOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMoveAssignmentEmptySourceRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyReadsConstOwnerInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyEmptyIndependentOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMoveAssignmentConstSourceGuardRejected', 'TranslateTest.CoreV2ForwardListCopyAssignmentGuardRejected', 'TranslateTest.CoreV2ForwardListMoveAssignmentNonIntGuardRejected', 'TranslateTest.CoreV2ForwardListCopyExplicitAllocatorGuardRejected', 'TranslateTest.CoreV2ForwardListCopyOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListCopySourceAllocatorGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9109)
        self.assertEqual(evidence['selected_count'], 11)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-move-assignment-retains-nodes', output)
        self.assertIn(b'forward-list-copy-source-allocator-guard', output)

    def test_forward_list_owner_assignment_and_copy_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_owner_assignment_and_copy_history(self.forward_list_owner_assignment_and_copy_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_owner_assignment_and_copy_registered, self.forward_list_owner_assignment_and_copy_suffix + b' ')


    def test_forward_list_copy_assignment_reverse_and_swap_retains_published_bodies(self):
        self.assertEqual(self.forward_list_copy_assignment_reverse_and_swap_original + self.forward_list_copy_assignment_reverse_and_swap_suffix, self.forward_list_copy_assignment_reverse_and_swap_registered)
        self.assertEqual(self.adapter.restore_forward_list_copy_assignment_reverse_and_swap_history(self.forward_list_copy_assignment_reverse_and_swap_original),
                         self.forward_list_owner_assignment_and_copy_original)
        output, evidence = self.extractor.extract(self.forward_list_copy_assignment_reverse_and_swap_original, ['TranslateTest.CoreV2ForwardListCopyAssignmentReusesNodesAndAppendsRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyAssignmentTruncatesAndHandlesSelfRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyAssignmentObeysCallOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListReversePreservesNodeAddressesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListReverseEmptyAndSingletonRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMemberSwapKeepsIteratorsAndReceiverSentinelRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListFreeSwapEvaluatesTheSelectedOwnersOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyAssignmentUnapprovedElementGuardRejected', 'TranslateTest.CoreV2ForwardListReverseOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListFreeSwapSourceAllocatorGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9119)
        self.assertEqual(evidence['selected_count'], 10)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-copy-assignment-reuses-nodes-and-appends', output)
        self.assertIn(b'forward-list-free-swap-source-allocator-guard', output)

    def test_forward_list_copy_assignment_reverse_and_swap_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_copy_assignment_reverse_and_swap_history(self.forward_list_copy_assignment_reverse_and_swap_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_copy_assignment_reverse_and_swap_registered, self.forward_list_copy_assignment_reverse_and_swap_suffix + b' ')


    def test_forward_list_splice_erase_and_emplace_retains_published_bodies(self):
        self.assertEqual(self.forward_list_splice_erase_and_emplace_original + self.forward_list_splice_erase_and_emplace_suffix, self.forward_list_splice_erase_and_emplace_registered)
        self.assertEqual(self.adapter.restore_forward_list_splice_erase_and_emplace_history(self.forward_list_splice_erase_and_emplace_original),
                         self.forward_list_copy_assignment_reverse_and_swap_original)
        output, evidence = self.extractor.extract(self.forward_list_splice_erase_and_emplace_original, ['TranslateTest.CoreV2ForwardListSpliceWholeInMiddleKeepsNodeIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListSpliceWholeRvalueAppendsWithoutDestroyingSourceRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListSpliceWholeEmptyEdgesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListSpliceSingleNodeOverloadGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListSpliceRangeOverloadGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEraseRangePreservesPredecessorAndSuffixRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEraseRangeReleasesAllAndReusesOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEraseRangeWithAdjacentBoundsIsEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEraseRangeAtHeadRetainsTheLiveTailRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListSpliceSingleSameOwnerPreservesOverlapRulesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListSpliceRangeSameOwnerSuffixRetainsNodeAddressesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceFrontDefaultReturnsStoredIntRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceFrontKeepsAliasedAndConstValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceAfterZeroAndRvalueReturnExactCursorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListSpliceWholeOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListEraseRangeOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListEraseRangeSourceAllocatorGuardRejected', 'TranslateTest.CoreV2ForwardListSpliceRangeOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListSpliceSingleSourceAllocatorGuardRejected', 'TranslateTest.CoreV2ForwardListEmplaceConvertedLongGuardRejected', 'TranslateTest.CoreV2ForwardListEmplaceUserConversionGuardRejected', 'TranslateTest.CoreV2ForwardListEmplaceOtherElementGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9141)
        self.assertEqual(evidence['selected_count'], 22)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-splice-whole-in-middle-keeps-node-identity', output)
        self.assertIn(b'forward-list-emplace-user-conversion-guard', output)

    def test_forward_list_splice_erase_and_emplace_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_splice_erase_and_emplace_history(self.forward_list_splice_erase_and_emplace_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_splice_erase_and_emplace_registered, self.forward_list_splice_erase_and_emplace_suffix + b' ')


    def test_forward_list_assignment_insert_resize_remove_retains_published_bodies(self):
        self.assertEqual(self.forward_list_assignment_insert_resize_remove_original + self.forward_list_assignment_insert_resize_remove_suffix, self.forward_list_assignment_insert_resize_remove_registered)
        self.assertEqual(self.adapter.restore_forward_list_assignment_insert_resize_remove_history(self.forward_list_assignment_insert_resize_remove_original),
                         self.forward_list_splice_erase_and_emplace_original)
        output, evidence = self.extractor.extract(self.forward_list_assignment_insert_resize_remove_original, ['TranslateTest.CoreV2ForwardListInitializerAssignmentReusesPrefixRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInitializerAssignCopiesNamedCarrierRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInitializerAssignmentObeysCallOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListAssignCountGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListAssignPointerRangeGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCountAssignmentReadsAliasedValueBeforeErasureRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPointerAssignmentGrowsAndTruncatesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertCountReturnsLastOrPositionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertInitializerRangePreservesOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertPointerRangeReturnsExactIteratorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListResizeValueInitializesAndKeepsPrefixRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListResizeFillPreservesExistingValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListResizeCapturesReceiverBeforeCountRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRemoveAcceptsAnAliasedValueRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListUniqueKeepsFirstInEachRunRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListFilterAllNoneAndEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInitializerAssignmentOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListAssignConvertedPointerElementsGuardRejected', 'TranslateTest.CoreV2ForwardListAssignOtherInputIteratorGuardRejected', 'TranslateTest.CoreV2ForwardListInsertRangeConvertedPointerGuardRejected', 'TranslateTest.CoreV2ForwardListInsertRangeOtherIteratorGuardRejected', 'TranslateTest.CoreV2ForwardListInsertCountOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListResizeDefaultOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListResizeFillOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListResizeIndirectMemberGuardRejected', 'TranslateTest.CoreV2ForwardListRemovePredicateGuardRejected', 'TranslateTest.CoreV2ForwardListUniqueCustomPredicateGuardRejected', 'TranslateTest.CoreV2ForwardListFilterOtherElementGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9169)
        self.assertEqual(evidence['selected_count'], 28)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-initializer-assignment-reuses-prefix', output)
        self.assertIn(b'forward-list-filter-other-element-guard', output)

    def test_forward_list_assignment_insert_resize_remove_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_assignment_insert_resize_remove_history(self.forward_list_assignment_insert_resize_remove_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_assignment_insert_resize_remove_registered, self.forward_list_assignment_insert_resize_remove_suffix + b' ')


    def test_forward_list_merge_and_sort_retains_published_bodies(self):
        self.assertEqual(self.forward_list_merge_and_sort_original + self.forward_list_merge_and_sort_suffix, self.forward_list_merge_and_sort_registered)
        self.assertEqual(self.adapter.restore_forward_list_merge_and_sort_history(self.forward_list_merge_and_sort_original),
                         self.forward_list_assignment_insert_resize_remove_original)
        output, evidence = self.extractor.extract(self.forward_list_merge_and_sort_original, ['TranslateTest.CoreV2ForwardListDefaultMergeIsStableAcrossOwnersRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultMergeRvalueAndSelfRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultMergeEmptyAndTailEdgesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultSortPreservesDuplicateOrderAndAddressesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultSortOrdersSignedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultSortEmptySingletonAndSortedRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMergeCustomComparatorGuardRejected', 'TranslateTest.CoreV2ForwardListMergeRvalueCustomComparatorGuardRejected', 'TranslateTest.CoreV2ForwardListMergeOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListSortCustomFunctionGuardRejected', 'TranslateTest.CoreV2ForwardListSortCustomObjectGuardRejected', 'TranslateTest.CoreV2ForwardListSortOtherElementGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9181)
        self.assertEqual(evidence['selected_count'], 12)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-default-merge-is-stable-across-owners', output)
        self.assertIn(b'forward-list-sort-other-element-guard', output)

    def test_forward_list_merge_and_sort_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_merge_and_sort_history(self.forward_list_merge_and_sort_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_merge_and_sort_registered, self.forward_list_merge_and_sort_suffix + b' ')


    def test_forward_list_count_and_pointer_construction_retains_published_bodies(self):
        self.assertEqual(self.forward_list_count_and_pointer_construction_original + self.forward_list_count_and_pointer_construction_suffix, self.forward_list_count_and_pointer_construction_registered)
        self.assertEqual(self.adapter.restore_forward_list_count_and_pointer_construction_history(self.forward_list_count_and_pointer_construction_original),
                         self.forward_list_merge_and_sort_original)
        output, evidence = self.extractor.extract(self.forward_list_count_and_pointer_construction_original, ['TranslateTest.CoreV2ForwardListCountConstructionValueInitializesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListFillConstructionCopiesValueRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCountConstructionWithDefaultAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPointerConstructionGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPointerRangeConstructionOwnsCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPointerConstructionWithDefaultAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPointerConstructionAcceptsEmptyRangeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCountConstructionOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListFillConstructionOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListPointerConstructionConvertingElementsGuardRejected', 'TranslateTest.CoreV2ForwardListIteratorConstructionGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9192)
        self.assertEqual(evidence['selected_count'], 11)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-count-construction-value-initializes', output)
        self.assertIn(b'forward-list-pointer-construction-converting-elements-guard', output)

    def test_forward_list_count_and_pointer_construction_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_count_and_pointer_construction_history(self.forward_list_count_and_pointer_construction_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_count_and_pointer_construction_registered, self.forward_list_count_and_pointer_construction_suffix + b' ')


    def test_forward_list_comparisons_observers_and_iterators_retains_published_bodies(self):
        self.assertEqual(self.forward_list_comparisons_observers_and_iterators_original + self.forward_list_comparisons_observers_and_iterators_suffix, self.forward_list_comparisons_observers_and_iterators_registered)
        self.assertEqual(self.adapter.restore_forward_list_comparisons_observers_and_iterators_history(self.forward_list_comparisons_observers_and_iterators_original),
                         self.forward_list_count_and_pointer_construction_original)
        output, evidence = self.extractor.extract(self.forward_list_comparisons_observers_and_iterators_original, ['TranslateTest.CoreV2ForwardListEqualityUsesValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEqualityDistinguishesPrefixAndEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEqualityEvaluatesBothOperandsOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOrderedComparisonGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOrderUsesTheFirstSignedDifferenceRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOrderRecognizesPrefixesAndEmptyOwnersRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOrderAgreesForEqualIndependentOwnersRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListGetAllocatorReturnsDefaultAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMaxSizeMatchesPinnedNodeCapacityRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListObserversEvaluateReceiversOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListAllocatorMoveStealsTheOriginalChainRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListAllocatorCopyOwnsSeparateNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListIteratorConstructionStopsAtInteriorBoundRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListConstIteratorConstructionWithAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListIteratorConstructionAcceptsEmptyBoundsRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListIteratorAssignmentReusesNodesAndTruncatesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListIteratorInsertionReturnsFinalNodeAndPositionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEqualityOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListIndirectOwnerComparisonGuardRejected', 'TranslateTest.CoreV2ForwardListOrderOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListIndirectOrderGuardRejected', 'TranslateTest.CoreV2ForwardListGetAllocatorOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListMaxSizeOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListIndirectMaxSizeGuardRejected', 'TranslateTest.CoreV2ForwardListAllocatorCopyOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListAllocatorMoveOtherElementGuardRejected', 'TranslateTest.CoreV2ForwardListIteratorConstructionForeignIteratorGuardRejected', 'TranslateTest.CoreV2ForwardListIteratorConstructionMoveWrapperGuardRejected', 'TranslateTest.CoreV2ForwardListIteratorAssignmentForeignOwnerGuardRejected', 'TranslateTest.CoreV2ForwardListIteratorInsertionMoveCursorGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9222)
        self.assertEqual(evidence['selected_count'], 30)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-equality-uses-values', output)
        self.assertIn(b'forward-list-iterator-insertion-move-cursor-guard', output)

    def test_forward_list_comparisons_observers_and_iterators_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_comparisons_observers_and_iterators_history(self.forward_list_comparisons_observers_and_iterators_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_comparisons_observers_and_iterators_registered, self.forward_list_comparisons_observers_and_iterators_suffix + b' ')


    def test_forward_list_function_comparisons_and_predicates_retains_published_bodies(self):
        self.assertEqual(self.forward_list_function_comparisons_and_predicates_original + self.forward_list_function_comparisons_and_predicates_suffix, self.forward_list_function_comparisons_and_predicates_registered)
        self.assertEqual(self.adapter.restore_forward_list_function_comparisons_and_predicates_history(self.forward_list_function_comparisons_and_predicates_original),
                         self.forward_list_comparisons_observers_and_iterators_original)
        output, evidence = self.extractor.extract(self.forward_list_function_comparisons_and_predicates_original, ['TranslateTest.CoreV2ForwardListOrderFunctionKeepsStabilityAndNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRemovePredicateEvaluatesOnceInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListUniquePredicateKeepsFirstAndComparesAdjacentRunsRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListSortObservableFunctionGuardRejected', 'TranslateTest.CoreV2ForwardListMergeOtherFunctionSignatureGuardRejected', 'TranslateTest.CoreV2ForwardListUniquePredicateOtherFunctionSignatureGuardRejected', 'TranslateTest.CoreV2ForwardListRemovePredicateObjectGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9229)
        self.assertEqual(evidence['selected_count'], 7)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-order-function-keeps-stability-and-nodes', output)
        self.assertIn(b'forward-list-remove-predicate-object-guard', output)

    def test_forward_list_function_comparisons_and_predicates_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_function_comparisons_and_predicates_history(self.forward_list_function_comparisons_and_predicates_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_function_comparisons_and_predicates_registered, self.forward_list_function_comparisons_and_predicates_suffix + b' ')


    def test_forward_list_long_element_operations_retains_published_bodies(self):
        self.assertEqual(self.forward_list_long_element_operations_original + self.forward_list_long_element_operations_suffix, self.forward_list_long_element_operations_registered)
        self.assertEqual(self.adapter.restore_forward_list_long_element_operations_history(self.forward_list_long_element_operations_original),
                         self.forward_list_function_comparisons_and_predicates_original)
        output, evidence = self.extractor.extract(self.forward_list_long_element_operations_original, ['TranslateTest.CoreV2ForwardListLongKeepsFullWidthThroughIteratorsAndCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListLongAssignAndInsertExactRangesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListLongSortMergeRemoveAndCompareRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListUnsignedElementGuardRejected', 'TranslateTest.CoreV2ForwardListLongSourceAllocatorGuardRejected', 'TranslateTest.CoreV2ForwardListLongConvertingPointerRangeGuardRejected', 'TranslateTest.CoreV2ForwardListLongNarrowingOrderFunctionGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9236)
        self.assertEqual(evidence['selected_count'], 7)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-long-assign-and-insert-exact-ranges', output)
        self.assertIn(b'forward-list-long-narrowing-order-function-guard', output)

    def test_forward_list_long_element_operations_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_long_element_operations_history(self.forward_list_long_element_operations_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_long_element_operations_registered, self.forward_list_long_element_operations_suffix + b' ')


    def test_forward_list_element_callbacks_retains_published_bodies(self):
        self.assertEqual(self.forward_list_element_callbacks_original + self.forward_list_element_callbacks_suffix, self.forward_list_element_callbacks_registered)
        self.assertEqual(self.adapter.restore_forward_list_element_callbacks_history(self.forward_list_element_callbacks_original),
                         self.forward_list_long_element_operations_original)
        output, evidence = self.extractor.extract(self.forward_list_element_callbacks_original, ['TranslateTest.CoreV2ForwardListLongTypedDescendingSortRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListLongTypedDescendingMergeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListLongTypedRemovePredicateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListLongTypedAdjacentPredicateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListIntWideningOrderFunctionGuardRejected', 'TranslateTest.CoreV2ForwardListLongNarrowingFilterFunctionGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9242)
        self.assertEqual(evidence['selected_count'], 6)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-long-typed-descending-sort', output)
        self.assertIn(b'forward-list-long-narrowing-filter-function-guard', output)

    def test_forward_list_element_callbacks_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_element_callbacks_history(self.forward_list_element_callbacks_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_element_callbacks_registered, self.forward_list_element_callbacks_suffix + b' ')


    def test_forward_list_converting_ranges_retains_published_bodies(self):
        self.assertEqual(self.forward_list_converting_ranges_original + self.forward_list_converting_ranges_suffix, self.forward_list_converting_ranges_registered)
        self.assertEqual(self.adapter.restore_forward_list_converting_ranges_history(self.forward_list_converting_ranges_original),
                         self.forward_list_element_callbacks_original)
        output, evidence = self.extractor.extract(self.forward_list_converting_ranges_original, ['TranslateTest.CoreV2ForwardListConstructFromSignedShortRangeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListAssignConvertingRangeReusesAndExtendsNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertConvertingConstLongRangeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListConvertingVolatilePointerRangeGuardRejected', 'TranslateTest.CoreV2ForwardListConvertingFloatingPointerRangeGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9247)
        self.assertEqual(evidence['selected_count'], 5)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-construct-from-signed-short-range', output)
        self.assertIn(b'forward-list-converting-volatile-pointer-range-guard', output)

    def test_forward_list_converting_ranges_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_converting_ranges_history(self.forward_list_converting_ranges_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_converting_ranges_registered, self.forward_list_converting_ranges_suffix + b' ')


    def test_forward_list_converting_emplace_retains_published_bodies(self):
        self.assertEqual(self.forward_list_converting_emplace_original + self.forward_list_converting_emplace_suffix, self.forward_list_converting_emplace_registered)
        self.assertEqual(self.adapter.restore_forward_list_converting_emplace_history(self.forward_list_converting_emplace_original),
                         self.forward_list_converting_ranges_original)
        output, evidence = self.extractor.extract(self.forward_list_converting_emplace_original, ['TranslateTest.CoreV2ForwardListEmplaceAfterConvertsConstShortRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListLongEmplaceFrontPreservesSourceEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceFrontConvertsMutableLongRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceVolatileShortGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9251)
        self.assertEqual(evidence['selected_count'], 4)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-emplace-after-converts-const-short', output)
        self.assertIn(b'forward-list-emplace-volatile-short-guard', output)

    def test_forward_list_converting_emplace_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_converting_emplace_history(self.forward_list_converting_emplace_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_converting_emplace_registered, self.forward_list_converting_emplace_suffix + b' ')


    def test_forward_list_empty_order_objects_retains_published_bodies(self):
        self.assertEqual(self.forward_list_empty_order_objects_original + self.forward_list_empty_order_objects_suffix, self.forward_list_empty_order_objects_registered)
        self.assertEqual(self.adapter.restore_forward_list_empty_order_objects_history(self.forward_list_empty_order_objects_original),
                         self.forward_list_converting_emplace_original)
        output, evidence = self.extractor.extract(self.forward_list_empty_order_objects_original, ['TranslateTest.CoreV2ForwardListEmptyOrderObjectEvaluatedOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmptyLongOrderObjectMergesEqualNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOrderObjectWithStateGuardRejected', 'TranslateTest.CoreV2ForwardListOrderObjectEffectGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9255)
        self.assertEqual(evidence['selected_count'], 4)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-empty-order-object-evaluated-once', output)
        self.assertIn(b'forward-list-order-object-effect-guard', output)

    def test_forward_list_empty_order_objects_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_empty_order_objects_history(self.forward_list_empty_order_objects_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_empty_order_objects_registered, self.forward_list_empty_order_objects_suffix + b' ')


    def test_forward_list_unsigned_elements_retains_published_bodies(self):
        self.assertEqual(self.forward_list_unsigned_elements_original + self.forward_list_unsigned_elements_suffix, self.forward_list_unsigned_elements_registered)
        self.assertEqual(self.adapter.restore_forward_list_unsigned_elements_history(self.forward_list_unsigned_elements_original),
                         self.forward_list_empty_order_objects_original)
        output, evidence = self.extractor.extract(self.forward_list_unsigned_elements_original, ['TranslateTest.CoreV2ForwardListUnsignedSortAndOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListUnsignedLongMergeAndCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListUnsignedRangeAndEmplacementRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListSignedOwnerFromUnsignedPointerRangeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListUnsignedVolatilePointerRangeGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9260)
        self.assertEqual(evidence['selected_count'], 5)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-unsigned-sort-and-order', output)
        self.assertIn(b'forward-list-unsigned-volatile-pointer-range-guard', output)

    def test_forward_list_unsigned_elements_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_forward_list_unsigned_elements_history(self.forward_list_unsigned_elements_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.forward_list_unsigned_elements_registered, self.forward_list_unsigned_elements_suffix + b' ')


    def test_list_scalar_access_and_comparators_retains_published_bodies(self):
        self.assertEqual(self.list_scalar_access_and_comparators_original + self.list_scalar_access_and_comparators_suffix, self.list_scalar_access_and_comparators_registered)
        self.assertEqual(self.adapter.restore_list_scalar_access_and_comparators_history(self.list_scalar_access_and_comparators_original),
                         self.forward_list_unsigned_elements_original)
        output, evidence = self.extractor.extract(self.list_scalar_access_and_comparators_original, ['TranslateTest.CoreV2ListReverseRetainsIteratorsReferencesAndSizeRunAtBothOptimizations', 'TranslateTest.CoreV2ListReverseEmptySingletonAndDoubleReversalRunAtBothOptimizations', 'TranslateTest.CoreV2ListReverseEvaluatesPointerReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ListReverseOtherElementGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ListRangeErasePreservesBoundaryAndEmptyRangeRunAtBothOptimizations', 'TranslateTest.CoreV2ListRangeEraseUnlinksBeforeReleaseRunAtBothOptimizations', 'TranslateTest.CoreV2ListRangeEraseOtherElementGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ListSpliceWholeIntoMiddlePreservesAddressRunAtBothOptimizations', 'TranslateTest.CoreV2ListSpliceRvalueIntoEmptyOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ListSpliceEmptySourceLeavesAnExistingPositionRunAtBothOptimizations', 'TranslateTest.CoreV2ListSpliceSingleTransfersAddressAndCountRunAtBothOptimizations', 'TranslateTest.CoreV2ListSpliceSingleWithinOwnerAndAdjacentNoOpsRunAtBothOptimizations', 'TranslateTest.CoreV2ListSpliceRvalueRangeKeepsBothOwnerBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2ListSpliceRangeWithinOwnerAndEmptyRangeRunAtBothOptimizations', 'TranslateTest.CoreV2ListSpliceOtherElementGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ListRemoveValueAliasedToFirstNodeRunAtBothOptimizations', 'TranslateTest.CoreV2ListUniqueKeepsFirstNodeOfEachRunRunAtBothOptimizations', 'TranslateTest.CoreV2ListRemoveAndUniqueUnlinkBeforeFirstReleaseRunAtBothOptimizations', 'TranslateTest.CoreV2ListUniqueUserPredicateGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ListSortDefaultIsStableAndKeepsNodeIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2ListSortDefaultEmptySingletonAndTwoNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ListMergeKeepsLeftEqualsFirstAndReusesOwnersRunAtBothOptimizations', 'TranslateTest.CoreV2ListSortExplicitOrderGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ListOwnerRelationsSignedDifferenceRunAtBothOptimizations', 'TranslateTest.CoreV2ListOwnerRelationsPrefixAndEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2ListOwnerRelationsEvaluateOperandsOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ListOwnerRelationsOtherElementGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ListResizeDefaultFillAndRepeatedCountRunAtBothOptimizations', 'TranslateTest.CoreV2ListResizeGrowthKeepsChainDetachedAndReadsFillAfterAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2ListResizeShrinkUnlinksBeforeReleasingTheTailRunAtBothOptimizations', 'TranslateTest.CoreV2ListResizeOtherElementGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ListLongStableOrderIteratorValuesAndCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListUnsignedMergesAndComparesInTheUnsignedDomainRunAtBothOptimizations', 'TranslateTest.CoreV2ListUnsignedLongResizeInsertAndSpliceRunAtBothOptimizations', 'TranslateTest.CoreV2ListLongLongGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ListObserverAllocatorConstructsATypedOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ListMaxSizeUsesTheCheckedNodeWidthRunAtBothOptimizations', 'TranslateTest.CoreV2ListObserversEvaluateAPointerReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ListRemoveIfChecksEachElementBeforeSplicingARunRunAtBothOptimizations', 'TranslateTest.CoreV2ListUniquePredicateComparesBeforeEachRunTransferRunAtBothOptimizations', 'TranslateTest.CoreV2ListWideSignedSortAndResizeKeepFullValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ListWideUnsignedMergePreservesHighBitAndStabilityRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceEndsReturnMutableReferencesRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceAtPositionRetainsNeighborIteratorsRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceReadsReferenceAfterAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2ListShortPayloadSortAndLvalueStoreRunAtBothOptimizations', 'TranslateTest.CoreV2ListUnsignedShortPayloadKeepsHighBitRunAtBothOptimizations', 'TranslateTest.CoreV2ListCharacterPayloadsKeepDistinctTypeAndOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ListCountAssignmentShrinksAndOverwritesRunAtBothOptimizations', 'TranslateTest.CoreV2ListCountAssignmentCopiesExistingNodesBeforeAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2ListCountAssignmentZeroAndWideRegrowthRunAtBothOptimizations', 'TranslateTest.CoreV2ListRangeAssignmentGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ListConvertingRangeRetainsNodesAndDefersAppendsRunAtBothOptimizations', 'TranslateTest.CoreV2ListIteratorRangeOverwritesAndShrinksRunAtBothOptimizations', 'TranslateTest.CoreV2ListConstructByCountValueAndDefaultAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2ListConstructRawRangeLoadsAfterAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2ListConstructFromConstIteratorsAndExplicitAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2ListAssignInitializerReusesPrefixAndClearsRunAtBothOptimizations', 'TranslateTest.CoreV2ListOperatorAssignmentByInitializerRetainsOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ListInitializerAssignmentCapturesRightSideFirstRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertCountValueAndEmptyRangeReturnPositionRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertConvertingRangeDefersAllLinksRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertConstIteratorRangeKeepsSourceNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertInitializerAtBeginAndEmptyAtEndRunAtBothOptimizations', 'TranslateTest.CoreV2ListExplicitOrderWideSortPreservesEquivalentNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ListExplicitOrderMergeKeepsDestinationTiesFirstRunAtBothOptimizations', 'TranslateTest.CoreV2ListReverseIteratorBaseAndNodeIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2ListConstReverseIteratorEmptyAndTraversalRunAtBothOptimizations', 'TranslateTest.CoreV2ListReverseIteratorFactoryAndConstConversionRunAtBothOptimizations', 'TranslateTest.CoreV2ListReverseIteratorDistanceSourceGuardRunAtBothOptimizations', 'TranslateTest.CoreV2ListIteratorSignedAdvanceAndDefaultNavigationRunAtBothOptimizations', 'TranslateTest.CoreV2ListConstReverseNavigationDirectionsRunAtBothOptimizations', 'TranslateTest.CoreV2ListIteratorNavigationEvaluatesDistanceOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ListFreeAccessEvaluatesReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ListFreeConstAccessMatchesMemberBaseRunAtBothOptimizations', 'TranslateTest.CoreV2ListFreeReverseAccessPreservesMutableAndEmptyEndpointsRunAtBothOptimizations', 'TranslateTest.CoreV2ListBoolAddressableReferencesAndNodeIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2ListBoolRangeConversionAndReusedPrefixRunAtBothOptimizations', 'TranslateTest.CoreV2ListBoolStableOrderAndUniqueRunAtBothOptimizations', 'TranslateTest.CoreV2ListBoolReverseBaseAddressAndConstAccessRunAtBothOptimizations', 'TranslateTest.CoreV2ListStandardGreaterKeepsSignedNodeOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ListTransparentGreaterMoveMergePreservesTiesRunAtBothOptimizations', 'TranslateTest.CoreV2ListExplicitStandardLessOrdersLvalueMergeRunAtBothOptimizations', 'TranslateTest.CoreV2ListUserDefinedIntegerAllocatorGuardRejected', 'TranslateTest.CoreV2ListIndirectCapacityGuardRejected', 'TranslateTest.CoreV2ListRemoveIfNarrowingPredicateGuardRejected', 'TranslateTest.CoreV2ListRemoveIfStatefulObjectGuardRejected', 'TranslateTest.CoreV2ListFloatingPayloadGuardRejected', 'TranslateTest.CoreV2ListEmplaceConvertingLongGuardRejected', 'TranslateTest.CoreV2ListEmplaceUserConversionGuardRejected', 'TranslateTest.CoreV2ListUserEnumPayloadGuardRejected', 'TranslateTest.CoreV2ListAssignRangeVolatileInputGuardRejected', 'TranslateTest.CoreV2ListAssignRangeFloatingInputGuardRejected', 'TranslateTest.CoreV2ListConstructRangeVolatileInputGuardRejected', 'TranslateTest.CoreV2ListFloatingInitializerAssignmentGuardRejected', 'TranslateTest.CoreV2ListInsertVolatilePointerRangeGuardRejected', 'TranslateTest.CoreV2ListOrderFunctionWithObservableBodyGuardRejected', 'TranslateTest.CoreV2ListOrderFunctionWithConvertingSignatureGuardRejected', 'TranslateTest.CoreV2ListReverseIteratorUnsupportedPayloadGuardRejected', 'TranslateTest.CoreV2ListIteratorNonScalarNavigationGuardRejected', 'TranslateTest.CoreV2ListFreeAccessRecordPayloadGuardRejected', 'TranslateTest.CoreV2ListFreeReverseAccessFloatingPayloadGuardRejected', 'TranslateTest.CoreV2ListBoolUserProxyPayloadGuardRejected', 'TranslateTest.CoreV2ListStandardOrderWidthConversionGuardRejected', 'TranslateTest.CoreV2ListStandardOrderUserLookalikeGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9365)
        self.assertEqual(evidence['selected_count'], 105)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-remove-value-aliased-to-first-node', output)
        self.assertIn(b'list-indirect-capacity-guard', output)

    def test_list_scalar_access_and_comparators_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_scalar_access_and_comparators_history(self.list_scalar_access_and_comparators_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_scalar_access_and_comparators_registered, self.list_scalar_access_and_comparators_suffix + b' ')


    def test_list_extended_scalar_retains_published_bodies(self):
        self.assertEqual(self.list_extended_scalar_original + self.list_extended_scalar_suffix, self.list_extended_scalar_registered)
        self.assertEqual(self.adapter.restore_list_extended_scalar_history(self.list_extended_scalar_original),
                         self.list_scalar_access_and_comparators_original)
        output, evidence = self.extractor.extract(self.list_extended_scalar_original, ['TranslateTest.CoreV2ListEmptyOrderSignedWideSortPreservesNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmptyOrderRvalueMergeCopiesAndKeepsEqualNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListStandardGreaterTypedStableSortRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListTransparentGreaterMoveMergePreservesTiesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListStandardLessLvalueMergeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListShortReferenceCopyAndConvertingEmplacementRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListUnsignedShortSortPreservesHighDuplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListBoolFrontRemainsAddressableAfterSortingRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCharacterTypesPreserveWidthAndOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListLongLongMergeKeepsLargeNegativeDuplicatesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListUnsignedLongLongSortKeepsTopBitRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmptyOrderObservableBodyGuardRejected', 'TranslateTest.CoreV2ListEmptyOrderObservableCopyGuardRejected', 'TranslateTest.CoreV2ForwardListStandardOrderSignednessConversionGuardRejected', 'TranslateTest.CoreV2ForwardListReferenceWrappedStandardOrderGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9380)
        self.assertEqual(evidence['selected_count'], 15)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-bool-front-remains-addressable-after-sorting', output)
        self.assertIn(b'forward-list-standard-order-signedness-conversion-guard', output)

    def test_list_extended_scalar_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_extended_scalar_history(self.list_extended_scalar_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_extended_scalar_registered, self.list_extended_scalar_suffix + b' ')


    def test_list_floating_and_converting_retains_published_bodies(self):
        self.assertEqual(self.list_floating_and_converting_original + self.list_floating_and_converting_suffix, self.list_floating_and_converting_registered)
        self.assertEqual(self.adapter.restore_list_floating_and_converting_history(self.list_floating_and_converting_original),
                         self.list_extended_scalar_original)
        output, evidence = self.extractor.extract(self.list_floating_and_converting_original, ['TranslateTest.CoreV2ListEmplaceConversionKeepsPositionAndUnsignedResidueRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceLoadsConvertingReferenceAfterAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2ListFloatStableMergeRetainsTheOriginalNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListFloatConstructAssignAndEmplaceSameTypeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDoubleStableSortKeepsFractionalValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDoubleInitializerInsertRetainsPositionRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceFloatingToIntegerGuardRejected', 'TranslateTest.CoreV2ListEmplaceVolatileIntegerConversionGuardRejected', 'TranslateTest.CoreV2ListDoubleRangeDoesNotAdmitFloatConversionRejected', 'TranslateTest.CoreV2ForwardListDoubleEmplaceVolatileArgumentGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9390)
        self.assertEqual(evidence['selected_count'], 10)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-emplace-conversion-keeps-position-and-unsigned-residue', output)
        self.assertIn(b'list-emplace-floating-to-integer-guard', output)

    def test_list_floating_and_converting_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_floating_and_converting_history(self.list_floating_and_converting_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_floating_and_converting_registered, self.list_floating_and_converting_suffix + b' ')


    def test_list_characters_and_enum_retains_published_bodies(self):
        self.assertEqual(self.list_characters_and_enum_original + self.list_characters_and_enum_suffix, self.list_characters_and_enum_registered)
        self.assertEqual(self.adapter.restore_list_characters_and_enum_history(self.list_characters_and_enum_original),
                         self.list_floating_and_converting_original)
        output, evidence = self.extractor.extract(self.list_characters_and_enum_original, ['TranslateTest.CoreV2ListWideCharNativeSignednessAndIteratorIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListWideCharResizeAndMergeRunAtBothOptimizations', 'TranslateTest.CoreV2ListUtf16PointerRangeWidensToUtf32RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListUtf16KeepsStoredAddressRunAtBothOptimizations', 'TranslateTest.CoreV2ListUtf16ConstReverseIteratorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListUtf32SplicePreservesNodeRunAtBothOptimizations', 'TranslateTest.CoreV2ListFixedSignedEnumSortPreservesReferencesRunAtBothOptimizations', 'TranslateTest.CoreV2ListFixedWideEnumRangeAndComparisonRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListFixedEnumRangeAndDefaultInitializationRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListFixedEnumMergePreservesStoredAddressRunAtBothOptimizations', 'TranslateTest.CoreV2ListUtf16VolatilePointerRangeGuardRejected', 'TranslateTest.CoreV2ForwardListWideCharVolatileEmplacementGuardRejected', 'TranslateTest.CoreV2ListFixedEnumCustomEqualityGuardRejected', 'TranslateTest.CoreV2ForwardListFixedEnumCustomDefaultOrderGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9404)
        self.assertEqual(evidence['selected_count'], 14)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-fixed-enum-merge-preserves-stored-address', output)
        self.assertIn(b'forward-list-fixed-enum-custom-default-order-guard', output)

    def test_list_characters_and_enum_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_characters_and_enum_history(self.list_characters_and_enum_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_characters_and_enum_registered, self.list_characters_and_enum_suffix + b' ')


    def test_list_object_pointers_retains_published_bodies(self):
        self.assertEqual(self.list_object_pointers_original + self.list_object_pointers_suffix, self.list_object_pointers_registered)
        self.assertEqual(self.adapter.restore_list_object_pointers_history(self.list_object_pointers_original),
                         self.list_characters_and_enum_original)
        output, evidence = self.extractor.extract(self.list_object_pointers_original, ['TranslateTest.CoreV2ListObjectPointerSortingKeepsStoredSlotRunAtBothOptimizations', 'TranslateTest.CoreV2ListConstPointeeRangeCopiesPointerValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListConstPointerAssignmentAndNullResizeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPointerMergeKeepsNodeAndPointeeRunAtBothOptimizations', 'TranslateTest.CoreV2ListFunctionPointerElementGuardRejected', 'TranslateTest.CoreV2ForwardListVolatilePointeeElementGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9410)
        self.assertEqual(evidence['selected_count'], 6)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-object-pointer-sorting-keeps-stored-slot', output)
        self.assertIn(b'forward-list-volatile-pointee-element-guard', output)

    def test_list_object_pointers_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_object_pointers_history(self.list_object_pointers_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_object_pointers_registered, self.list_object_pointers_suffix + b' ')


    def test_list_trivial_records_retains_published_bodies(self):
        self.assertEqual(self.list_trivial_records_original + self.list_trivial_records_suffix, self.list_trivial_records_registered)
        self.assertEqual(self.adapter.restore_list_trivial_records_history(self.list_trivial_records_original),
                         self.list_object_pointers_original)
        output, evidence = self.extractor.extract(self.list_trivial_records_original, ['TranslateTest.CoreV2ListTrivialRecordCopyAndValueInitRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListTrivialRecordRangeAndRelinkRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListTrivialRecordCopyAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordNodeSizesAllocationAndClearRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListWiderRecordRangeAndAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ListWiderRecordValueInitAndSpliceRunAtBothOptimizations', 'TranslateTest.CoreV2ListMixedTrivialRecordCopyAndSpliceRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMixedTrivialRecordRangeAndResizeRunAtBothOptimizations', 'TranslateTest.CoreV2ListMixedTrivialRecordReverseAndEraseRunAtBothOptimizations', 'TranslateTest.CoreV2ListNestedTrivialRecordCopyAndEraseRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListNestedTrivialRecordValueInitializationRunAtBothOptimizations', 'TranslateTest.CoreV2ListNestedTrivialRecordSpliceStabilityRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordFixedArrayValueCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordNestedAndMultidimensionalArraysRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordArrayRangeAndSpliceRunAtBothOptimizations', 'TranslateTest.CoreV2ListNontrivialRecordDestructionGuardRejected', 'TranslateTest.CoreV2ForwardListOveralignedRecordGuardRejected', 'TranslateTest.CoreV2ListTrivialRecordCustomDefaultOrderGuardRejected', 'TranslateTest.CoreV2ForwardListWiderRecordBitFieldGuardRejected', 'TranslateTest.CoreV2ListWiderRecordAlignmentGuardRejected', 'TranslateTest.CoreV2ListRecordVolatileFloatingFieldGuardRejected', 'TranslateTest.CoreV2ForwardListRecordFunctionPointerFieldGuardRejected', 'TranslateTest.CoreV2ListRecordLongDoubleFieldGuardRejected', 'TranslateTest.CoreV2ListNestedNontrivialRecordDestructionGuardRejected', 'TranslateTest.CoreV2ForwardListNestedPackedRecordLayoutGuardRejected', 'TranslateTest.CoreV2ListNestedTrivialUnionRecordGuardRejected', 'TranslateTest.CoreV2ListRecordArrayOfFunctionPointersGuardRejected', 'TranslateTest.CoreV2ForwardListRecordArrayOfOveralignedValuesGuardRejected', 'TranslateTest.CoreV2ListRecordVolatileArrayValueGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9439)
        self.assertEqual(evidence['selected_count'], 29)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-trivial-record-copy-assignment', output)
        self.assertIn(b'list-nontrivial-record-destruction-guard', output)

    def test_list_trivial_records_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_trivial_records_history(self.list_trivial_records_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_trivial_records_registered, self.list_trivial_records_suffix + b' ')


    def test_list_record_algorithms_retains_published_bodies(self):
        self.assertEqual(self.list_record_algorithms_original + self.list_record_algorithms_suffix, self.list_record_algorithms_registered)
        self.assertEqual(self.adapter.restore_list_record_algorithms_history(self.list_record_algorithms_original),
                         self.list_trivial_records_original)
        output, evidence = self.extractor.extract(self.list_record_algorithms_original, ['TranslateTest.CoreV2ListRecordRemoveIfBorrowsNodeValueRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordUniqueBorrowsAdjacentValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordRemoveIfKeepsNodeAddressesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordUniqueKeepsFirstOfRunRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordFieldStableSortRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordFieldStableMergeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordFieldStableSortRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordFieldStableMergeRunAtBothOptimizations', 'TranslateTest.CoreV2ListDefaultRecordOrderStableMergeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultRecordOrderStableSortRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultRecordOrderStableMergeRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordVolatileReferencePredicateGuardRejected', 'TranslateTest.CoreV2ForwardListScalarReferencePredicateGuardRejected', 'TranslateTest.CoreV2ListRecordByValueFieldComparatorGuardRejected', 'TranslateTest.CoreV2ForwardListCapturingFieldComparatorGuardRejected', 'TranslateTest.CoreV2ListRecordMemberDefaultOrderGuardRejected', 'TranslateTest.CoreV2ForwardListRecordCompoundDefaultOrderGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9456)
        self.assertEqual(evidence['selected_count'], 17)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'forward-list-default-record-order-stable-sort', output)
        self.assertIn(b'list-record-member-default-order-guard', output)

    def test_list_record_algorithms_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_record_algorithms_history(self.list_record_algorithms_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_record_algorithms_registered, self.list_record_algorithms_suffix + b' ')


    def test_list_record_comparisons_retains_published_bodies(self):
        self.assertEqual(self.list_record_comparisons_original + self.list_record_comparisons_suffix, self.list_record_comparisons_registered)
        self.assertEqual(self.adapter.restore_list_record_comparisons_history(self.list_record_comparisons_original),
                         self.list_record_algorithms_original)
        output, evidence = self.extractor.extract(self.list_record_comparisons_original, ['TranslateTest.CoreV2ListRecordRemoveWithAliasedValueRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordUniqueUsesEqualityOperatorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordRemoveWithAliasedValueRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordUniqueUsesEqualityOperatorRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordOwnerEqualityRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordOwnerOrderingRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordOwnerEqualityRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordOwnerOrderingRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordFloatingFieldStableSortRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordEnumFieldOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordPointerFieldEqualityWithAliasRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordDoubleFieldEqualityRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordMemberEqualityGuardRejected', 'TranslateTest.CoreV2ForwardListRecordCompoundEqualityGuardRejected', 'TranslateTest.CoreV2ListRecordMemberOwnerEqualityGuardRejected', 'TranslateTest.CoreV2ForwardListRecordCompoundOwnerOrderGuardRejected', 'TranslateTest.CoreV2ListRecordCompoundFloatingEqualityGuardRejected', 'TranslateTest.CoreV2ForwardListRecordPointerFieldOrderGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9474)
        self.assertEqual(evidence['selected_count'], 18)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-record-remove-with-aliased-value', output)
        self.assertIn(b'forward-list-record-pointer-field-order-guard', output)

    def test_list_record_comparisons_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_record_comparisons_history(self.list_record_comparisons_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_record_comparisons_registered, self.list_record_comparisons_suffix + b' ')


    def test_list_record_defaults_retains_published_bodies(self):
        self.assertEqual(self.list_record_defaults_original + self.list_record_defaults_suffix, self.list_record_defaults_registered)
        self.assertEqual(self.adapter.restore_list_record_defaults_history(self.list_record_defaults_original),
                         self.list_record_comparisons_original)
        output, evidence = self.extractor.extract(self.list_record_defaults_original, ['TranslateTest.CoreV2ListRecordLiteralDefaultInsertionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordLiteralDefaultInsertionRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordLiteralDefaultCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordLiteralDefaultCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordEffectfulDefaultGuardRejected', 'TranslateTest.CoreV2ForwardListRecordMemberDependentDefaultGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9480)
        self.assertEqual(evidence['selected_count'], 6)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-record-literal-default-insertion', output)
        self.assertIn(b'forward-list-record-member-dependent-default-guard', output)

    def test_list_record_defaults_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_record_defaults_history(self.list_record_defaults_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_record_defaults_registered, self.list_record_defaults_suffix + b' ')


    def test_list_record_member_operators_retains_published_bodies(self):
        self.assertEqual(self.list_record_member_operators_original + self.list_record_member_operators_suffix, self.list_record_member_operators_registered)
        self.assertEqual(self.adapter.restore_list_record_member_operators_history(self.list_record_member_operators_original),
                         self.list_record_defaults_original)
        output, evidence = self.extractor.extract(self.list_record_member_operators_original, ['TranslateTest.CoreV2ListRecordMemberOwnerOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordMemberOwnerEqualityRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordMemberOwnerOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordMemberRemoveAndUniqueRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordMemberStableSortAndMergeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordMemberRemoveAndUniqueRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordCompoundMemberOwnerOrderGuardRejected', 'TranslateTest.CoreV2ForwardListRecordIntegerMemberOwnerEqualityGuardRejected', 'TranslateTest.CoreV2ForwardListRecordCompoundMemberSortGuardRejected', 'TranslateTest.CoreV2ListRecordIntegerMemberRemovalGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9490)
        self.assertEqual(evidence['selected_count'], 10)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-record-member-remove-and-unique', output)
        self.assertIn(b'forward-list-record-compound-member-sort-guard', output)

    def test_list_record_member_operators_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_record_member_operators_history(self.list_record_member_operators_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_record_member_operators_registered, self.list_record_member_operators_suffix + b' ')


    def test_list_record_extended_comparisons_retains_published_bodies(self):
        self.assertEqual(self.list_record_extended_comparisons_original + self.list_record_extended_comparisons_suffix, self.list_record_extended_comparisons_registered)
        self.assertEqual(self.adapter.restore_list_record_extended_comparisons_history(self.list_record_extended_comparisons_original),
                         self.list_record_member_operators_original)
        output, evidence = self.extractor.extract(self.list_record_extended_comparisons_original, ['TranslateTest.CoreV2ListRecordMemberLexicographicSortRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordByValueStableMergeRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordByValueDescendingSortRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordEffectfulMemberOrderGuardRejected', 'TranslateTest.CoreV2ListRecordByValueMismatchedFieldGuardRejected', 'TranslateTest.CoreV2ForwardListRecordByValueEffectfulCopyGuardRejected', 'TranslateTest.CoreV2ListRecordByValueVolatileParameterGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9497)
        self.assertEqual(evidence['selected_count'], 7)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-record-member-lexicographic-sort', output)
        self.assertIn(b'list-record-effectful-member-order-guard', output)

    def test_list_record_extended_comparisons_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_record_extended_comparisons_history(self.list_record_extended_comparisons_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_record_extended_comparisons_registered, self.list_record_extended_comparisons_suffix + b' ')


    def test_list_record_destruction_retains_published_bodies(self):
        self.assertEqual(self.list_record_destruction_original + self.list_record_destruction_suffix, self.list_record_destruction_registered)
        self.assertEqual(self.adapter.restore_list_record_destruction_history(self.list_record_destruction_original),
                         self.list_record_extended_comparisons_original)
        output, evidence = self.extractor.extract(self.list_record_destruction_original, ['TranslateTest.CoreV2ListRecordDestructorAfterSpliceAndEraseRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordNestedDestructionOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordPotentiallyThrowingDestructorGuardRejected', 'TranslateTest.CoreV2ForwardListRecordDestructorWithCustomCopyGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9501)
        self.assertEqual(evidence['selected_count'], 4)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-record-destructor-after-splice-and-erase', output)
        self.assertIn(b'forward-list-record-destructor-with-custom-copy-guard', output)

    def test_list_record_destruction_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_record_destruction_history(self.list_record_destruction_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_record_destruction_registered, self.list_record_destruction_suffix + b' ')


    def test_list_record_defaults_and_integral_retains_published_bodies(self):
        self.assertEqual(self.list_record_defaults_and_integral_original + self.list_record_defaults_and_integral_suffix, self.list_record_defaults_and_integral_registered)
        self.assertEqual(self.adapter.restore_list_record_defaults_and_integral_history(self.list_record_defaults_and_integral_original),
                         self.list_record_destruction_original)
        output, evidence = self.extractor.extract(self.list_record_defaults_and_integral_original, ['TranslateTest.CoreV2ListRecordDependentDefaultResizeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordDependentDefaultEmplacementRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordDependentDefaultAggregateInputRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordIntegralDefaultSortResultRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordIntegralUniqueResultRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordMutatingDefaultGuardRejected', 'TranslateTest.CoreV2ForwardListRecordLaterFieldDefaultGuardRejected', 'TranslateTest.CoreV2ListRecordFloatingComparisonResultGuardRejected', 'TranslateTest.CoreV2ListRecordEffectfulIntegralComparisonResultGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9510)
        self.assertEqual(evidence['selected_count'], 9)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-record-dependent-default-resize', output)
        self.assertIn(b'list-record-floating-comparison-result-guard', output)

    def test_list_record_defaults_and_integral_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_record_defaults_and_integral_history(self.list_record_defaults_and_integral_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_record_defaults_and_integral_registered, self.list_record_defaults_and_integral_suffix + b' ')


    def test_list_record_direct_default_calls_retains_published_bodies(self):
        self.assertEqual(self.list_record_direct_default_calls_original + self.list_record_direct_default_calls_suffix, self.list_record_direct_default_calls_registered)
        self.assertEqual(self.adapter.restore_list_record_direct_default_calls_history(self.list_record_direct_default_calls_original),
                         self.list_record_defaults_and_integral_original)
        output, evidence = self.extractor.extract(self.list_record_direct_default_calls_original, ['TranslateTest.CoreV2ListRecordDefaultCallResizeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordDefaultCallEmplacementRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordDefaultCallAggregateSuppressionRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordIndirectDefaultCallGuardRejected', 'TranslateTest.CoreV2ForwardListRecordDefaultCallArgumentGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9515)
        self.assertEqual(evidence['selected_count'], 5)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-record-default-call-resize', output)
        self.assertIn(b'list-record-indirect-default-call-guard', output)

    def test_list_record_direct_default_calls_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_record_direct_default_calls_history(self.list_record_direct_default_calls_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_record_direct_default_calls_registered, self.list_record_direct_default_calls_suffix + b' ')


    def test_list_record_lifetime_and_floating_retains_published_bodies(self):
        self.assertEqual(self.list_record_lifetime_and_floating_original + self.list_record_lifetime_and_floating_suffix, self.list_record_lifetime_and_floating_registered)
        self.assertEqual(self.adapter.restore_list_record_lifetime_and_floating_history(self.list_record_lifetime_and_floating_original),
                         self.list_record_direct_default_calls_original)
        output, evidence = self.extractor.extract(self.list_record_lifetime_and_floating_original, ['TranslateTest.CoreV2ListRecordDependentDefaultAndDestructionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordDefaultCallAndDestructionRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordDefaultEmplacementSpliceAndDestructionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordDefaultAndNestedDestructionOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordFloatDefaultSortRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordDoubleDefaultUniqueRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordDoubleRemovalResultRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordDefaultWithThrowingDestructorGuardRejected', 'TranslateTest.CoreV2ForwardListNestedRecordDefaultAndDestructionGuardRejected', 'TranslateTest.CoreV2ListRecordLongDoubleComparisonResultGuardRejected', 'TranslateTest.CoreV2ListRecordEffectfulFloatComparisonResultGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9526)
        self.assertEqual(evidence['selected_count'], 11)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-record-dependent-default-and-destruction', output)
        self.assertIn(b'list-record-long-double-comparison-result-guard', output)

    def test_list_record_lifetime_and_floating_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_record_lifetime_and_floating_history(self.list_record_lifetime_and_floating_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_record_lifetime_and_floating_registered, self.list_record_lifetime_and_floating_suffix + b' ')


    def test_list_default_node_initialization_retains_published_bodies(self):
        self.assertEqual(self.list_default_node_initialization_original + self.list_default_node_initialization_suffix, self.list_default_node_initialization_registered)
        self.assertEqual(self.adapter.restore_list_default_node_initialization_history(self.list_default_node_initialization_original),
                         self.list_record_lifetime_and_floating_original)
        output, evidence = self.extractor.extract(self.list_default_node_initialization_original, ['TranslateTest.CoreV2ListDefaultConstructionCountAndResizeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultConstructionCountAndResizeRunAtBothOptimizations', 'TranslateTest.CoreV2ListDefaultEmplacementAndExplicitFillRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultEmplacementAndExplicitFillRunAtBothOptimizations', 'TranslateTest.CoreV2ListNodeDefaultIndirectCallGuardRejected', 'TranslateTest.CoreV2ForwardListNodeDefaultWritingMemberGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9532)
        self.assertEqual(evidence['selected_count'], 6)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-default-construction-count-and-resize', output)
        self.assertIn(b'forward-list-node-default-writing-member-guard', output)

    def test_list_default_node_initialization_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_default_node_initialization_history(self.list_default_node_initialization_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_default_node_initialization_registered, self.list_default_node_initialization_suffix + b' ')


    def test_list_record_scalar_default_calls_retains_published_bodies(self):
        self.assertEqual(self.list_record_scalar_default_calls_original + self.list_record_scalar_default_calls_suffix, self.list_record_scalar_default_calls_registered)
        self.assertEqual(self.adapter.restore_list_record_scalar_default_calls_history(self.list_record_scalar_default_calls_original),
                         self.list_default_node_initialization_original)
        output, evidence = self.extractor.extract(self.list_record_scalar_default_calls_original, ['TranslateTest.CoreV2ListRecordDefaultCallScalarEarlierFieldRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordDefaultCallNestedScalarRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordDefaultCallFloatingScalarRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordDefaultCallReferenceArgumentGuardRejected', 'TranslateTest.CoreV2ForwardListRecordDefaultCallNonliteralDefaultGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9537)
        self.assertEqual(evidence['selected_count'], 5)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-record-default-call-scalar-earlier-field', output)
        self.assertIn(b'forward-list-record-default-call-nonliteral-default-guard', output)

    def test_list_record_scalar_default_calls_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_record_scalar_default_calls_history(self.list_record_scalar_default_calls_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_record_scalar_default_calls_registered, self.list_record_scalar_default_calls_suffix + b' ')


    def test_list_record_default_arguments_retains_published_bodies(self):
        self.assertEqual(self.list_record_default_arguments_original + self.list_record_default_arguments_suffix, self.list_record_default_arguments_registered)
        self.assertEqual(self.adapter.restore_list_record_default_arguments_history(self.list_record_default_arguments_original),
                         self.list_record_scalar_default_calls_original)
        output, evidence = self.extractor.extract(self.list_record_default_arguments_original, ['TranslateTest.CoreV2ListRecordSelectedDefaultCallPerNodeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordSelectedDefaultCallExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordNestedSelectedDefaultArgumentsRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordSelectedDefaultIndirectCallGuardRejected', 'TranslateTest.CoreV2ForwardListRecordSelectedDefaultReferenceGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9542)
        self.assertEqual(evidence['selected_count'], 5)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-record-selected-default-call-per-node', output)
        self.assertIn(b'forward-list-record-selected-default-reference-guard', output)

    def test_list_record_default_arguments_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_record_default_arguments_history(self.list_record_default_arguments_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_record_default_arguments_registered, self.list_record_default_arguments_suffix + b' ')


    def test_list_record_nested_defaults_retains_published_bodies(self):
        self.assertEqual(self.list_record_nested_defaults_original + self.list_record_nested_defaults_suffix, self.list_record_nested_defaults_registered)
        self.assertEqual(self.adapter.restore_list_record_nested_defaults_history(self.list_record_nested_defaults_original),
                         self.list_record_default_arguments_original)
        output, evidence = self.extractor.extract(self.list_record_nested_defaults_original, ['TranslateTest.CoreV2ListNestedRecordDefaultAndDestroyOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListNestedArrayDefaultAndDestroyOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ListDeepRecordOnlyNestedDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2ListNestedUserProvidedDefaultConstructorGuardRejected', 'TranslateTest.CoreV2ForwardListNestedIndirectDefaultCallGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9547)
        self.assertEqual(evidence['selected_count'], 5)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-nested-record-default-and-destroy-order', output)
        self.assertIn(b'forward-list-nested-indirect-default-call-guard', output)

    def test_list_record_nested_defaults_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_record_nested_defaults_history(self.list_record_nested_defaults_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_record_nested_defaults_registered, self.list_record_nested_defaults_suffix + b' ')


    def test_list_explicit_default_constructors_retains_published_bodies(self):
        self.assertEqual(self.list_explicit_default_constructors_original + self.list_explicit_default_constructors_suffix, self.list_explicit_default_constructors_registered)
        self.assertEqual(self.adapter.restore_list_explicit_default_constructors_history(self.list_explicit_default_constructors_original),
                         self.list_record_nested_defaults_original)
        output, evidence = self.extractor.extract(self.list_explicit_default_constructors_original, ['TranslateTest.CoreV2ListDirectRecordDefaultConstructorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListNestedUserDefaultConstructorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListUserDefaultConstructorFillCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListUserDefaultConstructorDestructionRunAtBothOptimizations', 'TranslateTest.CoreV2ListUserDefaultConstructorParameterGuardRejected', 'TranslateTest.CoreV2ForwardListUserDefaultConstructorMoveGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9553)
        self.assertEqual(evidence['selected_count'], 6)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-direct-record-default-constructor', output)
        self.assertIn(b'forward-list-user-default-constructor-move-guard', output)

    def test_list_explicit_default_constructors_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_explicit_default_constructors_history(self.list_explicit_default_constructors_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_explicit_default_constructors_registered, self.list_explicit_default_constructors_suffix + b' ')


    def test_list_scalar_constructor_defaults_retains_published_bodies(self):
        self.assertEqual(self.list_scalar_constructor_defaults_original + self.list_scalar_constructor_defaults_suffix, self.list_scalar_constructor_defaults_registered)
        self.assertEqual(self.adapter.restore_list_scalar_constructor_defaults_history(self.list_scalar_constructor_defaults_original),
                         self.list_explicit_default_constructors_original)
        output, evidence = self.extractor.extract(self.list_scalar_constructor_defaults_original, ['TranslateTest.CoreV2ListPlainDefaultCtorEarlierScalarMemberRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPlainDefaultCtorNestedFieldDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPlainDefaultCtorOutOfLineFillRunAtBothOptimizations', 'TranslateTest.CoreV2ListPlainDefaultCtorBodyGuardRejected', 'TranslateTest.CoreV2ForwardListPlainDefaultCtorInitializerCallGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9558)
        self.assertEqual(evidence['selected_count'], 5)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-plain-default-ctor-earlier-scalar-member', output)
        self.assertIn(b'forward-list-plain-default-ctor-initializer-call-guard', output)

    def test_list_scalar_constructor_defaults_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_scalar_constructor_defaults_history(self.list_scalar_constructor_defaults_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_scalar_constructor_defaults_registered, self.list_scalar_constructor_defaults_suffix + b' ')


    def test_list_two_argument_emplacement_retains_published_bodies(self):
        self.assertEqual(self.list_two_argument_emplacement_original + self.list_two_argument_emplacement_suffix, self.list_two_argument_emplacement_registered)
        self.assertEqual(self.adapter.restore_list_two_argument_emplacement_history(self.list_two_argument_emplacement_original),
                         self.list_scalar_constructor_defaults_original)
        output, evidence = self.extractor.extract(self.list_two_argument_emplacement_original, ['TranslateTest.CoreV2ListTwoScalarEmplaceBackRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListTwoScalarEmplaceAfterRunAtBothOptimizations', 'TranslateTest.CoreV2ListTwoScalarEmplacePositionOverloadRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListTwoScalarEmplaceWithDestructionRunAtBothOptimizations', 'TranslateTest.CoreV2ListTwoScalarEmplaceReferenceParameterGuardRejected', 'TranslateTest.CoreV2ForwardListTwoEmplaceConversionGuardRejected'])
        self.assertEqual(evidence['original_test_names'], 9564)
        self.assertEqual(evidence['selected_count'], 6)
        self.assertTrue(evidence['all_non_test_source_retained'])
        self.assertIn(b'list-two-scalar-emplace-back', output)
        self.assertIn(b'forward-list-two-emplace-conversion-guard', output)

    def test_list_two_argument_emplacement_rejects_an_edited_source_or_suffix(self):
        with self.assertRaises(AssertionError):
            self.adapter.restore_list_two_argument_emplacement_history(self.list_two_argument_emplacement_registered + b' ')
        with self.assertRaises(AssertionError):
            self.adapter.restore_original_gtests(self.list_two_argument_emplacement_registered, self.list_two_argument_emplacement_suffix + b' ')


    def test_scalar_pack_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.scalar_pack_active + self.scalar_pack_suffix, self.scalar_pack_registered)
        self.assertEqual(self.adapter.restore_scalar_emplacement_pack_history(
            self.scalar_pack_registered, self.scalar_pack_suffix),
            self.scalar_pack_predecessor)

    def test_scalar_pack_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListOneScalarEmplaceExplicitRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListScalarEmplaceThreeValuesAndDefaultRunAtBothOptimizations', 'TranslateTest.CoreV2ListScalarEmplaceReferenceAliasRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceUserScalarConversionGuardRejected', 'TranslateTest.CoreV2ListEmplacePreservesSelectedReferenceParameters', 'TranslateTest.CoreV2ForwardListEmplaceConvertsSelectedScalarParameters']
        extractor = module('extract_scalar_pack_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.scalar_pack_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9568)


    def test_closed_constructor_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.closed_constructor_active + self.closed_constructor_suffix, self.closed_constructor_registered)
        self.assertEqual(self.adapter.restore_closed_constructor_history(
            self.closed_constructor_registered, self.closed_constructor_suffix),
            self.closed_constructor_predecessor)

    def test_closed_constructor_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ForwardListPlainDefaultCtorFieldWritesRunAtBothOptimizations', 'TranslateTest.CoreV2ListPlainDefaultCtorConstantCallsRunAtBothOptimizations', 'TranslateTest.CoreV2ListPlainDefaultCtorIndirectBodyCallRejected', 'TranslateTest.CoreV2ForwardListPlainDefaultCtorNonconstantInitializerCallRejected', 'TranslateTest.CoreV2ListPlainDefaultConstructorRunsCheckedBody', 'TranslateTest.CoreV2ForwardListPlainDefaultConstructorCallsConstantReturn']
        extractor = module('extract_closed_constructor_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.closed_constructor_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9572)


    def test_default_constructor_arguments_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.default_constructor_arguments_active + self.default_constructor_arguments_suffix, self.default_constructor_arguments_registered)
        self.assertEqual(self.adapter.restore_default_constructor_arguments_history(
            self.default_constructor_arguments_registered, self.default_constructor_arguments_suffix),
            self.default_constructor_arguments_predecessor)

    def test_default_constructor_arguments_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListTwoDefaultConstructorParametersResizeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultConstructorParameterEmplaceRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListNestedDefaultConstructorParametersRunAtBothOptimizations', 'TranslateTest.CoreV2ListDefaultConstructorReferenceParameterGuardRejected', 'TranslateTest.CoreV2ForwardListDefaultConstructorSideEffectParameterGuardRejected', 'TranslateTest.CoreV2ListDefaultConstructionUsesSelectedConstantArgument']
        extractor = module('extract_default_constructor_arguments_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.default_constructor_arguments_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9577)


    def test_default_constructor_references_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.default_constructor_references_active + self.default_constructor_references_suffix, self.default_constructor_references_registered)
        self.assertEqual(self.adapter.restore_default_constructor_references_history(
            self.default_constructor_references_registered, self.default_constructor_references_suffix),
            self.default_constructor_references_predecessor)

    def test_default_constructor_references_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ForwardListDefaultConstructorSharesGlobalReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2ListDefaultConstructorReferenceAndValueRunAtBothOptimizations', 'TranslateTest.CoreV2ListNestedDefaultConstructorGlobalReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2ListDefaultConstructorReferenceTemporaryGuardRejected', 'TranslateTest.CoreV2ForwardListDefaultConstructorReferenceDereferenceGuardRejected', 'TranslateTest.CoreV2ListDefaultConstructionKeepsGlobalReference']
        extractor = module('extract_default_constructor_references_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.default_constructor_references_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9582)


    def test_default_constructor_calls_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.default_constructor_calls_active + self.default_constructor_calls_suffix, self.default_constructor_calls_registered)
        self.assertEqual(self.adapter.restore_default_constructor_calls_history(
            self.default_constructor_calls_registered, self.default_constructor_calls_suffix),
            self.default_constructor_calls_predecessor)

    def test_default_constructor_calls_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListDefaultConstructorRepeatedNoexceptCallRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultConstructorCallAndExplicitFillRunAtBothOptimizations', 'TranslateTest.CoreV2ListDefaultConstructorSourceGlobalDecrementRunAtBothOptimizations', 'TranslateTest.CoreV2ListDefaultConstructorTwoEffectfulDefaultsGuardRejected', 'TranslateTest.CoreV2ForwardListDefaultConstructorIndirectCallArgumentGuardRejected', 'TranslateTest.CoreV2ForwardListDefaultArgumentsCallOncePerNode']
        extractor = module('extract_default_constructor_calls_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.default_constructor_calls_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9587)


    def test_checked_move_emplace_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.checked_move_emplace_active + self.checked_move_emplace_suffix, self.checked_move_emplace_registered)
        self.assertEqual(self.adapter.restore_checked_move_emplace_history(
            self.checked_move_emplace_registered, self.checked_move_emplace_suffix),
            self.checked_move_emplace_predecessor)

    def test_checked_move_emplace_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListEmplaceBackCallsSelectedRecordMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceAfterCallsSelectedRecordMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ListFillCallsTrivialDefaultedCopyWithCustomMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ListPushRecordCustomMoveNeedsSelectedConstructionRejected', 'TranslateTest.CoreV2ForwardListEmplacePotentiallyThrowingRecordMoveRejected', 'TranslateTest.CoreV2ForwardListDefaultConstructsAnElementWithCustomMove']
        extractor = module('extract_checked_move_emplace_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.checked_move_emplace_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9592)


    def test_checked_move_insert_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.checked_move_insert_active + self.checked_move_insert_suffix, self.checked_move_insert_registered)
        self.assertEqual(self.adapter.restore_checked_move_insert_history(
            self.checked_move_insert_registered, self.checked_move_insert_suffix),
            self.checked_move_insert_predecessor)

    def test_checked_move_insert_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListInsertRecordMovePreservesPositionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPushFrontAndInsertAfterUseCheckedMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ListPushFrontConstRecordPreservesTrivialCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPushFrontPotentiallyThrowingRecordMoveRejected', 'TranslateTest.CoreV2ListInsertUserProvidedCopyRemainsGuardedRejected', 'TranslateTest.CoreV2ListPushBackConstructsAnElementWithCustomMove']
        extractor = module('extract_checked_move_insert_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.checked_move_insert_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9597)


    def test_checked_copy_insert_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.checked_copy_insert_active + self.checked_copy_insert_suffix, self.checked_copy_insert_registered)
        self.assertEqual(self.adapter.restore_checked_copy_insert_history(
            self.checked_copy_insert_registered, self.checked_copy_insert_suffix),
            self.checked_copy_insert_predecessor)

    def test_checked_copy_insert_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListPushBackConstructsSelectedRecordCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceAfterConstructsSelectedRecordCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceFrontForwardsMutableLvalueToConstCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPushFrontPotentiallyThrowingRecordCopyRejected', 'TranslateTest.CoreV2ListResizeFillUserCopyNeedsPerNodeProofRejected', 'TranslateTest.CoreV2ListInsertConstructsAnElementWithSourceCopy']
        extractor = module('extract_checked_copy_insert_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.checked_copy_insert_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9602)


    def test_checked_copy_resize_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.checked_copy_resize_active + self.checked_copy_resize_suffix, self.checked_copy_resize_registered)
        self.assertEqual(self.adapter.restore_checked_copy_resize_history(
            self.checked_copy_resize_registered, self.checked_copy_resize_suffix),
            self.checked_copy_resize_predecessor)

    def test_checked_copy_resize_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListResizeFillCopiesFromAliasedNodeEachTimeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListResizeFillAppendsSelectedRecordCopiesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListResizeFillShrinkPreservesPrefixWithoutCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListResizeFillPotentiallyThrowingRecordCopyRejected', 'TranslateTest.CoreV2ListInsertCountWithUserCopyNeedsSelectedConstructionRejected', 'TranslateTest.CoreV2ListResizeConstructsEachSelectedCopy']
        extractor = module('extract_checked_copy_resize_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.checked_copy_resize_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9607)


    def test_checked_copy_count_insert_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.checked_copy_count_insert_active + self.checked_copy_count_insert_suffix, self.checked_copy_count_insert_registered)
        self.assertEqual(self.adapter.restore_checked_copy_count_insert_history(
            self.checked_copy_count_insert_registered, self.checked_copy_count_insert_suffix),
            self.checked_copy_count_insert_predecessor)

    def test_checked_copy_count_insert_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListInsertCountCopiesAliasedValueInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertAfterCountReturnsLastCopiedNodeRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListInsertZeroCountRetainsPositionRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertCountPotentiallyThrowingRecordCopyRejected', 'TranslateTest.CoreV2ForwardListInsertRangeWithUserCopyNeedsSelectedConstructionRejected', 'TranslateTest.CoreV2ListCountInsertionConstructsEachSelectedCopy']
        extractor = module('extract_checked_copy_count_insert_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.checked_copy_count_insert_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9612)


    def test_checked_copy_pointer_insert_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.checked_copy_pointer_insert_active + self.checked_copy_pointer_insert_suffix, self.checked_copy_pointer_insert_registered)
        self.assertEqual(self.adapter.restore_checked_copy_pointer_insert_history(
            self.checked_copy_pointer_insert_registered, self.checked_copy_pointer_insert_suffix),
            self.checked_copy_pointer_insert_predecessor)

    def test_checked_copy_pointer_insert_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListInsertMutablePointerRangeSelectsCopyAndReturnsFirstRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertConstPointerRangeSelectsCopyAndReturnsLastRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListEmptyPointerInsertionPreservesPositionAndSourceRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertPointerRangePotentiallyThrowingCopyRejected', 'TranslateTest.CoreV2ForwardListInsertIteratorRangeNeedsSelectedRecordCopyRejected', 'TranslateTest.CoreV2ForwardListPointerRangeConstructsEachSelectedCopy']
        extractor = module('extract_checked_copy_pointer_insert_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.checked_copy_pointer_insert_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9617)


    def test_checked_copy_iterator_insert_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.checked_copy_iterator_insert_active + self.checked_copy_iterator_insert_suffix, self.checked_copy_iterator_insert_registered)
        self.assertEqual(self.adapter.restore_checked_copy_iterator_insert_history(
            self.checked_copy_iterator_insert_registered, self.checked_copy_iterator_insert_suffix),
            self.checked_copy_iterator_insert_predecessor)

    def test_checked_copy_iterator_insert_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListInsertConstIteratorRangeSelectsPerNodeCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertConstIteratorRangeReturnsLastCopyRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListEmptyIteratorInsertRetainsPositionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertIteratorRangePotentiallyThrowingCopyRejected', 'TranslateTest.CoreV2ListInsertInitializerListNeedsSelectedRecordCopyRejected', 'TranslateTest.CoreV2ForwardListIteratorRangeConstructsEachSelectedCopy']
        extractor = module('extract_checked_copy_iterator_insert_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.checked_copy_iterator_insert_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9622)


    def test_checked_copy_initializer_insert_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.checked_copy_initializer_insert_active + self.checked_copy_initializer_insert_suffix, self.checked_copy_initializer_insert_registered)
        self.assertEqual(self.adapter.restore_checked_copy_initializer_insert_history(
            self.checked_copy_initializer_insert_registered, self.checked_copy_initializer_insert_suffix),
            self.checked_copy_initializer_insert_predecessor)

    def test_checked_copy_initializer_insert_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListInsertInitializerListCopiesInInputOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertInitializerListReturnsLastCopyRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListEmptyInitializerInsertRetainsPositionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertInitializerListPotentiallyThrowingCopyRejected', 'TranslateTest.CoreV2ListInitializerListConstructionNeedsSelectedRecordCopyRejected', 'TranslateTest.CoreV2ListInitializerListConstructsEachSelectedCopy']
        extractor = module('extract_checked_copy_initializer_insert_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.checked_copy_initializer_insert_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9627)


    def test_checked_copy_initializer_construction_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.checked_copy_initializer_construction_active + self.checked_copy_initializer_construction_suffix, self.checked_copy_initializer_construction_registered)
        self.assertEqual(self.adapter.restore_checked_copy_initializer_construction_history(
            self.checked_copy_initializer_construction_registered, self.checked_copy_initializer_construction_suffix),
            self.checked_copy_initializer_construction_predecessor)

    def test_checked_copy_initializer_construction_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListInitializerListConstructionCopiesInInputOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInitializerListConstructionCopiesInInputOrderRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListEmptyInitializerConstructionSkipsCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInitializerListConstructionPotentiallyThrowingCopyRejected', 'TranslateTest.CoreV2ListCountConstructionNeedsSelectedRecordCopyRejected', 'TranslateTest.CoreV2ListInitializerListConstructionCopiesEachSelectedElement']
        extractor = module('extract_checked_copy_initializer_construction_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.checked_copy_initializer_construction_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9632)


    def test_checked_copy_count_construction_registry_preserves_previous_fixture_source(self):
        self.assertEqual(self.checked_copy_count_construction_active + self.checked_copy_count_construction_suffix, self.checked_copy_count_construction_registered)
        self.assertEqual(self.adapter.restore_checked_copy_count_construction_history(
            self.checked_copy_count_construction_registered, self.checked_copy_count_construction_suffix),
            self.checked_copy_count_construction_predecessor)

    def test_checked_copy_count_construction_registry_selects_six_checked_programs(self):
        selected = ['TranslateTest.CoreV2ListCountConstructionEvaluatesCountOnceAndCopiesInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCountConstructionReadsBoundSourceForEachCopyRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListZeroCountConstructionSkipsSelectedCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListCountConstructionPotentiallyThrowingCopyRejected', 'TranslateTest.CoreV2ForwardListCountConstructionPotentiallyThrowingCopyRejected', 'TranslateTest.CoreV2ListCountConstructionCopiesEachSelectedElement']
        extractor = module('extract_checked_copy_count_construction_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.checked_copy_count_construction_active, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9637)


    def test_checked_copy_range_construction_preserves_previous_source(self):
        self.assertEqual(self.range_construction_maintained + self.range_construction_suffix,
                         self.range_construction_registered)
        self.assertEqual(self.adapter.restore_checked_copy_range_construction_history(
            self.range_construction_registered, self.range_construction_suffix),
            self.range_construction_predecessor)

    def test_checked_copy_range_construction_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListPointerRangeAndOwnerCopySelectEachElementRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListConstPointerRangeAndOwnerCopyKeepOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ListMutableAndConstIteratorRangeConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListIteratorRangeConstructionKeepsBothEndsRunAtBothOptimizations', 'TranslateTest.CoreV2ListRangeConstructionPotentiallyThrowingCopyRejected', 'TranslateTest.CoreV2ForwardListRangeConstructionMutableCopyOverloadRejected']
        extractor = module('extract_range_construction_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.range_construction_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9643)


    def test_checked_copy_count_assignment_preserves_previous_source(self):
        self.assertEqual(self.count_assignment_maintained + self.count_assignment_suffix,
                         self.count_assignment_registered)
        self.assertEqual(self.adapter.restore_checked_copy_count_assignment_history(
            self.count_assignment_registered, self.count_assignment_suffix),
            self.count_assignment_predecessor)

    def test_checked_copy_count_assignment_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListCountAssignmentCopiesGrowthFromAnExternalValueRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCountAssignmentReusesPrefixAndAppendsSelectedCopiesRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListZeroCountAssignmentErasesWithoutCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListCountAssignmentShrinksAfterAssigningPrefixRunAtBothOptimizations', 'TranslateTest.CoreV2ListCountAssignmentPotentiallyThrowingGrowthCopyRejected', 'TranslateTest.CoreV2ForwardListCountAssignmentUserDefinedAssignmentGuardRejected']
        extractor = module('extract_count_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.count_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9649)


    def test_checked_copy_range_assignment_preserves_previous_source(self):
        self.assertEqual(self.range_assignment_maintained + self.range_assignment_suffix,
                         self.range_assignment_registered)
        self.assertEqual(self.adapter.restore_checked_copy_range_assignment_history(
            self.range_assignment_registered, self.range_assignment_suffix),
            self.range_assignment_predecessor)

    def test_checked_copy_range_assignment_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListAssignPointerRangeConstructsOnlyTheNewNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListAssignIteratorRangeConstructsOnlyTheNewNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ListOwnerCopyAssignmentCopiesGrowthAndGuardsSelfAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInitializerAndOwnerAssignmentCopyGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2ListRangeAssignmentPotentiallyThrowingGrowthCopyRejected', 'TranslateTest.CoreV2ForwardListRangeAssignmentSelectsNontrivialMutableOverloadRejected']
        extractor = module('extract_range_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.range_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9655)


    def test_checked_selected_count_assignment_preserves_previous_source(self):
        self.assertEqual(self.selected_assignment_maintained + self.selected_assignment_suffix,
                         self.selected_assignment_registered)
        self.assertEqual(self.adapter.restore_checked_selected_count_assignment_history(
            self.selected_assignment_registered, self.selected_assignment_suffix),
            self.selected_assignment_predecessor)

    def test_checked_selected_count_assignment_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListCountAssignCallsSourceAssignmentOnTheExistingPrefixRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCountAssignAppliesSourceAssignmentBeforeShrinkingRunAtBothOptimizations', 'TranslateTest.CoreV2ListCountAssignVisitsExistingNodesInIteratorOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCountAssignCopiesIntoAnEmptyOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ListCountAssignPotentiallyThrowingSelectedAssignmentRejected', 'TranslateTest.CoreV2ForwardListRangeAssignUnboundSourceAssignmentRejected']
        extractor = module('extract_selected_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.selected_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9661)


    def test_selected_pointer_assignment_restores_previous_registry(self):
        self.assertEqual(self.pointer_assignment_maintained + self.pointer_assignment_suffix,
                         self.pointer_assignment_registered)
        self.assertEqual(self.adapter.restore_checked_selected_pointer_assignment_history(
            self.pointer_assignment_registered, self.pointer_assignment_suffix),
            self.pointer_assignment_predecessor)

    def test_selected_pointer_assignment_extracts_the_six_source_programs(self):
        selected = ['TranslateTest.CoreV2ListAssignConstPointerRangeCallsUserAssignmentBeforeGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListAssignMutablePointerRangeReusesAndErasesRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListEmptyPointerAssignmentRetainsNoElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListAssignConstPointerRangeCopiesAnEmptyOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ListAssignPointerRangePotentiallyThrowingCopyAssignmentRejected', 'TranslateTest.CoreV2ForwardListAssignPointerRangeInvokesSelectedAssignment']
        extractor = module('extract_pointer_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.pointer_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9666)


    def test_checked_selected_iterator_assignment_preserves_previous_source(self):
        self.assertEqual(self.iterator_assignment_maintained + self.iterator_assignment_suffix,
                         self.iterator_assignment_registered)
        self.assertEqual(self.adapter.restore_checked_selected_iterator_assignment_history(
            self.iterator_assignment_registered, self.iterator_assignment_suffix),
            self.iterator_assignment_predecessor)

    def test_checked_selected_iterator_assignment_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListAssignConstIteratorRangeCallsSourceAssignmentBeforeGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListAssignMutableIteratorRangeInvokesSourceAssignmentThenErasesRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListEmptyIteratorSubrangeSkipsSourceAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListAssignConstIteratorSubrangeCopiesNewSuffixRunAtBothOptimizations', 'TranslateTest.CoreV2ListAssignIteratorRangePotentiallyThrowingElementAssignmentRejected', 'TranslateTest.CoreV2ForwardListAssignIteratorRangePotentiallyThrowingElementAssignmentRejected']
        extractor = module('extract_iterator_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.iterator_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9672)


    def test_checked_selected_wrapper_assignment_preserves_previous_source(self):
        self.assertEqual(self.wrapper_assignment_maintained + self.wrapper_assignment_suffix,
                         self.wrapper_assignment_registered)
        self.assertEqual(self.adapter.restore_checked_selected_wrapper_assignment_history(
            self.wrapper_assignment_registered, self.wrapper_assignment_suffix),
            self.wrapper_assignment_predecessor)

    def test_checked_selected_wrapper_assignment_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListInitializerAssignmentInvokesSourceOperatorAndReturnsOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInitializerAssignmentCallsSourceOperatorOnlyForLivePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2ListOwnerCopyAssignmentChecksSelfAndPreservesReturnedStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOwnerCopyAssignmentCopiesGrowthAndSkipsSelfRunAtBothOptimizations', 'TranslateTest.CoreV2ListInitializerAssignmentPotentiallyThrowingElementAssignmentRejected', 'TranslateTest.CoreV2ForwardListOwnerCopyAssignmentPotentiallyThrowingElementAssignmentRejected']
        extractor = module('extract_wrapper_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.wrapper_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9678)


    def test_checked_checked_copy_and_assignment_preserves_previous_source(self):
        self.assertEqual(self.copy_and_assignment_maintained + self.copy_and_assignment_suffix,
                         self.copy_and_assignment_registered)
        self.assertEqual(self.adapter.restore_checked_checked_copy_and_assignment_history(
            self.copy_and_assignment_registered, self.copy_and_assignment_suffix),
            self.copy_and_assignment_predecessor)

    def test_checked_checked_copy_and_assignment_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListCountAssignInvokesSelectedAssignmentThenSelectedCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPointerAssignWithCheckedAssignmentCopiesIntoAnEmptyOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListIteratorAssignReusesPrefixBeforeInvokingCheckedCopiesRunAtBothOptimizations', 'TranslateTest.CoreV2ListOwnerCopyAssignmentPreservesSelectedCopyAndAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ListCountAssignmentWithUserCopyOperatorAndThrowingGrowthCopyRejected', 'TranslateTest.CoreV2ForwardListPointerAssignmentPotentiallyThrowingPrefixAssignmentRejected']
        extractor = module('extract_copy_and_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.copy_and_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9684)


    def test_checked_checked_copy_destruction_preserves_previous_source(self):
        self.assertEqual(self.copy_destruction_maintained + self.copy_destruction_suffix,
                         self.copy_destruction_registered)
        self.assertEqual(self.adapter.restore_checked_checked_copy_destruction_history(
            self.copy_destruction_registered, self.copy_destruction_suffix),
            self.copy_destruction_predecessor)

    def test_checked_checked_copy_destruction_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2LinkedListCombinedCopyDestructionCountedGrowthAndShrinkRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListCombinedCopyDestructionPointerRangeErasesUnusedNodeRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListCombinedCopyDestructionOwnerCopyAndSelfAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListCombinedCopyDestructionIteratorTrimAndClearRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListCombinedCopyDestructionPotentiallyThrowingDestructorRejected', 'TranslateTest.CoreV2LinkedListCombinedCopyDestructionPotentiallyThrowingCopyConstructorRejected']
        extractor = module('extract_copy_destruction_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.copy_destruction_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9690)


    def test_checked_checked_move_assignment_preserves_previous_source(self):
        self.assertEqual(self.move_assignment_maintained + self.move_assignment_suffix,
                         self.move_assignment_registered)
        self.assertEqual(self.adapter.restore_checked_checked_move_assignment_history(
            self.move_assignment_registered, self.move_assignment_suffix),
            self.move_assignment_predecessor)

    def test_checked_checked_move_assignment_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListCheckedCopyWithElementMoveAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCheckedInsertMoveAndAssignCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListCheckedOwnerMoveWithElementMoveAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCheckedExplicitElementMoveAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ListCheckedElementPotentiallyThrowingMoveAssignmentRejected', 'TranslateTest.CoreV2ForwardListCheckedElementMoveAssignmentVoidResultRejected']
        extractor = module('extract_move_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.move_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9696)


    def test_defaulted_list_record_preserves_previous_source(self):
        self.assertEqual(self.defaulted_list_record_maintained + self.defaulted_list_record_suffix,
                         self.defaulted_list_record_registered)
        self.assertEqual(self.adapter.restore_defaulted_list_record_history(
            self.defaulted_list_record_registered, self.defaulted_list_record_suffix),
            self.defaulted_list_record_predecessor)

    def test_defaulted_list_record_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListDefaultedRecordValueInitCountAndCopyAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultedRecordValueInitEmplacedNodeRunAtBothOptimizations', 'TranslateTest.CoreV2ListDefaultedRecordResizeValueInitPreservesExistingNodeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultedRecordOwnerCopyAndDestroyRunAtBothOptimizations', 'TranslateTest.CoreV2ListDefaultedRecordRejectsPotentiallyThrowingDestructorRejected', 'TranslateTest.CoreV2ForwardListDefaultedRecordRejectsPotentiallyThrowingCopyRejected']
        extractor = module('extract_defaulted_list_record_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.defaulted_list_record_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9702)


    def test_move_only_list_record_preserves_previous_source(self):
        self.assertEqual(self.move_only_list_record_maintained + self.move_only_list_record_suffix,
                         self.move_only_list_record_registered)
        self.assertEqual(self.adapter.restore_move_only_list_record_history(
            self.move_only_list_record_registered, self.move_only_list_record_suffix),
            self.move_only_list_record_predecessor)

    def test_move_only_list_record_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListMoveOnlyElementInsertionAndResizeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMoveOnlyElementEmplacementAndErasureRunAtBothOptimizations', 'TranslateTest.CoreV2ListMoveOnlyElementWholeOwnerMoveConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMoveOnlyElementMoveAssignmentAndOwnerTransferRunAtBothOptimizations', 'TranslateTest.CoreV2ListMoveOnlyElementPotentiallyThrowingMoveConstructorRejected', 'TranslateTest.CoreV2ForwardListMoveOnlyElementPotentiallyThrowingMoveAssignmentRejected']
        extractor = module('extract_move_only_list_record_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.move_only_list_record_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9708)


    def test_move_only_no_default_preserves_previous_source(self):
        self.assertEqual(self.move_only_no_default_maintained + self.move_only_no_default_suffix,
                         self.move_only_no_default_registered)
        self.assertEqual(self.adapter.restore_move_only_no_default_history(
            self.move_only_no_default_registered, self.move_only_no_default_suffix),
            self.move_only_no_default_predecessor)

    def test_move_only_no_default_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListMoveOnlyWithoutDefaultEmplaceAndClearRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMoveOnlyWithoutDefaultRvalueEmplaceRunAtBothOptimizations', 'TranslateTest.CoreV2ListMoveOnlyWithoutDefaultOwnerMoveAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListMoveOnlyWithoutDefaultOwnerMoveConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2ListMoveOnlyWithoutDefaultRejectsThrowingEmplacementRejected', 'TranslateTest.CoreV2ForwardListMoveOnlyWithoutDefaultRejectsThrowingDestructorRejected']
        extractor = module('extract_move_only_no_default_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.move_only_no_default_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9714)


    def test_immovable_list_record_preserves_previous_source(self):
        self.assertEqual(self.immovable_list_record_maintained + self.immovable_list_record_suffix,
                         self.immovable_list_record_registered)
        self.assertEqual(self.adapter.restore_immovable_list_record_history(
            self.immovable_list_record_registered, self.immovable_list_record_suffix),
            self.immovable_list_record_predecessor)

    def test_immovable_list_record_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListImmovableElementEmplaceAndDefaultGrowRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListImmovableElementEmplaceAndRemoveRunAtBothOptimizations', 'TranslateTest.CoreV2ListImmovableElementOwnerMoveAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListImmovableElementWholeSpliceRunAtBothOptimizations', 'TranslateTest.CoreV2ListImmovableElementRejectsThrowingMoveRejected', 'TranslateTest.CoreV2ForwardListImmovableElementRejectsThrowingDestructorRejected']
        extractor = module('extract_immovable_list_record_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.immovable_list_record_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9720)


    def test_trivial_defaulted_list_move_preserves_previous_source(self):
        self.assertEqual(self.trivial_defaulted_list_move_maintained + self.trivial_defaulted_list_move_suffix,
                         self.trivial_defaulted_list_move_registered)
        self.assertEqual(self.adapter.restore_trivial_defaulted_list_move_history(
            self.trivial_defaulted_list_move_registered, self.trivial_defaulted_list_move_suffix),
            self.trivial_defaulted_list_move_predecessor)

    def test_trivial_defaulted_list_move_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListTrivialDefaultedMoveRvaluePushRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListTrivialDefaultedMoveRvalueEmplacementRunAtBothOptimizations', 'TranslateTest.CoreV2ListTrivialDefaultedMovePreservesPointerFieldRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListTrivialDefaultedMoveOwnerTransferRunAtBothOptimizations', 'TranslateTest.CoreV2ListTrivialDefaultedMoveGuardPotentiallyThrowingMoveRejected', 'TranslateTest.CoreV2ForwardListTrivialDefaultedMoveGuardPotentiallyThrowingDestructorRejected']
        extractor = module('extract_trivial_defaulted_list_move_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.trivial_defaulted_list_move_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9726)


    def test_out_of_line_defaulted_list_move_preserves_previous_source(self):
        self.assertEqual(self.out_of_line_defaulted_list_move_maintained + self.out_of_line_defaulted_list_move_suffix,
                         self.out_of_line_defaulted_list_move_registered)
        self.assertEqual(self.adapter.restore_out_of_line_defaulted_list_move_history(
            self.out_of_line_defaulted_list_move_registered, self.out_of_line_defaulted_list_move_suffix),
            self.out_of_line_defaulted_list_move_predecessor)

    def test_out_of_line_defaulted_list_move_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListOutOfLineDefaultedMoveRvaluePushRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOutOfLineDefaultedMoveWithoutDefaultConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2ListOutOfLineDefaultedMovePreservesArrayAndPointerRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOutOfLineDefaultedMoveOwnerTransfersNodeRunAtBothOptimizations', 'TranslateTest.CoreV2ListOutOfLineMoveGuardPotentiallyThrowingMoveRejected', 'TranslateTest.CoreV2ForwardListOutOfLineDefaultedMoveGuardPotentiallyThrowingDestructorRejected']
        extractor = module('extract_out_of_line_defaulted_list_move_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.out_of_line_defaulted_list_move_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9732)


    def test_out_of_line_defaulted_list_copy_preserves_previous_source(self):
        self.assertEqual(self.out_of_line_defaulted_list_copy_maintained + self.out_of_line_defaulted_list_copy_suffix,
                         self.out_of_line_defaulted_list_copy_registered)
        self.assertEqual(self.adapter.restore_out_of_line_defaulted_list_copy_history(
            self.out_of_line_defaulted_list_copy_registered, self.out_of_line_defaulted_list_copy_suffix),
            self.out_of_line_defaulted_list_copy_predecessor)

    def test_out_of_line_defaulted_list_copy_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListOutOfLineDefaultedCopyLvaluePushRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOutOfLineDefaultedCopyEmplacementKeepsArrayAndPointerRunAtBothOptimizations', 'TranslateTest.CoreV2ListOutOfLineDefaultedCopyOwnerConstructsNewNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOutOfLineDefaultedCopyCountAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ListOutOfLineCopyGuardPotentiallyThrowingCopyRejected', 'TranslateTest.CoreV2ForwardListOutOfLineDefaultedCopyGuardPotentiallyThrowingDestructorRejected']
        extractor = module('extract_out_of_line_defaulted_list_copy_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.out_of_line_defaulted_list_copy_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9738)


    def test_out_of_line_defaulted_list_move_assignment_preserves_previous_source(self):
        self.assertEqual(self.out_of_line_defaulted_list_move_assignment_maintained + self.out_of_line_defaulted_list_move_assignment_suffix,
                         self.out_of_line_defaulted_list_move_assignment_registered)
        self.assertEqual(self.adapter.restore_out_of_line_defaulted_list_move_assignment_history(
            self.out_of_line_defaulted_list_move_assignment_registered, self.out_of_line_defaulted_list_move_assignment_suffix),
            self.out_of_line_defaulted_list_move_assignment_predecessor)

    def test_out_of_line_defaulted_list_move_assignment_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListOutOfLineDefaultedMoveAssignmentLvalueElementRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOutOfLineDefaultedMoveAssignmentArrayRunAtBothOptimizations', 'TranslateTest.CoreV2ListOutOfLineDefaultedMoveAssignmentWithCountedCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOutOfLineDefaultedMoveAssignmentOwnerTransferRunAtBothOptimizations', 'TranslateTest.CoreV2ListOutOfLineMoveAssignmentGuardPotentiallyThrowingAssignmentRejected', 'TranslateTest.CoreV2ForwardListOutOfLineDefaultedMoveAssignmentGuardPotentiallyThrowingDestructorRejected']
        extractor = module('extract_out_of_line_defaulted_list_move_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.out_of_line_defaulted_list_move_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9744)


    def test_copyable_list_without_default_preserves_previous_source(self):
        self.assertEqual(self.copyable_list_without_default_maintained + self.copyable_list_without_default_suffix,
                         self.copyable_list_without_default_registered)
        self.assertEqual(self.adapter.restore_copyable_list_without_default_history(
            self.copyable_list_without_default_registered, self.copyable_list_without_default_suffix),
            self.copyable_list_without_default_predecessor)

    def test_copyable_list_without_default_extracts_six_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListCopyWithoutDefaultLvaluePushRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyWithoutDefaultEmplaceAfterRunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyWithoutDefaultOwnerCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyWithoutDefaultCountedAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyWithoutDefaultRejectsPotentiallyThrowingCopyRejected', 'TranslateTest.CoreV2ForwardListCopyWithoutDefaultRejectsPotentiallyThrowingAssignmentRejected']
        extractor = module('extract_copyable_list_without_default_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.copyable_list_without_default_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9750)


    def test_list_and_valarray_repaired_preserves_previous_source(self):
        self.assertEqual(self.list_and_valarray_repaired_maintained + self.list_and_valarray_repaired_suffix,
                         self.list_and_valarray_repaired_registered)
        self.assertEqual(self.adapter.restore_list_and_valarray_repaired_history(
            self.list_and_valarray_repaired_registered, self.list_and_valarray_repaired_suffix),
            self.list_and_valarray_repaired_predecessor)

    def test_list_and_valarray_repaired_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ListSelectedCountAssignmentWithoutDefaultConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListSelectedPointerAssignmentWithoutDefaultConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2ListSelectedOwnerAssignmentWithoutDefaultConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListSelectedCountAssignmentWithoutDefaultConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2ListDefaultlessImplicitCopyAndCountedAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultlessExplicitTrivialCopyAndRangeAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ListDefaultlessCoexistingCopyAndMoveAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDefaultlessCoexistingCopyAndOwnerMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPointerCountReadsSelectedArrayAfterAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayInitializerListEvaluatesElementsInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayInitializerListCopiesANamedViewRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayEmptyPointerCountAndInitializerListRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayCompoundAssignmentSyntaxSequencesRhsFirstRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayScalarFillAssignmentRetainsStorageAndSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayInitializerAssignmentReusesAndReplacesStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayInitializerAssignmentEvaluatesElementsBeforeOperatorReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayScalarArithmeticCompoundAssignmentsRetainStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayScalarBitwiseCompoundAssignmentsPreserveLiveAliasRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayOtherScalarCompoundAssignmentsSequenceOperandAndReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayScalarCompoundAssignmentSignedQuotientRemainderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMutableEndpointsPreserveElementIdentityRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstEndpointsComposeWithPointerAccumulateRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayEmptyEndpointsCompareEqualRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayEndpointsEvaluateTheOwnerOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExtremaMixedSignedRepeatedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExtremaSingletonAndNegativeRangeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExtremaObserveConstViewAndWriteThroughPointerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExtremaEvaluatePointerReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayScalarShiftsPreserveTheSignBitRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayScalarShiftsReloadTheLiveCountReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayScalarShiftsSequenceTheOperatorAndExplicitCallRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayScalarShiftsEvaluateOperandsForEmptyStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayCshiftReducesPositiveAndNegativeOffsetsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayCshiftHandlesEmptyAndSingletonInputsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayCshiftEvaluatesReceiverBeforeOffsetOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayCshiftMoveAssignmentPreservesIndependentStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShiftZeroPadsBothDirectionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShiftHandlesEmptyExactAndExcessOffsetsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShiftEvaluatesReceiverBeforeOffsetOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShiftZeroOffsetUsesIndependentStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayApplyValueCallbackTraversesInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayApplyReferenceCallbackReceivesLiveElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayApplyEvaluatesReceiverAndCallbackBeforeEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayApplyResultHasIndependentStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayArrayCompoundAssignArithmeticRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayArrayCompoundAssignShiftsAndBitwiseRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayArrayCompoundAssignSequencesTheOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayArrayCompoundAssignHandlesSelfAndEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryMaterializesPositiveAndNegativeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryMaterializesComplementInSignedWidthRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryEvaluatesAnEmptyReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryMaterializesIndependentStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryAssignResizesAndReturnsOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryAssignUsesCurrentElementsOnSelfAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryAssignSequencesOperatorAndMemberSyntaxRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryAssignClearsNonemptyOwnerFromEmptyExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceMaterializesStridedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceMaterializesIndependentStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceMaterializesEmptySelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceCapturesReceiverBeforeIndexOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceFillMutatesOnlyStridedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceFillBindsBeforeSelectionAndReadsLiveScalarRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceFillHandlesEmptySelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceFillEvaluatesADynamicCountOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceAssignArrayWritesInStrideOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceAssignArrayBindsBeforeSelectingElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceAssignArrayHandlesEmptySelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceAssignArrayKeepsTemporaryThroughAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceCompoundArrayArithmeticRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceCompoundArrayShiftsAndBitwiseRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceCompoundArrayBindsBeforeSelectingElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceCompoundArrayHandlesEmptySelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceAssignResizesAndReturnsOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceAssignSequencesBothSyntaxesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceAssignKeepsMatchingStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceAssignClearsOwnerFromEmptySelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMutableSliceConstructsIndependentStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMutableSliceConstructsFromOrderedSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMutableSliceConstructionReadsElementsAfterAllocatingRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMutableSliceConstructsEmptyStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMutableSliceOwnerAssignsStridedElementsInPlaceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMutableSliceOwnerEvaluatesOperatorSourceFirstRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMutableSliceOwnerEvaluatesMemberReceiverFirstRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMutableSliceOwnerPreservesEmptyStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ListSelectedAssignmentWithoutDefaultRejectsPotentiallyThrowingCopyRejected', 'TranslateTest.CoreV2ForwardListSelectedAssignmentWithoutDefaultRejectsPotentiallyThrowingAssignmentRejected', 'TranslateTest.CoreV2ListDefaultlessCopyRejectsNonconstOnlyCopyRejected', 'TranslateTest.CoreV2ForwardListDefaultlessCopyRejectsPotentiallyThrowingMoveAssignmentRejected', 'TranslateTest.CoreV2ValarrayPointerCountRejectsUnboundedSizeRejected', 'TranslateTest.CoreV2ValarrayInitializerListRejectsSourceReplacedLoopTokenRejected', 'TranslateTest.CoreV2ValarrayScalarFillAssignmentRejectsSourceReplacedFillRejected', 'TranslateTest.CoreV2ValarrayInitializerAssignmentRejectsSourceReplacedRangeRejected', 'TranslateTest.CoreV2ValarrayScalarCompoundAssignRejectsSourceReplacedLoopVariableRejected', 'TranslateTest.CoreV2ValarrayScalarCompoundAssignRejectsSourceReplacedStorageRejected', 'TranslateTest.CoreV2ValarrayBeginRejectsSourceReplacedDeclarationRejected', 'TranslateTest.CoreV2ValarrayEndRejectsSourceReplacedStorageRejected', 'TranslateTest.CoreV2ValarrayMinRejectsSourceSpelledSelectedAlgorithmRejected', 'TranslateTest.CoreV2ValarrayMaxRejectsSourceSpelledComparatorRejected', 'TranslateTest.CoreV2ValarrayScalarLeftShiftRejectsSourceSpelledLimitRejected', 'TranslateTest.CoreV2ValarrayScalarRightShiftRejectsSourceSpelledStartRejected', 'TranslateTest.CoreV2ValarrayCshiftRejectsSourceSpelledMethodRejected', 'TranslateTest.CoreV2ValarrayCshiftRejectsSourceSpelledEndpointRejected', 'TranslateTest.CoreV2ValarrayShiftRejectsSourceSpelledMethodRejected', 'TranslateTest.CoreV2ValarrayShiftRejectsSourceSpelledCopyLimitRejected', 'TranslateTest.CoreV2ValarrayApplyRejectsSourceSpelledMethodRejected', 'TranslateTest.CoreV2ValarrayApplyRejectsSourceSpelledCallbackRejected', 'TranslateTest.CoreV2ValarrayArrayCompoundAssignRejectsSourceSpelledHelperRejected', 'TranslateTest.CoreV2ValarrayArrayCompoundAssignRejectsLazySliceExpressionRejected', 'TranslateTest.CoreV2ValarrayUnaryRejectsSourceSpelledExpressionMemberRejected', 'TranslateTest.CoreV2ValarrayUnaryRejectsEscapingLazyResultRejected', 'TranslateTest.CoreV2ValarrayUnaryAssignRejectsEscapedExpressionRejected', 'TranslateTest.CoreV2ValarrayUnaryAssignRejectsSourceSpelledProxyMemberRejected', 'TranslateTest.CoreV2ValarrayConstSliceRejectsSourceSpelledStorageRejected', 'TranslateTest.CoreV2ValarrayConstSliceRejectsStoredLazyObjectRejected', 'TranslateTest.CoreV2ValarraySliceFillRejectsSavedProxyRejected', 'TranslateTest.CoreV2ValarraySliceFillRejectsSourceSpelledPointerFieldRejected', 'TranslateTest.CoreV2ValarraySliceAssignArrayRejectsSavedProxyRejected', 'TranslateTest.CoreV2ValarraySliceAssignArrayRejectsUnmaterializedExpressionRejected', 'TranslateTest.CoreV2ValarraySliceCompoundArrayRejectsSavedProxyRejected', 'TranslateTest.CoreV2ValarraySliceCompoundArrayRejectsLazyOperandRejected', 'TranslateTest.CoreV2ValarrayConstSliceAssignRejectsEscapedExpressionRejected', 'TranslateTest.CoreV2ValarrayConstSliceAssignRejectsSourceSpelledStorageRejected', 'TranslateTest.CoreV2ValarrayMutableSliceConstructionRejectsSavedProxyRejected', 'TranslateTest.CoreV2ValarrayMutableSliceConstructionRejectsSourceSpelledStorageRejected', 'TranslateTest.CoreV2ValarrayMutableSliceOwnerRejectsSavedProxyRejected', 'TranslateTest.CoreV2ValarrayMutableSliceOwnerRejectsSourceSpelledStorageRejected']
        extractor = module('extract_list_and_valarray_repaired_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.list_and_valarray_repaired_maintained, selected)
        self.assertEqual(report['selected_count'], 126)
        self.assertEqual(report['original_test_names'], 9876)


    def test_valarray_binary_and_scalar_preserves_previous_source(self):
        self.assertEqual(self.valarray_binary_and_scalar_maintained + self.valarray_binary_and_scalar_suffix,
                         self.valarray_binary_and_scalar_registered)
        self.assertEqual(self.adapter.restore_valarray_binary_and_scalar_history(
            self.valarray_binary_and_scalar_registered, self.valarray_binary_and_scalar_suffix),
            self.valarray_binary_and_scalar_predecessor)

    def test_valarray_binary_and_scalar_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayBinaryMaterializesIntegerArithmeticRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryMaterializesBitwiseValuesAndSequencesShiftsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryLoadsLiveStorageAfterAllocatingResultRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryMaterializesEmptyResultRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayScalarBinaryMaterializesBothOperandOrdersRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayScalarBinarySequencesShiftOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayScalarBinaryLoadsReferentAfterAllocatingResultRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayScalarBinaryEmptyStillBindsOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryAssignmentKeepsSameSizeAliasesLiveRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryAssignmentResizesAndClearsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryAssignmentSequencesAndSizesAtCaptureRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryAssignmentReadsLiveScalarAndStorageAfterResizeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryRejectsSavedExpressionRejected', 'TranslateTest.CoreV2ValarrayBinaryRejectsSourceSpelledOperandStorageRejected', 'TranslateTest.CoreV2ValarrayScalarBinaryRejectsSavedExpressionRejected', 'TranslateTest.CoreV2ValarrayScalarBinaryRejectsSourceSpelledScalarBackingRejected', 'TranslateTest.CoreV2ValarrayBinaryAssignmentRejectsSavedExpressionRejected', 'TranslateTest.CoreV2ValarrayBinaryAssignmentRejectsTemporaryArrayOperandRejected']
        extractor = module('extract_valarray_binary_and_scalar_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_binary_and_scalar_maintained, selected)
        self.assertEqual(report['selected_count'], 18)
        self.assertEqual(report['original_test_names'], 9894)


    def test_valarray_magnitudes_and_temporaries_preserves_previous_source(self):
        self.assertEqual(self.valarray_magnitudes_and_temporaries_maintained + self.valarray_magnitudes_and_temporaries_suffix,
                         self.valarray_magnitudes_and_temporaries_registered)
        self.assertEqual(self.adapter.restore_valarray_magnitudes_and_temporaries_history(
            self.valarray_magnitudes_and_temporaries_registered, self.valarray_magnitudes_and_temporaries_suffix),
            self.valarray_magnitudes_and_temporaries_predecessor)

    def test_valarray_magnitudes_and_temporaries_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayAbsMaterializesSignedIntegerMagnitudesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsBindsEmptySourceOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsCopiesLiveElementsAfterAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsKeepsSourceReferenceAndResultIndependentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsAssignsIntoItsOwnStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsAssignmentReadsLiveElementsAfterResizeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsAssignmentEvaluatesSourceBeforeReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsMemberAssignmentEvaluatesReceiverBeforeSourceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsAssignmentWithTemporaryOperandRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryMaterializesTwoTemporaryOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMixedAssignmentResizesFromATemporaryOperandRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsMaterializesATemporaryOperandRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsAssignmentDestroysItsTemporaryAtFullExpressionEndRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsRejectsSavedExpressionRejected', 'TranslateTest.CoreV2ValarrayAbsRejectsSourceSpelledBorrowedOwnerFieldRejected', 'TranslateTest.CoreV2ValarrayAbsAssignmentRejectsSavedExpressionRejected', 'TranslateTest.CoreV2ValarrayBinaryRejectsStoringATemporaryBackedExpressionRejected', 'TranslateTest.CoreV2ValarrayAbsRejectsStoringATemporaryBackedExpressionRejected', 'TranslateTest.CoreV2ValarrayBinaryAssignmentWithTemporaryOperandRunAtBothOptimizations']
        extractor = module('extract_valarray_magnitudes_and_temporaries_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_magnitudes_and_temporaries_maintained, selected)
        self.assertEqual(report['selected_count'], 19)
        self.assertEqual(report['original_test_names'], 9912)


    def test_valarray_chained_expressions_preserves_previous_source(self):
        self.assertEqual(self.valarray_chained_expressions_maintained + self.valarray_chained_expressions_suffix,
                         self.valarray_chained_expressions_registered)
        self.assertEqual(self.adapter.restore_valarray_chained_expressions_history(
            self.valarray_chained_expressions_registered, self.valarray_chained_expressions_suffix),
            self.valarray_chained_expressions_predecessor)

    def test_valarray_chained_expressions_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayAbsMaterializesABinaryArrayExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsMaterializesMixedBinaryOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsAssignsBinaryExpressionIntoAliasedOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsBinaryUsesOneAllocationAndReadsLiveOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaterializesTwoImmediateBinaryOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAssignsAChainWithLiveAliasedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayChainedScalarLeftKeepsItsOriginalExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsChainMaterializesOnceAndReadsLiveScalarsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsRejectsASavedBinaryExpressionRejected', 'TranslateTest.CoreV2ValarrayAbsBinaryRejectsSourceSpelledExpressionFieldsRejected', 'TranslateTest.CoreV2ValarrayChainRejectsASavedLeftExpressionRejected', 'TranslateTest.CoreV2ValarrayChainRejectsSourceSpelledRightFieldRejected']
        extractor = module('extract_valarray_chained_expressions_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_chained_expressions_maintained, selected)
        self.assertEqual(report['selected_count'], 12)
        self.assertEqual(report['original_test_names'], 9924)


    def test_valarray_expression_observers_preserves_previous_source(self):
        self.assertEqual(self.valarray_expression_observers_maintained + self.valarray_expression_observers_suffix,
                         self.valarray_expression_observers_registered)
        self.assertEqual(self.adapter.restore_valarray_expression_observers_history(
            self.valarray_expression_observers_registered, self.valarray_expression_observers_suffix),
            self.valarray_expression_observers_predecessor)

    def test_valarray_expression_observers_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayBinaryObserversTraverseTheCompleteExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryObserversHandleEmptyAndSingletonOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinarySizeEvaluatesOperandsWithoutReadingElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryReductionDoesNotAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryObserverRejectsAStoredExpressionRejected', 'TranslateTest.CoreV2ValarrayBinaryObserverRejectsASourceSpelledMemberRejected']
        extractor = module('extract_valarray_expression_observers_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_expression_observers_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 9930)


    def test_valarray_index_and_predicate_observers_preserves_previous_source(self):
        self.assertEqual(self.valarray_index_and_predicate_observers_maintained + self.valarray_index_and_predicate_observers_suffix,
                         self.valarray_index_and_predicate_observers_registered)
        self.assertEqual(self.adapter.restore_valarray_index_and_predicate_observers_history(
            self.valarray_index_and_predicate_observers_registered, self.valarray_index_and_predicate_observers_suffix),
            self.valarray_index_and_predicate_observers_predecessor)

    def test_valarray_index_and_predicate_observers_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayExpressionIndexReadsLiveOperandsAfterTheIndexRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMagnitudeObserversComposeWithBinaryChainsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMagnitudeOwnerObserversCoverEmptyAndLiveStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMagnitudeObserverAllocatesOnlyItsTemporaryOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPredicateIndexChecksAllSixRelationalOperatorsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPredicateReductionsCoverScalarAndEmptyInputsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPredicateChainsPreserveBothBooleanOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPredicateIndexReadsLiveReferencesWithoutAllocatingRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndexRejectsAStoredExpressionRejected', 'TranslateTest.CoreV2ValarrayMagnitudeObserverRejectsASourceSpelledProxyMemberRejected', 'TranslateTest.CoreV2ValarrayPredicateRejectsASavedBooleanProxyRejected', 'TranslateTest.CoreV2ValarrayPredicateRejectsASourceSpelledBinaryOperandRejected']
        extractor = module('extract_valarray_index_and_predicate_observers_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_index_and_predicate_observers_maintained, selected)
        self.assertEqual(report['selected_count'], 12)
        self.assertEqual(report['original_test_names'], 9942)


    def test_valarray_boolean_owners_preserves_previous_source(self):
        self.assertEqual(self.valarray_boolean_owners_maintained + self.valarray_boolean_owners_suffix,
                         self.valarray_boolean_owners_registered)
        self.assertEqual(self.adapter.restore_valarray_boolean_owners_history(
            self.valarray_boolean_owners_registered, self.valarray_boolean_owners_suffix),
            self.valarray_boolean_owners_predecessor)

    def test_valarray_boolean_owners_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayBoolListPointerAndReferenceObserversRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolCopyMoveSwapAndListAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolResizeFillAndReductionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolByteAllocationAndLiveCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPredicateOwnerRetainsTheMaterializedComparisonRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPredicateOwnerAssignmentRetainsEqualCapacityStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPredicateOwnerAssignmentReadsALiveScalarReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPredicateOwnerAllocationPrecedesReadingTheBorrowedOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolRejectsSourceSpelledOwnerMemberRejected', 'TranslateTest.CoreV2ValarrayBoolRejectsASavedSliceProxyRejected', 'TranslateTest.CoreV2ValarrayPredicateOwnerRejectsASavedPredicateRejected', 'TranslateTest.CoreV2ValarrayPredicateOwnerRejectsASourceSpelledExpressionFieldRejected']
        extractor = module('extract_valarray_boolean_owners_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_boolean_owners_maintained, selected)
        self.assertEqual(report['selected_count'], 12)
        self.assertEqual(report['original_test_names'], 9954)


    def test_valarray_index_selectors_preserves_previous_source(self):
        self.assertEqual(self.valarray_index_selectors_maintained + self.valarray_index_selectors_suffix,
                         self.valarray_index_selectors_registered)
        self.assertEqual(self.adapter.restore_valarray_index_selectors_history(
            self.valarray_index_selectors_registered, self.valarray_index_selectors_suffix),
            self.valarray_index_selectors_predecessor)

    def test_valarray_index_selectors_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayIndexOwnerPreservesPointerElementsAndReferencesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexOwnerReductionsKeep64BitsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexOwnerCopiesMovesAndAssignsExactStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexOwnerAllocationKeepsLiveSourceAndByteCountRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndirectConstructionPreservesOrderRepeatsAndEmptySelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndirectScalarAssignmentSequencesTheProxyAndValueRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndirectOwnerAssignmentReadsAliasedValuesLiveRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndirectProxyRetainsIndexOwnershipThroughTheFullExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskGathersACheckedConstOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskScalarAssignmentUsesSelectedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskArrayAssignmentPreservesSelectedOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskIndexAllocationPrecedesTheSecondMaskReadRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstIndirectMaterializationRetainsRepeatedIndicesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstMaskMaterializationSelectsInSourceOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSelectionCopiesLiveIndicesAndReleasesTheFirstTableRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSelectionReadsSourceElementsAfterResultAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayRvalueIndexInitializerSelectsRepeatedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMovedIndexScalarAssignmentTransfersWithoutCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayRvalueIndexArrayAssignmentUsesTheTemporaryOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstMovedIndexSelectionCopiesOnlyTheExpressionWrapperRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexedObserverReportsTableCountWithoutResultAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexedObserverRetainsCopiedIndexAndReadsLiveSourceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexedObserverReducesRepeatedElementsAndEmptyIndicesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskObserverUsesOnlyTheIndexedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexOwnerRejectsAnUnboundedAllocationCountRejected', 'TranslateTest.CoreV2ValarrayIndexOwnerRejectsASourceSpelledStorageMemberRejected', 'TranslateTest.CoreV2ValarrayIndirectSelectionRejectsASavedProxyRejected', 'TranslateTest.CoreV2ValarrayIndirectSelectionRejectsASourceSpelledProxyMemberRejected', 'TranslateTest.CoreV2ValarrayMaskRejectsAnUnboundedIndexTableRejected', 'TranslateTest.CoreV2ValarrayMaskRejectsASourceSpelledIndexOwnerRejected', 'TranslateTest.CoreV2ValarrayConstSelectionRejectsASavedExpressionRejected', 'TranslateTest.CoreV2ValarrayConstSelectionRejectsASourceSpelledExpressionFieldRejected', 'TranslateTest.CoreV2ValarrayRvalueIndexRejectsASavedMutableProxyRejected', 'TranslateTest.CoreV2ValarrayRvalueIndexRejectsASourceSpelledIndexStorageFieldRejected', 'TranslateTest.CoreV2ValarrayIndexedObserverRejectsASavedViewRejected', 'TranslateTest.CoreV2ValarrayIndexedObserverRejectsASourceSpelledTableFieldRejected']
        extractor = module('extract_valarray_index_selectors_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_index_selectors_maintained, selected)
        self.assertEqual(report['selected_count'], 36)
        self.assertEqual(report['original_test_names'], 9990)


    def test_valarray_selector_extensions_preserves_previous_source(self):
        self.assertEqual(self.valarray_selector_extensions_maintained + self.valarray_selector_extensions_suffix,
                         self.valarray_selector_extensions_registered)
        self.assertEqual(self.adapter.restore_valarray_selector_extensions_history(
            self.valarray_selector_extensions_registered, self.valarray_selector_extensions_suffix),
            self.valarray_selector_extensions_predecessor)

    def test_valarray_selector_extensions_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayBoolMaskWritesScalarAndArrayValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolConstSelectionPreservesTypeAndReductionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySizeIndexedCopyAndReductionsPreserveBitsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySizeIndexedWritesPreserveAliasedScalarAndArrayValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndirectCompoundVisitsRepeatedIndicesInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndirectCompoundReadsTheLiveAliasedOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskCompoundWritesOnlySelectedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexedCompoundEvaluatesRightBeforeLeftRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayRvalueMaskScalarAssignmentSelectsInSourceOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayRvalueMaskConstCopiesAndObservesOnlySelectedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayRvalueMaskFillConstructorEvaluatesTheScalarOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayRvalueMaskAllocationPrecedesTheSecondLiveReadRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySizeSelectionRejectsASavedExpressionRejected', 'TranslateTest.CoreV2ValarrayBoolSelectionRejectsASourceSpelledOperandFieldRejected', 'TranslateTest.CoreV2ValarrayIndexedCompoundRejectsALazyRightOperandRejected', 'TranslateTest.CoreV2ValarrayIndexedCompoundRejectsASourceSpelledProxyFieldRejected', 'TranslateTest.CoreV2ValarrayRvalueMaskRejectsAnUnboundedMovedOwnerRejected', 'TranslateTest.CoreV2ValarrayRvalueMaskRejectsASourceSpelledTableFieldRejected']
        extractor = module('extract_valarray_selector_extensions_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_selector_extensions_maintained, selected)
        self.assertEqual(report['selected_count'], 18)
        self.assertEqual(report['original_test_names'], 10008)


    def test_valarray_indexed_owner_assignment_preserves_previous_source(self):
        self.assertEqual(self.valarray_indexed_owner_assignment_maintained + self.valarray_indexed_owner_assignment_suffix,
                         self.valarray_indexed_owner_assignment_registered)
        self.assertEqual(self.adapter.restore_valarray_indexed_owner_assignment_history(
            self.valarray_indexed_owner_assignment_registered, self.valarray_indexed_owner_assignment_suffix),
            self.valarray_indexed_owner_assignment_predecessor)

    def test_valarray_indexed_owner_assignment_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayMutableIndexedOwnerAssignmentKeepsUnselectedTailRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstIndexedOwnerAssignmentReadsLiveAliasedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexedOwnerAssignmentResizesWideValuesAndReturnsOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexedOwnerAssignmentKeepsAssignmentExpressionOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexedOwnerAssignmentRejectsASavedViewRejected', 'TranslateTest.CoreV2ValarrayIndexedOwnerAssignmentRejectsSourceSpelledProxyStorageRejected']
        extractor = module('extract_valarray_indexed_owner_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_indexed_owner_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 10014)


    def test_valarray_typed_slices_preserves_previous_source(self):
        self.assertEqual(self.valarray_typed_slices_maintained + self.valarray_typed_slices_suffix,
                         self.valarray_typed_slices_registered)
        self.assertEqual(self.adapter.restore_valarray_typed_slices_history(
            self.valarray_typed_slices_registered, self.valarray_typed_slices_suffix),
            self.valarray_typed_slices_predecessor)

    def test_valarray_typed_slices_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayWideMutableSliceBuildsIndependentStridedOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolConstSliceMaterializesStridedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideConstSliceRepeatsZeroStrideValueRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolMutableEmptySliceBuildsEmptyOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolSliceFillUpdatesOnlySelectedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideSliceFillEvaluatesTheValueBeforeTheReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolSliceArrayAssignmentPreservesTheUnselectedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideSliceArrayAssignmentKeepsFullWidthRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolSliceMaterializationRejectsStoredSelectorRejected', 'TranslateTest.CoreV2ValarrayWideSliceMaterializationRejectsSourceSpelledLayoutRejected', 'TranslateTest.CoreV2ValarrayBoolSliceWriteRejectsASavedProxyRejected', 'TranslateTest.CoreV2ValarrayWideSliceWriteRejectsSourceSpelledProxyStorageRejected']
        extractor = module('extract_valarray_typed_slices_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_typed_slices_maintained, selected)
        self.assertEqual(report['selected_count'], 12)
        self.assertEqual(report['original_test_names'], 10026)


    def test_valarray_slice_operations_preserves_previous_source(self):
        self.assertEqual(self.valarray_slice_operations_maintained + self.valarray_slice_operations_suffix,
                         self.valarray_slice_operations_registered)
        self.assertEqual(self.adapter.restore_valarray_slice_operations_history(
            self.valarray_slice_operations_registered, self.valarray_slice_operations_suffix),
            self.valarray_slice_operations_predecessor)

    def test_valarray_slice_operations_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayIntConstSliceObservesStridedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideConstSliceObservesDynamicCountAndZeroStrideRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolConstSliceObserversReduceAndHandleEmptyInputRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceIndexReadsTheLiveOwnerAfterIndexEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolMutableSliceOwnerAssignmentWritesTheExistingPrefixRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideConstSliceOwnerAssignmentResizesWithoutTruncationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolConstSliceOwnerAssignmentAcceptsAnEmptySelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideSliceOwnerAssignmentOrdersTheSourceAndTargetRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideSliceCompoundPreservesArithmeticWidthAndUnselectedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideSliceCompoundShiftsRetainTheHighBitsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolSliceCompoundPromotesAndConvertsBackToBoolRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceCompoundEvaluatesTheRightReferenceBeforeTheReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceObserverRejectsASavedProxyRejected', 'TranslateTest.CoreV2ValarrayConstSliceObserverRejectsSourceSpelledStrideRejected', 'TranslateTest.CoreV2ValarrayWideSliceOwnerAssignmentRejectsAStoredSelectorRejected', 'TranslateTest.CoreV2ValarrayBoolSliceOwnerAssignmentRejectsSourceSpelledProxyStorageRejected', 'TranslateTest.CoreV2ValarrayWideSliceCompoundRejectsASavedSelectorRejected', 'TranslateTest.CoreV2ValarrayBoolSliceCompoundRejectsSourceSpelledStridedStorageRejected']
        extractor = module('extract_valarray_slice_operations_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_slice_operations_maintained, selected)
        self.assertEqual(report['selected_count'], 18)
        self.assertEqual(report['original_test_names'], 10044)


    def test_valarray_typed_owner_operations_preserves_previous_source(self):
        self.assertEqual(self.valarray_typed_owner_operations_maintained + self.valarray_typed_owner_operations_suffix,
                         self.valarray_typed_owner_operations_registered)
        self.assertEqual(self.adapter.restore_valarray_typed_owner_operations_history(
            self.valarray_typed_owner_operations_registered, self.valarray_typed_owner_operations_suffix),
            self.valarray_typed_owner_operations_predecessor)

    def test_valarray_typed_owner_operations_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayWideIndirectCompoundUsesTheOrderOfTheIndicesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideMaskCompoundKeepsHighBitsWithATemporaryMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolIndirectCompoundKeepsCppIntegerPromotionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideMaskCompoundSkipsAnEmptySelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideOwnerScalarCompoundRereadsAnAliasedElementRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideOwnerArrayCompoundReadsEachFullWidthOperandRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolOwnerCompoundPromotesScalarAndArrayOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideOwnerCompoundRespectsOperatorAndMemberOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideResizeReplacesSameSizeElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideResizeClearsAndDefaultInitializesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideResizeEvaluatesABoundedCountAndFillOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideResizeThroughAPointerRetainsFullWidthRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideIndirectCompoundRejectsASavedProxyRejected', 'TranslateTest.CoreV2ValarrayBoolIndirectCompoundRejectsSourceSpelledIndexStorageRejected', 'TranslateTest.CoreV2ValarrayBoolOwnerCompoundRejectsSourceSpelledStorageRejected', 'TranslateTest.CoreV2ValarrayWideOwnerCompoundRejectsIndirectMemberDispatchRejected', 'TranslateTest.CoreV2ValarrayWideResizeRejectsAnUnboundedSizeTParameterRejected', 'TranslateTest.CoreV2ValarrayWideResizeRejectsSourceSpelledBodyDependenciesRejected']
        extractor = module('extract_valarray_typed_owner_operations_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_typed_owner_operations_maintained, selected)
        self.assertEqual(report['selected_count'], 18)
        self.assertEqual(report['original_test_names'], 10062)


    def test_valarray_typed_expressions_preserves_previous_source(self):
        self.assertEqual(self.valarray_typed_expressions_maintained + self.valarray_typed_expressions_suffix,
                         self.valarray_typed_expressions_registered)
        self.assertEqual(self.adapter.restore_valarray_typed_expressions_history(
            self.valarray_typed_expressions_registered, self.valarray_typed_expressions_suffix),
            self.valarray_typed_expressions_predecessor)

    def test_valarray_typed_expressions_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayFloatOwnersReduceScalarInitializersRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDoubleCountAndResizeUseAFloatingZeroRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatConstSliceObserversUseTypedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDoubleCompoundPreservesBinary64ValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolShiftsPadBothDirectionsWithFalseRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideShiftsPreserveFullWidthAndClampRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatCircularShiftsNormalizePositiveAndNegativeOffsetsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDoubleShiftPreservesWidePrecisionAndEmptyCircularShiftRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolApplyCallsTheValueOverloadRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideApplyBindsTheOriginalElementReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatApplyPreservesFractionalValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDoubleApplySkipsEmptyInputAndRetainsPrecisionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatNestedBinaryMaterializationRetainsFractionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDoubleBinaryAssignmentAndObservationUseBinary64RunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatPredicateChainsCompareOriginalValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideBinaryAssignmentAndPredicatePreserveHighBitsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatingOwnersRejectLongDoubleStorageRejected', 'TranslateTest.CoreV2ValarrayFloatOwnerRejectsSourceSpelledStorageRejected', 'TranslateTest.CoreV2ValarrayFloatingShiftsRejectLongDoubleStorageRejected', 'TranslateTest.CoreV2ValarrayWideShiftRejectsSourceSpelledOwnerFieldsRejected', 'TranslateTest.CoreV2ValarrayFloatingApplyRejectsLongDoubleStorageRejected', 'TranslateTest.CoreV2ValarrayBoolApplyRejectsSourceSpelledCallbackBodyRejected', 'TranslateTest.CoreV2ValarrayBinaryExpressionRejectsUnsupportedLongDoubleRejected', 'TranslateTest.CoreV2ValarrayBinaryExpressionRejectsSourceSpelledOperandFieldRejected']
        extractor = module('extract_valarray_typed_expressions_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_typed_expressions_maintained, selected)
        self.assertEqual(report['selected_count'], 24)
        self.assertEqual(report['original_test_names'], 10086)


    def test_valarray_unary_expressions_preserves_previous_source(self):
        self.assertEqual(self.valarray_unary_expressions_maintained + self.valarray_unary_expressions_suffix,
                         self.valarray_unary_expressions_registered)
        self.assertEqual(self.adapter.restore_valarray_unary_expressions_history(
            self.valarray_unary_expressions_registered, self.valarray_unary_expressions_suffix),
            self.valarray_unary_expressions_predecessor)

    def test_valarray_unary_expressions_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayFloatUnaryValuesPreserveFractionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideUnaryComplementAssignsAFullWidthOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDoubleNegationUsesFloatingTruthAndBoolOutputRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolUnaryAssignmentRetainsPromotionAndEmptySizeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatUnaryObserversFoldTheTransformedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDoubleUnaryIndexReadsTheResizedReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryBooleanObserversPreserveResultTypeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideUnaryComplementObservesHighBitsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideUnaryRejectsASavedProxyRejected', 'TranslateTest.CoreV2ValarrayFloatingUnaryRejectsLongDoubleStorageRejected', 'TranslateTest.CoreV2ValarrayUnaryObserverRejectsASavedWrapperRejected', 'TranslateTest.CoreV2ValarrayUnaryObserverRejectsSourceSpelledReferenceStorageRejected']
        extractor = module('extract_valarray_unary_expressions_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_unary_expressions_maintained, selected)
        self.assertEqual(report['selected_count'], 12)
        self.assertEqual(report['original_test_names'], 10098)


    def test_valarray_composed_expressions_preserves_previous_source(self):
        self.assertEqual(self.valarray_composed_expressions_maintained + self.valarray_composed_expressions_suffix,
                         self.valarray_composed_expressions_registered)
        self.assertEqual(self.adapter.restore_valarray_composed_expressions_history(
            self.valarray_composed_expressions_registered, self.valarray_composed_expressions_suffix),
            self.valarray_composed_expressions_predecessor)

    def test_valarray_composed_expressions_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayBoolBinaryMaterializationPromotesThenConvertsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolBinaryAssignmentPromotesWidthAndKeepsOwnerSizeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolOwnerCombinesIndependentIntAndFloatPredicatesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolBinaryObserversUseLiveBooleanStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatAbsMaterializesWithBinary32StorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDoubleAbsAssignmentReadsTheAliasedStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatAbsIndexObservesStorageAfterIndexEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDoubleAbsReducesACheckedBinaryExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryCompoundKeepsAnAliasedScalarLiveRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideBinaryCompoundSequencesNativeReceiverAndOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDoubleBinaryCompoundEvaluatesANestedExpressionInPlaceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolBinaryCompoundPromotesAndComparesTypedOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolBinaryRejectsEscapedMixedPredicatesRejected', 'TranslateTest.CoreV2ValarrayBoolBinaryRejectsSourceSpelledScalarReferenceRejected', 'TranslateTest.CoreV2ValarrayFloatAbsRejectsASavedExpressionRejected', 'TranslateTest.CoreV2ValarrayFloatAbsRejectsSourceSpelledBuiltinRejected', 'TranslateTest.CoreV2ValarrayBinaryCompoundRejectsASavedExpressionRejected', 'TranslateTest.CoreV2ValarrayBinaryCompoundRejectsSourceSpelledOperandStorageRejected']
        extractor = module('extract_valarray_composed_expressions_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_composed_expressions_maintained, selected)
        self.assertEqual(report['selected_count'], 18)
        self.assertEqual(report['original_test_names'], 10116)


    def test_valarray_gslice_observers_preserves_previous_source(self):
        self.assertEqual(self.valarray_gslice_observers_maintained + self.valarray_gslice_observers_suffix,
                         self.valarray_gslice_observers_registered)
        self.assertEqual(self.adapter.restore_valarray_gslice_observers_history(
            self.valarray_gslice_observers_registered, self.valarray_gslice_observers_suffix),
            self.valarray_gslice_observers_predecessor)

    def test_valarray_gslice_observers_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarraySliceTemporaryDefaultObserversAreZeroRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceTemporaryObserversPreserve64BitFieldsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceTemporaryObserverEvaluatesEveryConstructorArgumentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceTemporaryKeepsZeroAndDistinctFieldValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceReportsEmptyStartAndExtentsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceReturnsIndependentEmptyOwnersRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceEmptyCopyReleasesNoAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceObserversComposeWithRangeAndOwnerReturnRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceMaterializesAnEmptyConstIntegerOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceMaterializationEvaluatesTheBorrowedOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceMaterializesAnIndependentWideOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceConstResultAllocatesNoElementOrTableRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceObservesEmptyIntegerAndBooleanSelectionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceReductionRetainsFloatingResultTypeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceObserversEvaluateTheOwnerOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceObserversDoNotAllocateAnIndexTableRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceObserverRejectsNamedDescriptorStorageRejected', 'TranslateTest.CoreV2ValarraySliceObserverRejectsASourceSpelledMemberRejected', 'TranslateTest.CoreV2ValarrayDefaultGsliceRejectsNamedStorageRejected', 'TranslateTest.CoreV2ValarrayDefaultGsliceRejectsSourceSpelledIndexMemberRejected', 'TranslateTest.CoreV2ValarrayDefaultGsliceMaterializationRejectsAnEscapedExpressionRejected', 'TranslateTest.CoreV2ValarrayDefaultGsliceMaterializationRejectsSourceSpelledWrapperRejected', 'TranslateTest.CoreV2ValarrayDefaultGsliceObserverRejectsAnEscapedSelectionRejected', 'TranslateTest.CoreV2ValarrayDefaultGsliceObserverRejectsSourceSpelledWrapperFieldRejected']
        extractor = module('extract_valarray_gslice_observers_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_gslice_observers_maintained, selected)
        self.assertEqual(report['selected_count'], 24)
        self.assertEqual(report['original_test_names'], 10140)


    def test_valarray_shaped_gslice_preserves_previous_source(self):
        self.assertEqual(self.valarray_shaped_gslice_maintained + self.valarray_shaped_gslice_suffix,
                         self.valarray_shaped_gslice_registered)
        self.assertEqual(self.adapter.restore_valarray_shaped_gslice_history(
            self.valarray_shaped_gslice_registered, self.valarray_shaped_gslice_suffix),
            self.valarray_shaped_gslice_predecessor)

    def test_valarray_shaped_gslice_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayDefaultGsliceFillKeepsWideAndBooleanStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceWritesSequenceExplicitAndOperatorCallsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceArrayAssignmentAndCompoundEvaluateTheSourceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceWritesDoNotAllocateOrReleaseStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceMutableSelectionDirectlyConstructsAnOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceMutableOwnerAssignmentReturnsTheDestinationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceConstOwnerAssignmentClearsTheOriginalStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceAliasedConstAssignmentReleasesStorageOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceStartObservesATwoDimensionalIndexTableRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceStartIsZeroWhenAnExtentIsZeroRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceStartPreservesTheFullWidthAndSourceEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceStartBuildsAndDestroysTheIndexOwnersInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceSizeCopiesTheOriginalDimensionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceStridePreservesWideValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceZeroExtentRetainsTheDescriptorShapeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceDescriptorRetainsOneResultAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceGathersMultidimensionalIndicesInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceWithAZeroExtentStillEvaluatesTheOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceMaterializesRepeatedBooleanElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceCopiesTheIndexTableBeforeAllocatingElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayDefaultGsliceWriteRejectsAnEscapedMutableProxyRejected', 'TranslateTest.CoreV2ValarrayDefaultGsliceWriteRejectsASourceSpelledProxyFieldRejected', 'TranslateTest.CoreV2ValarrayDefaultGsliceOwnerConstructionRejectsAStoredProxyRejected', 'TranslateTest.CoreV2ValarrayDefaultGsliceOwnerAssignmentRejectsASourceSpelledProxyFieldRejected', 'TranslateTest.CoreV2ValarrayShapedGsliceStartRejectsAnUnprovedExtentRejected', 'TranslateTest.CoreV2ValarrayShapedGsliceStartRejectsASourceSpelledInitializerRejected', 'TranslateTest.CoreV2ValarrayShapedGsliceDescriptorRejectsNamedDescriptorStorageRejected', 'TranslateTest.CoreV2ValarrayShapedGsliceDescriptorRejectsASourceSpelledStrideFieldRejected', 'TranslateTest.CoreV2ValarrayShapedGsliceMaterializationRejectsAnEscapedSelectionRejected', 'TranslateTest.CoreV2ValarrayShapedGsliceMaterializationRejectsASourceSpelledProxyFieldRejected']
        extractor = module('extract_valarray_shaped_gslice_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_shaped_gslice_maintained, selected)
        self.assertEqual(report['selected_count'], 30)
        self.assertEqual(report['original_test_names'], 10170)


    def test_valarray_gslice_operations_and_dimensions_preserves_previous_source(self):
        self.assertEqual(self.valarray_gslice_operations_and_dimensions_maintained + self.valarray_gslice_operations_and_dimensions_suffix,
                         self.valarray_gslice_operations_and_dimensions_registered)
        self.assertEqual(self.adapter.restore_valarray_gslice_operations_and_dimensions_history(
            self.valarray_gslice_operations_and_dimensions_registered, self.valarray_gslice_operations_and_dimensions_suffix),
            self.valarray_gslice_operations_and_dimensions_predecessor)

    def test_valarray_gslice_operations_and_dimensions_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayShapedGsliceFillsTheSelectedBooleanElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceWritesArraysInIndexOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceSequencesBothSpellingsOfWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceMutableProxyMovesItsIndexAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceReducesMultidimensionalIndicesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceSumsFloatingValuesInIndexOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceReducesAZeroExtentWithSourceEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceReductionAllocatesNoResultElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceMaterializesAnOwnerFromAMutableSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceOwnerAssignsAMutableSelectionInPlaceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceConstOwnerAssignmentResizesItsStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceOwnerAssignmentSequencesBothSpellingsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceExplicitZeroRankEvaluatesItsStartRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceFilledDimensionsGatherInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceCountConstructedExtentsRetainZeroDimensionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceFilledStridesRetainSourceEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShapedGsliceRejectsAStoredMutableProxyRejected', 'TranslateTest.CoreV2ValarrayShapedGsliceWriteRejectsASourceSpelledDataFieldRejected', 'TranslateTest.CoreV2ValarrayShapedGsliceReductionRejectsAStoredExpressionRejected', 'TranslateTest.CoreV2ValarrayShapedGsliceReductionRejectsASourceSpelledIndexFieldRejected', 'TranslateTest.CoreV2ValarrayShapedGsliceOwnerRejectsAStoredMutableSelectionRejected', 'TranslateTest.CoreV2ValarrayShapedGsliceOwnerRejectsASourceSpelledTableFieldRejected', 'TranslateTest.CoreV2ValarrayGsliceRejectsDimensionOwnersWithDifferentRanksRejected', 'TranslateTest.CoreV2ValarrayGsliceRejectsAnUnprovedFilledExtentRejected']
        extractor = module('extract_valarray_gslice_operations_and_dimensions_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_gslice_operations_and_dimensions_maintained, selected)
        self.assertEqual(report['selected_count'], 24)
        self.assertEqual(report['original_test_names'], 10194)


    def test_valarray_named_selectors_and_proxies_preserves_previous_source(self):
        self.assertEqual(self.valarray_named_selectors_and_proxies_maintained + self.valarray_named_selectors_and_proxies_suffix,
                         self.valarray_named_selectors_and_proxies_registered)
        self.assertEqual(self.adapter.restore_valarray_named_selectors_and_proxies_history(
            self.valarray_named_selectors_and_proxies_registered, self.valarray_named_selectors_and_proxies_suffix),
            self.valarray_named_selectors_and_proxies_predecessor)

    def test_valarray_named_selectors_and_proxies_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayNamedGsliceSizeCopiesTheShapeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceDefaultConstructionKeepsEmptyFieldsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceObserversCopyIndependentDimensionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceReleasesItsIndexLifetimeAtScopeExitRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceCopyPropagatesStartRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceCopyRetainsEveryDescriptorFieldRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceMoveTransfersAllThreeFieldsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceCopyAllocatesAndMoveTransfersRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceGathersAndReducesConstElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceWritesAndReusesTheSameDescriptorRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceSelectionPreservesReferenceOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceConstWrapperCopiesTheBorrowedTableTwiceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceAssignmentInitializesDefaultFieldsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceCopyAssignmentPreservesTheOriginalRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceMoveAssignmentReleasesOldFieldsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceDescriptorAssignmentPreservesEvaluationOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceCopiesTwoBorrowedDimensionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceCopiesShapeAndMovesTemporaryStridesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceMovesTemporaryShapeAndCopiesStridesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceBorrowedRankZeroDimensionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceProxyCopiesSelectedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceProxyCopiesDisjointSelectionsInOneOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceProxyAssignmentRespectsCallSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceProxyEmptyDestinationPreservesOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSliceObservesStoredSizeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSliceDefaultsAllFieldsToZeroRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSlicePreservesBracedInitializerOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSliceCopyKeepsEveryDescriptorFieldRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSliceMaterializesConstSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSliceWritesTheSelectedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSliceInitializesAnIndependentOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSliceWriteEvaluatesBorrowedDescriptorOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSliceCopyAssignmentReturnsTheDestinationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSliceAssignmentPreservesEvaluationOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSliceMaterializesBoolOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSliceAssignsWideOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedSliceCompoundWritesWideElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceProxyCopiesBoolSelectionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceProxyCopiesFullWidthFromAZeroStrideRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceProxyCopiesDisjointSelectionsOfOneArrayRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceProxyAssignmentPreservesBothCallOrdersRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndirectProxyCopiesDistinctIndexTablesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndirectProxyCopyPreservesCallSequencingRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskProxyCopiesASharedSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskProxyCopyKeepsAnEmptySelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedDefaultGsliceReportsZeroStartRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedGsliceRejectsASourceSpelledIndexFieldRejected', 'TranslateTest.CoreV2ValarrayNamedGsliceCopyRejectsSourceSpelledExtentsRejected', 'TranslateTest.CoreV2ValarrayNamedGsliceRejectsAStoredSelectionWrapperRejected', 'TranslateTest.CoreV2ValarrayNamedGsliceSelectionRejectsASourceSpelledIndexFieldRejected', 'TranslateTest.CoreV2ValarrayNamedGsliceAssignmentRejectsASourceSpelledStrideRejected', 'TranslateTest.CoreV2ValarrayNamedGsliceAssignmentRejectsASourceSpelledIndexTableRejected', 'TranslateTest.CoreV2ValarrayGsliceRejectsUnprovedMutableDimensionStorageRejected', 'TranslateTest.CoreV2ValarrayGsliceRejectsBorrowedDimensionRankMismatchRejected', 'TranslateTest.CoreV2ValarrayGsliceProxyRejectsEscapingAssignmentResultRejected', 'TranslateTest.CoreV2ValarrayGsliceProxyRejectsAStoredRightOperandRejected', 'TranslateTest.CoreV2ValarrayNamedSliceRejectsASourceSpelledSizeFieldRejected', 'TranslateTest.CoreV2ValarrayNamedSliceRejectsASourceSpelledRecordNameRejected', 'TranslateTest.CoreV2ValarrayNamedSliceRejectsUnprovedConstMaterializationSizeRejected', 'TranslateTest.CoreV2ValarrayNamedSliceRejectsUnprovedMutableMaterializationSizeRejected', 'TranslateTest.CoreV2ValarraySliceProxyRejectsEscapingAssignmentResultRejected', 'TranslateTest.CoreV2ValarraySliceProxyRejectsStoredSourceProxyRejected', 'TranslateTest.CoreV2ValarrayMaskProxyRejectsDifferentMaskOwnersRejected', 'TranslateTest.CoreV2ValarrayIndirectProxyRejectsEscapingAssignmentResultRejected']
        extractor = module('extract_valarray_named_selectors_and_proxies_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_named_selectors_and_proxies_maintained, selected)
        self.assertEqual(report['selected_count'], 64)
        self.assertEqual(report['original_test_names'], 10252)


    def test_valarray_explicit_proxy_write_preserves_previous_source(self):
        self.assertEqual(self.valarray_explicit_proxy_write_maintained + self.valarray_explicit_proxy_write_suffix,
                         self.valarray_explicit_proxy_write_registered)
        self.assertEqual(self.adapter.restore_valarray_explicit_proxy_write_history(
            self.valarray_explicit_proxy_write_registered, self.valarray_explicit_proxy_write_suffix),
            self.valarray_explicit_proxy_write_predecessor)

    def test_valarray_explicit_proxy_write_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarraySliceExplicitFillEvaluatesTheReceiverFirstRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceExplicitCompoundPreservesWideElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskExplicitAssignmentCapturesTheSelectionFirstRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndirectExplicitCompoundKeepsMovedIndexOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceExplicitWriteRejectsASavedProxyRejected', 'TranslateTest.CoreV2ValarrayIndexedExplicitWriteRejectsASavedProxyRejected']
        extractor = module('extract_valarray_explicit_proxy_write_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_explicit_proxy_write_maintained, selected)
        self.assertEqual(report['selected_count'], 6)
        self.assertEqual(report['original_test_names'], 10258)


    def test_valarray_selection_binary_rhs_preserves_previous_source(self):
        self.assertEqual(self.valarray_selection_binary_rhs_maintained + self.valarray_selection_binary_rhs_suffix,
                         self.valarray_selection_binary_rhs_registered)
        self.assertEqual(self.adapter.restore_valarray_selection_binary_rhs_history(
            self.valarray_selection_binary_rhs_registered, self.valarray_selection_binary_rhs_suffix),
            self.valarray_selection_binary_rhs_predecessor)

    def test_valarray_selection_binary_rhs_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarraySliceAssignsAnImmediateWideExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskCompoundsAnImmediateExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndirectExpressionAssignmentPreservesEvaluationOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceWritesAnImmediateFloatingExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceWritesANestedExpressionInIndexOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceCompoundsAnExpressionInExplicitCallOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayEmptyGsliceEvaluatesExpressionAndReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexedCompoundAppliesAnImmediateBinaryExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceExpressionWriteRejectsAStoredInputRejected', 'TranslateTest.CoreV2ValarrayIndexedExpressionWriteRejectsAStoredProxyRejected', 'TranslateTest.CoreV2ValarrayGsliceExpressionWriteRejectsAStoredInputRejected']
        extractor = module('extract_valarray_selection_binary_rhs_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_selection_binary_rhs_maintained, selected)
        self.assertEqual(report['selected_count'], 11)
        self.assertEqual(report['original_test_names'], 10268)


    def test_valarray_unary_and_const_slice_compound_preserves_previous_source(self):
        self.assertEqual(self.valarray_unary_and_const_slice_compound_maintained + self.valarray_unary_and_const_slice_compound_suffix,
                         self.valarray_unary_and_const_slice_compound_registered)
        self.assertEqual(self.adapter.restore_valarray_unary_and_const_slice_compound_history(
            self.valarray_unary_and_const_slice_compound_registered, self.valarray_unary_and_const_slice_compound_suffix),
            self.valarray_unary_and_const_slice_compound_predecessor)

    def test_valarray_unary_and_const_slice_compound_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarraySliceAssignsAnImmediateUnaryExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceCompoundUsesAnImmediateUnaryExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideIndirectAssignmentPreservesUnaryComplementRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskAssignmentUsesTheBooleanResultOfFloatingNotRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExplicitGsliceUnaryCompoundEvaluatesTheReceiverFirstRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayEmptyGsliceEvaluatesTheUnaryOperandBeforeTheReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayOwnerCompoundsAnImmediateConstSliceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideSliceCompoundKeepsTheOwnerAddressRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayOwnerCompoundReadsALiveAliasedSliceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceCompoundPreservesExplicitCallOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryProxyAssignmentRejectsASavedExpressionRejected', 'TranslateTest.CoreV2ValarrayUnaryProxyAssignmentRejectsSourceSpelledUnaryStorageRejected', 'TranslateTest.CoreV2ValarrayOwnerCompoundRejectsAStoredConstSliceRejected']
        extractor = module('extract_valarray_unary_and_const_slice_compound_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_unary_and_const_slice_compound_maintained, selected)
        self.assertEqual(report['selected_count'], 13)
        self.assertEqual(report['original_test_names'], 10278)


    def test_valarray_selection_const_slice_rhs_preserves_previous_source(self):
        self.assertEqual(self.valarray_selection_const_slice_rhs_maintained + self.valarray_selection_const_slice_rhs_suffix,
                         self.valarray_selection_const_slice_rhs_registered)
        self.assertEqual(self.adapter.restore_valarray_selection_const_slice_rhs_history(
            self.valarray_selection_const_slice_rhs_registered, self.valarray_selection_const_slice_rhs_suffix),
            self.valarray_selection_const_slice_rhs_predecessor)

    def test_valarray_selection_const_slice_rhs_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarraySliceAssignsAConstWideSliceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceCompoundsAConstFloatingSliceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskAssignsAConstBooleanSliceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndirectConstSlicePreservesExplicitAndInfixOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayEmptySelectionStillEvaluatesTheConstSliceSourceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySelectionRejectsASavedConstSliceRejected', 'TranslateTest.CoreV2ValarraySelectionRejectsSourceSpelledConstSliceStorageRejected']
        extractor = module('extract_valarray_selection_const_slice_rhs_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_selection_const_slice_rhs_maintained, selected)
        self.assertEqual(report['selected_count'], 7)
        self.assertEqual(report['original_test_names'], 10285)


    def test_valarray_selection_const_indexed_rhs_preserves_previous_source(self):
        self.assertEqual(self.valarray_selection_const_indexed_rhs_maintained + self.valarray_selection_const_indexed_rhs_suffix,
                         self.valarray_selection_const_indexed_rhs_registered)
        self.assertEqual(self.adapter.restore_valarray_selection_const_indexed_rhs_history(
            self.valarray_selection_const_indexed_rhs_registered, self.valarray_selection_const_indexed_rhs_suffix),
            self.valarray_selection_const_indexed_rhs_predecessor)

    def test_valarray_selection_const_indexed_rhs_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarraySliceAssignsAConstMaskExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskAssignsAConstIndirectExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayGsliceCompoundsAConstTemporaryIndirectExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndirectAssignsAConstNamedGsliceExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskCompoundsAConstTemporaryGsliceExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstIndexExpressionCopiesTheSelectorInCppOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayEmptyConstGsliceRetainsProxyOperandEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySelectionRejectsASavedConstIndexExpressionRejected', 'TranslateTest.CoreV2ValarraySelectionRejectsSourceSpelledConstIndexStorageRejected']
        extractor = module('extract_valarray_selection_const_indexed_rhs_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_selection_const_indexed_rhs_maintained, selected)
        self.assertEqual(report['selected_count'], 9)
        self.assertEqual(report['original_test_names'], 10294)


    def test_valarray_owner_const_indexed_compound_preserves_previous_source(self):
        self.assertEqual(self.valarray_owner_const_indexed_compound_maintained + self.valarray_owner_const_indexed_compound_suffix,
                         self.valarray_owner_const_indexed_compound_registered)
        self.assertEqual(self.adapter.restore_valarray_owner_const_indexed_compound_history(
            self.valarray_owner_const_indexed_compound_registered, self.valarray_owner_const_indexed_compound_suffix),
            self.valarray_owner_const_indexed_compound_predecessor)

    def test_valarray_owner_const_indexed_compound_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayOwnerCompoundsAConstFloatingMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayOwnerCompoundReadsALiveAliasedIndirectSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayOwnerCompoundsAConstWideNamedGsliceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayOwnerCompoundsAConstTemporaryGsliceInTableOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayOwnerConstIndexCompoundKeepsCppOperandEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayEmptyOwnerCompoundEvaluatesTheConstDefaultGsliceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayOwnerCompoundRejectsASavedConstIndexExpressionRejected', 'TranslateTest.CoreV2ValarrayOwnerCompoundRejectsSourceSpelledConstIndexStorageRejected']
        extractor = module('extract_valarray_owner_const_indexed_compound_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_owner_const_indexed_compound_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10302)


    def test_valarray_floating_math_preserves_previous_source(self):
        self.assertEqual(self.valarray_floating_math_maintained + self.valarray_floating_math_suffix,
                         self.valarray_floating_math_registered)
        self.assertEqual(self.adapter.restore_valarray_floating_math_history(
            self.valarray_floating_math_registered, self.valarray_floating_math_suffix),
            self.valarray_floating_math_predecessor)

    def test_valarray_floating_math_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarraySqrtMaterializesFloatAndPreservesNegativeZeroRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySqrtOfABinaryExpressionReadsElementsInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayLogReducesCheckedDoubleResultsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpWritesThroughAnAliasedOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTanObservesABinaryExpressionWithSourceEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatingMathRejectsAStoredWrapperRejected', 'TranslateTest.CoreV2ValarrayFloatingMathRejectsSourceSpelledFunctorRejected', 'TranslateTest.CoreV2ValarrayFloatingMathRejectsARedeclaredScalarRootRejected']
        extractor = module('extract_valarray_floating_math_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_floating_math_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10310)


    def test_valarray_math_and_unary_writes_preserves_previous_source(self):
        self.assertEqual(self.valarray_math_and_unary_writes_maintained + self.valarray_math_and_unary_writes_suffix,
                         self.valarray_math_and_unary_writes_registered)
        self.assertEqual(self.adapter.restore_valarray_math_and_unary_writes_history(
            self.valarray_math_and_unary_writes_registered, self.valarray_math_and_unary_writes_suffix),
            self.valarray_math_and_unary_writes_predecessor)

    def test_valarray_math_and_unary_writes_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayOwnerCompoundAppliesBuiltInUnaryMinusRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayOwnerCompoundAppliesPromotedUnaryTruthValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayOwnerCompoundUsesTheCheckedSqrtAndKeepsStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayOwnerCompoundAppliesMagnitudeToAnImmediateBinaryExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySelectionWritesMathFromAFullExpressionOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskCompoundsCheckedMathOfAnImmediateBinarySourceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathWriteRejectsAStoredRightExpressionRejected', 'TranslateTest.CoreV2ValarrayMathCompoundRejectsASourceRedeclaredScalarRejected']
        extractor = module('extract_valarray_math_and_unary_writes_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_math_and_unary_writes_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10318)


    def test_valarray_unary_math_suite_preserves_previous_source(self):
        self.assertEqual(self.valarray_unary_math_suite_maintained + self.valarray_unary_math_suite_suffix,
                         self.valarray_unary_math_suite_registered)
        self.assertEqual(self.adapter.restore_valarray_unary_math_suite_history(
            self.valarray_unary_math_suite_registered, self.valarray_unary_math_suite_suffix),
            self.valarray_unary_math_suite_predecessor)

    def test_valarray_unary_math_suite_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayInverseTrigonometricDoubleObservationsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayInverseTrigonometricFloatWritesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySinesAndCosinesPreserveBinarySourceAndElementWidthRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayHyperbolicDoubleObservationsIncludeNegativeZeroRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayHyperbolicFloatWritesViaCheckedSelectionsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayLog10KeepsFloatAndDoubleResultsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryMathRejectsARedeclaredScalarLog10Rejected', 'TranslateTest.CoreV2ValarrayUnaryMathRejectsASourceSpelledTrigonometricFunctorRejected']
        extractor = module('extract_valarray_unary_math_suite_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_unary_math_suite_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10326)


    def test_valarray_binary_math_preserves_previous_source(self):
        self.assertEqual(self.valarray_binary_math_maintained + self.valarray_binary_math_suffix,
                         self.valarray_binary_math_registered)
        self.assertEqual(self.adapter.restore_valarray_binary_math_history(
            self.valarray_binary_math_registered, self.valarray_binary_math_suffix),
            self.valarray_binary_math_predecessor)

    def test_valarray_binary_math_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayPowMaterializesFloatArrayPairsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPowBorrowsAScalarBaseForNestedObservationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPowerAndSquareRootComposeInCompoundWritesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAtan2PreservesArgumentOrderAndQuadrantsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAtan2WritesFromAScalarAndCheckedFloatOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryMathKeepsBothCheckedScalarDependenciesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryMathRejectsARedeclaredScalarAtan2Rejected', 'TranslateTest.CoreV2ValarrayBinaryMathRejectsASourceSpelledPowFunctorRejected']
        extractor = module('extract_valarray_binary_math_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_binary_math_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10334)


    def test_valarray_integral_unary_math_preserves_previous_source(self):
        self.assertEqual(self.valarray_integral_unary_math_maintained + self.valarray_integral_unary_math_suffix,
                         self.valarray_integral_unary_math_registered)
        self.assertEqual(self.adapter.restore_valarray_integral_unary_math_history(
            self.valarray_integral_unary_math_registered, self.valarray_integral_unary_math_suffix),
            self.valarray_integral_unary_math_predecessor)

    def test_valarray_integral_unary_math_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayIntegralSquareRootConvertsEachResultToIntRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIntegralTangentTruncatesTowardZeroRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIntegralMathCompoundsAnImmediateBinaryExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolUnaryMathConvertsByTruthRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySizeElementsUseFullWidthUnaryConversionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIntegralUnaryMathWritesAMaskedSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIntegralMathRejectsASourceSpelledFunctorRejected', 'TranslateTest.CoreV2ValarrayIntegralMathRejectsAStoredExpressionRejected']
        extractor = module('extract_valarray_integral_unary_math_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_integral_unary_math_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10342)


    def test_valarray_integral_binary_math_preserves_previous_source(self):
        self.assertEqual(self.valarray_integral_binary_math_maintained + self.valarray_integral_binary_math_suffix,
                         self.valarray_integral_binary_math_registered)
        self.assertEqual(self.adapter.restore_valarray_integral_binary_math_history(
            self.valarray_integral_binary_math_registered, self.valarray_integral_binary_math_suffix),
            self.valarray_integral_binary_math_predecessor)

    def test_valarray_integral_binary_math_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayIntegerPowConvertsTheResultAfterEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIntegerAtan2PreservesQuadrantBeforeConversionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIntegerPowWritesAMaskedSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolBinaryMathConvertsByTruthRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySizePowRetainsAWideResultRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIntegerPowBorrowsAScalarBaseRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIntegerBinaryMathRejectsASourceSpelledFunctorRejected', 'TranslateTest.CoreV2ValarrayIntegerBinaryMathRejectsAStoredExpressionRejected']
        extractor = module('extract_valarray_integral_binary_math_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_integral_binary_math_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10350)


    def test_valarray_nested_unary_math_preserves_previous_source(self):
        self.assertEqual(self.valarray_nested_unary_math_maintained + self.valarray_nested_unary_math_suffix,
                         self.valarray_nested_unary_math_registered)
        self.assertEqual(self.adapter.restore_valarray_nested_unary_math_history(
            self.valarray_nested_unary_math_registered, self.valarray_nested_unary_math_suffix),
            self.valarray_nested_unary_math_predecessor)

    def test_valarray_nested_unary_math_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayNestedUnaryFloatMathMaterializesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedUnaryDoubleMathObservesElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedUnaryIntegralMathConvertsBetweenOperationsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedUnaryMathWrapsABinaryOwnerUpdateRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedUnaryMathWritesAMaskedSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedUnaryMathSizeKeepsEvaluationLazyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedUnaryMathRejectsASourceSpelledInnerFunctorRejected', 'TranslateTest.CoreV2ValarrayNestedUnaryMathRejectsAStoredInnerProxyRejected']
        extractor = module('extract_valarray_nested_unary_math_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_nested_unary_math_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10358)


    def test_valarray_math_operands_in_binary_preserves_previous_source(self):
        self.assertEqual(self.valarray_math_operands_in_binary_maintained + self.valarray_math_operands_in_binary_suffix,
                         self.valarray_math_operands_in_binary_registered)
        self.assertEqual(self.adapter.restore_valarray_math_operands_in_binary_history(
            self.valarray_math_operands_in_binary_registered, self.valarray_math_operands_in_binary_suffix),
            self.valarray_math_operands_in_binary_predecessor)

    def test_valarray_math_operands_in_binary_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayBinaryOperationConsumesTwoCheckedMathOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPowConsumesAnIntegerSquareRootExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAtan2CompoundWriteConsumesMathOnTheRightRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPredicateComparesFloatMathWithACheckedOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceCompoundWriteConsumesAMathBinaryExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathMixesThreeImmediateOperatorsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryMathRejectsASourceSpelledUnaryOperandRejected', 'TranslateTest.CoreV2ValarrayBinaryMathRejectsAStoredUnaryOperandRejected']
        extractor = module('extract_valarray_math_operands_in_binary_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_math_operands_in_binary_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10366)


    def test_valarray_boolean_abs_preserves_previous_source(self):
        self.assertEqual(self.valarray_boolean_abs_maintained + self.valarray_boolean_abs_suffix,
                         self.valarray_boolean_abs_registered)
        self.assertEqual(self.adapter.restore_valarray_boolean_abs_history(
            self.valarray_boolean_abs_registered, self.valarray_boolean_abs_suffix),
            self.valarray_boolean_abs_predecessor)

    def test_valarray_boolean_abs_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayBoolAbsMaterializesEachTruthValueRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolAbsObservesCurrentInputValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolAbsNestsUnderCheckedUnaryMathRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolAbsAssignsAMaskSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolAbsIsACheckedBinaryOperandRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolAbsAssignmentResizesToEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBoolAbsRejectsASourceSpelledFunctorRejected', 'TranslateTest.CoreV2ValarrayBoolAbsRejectsAStoredProxyRejected']
        extractor = module('extract_valarray_boolean_abs_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_boolean_abs_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10374)


    def test_valarray_operator_operands_in_binary_preserves_previous_source(self):
        self.assertEqual(self.valarray_operator_operands_in_binary_maintained + self.valarray_operator_operands_in_binary_suffix,
                         self.valarray_operator_operands_in_binary_registered)
        self.assertEqual(self.adapter.restore_valarray_operator_operands_in_binary_history(
            self.valarray_operator_operands_in_binary_registered, self.valarray_operator_operands_in_binary_suffix),
            self.valarray_operator_operands_in_binary_predecessor)

    def test_valarray_operator_operands_in_binary_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayBinaryReadsImmediateNegationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryReadsImmediateBitwiseComplementRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryUsesLogicalNegationResultTypeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryScalarBeforeImmediateUnaryPlusRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPowReadsImmediateNegationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskedWriteComposesImmediateNegationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryRejectsSourceSpelledUnaryFunctorRejected', 'TranslateTest.CoreV2ValarrayBinaryRejectsStoredUnaryOperandRejected']
        extractor = module('extract_valarray_operator_operands_in_binary_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_operator_operands_in_binary_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10382)


    def test_valarray_math_over_operator_preserves_previous_source(self):
        self.assertEqual(self.valarray_math_over_operator_maintained + self.valarray_math_over_operator_suffix,
                         self.valarray_math_over_operator_registered)
        self.assertEqual(self.adapter.restore_valarray_math_over_operator_history(
            self.valarray_math_over_operator_registered, self.valarray_math_over_operator_suffix),
            self.valarray_math_over_operator_predecessor)

    def test_valarray_math_over_operator_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayAbsConsumesImmediateOwnerNegationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySqrtConsumesImmediateFloatNegationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBooleanAbsConsumesImmediateLogicalNegationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathOverUnarySizeDoesNotReadElementRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathOverUnaryWritesMaskedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedMathOverUnaryFeedsBinaryExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathRejectsSourceSpelledUnaryOperandRejected', 'TranslateTest.CoreV2ValarrayMathRejectsStoredUnaryOperandRejected']
        extractor = module('extract_valarray_math_over_operator_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_math_over_operator_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10390)


    def test_valarray_temporary_unary_receiver_preserves_previous_source(self):
        self.assertEqual(self.valarray_temporary_unary_receiver_maintained + self.valarray_temporary_unary_receiver_suffix,
                         self.valarray_temporary_unary_receiver_registered)
        self.assertEqual(self.adapter.restore_valarray_temporary_unary_receiver_history(
            self.valarray_temporary_unary_receiver_registered, self.valarray_temporary_unary_receiver_suffix),
            self.valarray_temporary_unary_receiver_predecessor)

    def test_valarray_temporary_unary_receiver_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayUnaryNegatesAnImmediateTemporaryOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryObserverCapturesReturnedOwnerOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnarySizeObservesAReturnedTemporaryOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathOverUnaryUsesTemporaryOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryUsesUnaryOnTemporaryOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySelectionWriteConsumesUnaryTemporaryOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayRejectsStoredUnaryProxyAfterTemporaryOwnerRejected', 'TranslateTest.CoreV2ValarrayRejectsSourceSpelledUnaryOnTemporaryOwnerRejected']
        extractor = module('extract_valarray_temporary_unary_receiver_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_temporary_unary_receiver_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10398)


    def test_valarray_unary_proxy_composition_preserves_previous_source(self):
        self.assertEqual(self.valarray_unary_proxy_composition_maintained + self.valarray_unary_proxy_composition_suffix,
                         self.valarray_unary_proxy_composition_registered)
        self.assertEqual(self.adapter.restore_valarray_unary_proxy_composition_history(
            self.valarray_unary_proxy_composition_registered, self.valarray_unary_proxy_composition_suffix),
            self.valarray_unary_proxy_composition_predecessor)

    def test_valarray_unary_proxy_composition_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayNegatesABinaryExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayLogicalNotOfBinaryExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryReadsComposedBitwiseUnaryRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryPlusReducesNamedMathRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryOverBinarySizeDoesNotReadElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySelectionWriteReadsComposedUnaryRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayRejectsUnaryOnAStoredExpressionProxyRejected', 'TranslateTest.CoreV2ValarrayRejectsSourceSpelledUnaryProxyFunctorRejected']
        extractor = module('extract_valarray_unary_proxy_composition_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_unary_proxy_composition_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10406)


    def test_valarray_composed_lazy_size_preserves_previous_source(self):
        self.assertEqual(self.valarray_composed_lazy_size_maintained + self.valarray_composed_lazy_size_suffix,
                         self.valarray_composed_lazy_size_registered)
        self.assertEqual(self.adapter.restore_valarray_composed_lazy_size_history(
            self.valarray_composed_lazy_size_registered, self.valarray_composed_lazy_size_suffix),
            self.valarray_composed_lazy_size_predecessor)

    def test_valarray_composed_lazy_size_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarraySizeReadsUnaryOverSquareRootRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySizeReadsScalarLeftPowExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySizeReadsMathOverABinaryCompositionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComposedSizeKeepsOperandEvaluationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySizeOfAtan2KeepsTemporaryOwnersRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComposedMathReductionStillReadsElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayRejectsSizeAfterStoringMathProxyRejected', 'TranslateTest.CoreV2ValarrayRejectsSizeThroughSourceSpelledSqrtFunctorRejected']
        extractor = module('extract_valarray_composed_lazy_size_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_composed_lazy_size_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10414)


    def test_valarray_signed_wide_storage_preserves_previous_source(self):
        self.assertEqual(self.valarray_signed_wide_storage_maintained + self.valarray_signed_wide_storage_suffix,
                         self.valarray_signed_wide_storage_registered)
        self.assertEqual(self.adapter.restore_valarray_signed_wide_storage_history(
            self.valarray_signed_wide_storage_registered, self.valarray_signed_wide_storage_suffix),
            self.valarray_signed_wide_storage_predecessor)

    def test_valarray_signed_wide_storage_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayWideListInitializationPreservesBitsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideFillAndResizePreserveElementTypeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWidePointerConstructionAndCopyOwnTheirElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideCompoundAssignmentPreservesSignedWidthRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideAssignsAStridedSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideReductionsPreserveLargeSignedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayRejectsUnsupportedNarrowOwnerRejected', 'TranslateTest.CoreV2ValarrayWideRejectsSourceSpelledStorageFieldRejected']
        extractor = module('extract_valarray_signed_wide_storage_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_signed_wide_storage_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10422)


    def test_valarray_signed_wide_abs_preserves_previous_source(self):
        self.assertEqual(self.valarray_signed_wide_abs_maintained + self.valarray_signed_wide_abs_suffix,
                         self.valarray_signed_wide_abs_registered)
        self.assertEqual(self.adapter.restore_valarray_signed_wide_abs_history(
            self.valarray_signed_wide_abs_registered, self.valarray_signed_wide_abs_suffix),
            self.valarray_signed_wide_abs_predecessor)

    def test_valarray_signed_wide_abs_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayWideAbsMaterializesRepresentableMagnitudesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideAbsReducesWithoutNarrowingRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideAbsIndexesAnImmediateBinaryExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideAbsAssignsAMaskSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideAbsSizeDoesNotEvaluateElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideAbsAssignsThroughItsOwnStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWideAbsRejectsAStoredProxyRejected', 'TranslateTest.CoreV2ValarrayWideAbsRejectsASourceSpelledBuiltinRejected']
        extractor = module('extract_valarray_signed_wide_abs_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_signed_wide_abs_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10430)


    def test_valarray_unsigned_wide_storage_preserves_previous_source(self):
        self.assertEqual(self.valarray_unsigned_wide_storage_maintained + self.valarray_unsigned_wide_storage_suffix,
                         self.valarray_unsigned_wide_storage_registered)
        self.assertEqual(self.adapter.restore_valarray_unsigned_wide_storage_history(
            self.valarray_unsigned_wide_storage_registered, self.valarray_unsigned_wide_storage_suffix),
            self.valarray_unsigned_wide_storage_predecessor)

    def test_valarray_unsigned_wide_storage_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayUnsignedWideListPreservesTheHighBitRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedWidePointerAndCopyUseIndependentOwnersRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedWideCompoundAdditionWrapsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedWideShiftsOwnTheirResultsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedWideMinMaxAndSumUseUnsignedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedWideMaskedWriteWithLazyNegationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayRejectsUnsupportedUnsignedNarrowOwnerRejected', 'TranslateTest.CoreV2ValarrayUnsignedWideRejectsSourceSpelledEndFieldRejected']
        extractor = module('extract_valarray_unsigned_wide_storage_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_unsigned_wide_storage_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10438)


    def test_valarray_ptrdiff_storage_preserves_previous_source(self):
        self.assertEqual(self.valarray_ptrdiff_storage_maintained + self.valarray_ptrdiff_storage_suffix,
                         self.valarray_ptrdiff_storage_registered)
        self.assertEqual(self.adapter.restore_valarray_ptrdiff_storage_history(
            self.valarray_ptrdiff_storage_registered, self.valarray_ptrdiff_storage_suffix),
            self.valarray_ptrdiff_storage_predecessor)

    def test_valarray_ptrdiff_storage_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayPtrdiffCopyAndReductionsRetainSignedWidthRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPtrdiffAbsoluteValuesRetainLargeBitsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPtrdiffAbsoluteValuesCanObserveAnImmediateBinaryExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPtrdiffAbsWritesAStridedSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPtrdiffAbsoluteSizeRemainsLazyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPtrdiffAbsCanReadAndReplaceItsOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPtrdiffAbsRejectsAStoredProxyRejected', 'TranslateTest.CoreV2ValarrayPtrdiffAbsRejectsASourceSpelledFunctorRejected']
        extractor = module('extract_valarray_ptrdiff_storage_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_ptrdiff_storage_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10446)


    def test_valarray_unsigned_int_preserves_previous_source(self):
        self.assertEqual(self.valarray_unsigned_int_maintained + self.valarray_unsigned_int_suffix,
                         self.valarray_unsigned_int_registered)
        self.assertEqual(self.adapter.restore_valarray_unsigned_int_history(
            self.valarray_unsigned_int_registered, self.valarray_unsigned_int_suffix),
            self.valarray_unsigned_int_predecessor)

    def test_valarray_unsigned_int_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayUnsignedIntCopyAndReduceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedIntBinaryRhsWrapsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedIntMaskedNegationWrapsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedIntPointerAndShiftPreserveBitsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedIntApplyKeepsResultTypeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedIntSliceCompoundFollowsStrideRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedIntRejectsAStoredBinaryExpressionRejected', 'TranslateTest.CoreV2ValarrayUnsignedIntRejectsASourceSpelledEndFieldRejected']
        extractor = module('extract_valarray_unsigned_int_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_unsigned_int_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10454)


    def test_valarray_byte_integer_promotions_preserves_previous_source(self):
        self.assertEqual(self.valarray_byte_integer_promotions_maintained + self.valarray_byte_integer_promotions_suffix,
                         self.valarray_byte_integer_promotions_registered)
        self.assertEqual(self.adapter.restore_valarray_byte_integer_promotions_history(
            self.valarray_byte_integer_promotions_registered, self.valarray_byte_integer_promotions_suffix),
            self.valarray_byte_integer_promotions_predecessor)

    def test_valarray_byte_integer_promotions_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarraySignedCharCopyAndReduceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySignedCharSliceCompoundNarrowsResultRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedCharAdditionAndShiftNarrowResultsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedCharUnaryComplementNarrowsResultRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySignedCharMaskedNegationPreservesSignRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedCharReductionsUseTheElementTypeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySignedCharRejectsAStoredUnaryExpressionRejected', 'TranslateTest.CoreV2ValarrayUnsignedCharRejectsASourceSpelledEndFieldRejected']
        extractor = module('extract_valarray_byte_integer_promotions_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_byte_integer_promotions_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10462)


    def test_valarray_short_integers_preserves_previous_source(self):
        self.assertEqual(self.valarray_short_integers_maintained + self.valarray_short_integers_suffix,
                         self.valarray_short_integers_registered)
        self.assertEqual(self.adapter.restore_valarray_short_integers_history(
            self.valarray_short_integers_registered, self.valarray_short_integers_suffix),
            self.valarray_short_integers_predecessor)

    def test_valarray_short_integers_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayShortCopyAndReduceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShortSliceCompoundKeepsSignedDivisionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedShortAdditionAndShiftNarrowResultsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedShortComplementNarrowsResultRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShortMaskedNegationPreservesSignRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedShortReductionsUseTheElementTypeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShortRejectsAStoredUnaryExpressionRejected', 'TranslateTest.CoreV2ValarrayUnsignedShortRejectsASourceSpelledEndFieldRejected']
        extractor = module('extract_valarray_short_integers_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_short_integers_maintained, selected)
        promoted = ['TranslateTest.CoreV2ValarrayReadsSignedShortOwner', 'TranslateTest.CoreV2ValarrayReadsUnsignedShortOwner']
        _, promoted_report = extractor.extract(self.valarray_short_integers_maintained, promoted)
        self.assertEqual(promoted_report['selected_count'], len(promoted))
        self.assertFalse(promoted_report['selected_bodies_modified'])
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10470)


    def test_valarray_plain_char_preserves_previous_source(self):
        self.assertEqual(self.valarray_plain_char_maintained + self.valarray_plain_char_suffix,
                         self.valarray_plain_char_registered)
        self.assertEqual(self.adapter.restore_valarray_plain_char_history(
            self.valarray_plain_char_registered, self.valarray_plain_char_suffix),
            self.valarray_plain_char_predecessor)

    def test_valarray_plain_char_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayPlainCharCopyPreservesTargetSignednessRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPlainCharReductionsFollowTargetSignednessRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPlainCharAdditionAndShiftPromoteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPlainCharApplyConvertsToCharRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPlainCharSliceCompoundFollowsStrideRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPlainCharMaskStoresPromotedComplementRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPlainCharRejectsAStoredUnaryExpressionRejected', 'TranslateTest.CoreV2ValarrayPlainCharRejectsASourceSpelledEndFieldRejected']
        extractor = module('extract_valarray_plain_char_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_plain_char_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10478)


    def test_valarray_verified_masks_preserves_previous_source(self):
        self.assertEqual(self.valarray_verified_masks_maintained + self.valarray_verified_masks_suffix,
                         self.valarray_verified_masks_registered)
        self.assertEqual(self.adapter.restore_valarray_verified_masks_history(
            self.valarray_verified_masks_registered, self.valarray_verified_masks_suffix),
            self.valarray_verified_masks_predecessor)

    def test_valarray_verified_masks_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayChar16CopyRetainsCodeUnitAndReductionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayChar16BinaryArithmeticPromotesAndNarrowsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayChar16ApplyAndMaskNarrowToCodeUnitRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayChar32ReductionPreservesHighBitRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayChar32SliceCompoundWrapsInUnsignedTypeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayChar32ComplementAndShiftPreserveWidthRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWcharCopyKeepsTargetSignednessRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWcharShiftExpressionNarrowsToTargetWidthRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWcharBinaryAndCompoundRetainElementTypeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWcharApplyMaterializesBeforeMaskWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWcharSliceCompoundPreservesSkippedSlotsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayWcharMemberShiftPreservesSignedValueRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayLongCopyAndReductionPreserveSignedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayLongAbsMaterializesTheExactLongOverloadRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayLongComparisonAndSliceUseSignedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedLongAdditionWrapsAtTargetWidthRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedLongShiftsRetainTheTargetHighBitRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedLongApplyAndMaskNarrowAtTargetWidthRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySignedByteAbsPromotesThenNarrowsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySignedShortAbsSelfAssignmentIsElementwiseRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedByteAbsPreservesTheHighBitRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnsignedShortAbsFeedsASelectedWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayPlainCharAbsFollowsTargetSignednessRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayChar16AbsUsesThePromotedIntCallRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceScalarLeftKeepsTheSelectionSizeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBinaryOperandsKeepIndependentStridesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceFeedsAComposedUnaryReductionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayConstSliceFeedsBinaryMathRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySelectionCompoundWriteReadsAConstSliceExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayEmptySliceExpressionSizeKeepsConstructionEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySqrtMaterializesAConstFloatSliceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayAbsOfAConstSliceResizesAnAssignmentTargetRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathComposesAndReducesAConstSliceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathOnAConstSliceRetainsCaptureAndSubscriptRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathOnAConstSliceFeedsASelectionCompoundWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathSizeOfAnEmptyConstSliceKeepsEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceMaterializesPartOfAnArithmeticExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceReducesPartOfAMathExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySlicedExpressionFeedsAnOuterBinaryOperationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySlicedExpressionFeedsASelectedWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarraySliceOfASliceAppliesBothIndexMappingsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayEmptySliceOfAnExpressionPreservesCaptureOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExplicitSliceMaterializesAnArithmeticExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExplicitSliceReducesMathWithANamedDescriptorRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExplicitSliceReducesConstStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExplicitSliceAssignsWithTwoExplicitSubscriptsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExplicitSliceComposesWithBracketSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExplicitEmptySliceEvaluatesTheReceiverFirstRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionCshiftMaterializesARotationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionCshiftIndexesANegativeMathRotationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionCshiftComposesWithBinaryArithmeticRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionCshiftComposesWithASliceAndAnotherRotationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionCshiftFeedsASelectedWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionCshiftSizePreservesCaptureOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionShiftPadsTheTailRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionShiftPadsTheHeadRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionShiftHandlesTheSmallestIntOffsetRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionShiftComposesWithCircularShiftRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionShiftFeedsASelectedWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionShiftPadsPredicateResultsWithFalseRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionApplyMaterializesValueCallbackResultsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionApplyReducesConstReferenceCallbackResultsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionApplySizeCapturesWithoutRunningTheCallbackRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionApplyFollowsACircularShiftRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionApplyFeedsASelectedWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionApplyChainsReferenceAndValueCallbacksRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndirectMaterializesReorderedAndDuplicateIndicesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndirectReducesAFloatingExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndirectKeepsACopyDuringCallbacksRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndirectEmptyTableOnlyAsksForSizeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndirectExplicitSubscriptWithTemporaryIndicesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndirectFeedsASelectedWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionMaskMaterializesSelectedElementsInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionMaskReducesAFloatingExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionMaskCallsApplyOnlyForSelectedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionMaskSizeSkipsElementCallbacksRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionMaskExplicitSubscriptWithATemporaryRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionMaskFeedsASelectedWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionGsliceMaterializesANamedShapeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionGsliceReducesAFloatingExpressionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionGsliceDefaultShapeSkipsElementCallbacksRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionGsliceExplicitSubscriptWithTemporaryShapeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionGsliceTraversesANamedSelectionInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionGsliceFeedsASelectedWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndexSliceMaterializesReorderedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndexSliceReducesSelectedMathRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndexSliceSizeSkipsElementCallbacksRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndexSliceExplicitlySubscriptsAGsliceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndexSliceFeedsASelectedWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionIndexSliceCopiesAndReleasesBothTablesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionShiftMaterializesReorderedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionShiftRotatesAFloatingMaskSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionShiftEvaluatesThePaddedElementSourceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionShiftRotatesAGsliceForSelectedWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionShiftReadsEmptySizeWithoutCallbacksRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionShiftCopiesTablesAfterEvaluatingTheOffsetRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionApplyMaterializesCallbackResultsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionApplyReducesAFloatingMaskSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionApplyKeepsIndicesDuringCallbacksRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionApplyFeedsAGsliceCallbackIntoAWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionApplyReadsSizeWithoutInvokingTheCallbackRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionApplyCopiesTablesAfterCapturingTheCallbackRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionChainSlicesARotatedIndexedViewRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionChainShiftsASlicedIndexedViewRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionChainAppliesAfterAFloatingMaskRotationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionChainRotatesAGsliceCallbackIntoAWriteRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionChainObservesCallbackOrderThroughARotationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionChainCopiesTheTableOncePerValueCaptureRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionReindexMaterializesDuplicateIndexedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionReindexMasksARotatedFloatingSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionReindexRotatesANamedGsliceOfIndexedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionReindexInvokesCallbacksOnlyForTheFinalSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionReindexEmptyMaskOnlyObservesTheFinalSizeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayExpressionReindexCopiesAndReleasesBothTablesInMemberOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionUnaryNegatesAReorderedSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionUnaryComplementsAReindexedSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionUnaryNegatesAFloatingMaskedRotationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionUnaryMaterializesBoolsThroughAGsliceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionUnaryReadsSizeWithoutCallingTheOperandRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionUnaryCopiesEachReindexedTableRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionBinaryAddsTwoIndexedOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionBinarySubtractsFromAScalarRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionBinaryComparesAnOwnerWithAnIndexedOperandRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionBinaryAppliesPowToBothSelectedOperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionBinaryKeepsBothOperandsThroughAShiftRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionBinaryCopiesTableMembersInFieldOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatingExpressionShiftReadsTheSizeOfDoubleElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatingExpressionShiftPreservesAMaskSelectionSizeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatingExpressionShiftEvaluatesTheOffsetWithoutCallbacksRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatingExpressionShiftKeepsARotatedGeneralizedSliceSizeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatingExpressionShiftObservesAnEmptyMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayFloatingExpressionShiftObservesABinaryMathResultSizeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionMathMaterializesSquareRootsInIndexOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionMathReducesTheMaskedIntegerMagnitudesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionMathNestsTwoSquareRootsOverAGsliceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionMathObservesSizeWithoutInvokingApplyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionMathCarriesTheSelectionIntoACircularShiftRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayIndexExpressionMathCopiesAndReleasesTheSelectedTableRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComputedMaskSelectsInSourceOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComputedMaskRetainsAConstLocalOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComputedMaskBindsToAConstValarrayReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComputedMaskObservesSizeBeforeElementCallsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComputedMaskKeepsAnEmptyTableEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComputedMaskProvesAFillConstructorCountRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryMaskSelectsZeroValuesInOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryMaskRetainsAConstLocalOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryMaskSelectsFromAConstOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryMaskKeepsEmptySelectionEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryMaskBindsTheFillExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayUnaryMaskBindsThePointerCountExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayCopiedMaskKeepsTheSelectionOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayCopiedMaskKeepsABinaryPredicateBoundRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayCopiedMaskFollowsTwoCopiesOfAUnaryMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayCopiedMaskKeepsEmptyOwnersEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayCopiedMaskSupportsCopyInitializationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayCopiedMaskKeepsAPointerCountBoundRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryCopiedMaskAcceptsAWrittenOwnerTypeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryCopiedMaskAcceptsAnOwnerAliasRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryCopiedMaskKeepsAComputedSourceRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryCopiedMaskKeepsAnEmptyExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryCopiedMaskKeepsTheResultOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryCopiedMaskKeepsAPointerCountRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryMaskCastKeepsAnElidedCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryMaskCastKeepsABinaryPredicateRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryMaskCastKeepsALogicalNotPredicateRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryMaskCastKeepsAnEmptyElidedCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryMaskCastKeepsAWrittenTypesOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryMaskCastKeepsNestedPredicateSelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBracedMaskKeepsAnElidedCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBracedMaskKeepsABinaryPredicateRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBracedMaskKeepsALogicalNotPredicateRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBracedMaskKeepsAnEmptyTemporaryRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBracedMaskKeepsOrderWithAWrittenTypeRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayBracedMaskKeepsAScalarInitializerListRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayStaticCastMaskKeepsCopySelectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayStaticCastMaskKeepsABinaryPredicateRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayStaticCastMaskKeepsALogicalNotPredicateRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayStaticCastMaskKeepsAnEmptyOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayStaticCastMaskKeepsAWrittenTypesOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayStaticCastMaskComposesWithABracedOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedMaskPredicatePreservesTheLeftOperandExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedMaskPredicatePreservesTheScalarLeftOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedMaskPredicateKeepsBothOwnersRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedMaskPredicateKeepsANamedCalculatedOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedMaskPredicateKeepsAnEmptyExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNestedMaskPredicateRetainsTheBracedConversionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComposedLogicalMaskUsesTheArithmeticOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComposedLogicalMaskKeepsTheBracedPredicateRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComposedLogicalMaskKeepsScalarLeftOrderRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComposedLogicalMaskKeepsEmptyUnaryExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComposedLogicalMaskKeepsDoubleNegationRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComposedLogicalMaskWorksAsAPredicateOperandRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShiftedLogicalMaskKeepsZeroFillRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShiftedLogicalMaskKeepsCircularDirectionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShiftedLogicalMaskKeepsBracedCircularConversionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShiftedLogicalMaskKeepsApplyExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShiftedLogicalMaskKeepsEmptyExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayShiftedLogicalMaskPreservesNestedOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayComputedMaskProvesANestedLocalCountRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayChar16RejectsAStoredUnaryExpressionRejected', 'TranslateTest.CoreV2ValarrayChar32RejectsASourceSpelledEndFieldRejected', 'TranslateTest.CoreV2ValarrayWcharRejectsAStoredUnaryExpressionRejected', 'TranslateTest.CoreV2ValarrayWcharRejectsASourceSpelledEndFieldRejected', 'TranslateTest.CoreV2ValarrayLongRejectsAStoredUnaryExpressionRejected', 'TranslateTest.CoreV2ValarrayUnsignedLongRejectsASourceSpelledEndFieldRejected', 'TranslateTest.CoreV2ValarrayPromotedAbsRejectsAStoredMathExpressionRejected', 'TranslateTest.CoreV2ValarrayPromotedAbsRejectsSourceSpelledCarrierFieldsRejected', 'TranslateTest.CoreV2ValarrayBinaryExpressionRejectsAStoredConstSliceRejected', 'TranslateTest.CoreV2ValarrayBinaryExpressionRejectsSourceSpelledSliceStorageRejected', 'TranslateTest.CoreV2ValarrayMathRejectsAStoredConstSliceRejected', 'TranslateTest.CoreV2ValarrayMathRejectsSourceSpelledConstSliceStorageRejected', 'TranslateTest.CoreV2ValarraySliceRejectsAnEscapedArithmeticExpressionRejected', 'TranslateTest.CoreV2ValarraySliceOfExpressionRejectsSourceSpelledStorageRejected', 'TranslateTest.CoreV2ValarrayExplicitSliceRejectsAnEscapedExpressionRejected', 'TranslateTest.CoreV2ValarrayExplicitSliceRejectsSourceSpelledDescriptorStorageRejected', 'TranslateTest.CoreV2ValarrayExpressionCshiftRejectsAnEscapedExpressionRejected', 'TranslateTest.CoreV2ValarrayExpressionCshiftRejectsSourceSpelledProxyStorageRejected', 'TranslateTest.CoreV2ValarrayExpressionShiftRejectsAnEscapedExpressionRejected', 'TranslateTest.CoreV2ValarrayExpressionShiftRejectsAUserDefinedCharWidthRejected', 'TranslateTest.CoreV2ValarrayExpressionApplyRejectsAnEscapedExpressionRejected', 'TranslateTest.CoreV2ValarrayExpressionApplyRejectsSourceSpelledCallbackStorageRejected', 'TranslateTest.CoreV2ValarrayExpressionIndirectRejectsASavedReceiverRejected', 'TranslateTest.CoreV2ValarrayExpressionIndirectRejectsSourceSpelledTableStorageRejected', 'TranslateTest.CoreV2ValarrayExpressionMaskRejectsAnUnverifiedMutableMaskRejected', 'TranslateTest.CoreV2ValarrayExpressionMaskRejectsSourceSpelledTableStorageRejected', 'TranslateTest.CoreV2ValarrayExpressionGsliceRejectsASavedReceiverRejected', 'TranslateTest.CoreV2ValarrayExpressionGsliceRejectsSourceSpelledIndexStorageRejected', 'TranslateTest.CoreV2ValarrayExpressionIndexSliceRejectsASavedSelectionRejected', 'TranslateTest.CoreV2ValarrayExpressionIndexSliceRejectsSourceSpelledSliceStorageRejected', 'TranslateTest.CoreV2ValarrayIndexExpressionShiftRejectsASavedSelectionRejected', 'TranslateTest.CoreV2ValarrayIndexExpressionShiftRejectsSourceSpelledRotationStorageRejected', 'TranslateTest.CoreV2ValarrayIndexExpressionApplyRejectsASavedSelectionRejected', 'TranslateTest.CoreV2ValarrayIndexExpressionApplyRejectsSourceSpelledCallbackStorageRejected', 'TranslateTest.CoreV2ValarrayIndexExpressionChainRejectsASavedRotatedSelectionRejected', 'TranslateTest.CoreV2ValarrayIndexExpressionChainRejectsSourceSpelledInnerRotationStorageRejected', 'TranslateTest.CoreV2ValarrayExpressionReindexRejectsASavedIndexedReceiverRejected', 'TranslateTest.CoreV2ValarrayExpressionReindexRejectsSourceSpelledInnerIndexStorageRejected', 'TranslateTest.CoreV2ValarrayIndexExpressionUnaryRejectsASavedIndexedExpressionRejected', 'TranslateTest.CoreV2ValarrayIndexExpressionUnaryRejectsSourceSpelledCaptureStorageRejected', 'TranslateTest.CoreV2ValarrayIndexExpressionBinaryRejectsASavedIndexedOperandRejected', 'TranslateTest.CoreV2ValarrayIndexExpressionBinaryRejectsSourceSpelledBinaryCaptureRejected', 'TranslateTest.CoreV2ValarrayFloatingExpressionShiftRejectsASavedReceiverRejected', 'TranslateTest.CoreV2ValarrayFloatingExpressionShiftRejectsSourceSpelledSignStorageRejected', 'TranslateTest.CoreV2ValarrayIndexExpressionMathRejectsASavedIndexedExpressionRejected', 'TranslateTest.CoreV2ValarrayIndexExpressionMathRejectsSourceSpelledCaptureStorageRejected', 'TranslateTest.CoreV2ValarrayComputedMaskRejectsAMutableSourceOwnerRejected', 'TranslateTest.CoreV2ValarrayUnaryMaskRejectsAMutableOwnerRejected', 'TranslateTest.CoreV2ValarrayUnaryMaskRejectsARuntimeCountRejected', 'TranslateTest.CoreV2ValarrayCopiedMaskRejectsAResizableSourceRejected', 'TranslateTest.CoreV2ValarrayCopiedMaskRejectsAnUnboundedReferenceSourceRejected', 'TranslateTest.CoreV2ValarrayTemporaryCopiedMaskRejectsAMutableSourceRejected', 'TranslateTest.CoreV2ValarrayTemporaryCopiedMaskRejectsAReferenceWithoutAnExtentRejected', 'TranslateTest.CoreV2ValarrayTemporaryMaskCastRejectsAnUnboundedResizableSourceRejected', 'TranslateTest.CoreV2ValarrayTemporaryMaskCastRejectsAnUnprovenReferenceRejected', 'TranslateTest.CoreV2ValarrayBracedMaskRejectsAResizedCopySourceRejected', 'TranslateTest.CoreV2ValarrayBracedMaskRejectsAReferenceWithoutAnExtentRejected', 'TranslateTest.CoreV2ValarrayStaticCastMaskRejectsAResizedSourceRejected', 'TranslateTest.CoreV2ValarrayStaticCastMaskRejectsAnUnprovenReferenceRejected', 'TranslateTest.CoreV2ValarrayNestedMaskPredicateRejectsAnUnprovenOwnerRejected', 'TranslateTest.CoreV2ValarrayNestedMaskPredicateRejectsAReindexedExtentRejected', 'TranslateTest.CoreV2ValarrayComposedLogicalMaskRejectsAnUnprovenReferenceRejected', 'TranslateTest.CoreV2ValarrayComposedLogicalMaskRejectsAReindexedOperandRejected', 'TranslateTest.CoreV2ValarrayShiftedLogicalMaskRejectsUnprovenShiftOwnerRejected', 'TranslateTest.CoreV2ValarrayShiftedLogicalMaskRejectsReindexUnderShiftRejected', 'TranslateTest.CoreV2ValarrayComputedMaskRejectsANestedParameterCountRejected']
        extractor = module('extract_valarray_verified_masks_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_verified_masks_maintained, selected)
        self.assertEqual(report['selected_count'], 265)
        self.assertEqual(report['original_test_names'], 10743)


    def test_valarray_math_masks_preserves_previous_source(self):
        self.assertEqual(self.valarray_math_masks_maintained + self.valarray_math_masks_suffix,
                         self.valarray_math_masks_registered)
        self.assertEqual(self.adapter.restore_valarray_math_masks_history(
            self.valarray_math_masks_registered, self.valarray_math_masks_suffix),
            self.valarray_math_masks_predecessor)

    def test_valarray_math_masks_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayMathMaskUsesAbsoluteValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathMaskKeepsUnaryExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathMaskKeepsScalarPowerExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathMaskChecksBothAtan2OperandsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathMaskKeepsNestedMathExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathMaskKeepsEmptyExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMathMaskRejectsUnprovedAtan2OperandRejected', 'TranslateTest.CoreV2ValarrayMathMaskRejectsReindexThroughPowerRejected']
        extractor = module('extract_valarray_math_masks_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_math_masks_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10751)


    def test_valarray_temporary_owner_masks_preserves_previous_source(self):
        self.assertEqual(self.valarray_temporary_owner_masks_maintained + self.valarray_temporary_owner_masks_suffix,
                         self.valarray_temporary_owner_masks_registered)
        self.assertEqual(self.adapter.restore_valarray_temporary_owner_masks_history(
            self.valarray_temporary_owner_masks_registered, self.valarray_temporary_owner_masks_suffix),
            self.valarray_temporary_owner_masks_predecessor)

    def test_valarray_temporary_owner_masks_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayTemporaryOwnerPredicateMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryOwnerAbsoluteMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryFillOwnerRootMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryOwnersPowerMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryOwnerShiftMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryOwnerNestedRootMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayTemporaryMaskRejectsUnprovedOwnerCountRejected', 'TranslateTest.CoreV2ValarrayTemporaryMaskRejectsUnprovedBinaryOwnerRejected']
        extractor = module('extract_valarray_temporary_owner_masks_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_temporary_owner_masks_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10759)


    def test_valarray_temporary_logical_not_preserves_previous_source(self):
        self.assertEqual(self.valarray_temporary_logical_not_maintained + self.valarray_temporary_logical_not_suffix,
                         self.valarray_temporary_logical_not_registered)
        self.assertEqual(self.adapter.restore_valarray_temporary_logical_not_history(
            self.valarray_temporary_logical_not_registered, self.valarray_temporary_logical_not_suffix),
            self.valarray_temporary_logical_not_predecessor)

    def test_valarray_temporary_logical_not_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayLogicalNotTemporaryOwnerMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayLogicalNotTemporaryFillOwnerMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayLogicalNotTemporaryPointerRangeOwnerMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayLogicalNotEmptyTemporaryOwnerMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayLogicalNotTemporaryOwnerConstReceiverMaskRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayLogicalNotTemporaryMaskNamedResultRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayLogicalNotTemporaryOwnerMaskRejectsUnprovedCountRejected', 'TranslateTest.CoreV2ValarrayLogicalNotTemporaryOwnerMaskRejectsUnprovedReferenceRejected']
        extractor = module('extract_valarray_temporary_logical_not_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.valarray_temporary_logical_not_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10767)


    def test_mask_and_string_repairs_preserves_previous_source(self):
        self.assertEqual(self.mask_and_string_repairs_maintained + self.mask_and_string_repairs_suffix,
                         self.mask_and_string_repairs_registered)
        self.assertEqual(self.adapter.restore_mask_and_string_repairs_history(
            self.mask_and_string_repairs_registered, self.mask_and_string_repairs_suffix),
            self.mask_and_string_repairs_predecessor)

    def test_mask_and_string_repairs_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ValarrayMaskFromBooleanXorRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskFromBooleanAdditionRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskFromBooleanComplementRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskFromTemporaryBooleanComplementRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskFromNestedBooleanOperatorsRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayNamedMaskFromBooleanOrRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskFromOwningBoolShiftRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskFromOwningBoolCshiftRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskFromOwningBoolApplyRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskFromBooleanAbsoluteValueRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskFromBooleanPowerRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskFromLazyBooleanCshiftRunAtBothOptimizations', 'TranslateTest.CoreV2StringInitializerListTemporaryAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringInitializerListNamedAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyInitializerListExplicitAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringInitializerListOrdersAllocatorArgumentEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2StringAllocatedInitializerListKeepsEmbeddedZeroRunAtBothOptimizations', 'TranslateTest.CoreV2StringInitializerListConvertedAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringSuffixReadsUpdatedSourceAfterPositionRunAtBothOptimizations', 'TranslateTest.CoreV2StringSubstringReadsUpdatedSourceAfterCountRunAtBothOptimizations', 'TranslateTest.CoreV2StringViewSubstringReadsUpdatedViewAfterPositionRunAtBothOptimizations', 'TranslateTest.CoreV2StringViewSubstringReadsUpdatedViewAfterCountRunAtBothOptimizations', 'TranslateTest.CoreV2StringViewSubstringReadsUpdatedViewAfterAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringBracedSubstringKeepsWrittenArgumentOrderRunAtBothOptimizations', 'TranslateTest.CoreV2StringOwningSuffixWithAllocatorAndEmbeddedZeroRunAtBothOptimizations', 'TranslateTest.CoreV2StringOwningCountedSubstringWithExplicitAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringOwningSubstringReadsSourceAfterExplicitAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringWholeViewReadsAfterExplicitAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringOwningSubstringWithReboundExplicitAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringWholeTemporaryViewRetainsAllocatorEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2StringAssignSliceReadsViewAfterPositionRunAtBothOptimizations', 'TranslateTest.CoreV2StringAppendSliceReadsViewAfterCountRunAtBothOptimizations', 'TranslateTest.CoreV2StringInsertSliceReadsViewAfterPositionRunAtBothOptimizations', 'TranslateTest.CoreV2StringReplaceSliceReadsViewAfterCountRunAtBothOptimizations', 'TranslateTest.CoreV2StringSliceModifierSupportsTemporaryViewAndMutableBytesRunAtBothOptimizations', 'TranslateTest.CoreV2StringAppendSliceBorrowsCurrentReceiverBytesRunAtBothOptimizations', 'TranslateTest.CoreV2ValarrayMaskFromBooleanOrRejectsUnprovedOwnerRejected', 'TranslateTest.CoreV2ValarrayMaskRejectsEscapedBooleanXorProxyRejected', 'TranslateTest.CoreV2ValarrayMaskFromBoolShiftRejectsUnprovedCountRejected', 'TranslateTest.CoreV2ValarrayMaskFromBoolApplyRejectsUnprovedSliceSizeRejected', 'TranslateTest.CoreV2StringInitializerListRejectsCustomAllocatorRejected', 'TranslateTest.CoreV2StringInitializerListRejectsCustomCharacterTraitsRejected', 'TranslateTest.CoreV2StringSubstringRejectsUserDefinedViewConversionRejected', 'TranslateTest.CoreV2StringSubstringRejectsCustomCharacterTraitsRejected', 'TranslateTest.CoreV2StringOwningSuffixRejectsUserAllocatorRejected', 'TranslateTest.CoreV2StringWholeViewAllocatorRejectsUserConversionRejected', 'TranslateTest.CoreV2StringAssignSliceRejectsUserViewConversionRejected', 'TranslateTest.CoreV2StringReplaceSliceRejectsCustomCharacterTraitsRejected']
        extractor = module('extract_mask_and_string_repairs_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.mask_and_string_repairs_maintained, selected)
        self.assertEqual(report['selected_count'], 48)
        self.assertEqual(report['original_test_names'], 10815)


    def test_string_owner_assignment_preserves_previous_source(self):
        self.assertEqual(self.string_owner_assignment_maintained + self.string_owner_assignment_suffix,
                         self.string_owner_assignment_registered)
        self.assertEqual(self.adapter.restore_string_owner_assignment_history(
            self.string_owner_assignment_registered, self.string_owner_assignment_suffix),
            self.string_owner_assignment_predecessor)

    def test_string_owner_assignment_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2StringCompareReadsViewAfterRightPositionRunAtBothOptimizations', 'TranslateTest.CoreV2StringCompareReadsViewAfterRightCountRunAtBothOptimizations', 'TranslateTest.CoreV2StringFindReadsViewAfterPositionRunAtBothOptimizations', 'TranslateTest.CoreV2StringRfindReadsViewAfterPositionRunAtBothOptimizations', 'TranslateTest.CoreV2StringFindFirstOfReadsViewAfterPositionRunAtBothOptimizations', 'TranslateTest.CoreV2StringFindLastNotOfReadsViewAfterPositionRunAtBothOptimizations', 'TranslateTest.CoreV2StringCstringAllocatorEffectsPrecedeLengthScanRunAtBothOptimizations', 'TranslateTest.CoreV2StringCountedPointerWithAllocatorKeepsZeroRunAtBothOptimizations', 'TranslateTest.CoreV2StringFillWithExplicitReboundAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringPointerRangeReadsAfterAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringWrappedIteratorRangeWithExplicitAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyRangeEvaluatesExplicitAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyConstructorEvaluatesExplicitAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyWithReboundExplicitAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2StringExplicitAllocatorCopyPreservesZeroAndOwnershipRunAtBothOptimizations', 'TranslateTest.CoreV2StringExplicitAllocatorCopyReadsUpdatedSourceRunAtBothOptimizations', 'TranslateTest.CoreV2StringExplicitEqualAllocatorMoveRetainsBufferRunAtBothOptimizations', 'TranslateTest.CoreV2StringExplicitAllocatorMoveReadsUpdatedShortSourceRunAtBothOptimizations', 'TranslateTest.CoreV2StringViewAssignmentPreservesCountAndResultReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2StringViewAssignmentReusesSelfSliceStorageRunAtBothOptimizations', 'TranslateTest.CoreV2StringViewAssignmentCopiesTemporaryViewBytesRunAtBothOptimizations', 'TranslateTest.CoreV2StringInfixViewAssignmentBindsSourceBeforeReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2StringDirectViewAssignmentEvaluatesReceiverFirstRunAtBothOptimizations', 'TranslateTest.CoreV2StringViewAssignmentClearsFromNullEmptyViewRunAtBothOptimizations', 'TranslateTest.CoreV2StringPlusEqualCapturesCharacterBeforeReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2StringPlusEqualCapturesPointerBeforeScanningUpdatedBytesRunAtBothOptimizations', 'TranslateTest.CoreV2StringPlusEqualBindsStringBeforeReceiverAndReadsAfterRunAtBothOptimizations', 'TranslateTest.CoreV2StringPlusEqualBindsViewBeforeReceiverAndReadsAfterRunAtBothOptimizations', 'TranslateTest.CoreV2StringPlusEqualKeepsInitializerListBeforeReceiverRunAtBothOptimizations', 'TranslateTest.CoreV2StringDirectPlusEqualEvaluatesReceiverBeforeViewRunAtBothOptimizations', 'TranslateTest.CoreV2StringSelfMoveShortOwnerLeavesValidEmptyStorageRunAtBothOptimizations', 'TranslateTest.CoreV2StringSelfMoveLongOwnerCanBeReusedRunAtBothOptimizations', 'TranslateTest.CoreV2StringNamedMoveAssignTransfersTheLongAllocationRunAtBothOptimizations', 'TranslateTest.CoreV2StringNamedSelfMoveAssignClearsTheOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2StringDirectMoveAssignmentEvaluatesReceiverFirstRunAtBothOptimizations', 'TranslateTest.CoreV2StringDirectCopyAssignmentPreservesEmbeddedZeroRunAtBothOptimizations', 'TranslateTest.CoreV2StringFindRejectsUserViewConversionRejected', 'TranslateTest.CoreV2StringComparisonRejectsCustomCharacterTraitsRejected', 'TranslateTest.CoreV2StringCountedPointerRejectsUserAllocatorRejected', 'TranslateTest.CoreV2StringAllocatorRangeRejectsCustomTraitsRejected', 'TranslateTest.CoreV2StringAllocatorCopyRejectsCustomCharacterTraitsRejected', 'TranslateTest.CoreV2StringAllocatorMoveRejectsUserAllocatorRejected', 'TranslateTest.CoreV2StringViewAssignmentRejectsUserDefinedConversionRejected', 'TranslateTest.CoreV2StringViewAssignmentRejectsCustomCharacterTraitsRejected', 'TranslateTest.CoreV2StringPlusEqualRejectsUserDefinedViewConversionRejected', 'TranslateTest.CoreV2StringDirectPlusEqualRejectsCustomCharacterTraitsRejected', 'TranslateTest.CoreV2StringNamedMoveAssignmentRejectsCustomCharacterTraitsRejected', 'TranslateTest.CoreV2StringDirectMoveAssignmentRejectsUserAllocatorRejected']
        extractor = module('extract_string_owner_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.string_owner_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 48)
        self.assertEqual(report['original_test_names'], 10863)


    def test_string_iterator_view_replacement_preserves_previous_source(self):
        self.assertEqual(self.string_iterator_view_replacement_maintained + self.string_iterator_view_replacement_suffix,
                         self.string_iterator_view_replacement_registered)
        self.assertEqual(self.adapter.restore_string_iterator_view_replacement_history(
            self.string_iterator_view_replacement_registered, self.string_iterator_view_replacement_suffix),
            self.string_iterator_view_replacement_predecessor)

    def test_string_iterator_view_replacement_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2StringIteratorReplaceWithViewRunAtBothOptimizations', 'TranslateTest.CoreV2StringIteratorReplaceWithOverlappingShortViewRunAtBothOptimizations', 'TranslateTest.CoreV2StringIteratorInsertWithOverlappingViewOnGrowthRunAtBothOptimizations', 'TranslateTest.CoreV2StringIteratorReplaceWithEmptyViewRunAtBothOptimizations', 'TranslateTest.CoreV2StringIteratorReplaceWithViewFactoryRunAtBothOptimizations', 'TranslateTest.CoreV2StringIteratorReplaceWithConstViewAtEndRunAtBothOptimizations', 'TranslateTest.CoreV2StringIteratorReplaceRejectsUserViewConversionRejected', 'TranslateTest.CoreV2StringIteratorReplaceRejectsCustomCharacterTraitsRejected']
        extractor = module('extract_string_iterator_view_replacement_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.string_iterator_view_replacement_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10871)


    def test_allocator_elements_local_unwind_preserves_previous_source(self):
        self.assertEqual(self.allocator_elements_local_unwind_maintained + self.allocator_elements_local_unwind_suffix,
                         self.allocator_elements_local_unwind_registered)
        self.assertEqual(self.adapter.restore_allocator_elements_local_unwind_history(
            self.allocator_elements_local_unwind_registered, self.allocator_elements_local_unwind_suffix),
            self.allocator_elements_local_unwind_predecessor)

    def test_allocator_elements_local_unwind_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2AllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2AllocatorHintRunAtBothOptimizations', 'TranslateTest.CoreV2AllocatorLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRecordTrivialDestructorRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionVectorCleanupRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionHandlerStorageRunAtBothOptimizations', 'TranslateTest.CoreV2RejectAllocatorIndirectRejected', 'TranslateTest.CoreV2RejectAllocatorUndefinedRejected']
        extractor = module('extract_allocator_elements_local_unwind_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.allocator_elements_local_unwind_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10879)


    def test_allocator_pointer_elements_escape_preserves_previous_source(self):
        self.assertEqual(self.allocator_pointer_elements_escape_maintained + self.allocator_pointer_elements_escape_suffix,
                         self.allocator_pointer_elements_escape_registered)
        self.assertEqual(self.adapter.restore_allocator_pointer_elements_escape_history(
            self.allocator_pointer_elements_escape_registered, self.allocator_pointer_elements_escape_suffix),
            self.allocator_pointer_elements_escape_predecessor)

    def test_allocator_pointer_elements_escape_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2AllocatorTraitsFallbacksRunAtBothOptimizations', 'TranslateTest.CoreV2AllocatorTraitsFancyPointerRunAtBothOptimizations', 'TranslateTest.CoreV2AllocatorTraitsScalarFallbackRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionRecursivePropagationRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionCallTemporaryRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEnumAndByteRunAtBothOptimizations', 'TranslateTest.CoreV2RejectExceptionIndirectCallRejected', 'TranslateTest.CoreV2RejectExceptionThrowingInitializerRejected']
        extractor = module('extract_allocator_pointer_elements_escape_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.allocator_pointer_elements_escape_maintained, selected)
        self.assertEqual(report['selected_count'], 8)
        self.assertEqual(report['original_test_names'], 10887)


    def test_allocator_elements_unwind_batch_preserves_previous_source(self):
        self.assertEqual(self.allocator_elements_unwind_batch_maintained + self.allocator_elements_unwind_batch_suffix,
                         self.allocator_elements_unwind_batch_registered)
        self.assertEqual(self.adapter.restore_allocator_elements_unwind_batch_history(
            self.allocator_elements_unwind_batch_registered, self.allocator_elements_unwind_batch_suffix),
            self.allocator_elements_unwind_batch_predecessor)

    def test_allocator_elements_unwind_batch_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2AllocatorTraitsRecordLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCopyMoveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRecordDefaultMemberInitializerRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionTypedHandlerForwardingRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionTypedHandlerRethrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPackedBoolResizeAssignRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPackedBoolAssignmentSwapRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorResizeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionSourceRecordRethrowRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionFixedEnumAndRecordCatchAllRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPackedBoolIteratorRandomAccessRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPackedBoolRangeForRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCompareMoveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorPropagatingCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionMemberReturnAndConditionRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionMemberLoopConditionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorTrivialRecordRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCountConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorScalarCountRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorRecordAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionScalarInitializerUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionScalarInitializerTypedRethrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorRecordDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDefaultStatefulSourceAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDefaultSourceAllocatorMemberInitializerRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionComposedOperandsRaiiRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionLifecycleLocalHandlersRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionLifecycleNestedActiveHandlerRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorRangeConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorInitializerListRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorArrayElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorOptionalElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorPairElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorReferenceWrapperRunAtBothOptimizations', 'TranslateTest.CoreV2RejectVectorSourceRecordAllocatorCustomConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorDefaultConstructionHookRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorFillAliasRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorOverloadedHooksRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionDirectScalarArgumentRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionDirectScalarArgumentTemporaryRunAtBothOptimizations', 'TranslateTest.CoreV2ExceptionScalarArgumentToThrowingCalleeRunAtBothOptimizations', 'TranslateTest.CoreV2RejectVectorAllocatorThrowingConstructionHookRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorDestroyHookRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCombinedLifetimeHooksRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorDestroyCopiedValuesRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorDestroyArrayElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorDestroyOptionalElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorDestroyDuringUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorFirstElementFailureRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorPartialElementsUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2RejectVectorSourceAllocatorOwningDestructionHookRunAtBothOptimizations', 'TranslateTest.CoreV2RejectVectorSourceAllocatorUnequalUniqueMoveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorNestedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorNestedUniqueElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorPropagatingUniqueMoveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorStringElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorStringResizeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorUniqueElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorConstantMaxSizeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorMaxSizeInitializerListRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorZeroMaxSizeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorUniqueArrayMoveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorUniqueMoveLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2RejectVectorSourceAllocatorOwningHookRelocationRunAtBothOptimizations', 'TranslateTest.CoreV2VectorResultExceptionPropagationRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorNestedDestructionHookRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorStringConstructionUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorUniqueDestructionHookRunAtBothOptimizations', 'TranslateTest.CoreV2RejectVectorSourceAllocatorCustomConstructionRelocationRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorOwningPushOrderRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorReserveDestructionOrderRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorReserveUniqueDestructionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorReserveConstructionUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2AllocatorTraitsCustomAllocateUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2AllocatorTraitsCustomConstructUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorBitsetElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorStringViewElementsRunAtBothOptimizations', 'TranslateTest.CoreV2RejectExceptionUnmatchedTypeRejected', 'TranslateTest.CoreV2RejectVectorAllocatorCustomConstructRejected', 'TranslateTest.CoreV2RejectExceptionThroughConstructorInitializerRejected', 'TranslateTest.CoreV2RejectExceptionOveralignedRecordRejected', 'TranslateTest.CoreV2RejectPackedVectorUncheckedBitAllocatorRejected', 'TranslateTest.CoreV2RejectSourceVectorAllocatorUncheckedComparisonRejected', 'TranslateTest.CoreV2RejectVectorSourceAllocatorDynamicCountRejected', 'TranslateTest.CoreV2RejectExceptionIndirectScalarInitializerRejected', 'TranslateTest.CoreV2RejectVectorDefaultPotentiallyThrowingSourceAllocatorRejected', 'TranslateTest.CoreV2RejectExceptionLifecycleEscapeRejected', 'TranslateTest.CoreV2RejectVectorSourceAllocatorReverseRangeRejected', 'TranslateTest.CoreV2RejectExceptionIndirectScalarArgumentRejected', 'TranslateTest.CoreV2RejectVectorAllocatorThrowingDestructionHookRejected', 'TranslateTest.CoreV2RejectVectorAllocatorThrowingConstructionDynamicOwnerRejected', 'TranslateTest.CoreV2RejectVectorSourceAllocatorEffectfulMaxSizeRejected', 'TranslateTest.CoreV2RejectVectorSourceAllocatorReserveOverMaxSizeRejected', 'TranslateTest.CoreV2RejectVectorResultExceptionMemberTemporaryRejected', 'TranslateTest.CoreV2RejectAllocatorTraitsNoexceptWrapperExceptionRejected', 'TranslateTest.CoreV2ExceptionScalarInitializerUnwindsAtBothOptimizations']
        extractor = module('extract_allocator_elements_unwind_batch_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.allocator_elements_unwind_batch_maintained, selected)
        self.assertEqual(report['selected_count'], 98)
        self.assertEqual(report['original_test_names'], 10984)


    def test_vector_allocator_move_assignment_unwind_preserves_previous_source(self):
        self.assertEqual(self.vector_allocator_move_assignment_unwind_maintained + self.vector_allocator_move_assignment_unwind_suffix,
                         self.vector_allocator_move_assignment_unwind_registered)
        self.assertEqual(self.adapter.restore_vector_allocator_move_assignment_unwind_history(
            self.vector_allocator_move_assignment_unwind_registered, self.vector_allocator_move_assignment_unwind_suffix),
            self.vector_allocator_move_assignment_unwind_predecessor)

    def test_vector_allocator_move_assignment_unwind_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorSourceAllocatorReverseWrappedElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorScalarVariantElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorAppendDestructionOrderRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorAppendConstructionUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorResizeDestructionOrderRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorResizeConstructionUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorDefaultResizeDualUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorDefaultResizeHookOnlyRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorDefaultResizeRelocationOnlyRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScalarTupleElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorScalarTupleElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorAllocateUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCountAllocateAndConstructUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedListsFunctionPointerElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCopyAllocationUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorRangeAndListAllocationUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCopyAssignmentAllocationUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCopyAssignmentFrameUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorFunctionPointerElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorFunctionPointerElementUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorMoveAssignmentAllocationUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorMoveAssignmentCallbackUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2SourceAllocatorReverseRangeAtBothOptimizations', 'TranslateTest.CoreV2ListFunctionPointerElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListRecordFunctionPointerFieldRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordArrayOfFunctionPointersRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorCustomConstructRunAtBothOptimizations']
        extractor = module('extract_vector_allocator_move_assignment_unwind_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_allocator_move_assignment_unwind_maintained, selected)
        self.assertEqual(report['selected_count'], 27)
        self.assertEqual(report['original_test_names'], 11006)


    def test_vector_temporary_unwind_and_callback_tuples_preserves_previous_source(self):
        self.assertEqual(self.vector_temporary_unwind_and_callback_tuples_maintained + self.vector_temporary_unwind_and_callback_tuples_suffix,
                         self.vector_temporary_unwind_and_callback_tuples_registered)
        self.assertEqual(self.adapter.restore_vector_temporary_unwind_and_callback_tuples_history(
            self.vector_temporary_unwind_and_callback_tuples_registered, self.vector_temporary_unwind_and_callback_tuples_suffix),
            self.vector_temporary_unwind_and_callback_tuples_predecessor)

    def test_vector_temporary_unwind_and_callback_tuples_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorSourceAllocatorStatefulMaxSizeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorResultExceptionObserverUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCallbackTupleElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorEffectfulMaxSizeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorResultExceptionMemberTemporaryRunAtBothOptimizations']
        extractor = module('extract_vector_temporary_unwind_and_callback_tuples_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_temporary_unwind_and_callback_tuples_maintained, selected)
        self.assertEqual(report['selected_count'], 5)
        self.assertEqual(report['original_test_names'], 11009)


    def test_vector_allocator_custom_deleter_elements_preserves_previous_source(self):
        self.assertEqual(self.vector_allocator_custom_deleter_elements_maintained + self.vector_allocator_custom_deleter_elements_suffix,
                         self.vector_allocator_custom_deleter_elements_registered)
        self.assertEqual(self.adapter.restore_vector_allocator_custom_deleter_elements_history(
            self.vector_allocator_custom_deleter_elements_registered, self.vector_allocator_custom_deleter_elements_suffix),
            self.vector_allocator_custom_deleter_elements_predecessor)

    def test_vector_allocator_custom_deleter_elements_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorSourceAllocatorBoundedDefaultCountRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorBoundedCountConstructionUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCustomDeleterElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCustomDeleterReserveUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCustomDeleterMoveAssignmentRunAtBothOptimizations']
        extractor = module('extract_vector_allocator_custom_deleter_elements_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_allocator_custom_deleter_elements_maintained, selected)
        self.assertEqual(report['selected_count'], 5)
        self.assertEqual(report['original_test_names'], 11014)


    def test_vector_stateful_allocator_bounded_reserve_preserves_previous_source(self):
        self.assertEqual(self.vector_stateful_allocator_bounded_reserve_maintained + self.vector_stateful_allocator_bounded_reserve_suffix,
                         self.vector_stateful_allocator_bounded_reserve_registered)
        self.assertEqual(self.adapter.restore_vector_stateful_allocator_bounded_reserve_history(
            self.vector_stateful_allocator_bounded_reserve_registered, self.vector_stateful_allocator_bounded_reserve_suffix),
            self.vector_stateful_allocator_bounded_reserve_predecessor)

    def test_vector_stateful_allocator_bounded_reserve_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorStatefulAllocatorBoundedReserveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorStatefulAllocatorBoundedReserveUnwindRunAtBothOptimizations']
        extractor = module('extract_vector_stateful_allocator_bounded_reserve_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_stateful_allocator_bounded_reserve_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11016)


    def test_vector_stateful_allocator_bounded_resize_preserves_previous_source(self):
        self.assertEqual(self.vector_stateful_allocator_bounded_resize_maintained + self.vector_stateful_allocator_bounded_resize_suffix,
                         self.vector_stateful_allocator_bounded_resize_registered)
        self.assertEqual(self.adapter.restore_vector_stateful_allocator_bounded_resize_history(
            self.vector_stateful_allocator_bounded_resize_registered, self.vector_stateful_allocator_bounded_resize_suffix),
            self.vector_stateful_allocator_bounded_resize_predecessor)

    def test_vector_stateful_allocator_bounded_resize_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorStatefulAllocatorBoundedResizeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorStatefulAllocatorBoundedResizeUnwindRunAtBothOptimizations']
        extractor = module('extract_vector_stateful_allocator_bounded_resize_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_stateful_allocator_bounded_resize_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11018)


    def test_vector_reference_wrapper_tuple_elements_preserves_previous_source(self):
        self.assertEqual(self.vector_reference_wrapper_tuple_elements_maintained + self.vector_reference_wrapper_tuple_elements_suffix,
                         self.vector_reference_wrapper_tuple_elements_registered)
        self.assertEqual(self.adapter.restore_vector_reference_wrapper_tuple_elements_history(
            self.vector_reference_wrapper_tuple_elements_registered, self.vector_reference_wrapper_tuple_elements_suffix),
            self.vector_reference_wrapper_tuple_elements_predecessor)

    def test_vector_reference_wrapper_tuple_elements_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorSourceAllocatorReferenceWrapperTupleRunAtBothOptimizations', 'TranslateTest.CoreV2VectorReferenceWrapperTupleCopyRunAtBothOptimizations']
        extractor = module('extract_vector_reference_wrapper_tuple_elements_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_reference_wrapper_tuple_elements_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11020)


    def test_vector_copy_only_elements_preserves_previous_source(self):
        self.assertEqual(self.vector_copy_only_elements_maintained + self.vector_copy_only_elements_suffix,
                         self.vector_copy_only_elements_registered)
        self.assertEqual(self.adapter.restore_vector_copy_only_elements_history(
            self.vector_copy_only_elements_registered, self.vector_copy_only_elements_suffix),
            self.vector_copy_only_elements_predecessor)

    def test_vector_copy_only_elements_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorCopyOnlyElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCopyOnlyElementsRunAtBothOptimizations']
        extractor = module('extract_vector_copy_only_elements_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_copy_only_elements_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11022)


    def test_vector_source_allocator_owning_pair_unwind_preserves_previous_source(self):
        self.assertEqual(self.vector_source_allocator_owning_pair_unwind_maintained + self.vector_source_allocator_owning_pair_unwind_suffix,
                         self.vector_source_allocator_owning_pair_unwind_registered)
        self.assertEqual(self.adapter.restore_vector_source_allocator_owning_pair_unwind_history(
            self.vector_source_allocator_owning_pair_unwind_registered, self.vector_source_allocator_owning_pair_unwind_suffix),
            self.vector_source_allocator_owning_pair_unwind_predecessor)

    def test_vector_source_allocator_owning_pair_unwind_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorCopyRelocationRunAtBothOptimizations', 'TranslateTest.CoreV2VectorCopyRelocationAliasedPushRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCopyRelocationUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCopyRelocationResizeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorRvalueConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorRvalueRelocationUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorRecordRvalueConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorRecordRvalueUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorUniquePtrRvalueConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorUniquePtrRvalueUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmplaceThrowingElementRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmplaceThrowingElementAcrossFunctionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorStringRvalueConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorStringRvalueUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorReserveLengthErrorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorReserveLengthErrorRethrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorFancyStoragePointerRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorFancyPointerConstResizeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorNestedVectorRvalueUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorNestedMoveOnlyElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAtOutOfRangeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAtDistinctExceptionUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorResizeLengthErrorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorFillResizeLengthErrorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorOwningPairUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOwningPairCustomDeleterRunAtBothOptimizations']
        extractor = module('extract_vector_source_allocator_owning_pair_unwind_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_source_allocator_owning_pair_unwind_maintained, selected)
        self.assertEqual(report['selected_count'], 26)
        self.assertEqual(report['original_test_names'], 11048)


    def test_deque_at_bounds_exception_preserves_previous_source(self):
        self.assertEqual(self.deque_at_bounds_exception_maintained + self.deque_at_bounds_exception_suffix,
                         self.deque_at_bounds_exception_registered)
        self.assertEqual(self.adapter.restore_deque_at_bounds_exception_history(
            self.deque_at_bounds_exception_registered, self.deque_at_bounds_exception_suffix),
            self.deque_at_bounds_exception_predecessor)

    def test_deque_at_bounds_exception_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2PairOwningDirectConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2PairCustomOwnerDirectConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDefaultReserveLengthErrorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDefaultResizeLengthErrorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOwningTupleRunAtBothOptimizations', 'TranslateTest.CoreV2VectorCustomDeleterOwningTupleRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDefaultFillLengthErrorAllocationOrderRunAtBothOptimizations', 'TranslateTest.CoreV2VectorNestedFillLengthErrorAllocationOrderRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorAppendLengthErrorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorOwningAppendLengthErrorRunAtBothOptimizations', 'TranslateTest.CoreV2DequeAtBoundsExceptionRunAtBothOptimizations', 'TranslateTest.CoreV2DequeVectorSharedRangeExceptionRunAtBothOptimizations']
        extractor = module('extract_deque_at_bounds_exception_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.deque_at_bounds_exception_maintained, selected)
        self.assertEqual(report['selected_count'], 12)
        self.assertEqual(report['original_test_names'], 11060)


    def test_vector_stateless_allocator_preserves_previous_source(self):
        self.assertEqual(self.vector_stateless_allocator_maintained + self.vector_stateless_allocator_suffix,
                         self.vector_stateless_allocator_registered)
        self.assertEqual(self.adapter.restore_vector_stateless_allocator_history(
            self.vector_stateless_allocator_registered, self.vector_stateless_allocator_suffix),
            self.vector_stateless_allocator_predecessor)

    def test_vector_stateless_allocator_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorSourceAllocatorOwningTupleAllocationUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorOwningTupleReserveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorStatelessAllocatorOwningTupleRunAtBothOptimizations', 'TranslateTest.CoreV2VectorStatelessAllocatorThrowingAppendRunAtBothOptimizations']
        extractor = module('extract_vector_stateless_allocator_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_stateless_allocator_maintained, selected)
        self.assertEqual(report['selected_count'], 4)
        self.assertEqual(report['original_test_names'], 11064)


    def test_vector_owning_allocator_observer_preserves_previous_source(self):
        self.assertEqual(self.vector_owning_allocator_observer_maintained + self.vector_owning_allocator_observer_suffix,
                         self.vector_owning_allocator_observer_registered)
        self.assertEqual(self.adapter.restore_vector_owning_allocator_observer_history(
            self.vector_owning_allocator_observer_registered, self.vector_owning_allocator_observer_suffix),
            self.vector_owning_allocator_observer_predecessor)

    def test_vector_owning_allocator_observer_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorNestedOwningTupleReserveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorNestedOwningTupleAllocatorUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOwningAllocatorObserverStateRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOwningAllocatorObserverDefaultRunAtBothOptimizations']
        extractor = module('extract_vector_owning_allocator_observer_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_owning_allocator_observer_maintained, selected)
        self.assertEqual(report['selected_count'], 4)
        self.assertEqual(report['original_test_names'], 11068)


    def test_vector_scalar_owning_pair_preserves_previous_source(self):
        self.assertEqual(self.vector_scalar_owning_pair_maintained + self.vector_scalar_owning_pair_suffix,
                         self.vector_scalar_owning_pair_registered)
        self.assertEqual(self.adapter.restore_vector_scalar_owning_pair_history(
            self.vector_scalar_owning_pair_registered, self.vector_scalar_owning_pair_suffix),
            self.vector_scalar_owning_pair_predecessor)

    def test_vector_scalar_owning_pair_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorPairScalarStringRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPairScalarOwnerUnwindRunAtBothOptimizations']
        extractor = module('extract_vector_scalar_owning_pair_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_scalar_owning_pair_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11070)


    def test_vector_stateless_allocator_callbacks_preserves_previous_source(self):
        self.assertEqual(self.vector_stateless_allocator_callbacks_maintained + self.vector_stateless_allocator_callbacks_suffix,
                         self.vector_stateless_allocator_callbacks_registered)
        self.assertEqual(self.adapter.restore_vector_stateless_allocator_callbacks_history(
            self.vector_stateless_allocator_callbacks_registered, self.vector_stateless_allocator_callbacks_suffix),
            self.vector_stateless_allocator_callbacks_predecessor)

    def test_vector_stateless_allocator_callbacks_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorStatelessAllocatorLengthErrorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorStatelessAllocatorLifetimeCallbacksRunAtBothOptimizations']
        extractor = module('extract_vector_stateless_allocator_callbacks_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_stateless_allocator_callbacks_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11072)


    def test_vector_owning_iterators_preserves_previous_source(self):
        self.assertEqual(self.vector_owning_iterators_maintained + self.vector_owning_iterators_suffix,
                         self.vector_owning_iterators_registered)
        self.assertEqual(self.adapter.restore_vector_owning_iterators_history(
            self.vector_owning_iterators_registered, self.vector_owning_iterators_suffix),
            self.vector_owning_iterators_predecessor)

    def test_vector_owning_iterators_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorOwningPairIteratorsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOwningTupleAllocatorIteratorsRunAtBothOptimizations']
        extractor = module('extract_vector_owning_iterators_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_owning_iterators_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11074)


    def test_vector_fancy_owning_tuple_preserves_previous_source(self):
        self.assertEqual(self.vector_fancy_owning_tuple_maintained + self.vector_fancy_owning_tuple_suffix,
                         self.vector_fancy_owning_tuple_registered)
        self.assertEqual(self.adapter.restore_vector_fancy_owning_tuple_history(
            self.vector_fancy_owning_tuple_registered, self.vector_fancy_owning_tuple_suffix),
            self.vector_fancy_owning_tuple_predecessor)

    def test_vector_fancy_owning_tuple_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorFancyStorageOwningTupleRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyStorageOwningTupleUnwindRunAtBothOptimizations']
        extractor = module('extract_vector_fancy_owning_tuple_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_fancy_owning_tuple_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11076)


    def test_vector_throwing_fancy_allocator_preserves_previous_source(self):
        self.assertEqual(self.vector_throwing_fancy_allocator_maintained + self.vector_throwing_fancy_allocator_suffix,
                         self.vector_throwing_fancy_allocator_registered)
        self.assertEqual(self.adapter.restore_vector_throwing_fancy_allocator_history(
            self.vector_throwing_fancy_allocator_registered, self.vector_throwing_fancy_allocator_suffix),
            self.vector_throwing_fancy_allocator_predecessor)

    def test_vector_throwing_fancy_allocator_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorThrowingFancyTupleReserveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorThrowingFancyTupleAppendRunAtBothOptimizations']
        extractor = module('extract_vector_throwing_fancy_allocator_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_throwing_fancy_allocator_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11078)


    def test_vector_fancy_owning_pair_preserves_previous_source(self):
        self.assertEqual(self.vector_fancy_owning_pair_maintained + self.vector_fancy_owning_pair_suffix,
                         self.vector_fancy_owning_pair_registered)
        self.assertEqual(self.adapter.restore_vector_fancy_owning_pair_history(
            self.vector_fancy_owning_pair_registered, self.vector_fancy_owning_pair_suffix),
            self.vector_fancy_owning_pair_predecessor)

    def test_vector_fancy_owning_pair_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorThrowingFancyPairReserveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorThrowingFancyPairAppendRunAtBothOptimizations']
        extractor = module('extract_vector_fancy_owning_pair_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_fancy_owning_pair_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11080)


    def test_vector_fancy_owning_elements_preserves_previous_source(self):
        self.assertEqual(self.vector_fancy_owning_elements_maintained + self.vector_fancy_owning_elements_suffix,
                         self.vector_fancy_owning_elements_registered)
        self.assertEqual(self.adapter.restore_vector_fancy_owning_elements_history(
            self.vector_fancy_owning_elements_registered, self.vector_fancy_owning_elements_suffix),
            self.vector_fancy_owning_elements_predecessor)

    def test_vector_fancy_owning_elements_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorThrowingFancyStringReserveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorThrowingFancyUniqueAppendRunAtBothOptimizations']
        extractor = module('extract_vector_fancy_owning_elements_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_fancy_owning_elements_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11082)


    def test_vector_fancy_allocator_count_preserves_previous_source(self):
        self.assertEqual(self.vector_fancy_allocator_count_maintained + self.vector_fancy_allocator_count_suffix,
                         self.vector_fancy_allocator_count_registered)
        self.assertEqual(self.adapter.restore_vector_fancy_allocator_count_history(
            self.vector_fancy_allocator_count_registered, self.vector_fancy_allocator_count_suffix),
            self.vector_fancy_allocator_count_predecessor)

    def test_vector_fancy_allocator_count_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorFancyCountScalarRunAtBothOptimizations', 'TranslateTest.CoreV2VectorThrowingFancyCountOwnerRunAtBothOptimizations']
        extractor = module('extract_vector_fancy_allocator_count_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_fancy_allocator_count_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11084)


    def test_vector_fancy_allocator_fill_preserves_previous_source(self):
        self.assertEqual(self.vector_fancy_allocator_fill_maintained + self.vector_fancy_allocator_fill_suffix,
                         self.vector_fancy_allocator_fill_registered)
        self.assertEqual(self.adapter.restore_vector_fancy_allocator_fill_history(
            self.vector_fancy_allocator_fill_registered, self.vector_fancy_allocator_fill_suffix),
            self.vector_fancy_allocator_fill_predecessor)

    def test_vector_fancy_allocator_fill_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorFancyFillScalarRunAtBothOptimizations', 'TranslateTest.CoreV2VectorThrowingFancyFillStringRunAtBothOptimizations']
        extractor = module('extract_vector_fancy_allocator_fill_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_fancy_allocator_fill_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11086)


    def test_vector_fancy_allocator_range_preserves_previous_source(self):
        self.assertEqual(self.vector_fancy_allocator_range_maintained + self.vector_fancy_allocator_range_suffix,
                         self.vector_fancy_allocator_range_registered)
        self.assertEqual(self.adapter.restore_vector_fancy_allocator_range_history(
            self.vector_fancy_allocator_range_registered, self.vector_fancy_allocator_range_suffix),
            self.vector_fancy_allocator_range_predecessor)

    def test_vector_fancy_allocator_range_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorFancyRangeAndInitializerListRunAtBothOptimizations', 'TranslateTest.CoreV2VectorThrowingFancyRangeStringRunAtBothOptimizations']
        extractor = module('extract_vector_fancy_allocator_range_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_fancy_allocator_range_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11088)


    def test_vector_fancy_allocator_vector_move_preserves_previous_source(self):
        self.assertEqual(self.vector_fancy_allocator_vector_move_maintained + self.vector_fancy_allocator_vector_move_suffix,
                         self.vector_fancy_allocator_vector_move_registered)
        self.assertEqual(self.adapter.restore_vector_fancy_allocator_vector_move_history(
            self.vector_fancy_allocator_vector_move_registered, self.vector_fancy_allocator_vector_move_suffix),
            self.vector_fancy_allocator_vector_move_predecessor)

    def test_vector_fancy_allocator_vector_move_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorFancyScalarMoveConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyOwningPairMoveConstructionRunAtBothOptimizations']
        extractor = module('extract_vector_fancy_allocator_vector_move_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_fancy_allocator_vector_move_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11090)


    def test_deque_unsigned_elements_preserves_previous_source(self):
        self.assertEqual(self.deque_unsigned_elements_maintained + self.deque_unsigned_elements_suffix,
                         self.deque_unsigned_elements_registered)
        self.assertEqual(self.adapter.restore_deque_unsigned_elements_history(
            self.deque_unsigned_elements_registered, self.deque_unsigned_elements_suffix),
            self.deque_unsigned_elements_predecessor)

    def test_deque_unsigned_elements_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2DequeUnsignedBlockBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2DequeUnsignedReferenceAndUnwindRunAtBothOptimizations']
        extractor = module('extract_deque_unsigned_elements_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.deque_unsigned_elements_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11092)


    def test_vector_fancy_allocator_vector_copy_preserves_previous_source(self):
        self.assertEqual(self.vector_fancy_allocator_vector_copy_maintained + self.vector_fancy_allocator_vector_copy_suffix,
                         self.vector_fancy_allocator_vector_copy_registered)
        self.assertEqual(self.adapter.restore_vector_fancy_allocator_vector_copy_history(
            self.vector_fancy_allocator_vector_copy_registered, self.vector_fancy_allocator_vector_copy_suffix),
            self.vector_fancy_allocator_vector_copy_predecessor)

    def test_vector_fancy_allocator_vector_copy_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2DequeByteAndBoolEndpointsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeWideAndFloatingEndpointsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyCopySelectsBufferOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2VectorThrowingFancyCopyOwnsStringsRunAtBothOptimizations']
        extractor = module('extract_vector_fancy_allocator_vector_copy_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_fancy_allocator_vector_copy_maintained, selected)
        self.assertEqual(report['selected_count'], 4)
        self.assertEqual(report['original_test_names'], 11096)


    def test_deque_scalar_iterators_preserves_previous_source(self):
        self.assertEqual(self.deque_scalar_iterators_maintained + self.deque_scalar_iterators_suffix,
                         self.deque_scalar_iterators_registered)
        self.assertEqual(self.adapter.restore_deque_scalar_iterators_history(
            self.deque_scalar_iterators_registered, self.deque_scalar_iterators_suffix),
            self.deque_scalar_iterators_predecessor)

    def test_deque_scalar_iterators_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2DequeUnsignedCrossBlockIteratorsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeDoubleAndByteIteratorBlockSizeRunAtBothOptimizations']
        extractor = module('extract_deque_scalar_iterators_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.deque_scalar_iterators_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11098)


    def test_deque_string_endpoints_preserves_previous_source(self):
        self.assertEqual(self.deque_string_endpoints_maintained + self.deque_string_endpoints_suffix,
                         self.deque_string_endpoints_registered)
        self.assertEqual(self.adapter.restore_deque_string_endpoints_history(
            self.deque_string_endpoints_registered, self.deque_string_endpoints_suffix),
            self.deque_string_endpoints_predecessor)

    def test_deque_string_endpoints_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2DequeStringCopyMoveAndIteratorsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeStringOrderedCleanupAndUnwindRunAtBothOptimizations']
        extractor = module('extract_deque_string_endpoints_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.deque_string_endpoints_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11100)


    def test_deque_unique_ptr_preserves_previous_source(self):
        self.assertEqual(self.deque_unique_ptr_maintained + self.deque_unique_ptr_suffix,
                         self.deque_unique_ptr_registered)
        self.assertEqual(self.adapter.restore_deque_unique_ptr_history(
            self.deque_unique_ptr_registered, self.deque_unique_ptr_suffix),
            self.deque_unique_ptr_predecessor)

    def test_deque_unique_ptr_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2DequeUniquePtrMoveAndIteratorsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeUniquePtrDeleterAndUnwindRunAtBothOptimizations']
        extractor = module('extract_deque_unique_ptr_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.deque_unique_ptr_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11102)


    def test_fancy_vector_move_assignment_preserves_previous_source(self):
        self.assertEqual(self.fancy_vector_move_assignment_maintained + self.fancy_vector_move_assignment_suffix,
                         self.fancy_vector_move_assignment_registered)
        self.assertEqual(self.adapter.restore_fancy_vector_move_assignment_history(
            self.fancy_vector_move_assignment_registered, self.fancy_vector_move_assignment_suffix),
            self.fancy_vector_move_assignment_predecessor)

    def test_fancy_vector_move_assignment_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorFancyPropagatingMoveAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyPropagatingMoveAssignmentUnwindRunAtBothOptimizations']
        extractor = module('extract_fancy_vector_move_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.fancy_vector_move_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11104)


    def test_deque_owning_move_swap_preserves_previous_source(self):
        self.assertEqual(self.deque_owning_move_swap_maintained + self.deque_owning_move_swap_suffix,
                         self.deque_owning_move_swap_registered)
        self.assertEqual(self.adapter.restore_deque_owning_move_swap_history(
            self.deque_owning_move_swap_registered, self.deque_owning_move_swap_suffix),
            self.deque_owning_move_swap_predecessor)

    def test_deque_owning_move_swap_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2DequeStringOwnerMoveAndSwapRunAtBothOptimizations', 'TranslateTest.CoreV2DequeUniqueOwnerMoveSwapAndUnwindRunAtBothOptimizations']
        extractor = module('extract_deque_owning_move_swap_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.deque_owning_move_swap_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11106)


    def test_deque_scalar_pointer_enum_preserves_previous_source(self):
        self.assertEqual(self.deque_scalar_pointer_enum_maintained + self.deque_scalar_pointer_enum_suffix,
                         self.deque_scalar_pointer_enum_registered)
        self.assertEqual(self.adapter.restore_deque_scalar_pointer_enum_history(
            self.deque_scalar_pointer_enum_registered, self.deque_scalar_pointer_enum_suffix),
            self.deque_scalar_pointer_enum_predecessor)

    def test_deque_scalar_pointer_enum_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2DequeObjectAndFunctionPointersRunAtBothOptimizations', 'TranslateTest.CoreV2DequeFixedEnumBlocksAndBoundsRunAtBothOptimizations']
        extractor = module('extract_deque_scalar_pointer_enum_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.deque_scalar_pointer_enum_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11108)


    def test_fancy_vector_nonpropagating_move_assignment_preserves_previous_source(self):
        self.assertEqual(self.fancy_vector_nonpropagating_move_assignment_maintained + self.fancy_vector_nonpropagating_move_assignment_suffix,
                         self.fancy_vector_nonpropagating_move_assignment_registered)
        self.assertEqual(self.adapter.restore_fancy_vector_nonpropagating_move_assignment_history(
            self.fancy_vector_nonpropagating_move_assignment_registered, self.fancy_vector_nonpropagating_move_assignment_suffix),
            self.fancy_vector_nonpropagating_move_assignment_predecessor)

    def test_fancy_vector_nonpropagating_move_assignment_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorFancyNonpropagatingMoveAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyNonpropagatingMoveAssignmentUnwindRunAtBothOptimizations']
        extractor = module('extract_fancy_vector_nonpropagating_move_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.fancy_vector_nonpropagating_move_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11110)


    def test_standard_bad_alloc_unwind_preserves_previous_source(self):
        self.assertEqual(self.standard_bad_alloc_unwind_maintained + self.standard_bad_alloc_unwind_suffix,
                         self.standard_bad_alloc_unwind_registered)
        self.assertEqual(self.adapter.restore_standard_bad_alloc_unwind_history(
            self.standard_bad_alloc_unwind_registered, self.standard_bad_alloc_unwind_suffix),
            self.standard_bad_alloc_unwind_predecessor)

    def test_standard_bad_alloc_unwind_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2StandardBadAllocRethrowAndCleanupRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyAllocatorBadAllocUnwindRunAtBothOptimizations']
        extractor = module('extract_standard_bad_alloc_unwind_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.standard_bad_alloc_unwind_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11112)


    def test_deque_owning_pair_tuple_preserves_previous_source(self):
        self.assertEqual(self.deque_owning_pair_tuple_maintained + self.deque_owning_pair_tuple_suffix,
                         self.deque_owning_pair_tuple_registered)
        self.assertEqual(self.adapter.restore_deque_owning_pair_tuple_history(
            self.deque_owning_pair_tuple_registered, self.deque_owning_pair_tuple_suffix),
            self.deque_owning_pair_tuple_predecessor)

    def test_deque_owning_pair_tuple_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2DequeOwningPairMovesAndBlocksRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOwningTupleOrderedUnwindRunAtBothOptimizations']
        extractor = module('extract_deque_owning_pair_tuple_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.deque_owning_pair_tuple_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11114)


    def test_fancy_vector_copy_assignment_preserves_previous_source(self):
        self.assertEqual(self.fancy_vector_copy_assignment_maintained + self.fancy_vector_copy_assignment_suffix,
                         self.fancy_vector_copy_assignment_registered)
        self.assertEqual(self.adapter.restore_fancy_vector_copy_assignment_history(
            self.fancy_vector_copy_assignment_registered, self.fancy_vector_copy_assignment_suffix),
            self.fancy_vector_copy_assignment_predecessor)

    def test_fancy_vector_copy_assignment_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorFancyCopyAssignmentRetainsAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyCopyAssignmentPropagatesAndUnwindsRunAtBothOptimizations']
        extractor = module('extract_fancy_vector_copy_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.fancy_vector_copy_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11116)


    def test_deque_owning_pair_tuple_copy_preserves_previous_source(self):
        self.assertEqual(self.deque_owning_pair_tuple_copy_maintained + self.deque_owning_pair_tuple_copy_suffix,
                         self.deque_owning_pair_tuple_copy_registered)
        self.assertEqual(self.adapter.restore_deque_owning_pair_tuple_copy_history(
            self.deque_owning_pair_tuple_copy_registered, self.deque_owning_pair_tuple_copy_suffix),
            self.deque_owning_pair_tuple_copy_predecessor)

    def test_deque_owning_pair_tuple_copy_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2DequeCopiesOwningPairsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeCopiesOwningTuplesAndUnwindsRunAtBothOptimizations']
        extractor = module('extract_deque_owning_pair_tuple_copy_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.deque_owning_pair_tuple_copy_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11118)


    def test_fancy_vector_record_copy_assignment_preserves_previous_source(self):
        self.assertEqual(self.fancy_vector_record_copy_assignment_maintained + self.fancy_vector_record_copy_assignment_suffix,
                         self.fancy_vector_record_copy_assignment_registered)
        self.assertEqual(self.adapter.restore_explicit_exceptions_and_typed_containers_history(
            self.fancy_vector_record_copy_assignment_registered, self.fancy_vector_record_copy_assignment_suffix),
            self.fancy_vector_record_copy_assignment_predecessor)

    def test_fancy_vector_record_copy_assignment_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2StandardLiteralExceptionsRethrowAndCleanupRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyAllocatorLiteralLengthErrorUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2DequeTrivialRecordCrossBlockIteratorsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeWideTrivialRecordMoveAndSwapRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyRecordCopyAssignmentRetainsAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyRecordCopyAssignmentPropagatesAndUnwindsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAtExplicitStdOutOfRangeRunAtBothOptimizations']
        extractor = module('extract_fancy_vector_record_copy_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.fancy_vector_record_copy_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 7)
        self.assertEqual(report['original_test_names'], 11125)


    def test_fancy_vector_record_move_assignment_preserves_previous_source(self):
        self.assertEqual(self.fancy_vector_record_move_assignment_maintained + self.fancy_vector_record_move_assignment_suffix,
                         self.fancy_vector_record_move_assignment_registered)
        self.assertEqual(self.adapter.restore_fancy_vector_record_move_assignment_history(
            self.fancy_vector_record_move_assignment_registered, self.fancy_vector_record_move_assignment_suffix),
            self.fancy_vector_record_move_assignment_predecessor)

    def test_fancy_vector_record_move_assignment_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorFancyRecordNonpropagatingMoveAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyRecordNonpropagatingMoveAssignmentUnwindRunAtBothOptimizations']
        extractor = module('extract_fancy_vector_record_move_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.fancy_vector_record_move_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11127)


    def test_vector_allocator_propagating_hook_move_preserves_previous_source(self):
        self.assertEqual(self.vector_allocator_propagating_hook_move_maintained + self.vector_allocator_propagating_hook_move_suffix,
                         self.vector_allocator_propagating_hook_move_registered)
        self.assertEqual(self.adapter.restore_vector_allocator_propagating_hook_move_history(
            self.vector_allocator_propagating_hook_move_registered, self.vector_allocator_propagating_hook_move_suffix),
            self.vector_allocator_propagating_hook_move_predecessor)

    def test_vector_allocator_propagating_hook_move_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorSourceAllocatorPropagatingHookMoveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorPropagatingOwnerHookMoveRunAtBothOptimizations']
        extractor = module('extract_vector_allocator_propagating_hook_move_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_allocator_propagating_hook_move_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11129)


    def test_vector_allocator_propagating_copy_hooks_preserves_previous_source(self):
        self.assertEqual(self.vector_allocator_propagating_copy_hooks_maintained + self.vector_allocator_propagating_copy_hooks_suffix,
                         self.vector_allocator_propagating_copy_hooks_registered)
        self.assertEqual(self.adapter.restore_vector_allocator_propagating_copy_hooks_history(
            self.vector_allocator_propagating_copy_hooks_registered, self.vector_allocator_propagating_copy_hooks_suffix),
            self.vector_allocator_propagating_copy_hooks_predecessor)

    def test_vector_allocator_propagating_copy_hooks_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorSourceAllocatorCopyHooksReuseAndTrimRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCopyHooksPropagationAndAllocationUnwindRunAtBothOptimizations']
        extractor = module('extract_vector_allocator_propagating_copy_hooks_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_allocator_propagating_copy_hooks_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11131)


    def test_vector_allocator_nonpropagating_copy_hooks_preserves_previous_source(self):
        self.assertEqual(self.vector_allocator_nonpropagating_copy_hooks_maintained + self.vector_allocator_nonpropagating_copy_hooks_suffix,
                         self.vector_allocator_nonpropagating_copy_hooks_registered)
        self.assertEqual(self.adapter.restore_vector_allocator_nonpropagating_copy_hooks_history(
            self.vector_allocator_nonpropagating_copy_hooks_registered, self.vector_allocator_nonpropagating_copy_hooks_suffix),
            self.vector_allocator_nonpropagating_copy_hooks_predecessor)

    def test_vector_allocator_nonpropagating_copy_hooks_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorNonpropagatingCopyHooksGrowAndUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorNonpropagatingCopyHooksReuseAndTrimRunAtBothOptimizations']
        extractor = module('extract_vector_allocator_nonpropagating_copy_hooks_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_allocator_nonpropagating_copy_hooks_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11133)


    def test_vector_throwing_copy_hooks_preserves_previous_source(self):
        self.assertEqual(self.vector_throwing_copy_hooks_maintained + self.vector_throwing_copy_hooks_suffix,
                         self.vector_throwing_copy_hooks_registered)
        self.assertEqual(self.adapter.restore_vector_throwing_copy_hooks_history(
            self.vector_throwing_copy_hooks_registered, self.vector_throwing_copy_hooks_suffix),
            self.vector_throwing_copy_hooks_predecessor)

    def test_vector_throwing_copy_hooks_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorCopyHookThrowAfterPropagationRunAtBothOptimizations', 'TranslateTest.CoreV2VectorCopyHookThrowReusesStorageRunAtBothOptimizations']
        extractor = module('extract_vector_throwing_copy_hooks_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_throwing_copy_hooks_maintained, selected)
        self.assertEqual(report['selected_count'], 2)
        self.assertEqual(report['original_test_names'], 11135)


    def test_vector_record_and_implicit_destroy_copy_hooks_preserves_previous_source(self):
        self.assertEqual(self.vector_record_and_implicit_destroy_copy_hooks_maintained + self.vector_record_and_implicit_destroy_copy_hooks_suffix,
                         self.vector_record_and_implicit_destroy_copy_hooks_registered)
        self.assertEqual(self.adapter.restore_vector_record_and_implicit_destroy_copy_hooks_history(
            self.vector_record_and_implicit_destroy_copy_hooks_registered, self.vector_record_and_implicit_destroy_copy_hooks_suffix),
            self.vector_record_and_implicit_destroy_copy_hooks_predecessor)

    def test_vector_record_and_implicit_destroy_copy_hooks_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorRecordCopyHooksImplicitDestroyOnThrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRecordCopyHooksImplicitDestroyRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRecordCopyHooksPropagationRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRecordCopyHooksRollbackRunAtBothOptimizations']
        extractor = module('extract_vector_record_and_implicit_destroy_copy_hooks_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_record_and_implicit_destroy_copy_hooks_maintained, selected)
        self.assertEqual(report['selected_count'], 4)
        self.assertEqual(report['original_test_names'], 11139)


    def test_vector_allocator_construction_and_assignment_preserves_previous_source(self):
        self.assertEqual(self.vector_allocator_construction_and_assignment_maintained + self.vector_allocator_construction_and_assignment_suffix,
                         self.vector_allocator_construction_and_assignment_registered)
        self.assertEqual(self.adapter.restore_vector_allocator_construction_and_assignment_history(
            self.vector_allocator_construction_and_assignment_registered, self.vector_allocator_construction_and_assignment_suffix),
            self.vector_allocator_construction_and_assignment_predecessor)

    def test_vector_allocator_construction_and_assignment_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2VectorCopyImplicitConstructDefaultRecordRunAtBothOptimizations', 'TranslateTest.CoreV2VectorCopyImplicitConstructDestroyOnlyRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyDestroyCopyDefaultRecordRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyDestroyCopyDestroyOnlyRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyDestroyHookClearRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyDestroyHookPropagatingMoveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyDestroyRecordPropagatingMoveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyDestroyUnequalMoveDestroyOnlyRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyImplicitCopyAndDefaultConstructRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyRecordCopyConstructHooksRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyRecordImplicitCopyAndDefaultConstructRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyThrowingCopyHooksReuseRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyThrowingCountFillHooksRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyThrowingMoveHooksGrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorUnequalMoveHooksFallbackRunAtBothOptimizations', 'TranslateTest.CoreV2VectorUnequalMoveHooksGrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorUnequalMoveHooksReuseRunAtBothOptimizations', 'TranslateTest.CoreV2VectorUnequalMoveImplicitConstructDefaultRecordRunAtBothOptimizations', 'TranslateTest.CoreV2VectorUnequalMoveImplicitConstructDestroyOnlyRunAtBothOptimizations', 'TranslateTest.CoreV2RejectFancyConstructEffectfulArrowRejected', 'TranslateTest.CoreV2RejectFancyRollbackAdlComparisonRejected', 'TranslateTest.CoreV2VectorFancyDestroyCopyRejectEffectfulDerefRejected', 'TranslateTest.CoreV2VectorFancyDestroyHookRejectEffectfulArrowRejected', 'TranslateTest.CoreV2VectorUnequalMoveHooksSourceIteratorOverloadRejected']
        extractor = module('extract_vector_allocator_construction_and_assignment_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_allocator_construction_and_assignment_maintained, selected)
        self.assertEqual(report['selected_count'], 24)
        self.assertEqual(report['original_test_names'], 11163)


    def test_fixed_array_stl_lifetimes_preserves_previous_source(self):
        self.assertEqual(self.fixed_array_stl_lifetimes_maintained + self.fixed_array_stl_lifetimes_suffix,
                         self.fixed_array_stl_lifetimes_registered)
        self.assertEqual(self.adapter.restore_fixed_array_stl_lifetimes_history(
            self.fixed_array_stl_lifetimes_registered, self.fixed_array_stl_lifetimes_suffix),
            self.fixed_array_stl_lifetimes_predecessor)

    def test_fixed_array_stl_lifetimes_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2ArrayDequeCopyAssignmentLargeElementRunAtBothOptimizations', 'TranslateTest.CoreV2ArrayDequeCopyAssignmentReuseAndShrinkRunAtBothOptimizations', 'TranslateTest.CoreV2ArrayDequeRecordCopyAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ArrayDequeScalarCopyAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2DequeFixedArrayAliasedFillRunAtBothOptimizations', 'TranslateTest.CoreV2DequeFixedArrayCopyMultiBlockRunAtBothOptimizations', 'TranslateTest.CoreV2DequeFixedArrayMultiBlockRunAtBothOptimizations', 'TranslateTest.CoreV2DequeFixedArrayResizeAndAssignRunAtBothOptimizations', 'TranslateTest.CoreV2DequeFixedArrayTrivialRecordEndpointsRunAtBothOptimizations', 'TranslateTest.CoreV2ExplicitDtorArrayReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ExplicitDtorSdkArrayNameRunAtBothOptimizations', 'TranslateTest.CoreV2ExplicitDtorSdkArrayTemplateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListFixedArrayCopyOperationsRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListFixedArrayElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListFixedArrayGrowAndInitializeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListFixedRecordArrayElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ListFixedArrayCopyOperationsRunAtBothOptimizations', 'TranslateTest.CoreV2ListFixedArrayElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ListFixedArrayGrowAndInitializeRunAtBothOptimizations', 'TranslateTest.CoreV2ListFixedRecordArrayElementsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyAllocatorArrayCopyRollbackExplicitDtorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyAllocatorFixedArrayCopyRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFixedArrayKnownBadAllocUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRawAllocatorCopyFixedArrayRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRawAllocatorExplicitArrayDtorRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeArrayPaddedCopyAssignmentRejected', 'TranslateTest.CoreV2RejectDequeBoolArrayBytewiseCopyRejected', 'TranslateTest.CoreV2RejectDequeOveralignedFixedArrayElementsRejected', 'TranslateTest.CoreV2RejectDequeOwningArrayElementsRejected', 'TranslateTest.CoreV2RejectExplicitDtorNontrivialSdkArrayRejected', 'TranslateTest.CoreV2RejectForwardListOwningArrayElementsRejected', 'TranslateTest.CoreV2RejectListOwningArrayElementsRejected', 'TranslateTest.CoreV2RejectVectorArrayFancyPointerEffectfulArrowRejected']
        extractor = module('extract_fixed_array_stl_lifetimes_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.fixed_array_stl_lifetimes_maintained, selected)
        self.assertEqual(report['selected_count'], 33)
        self.assertEqual(report['original_test_names'], 11196)


    def test_array_optional_lifetimes_preserves_previous_source(self):
        self.assertEqual(self.array_optional_lifetimes_maintained + self.array_optional_lifetimes_suffix,
                         self.array_optional_lifetimes_registered)
        self.assertEqual(self.adapter.restore_array_optional_lifetimes_history(
            self.array_optional_lifetimes_registered, self.array_optional_lifetimes_suffix),
            self.array_optional_lifetimes_predecessor)

    def test_array_optional_lifetimes_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2DequeEmptyArrayLifetimesRunAtBothOptimizations', 'TranslateTest.CoreV2DequeFixedEnumArrayCopyRunAtBothOptimizations', 'TranslateTest.CoreV2DequeFixedEnumRecordArrayCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ExplicitEmptyArrayDtorEvaluateOnceRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmptyArrayLifetimesRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmptyArrayLifetimesRunAtBothOptimizations', 'TranslateTest.CoreV2OptionalRawEngagedNullPayloadRunAtBothOptimizations', 'TranslateTest.CoreV2OptionalRawHasValueReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmptyArrayAllocatorFallbackRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmptyArrayFancyAllocatorUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmptyArrayRawAllocatorPropagationRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFixedArrayFancyMoveHookUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalFancyAllocatorTraitsFallbackRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalFancyAllocatorUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalRawAllocatorExplicitDtorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalRawAllocatorPropagationRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalRawMoveHookUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeArrayOfBoolBackedEnumRejected', 'TranslateTest.CoreV2RejectDequeArrayOfRecordWithEnumAndPaddingRejected', 'TranslateTest.CoreV2RejectDequeArrayOfUnfixedEnumRejected', 'TranslateTest.CoreV2RejectDequeEmptyArrayBytewiseCopyRejected', 'TranslateTest.CoreV2RejectForwardListEmptyArrayOveralignedRejected', 'TranslateTest.CoreV2RejectListEmptyArrayOveralignedRejected', 'TranslateTest.CoreV2RejectOptionalHasValueOverloadedArrowRejected', 'TranslateTest.CoreV2RejectVectorEmptyArrayPointerArrowRejected', 'TranslateTest.CoreV2RejectVectorFixedArrayMoveEffectfulPointerRejected', 'TranslateTest.CoreV2RejectVectorOptionalEffectfulFancyPointerRejected', 'TranslateTest.CoreV2RejectVectorOptionalRecordAllocatorHooksRejected']
        extractor = module('extract_array_optional_lifetimes_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.array_optional_lifetimes_maintained, selected)
        self.assertEqual(report['selected_count'], 28)
        self.assertEqual(report['original_test_names'], 11224)


    def test_vector_fancy_traits_scalar_deque_preserves_previous_source(self):
        self.assertEqual(self.vector_fancy_traits_scalar_deque_maintained + self.vector_fancy_traits_scalar_deque_suffix,
                         self.vector_fancy_traits_scalar_deque_registered)
        self.assertEqual(self.adapter.restore_vector_fancy_traits_scalar_deque_history(
            self.vector_fancy_traits_scalar_deque_registered, self.vector_fancy_traits_scalar_deque_suffix),
            self.vector_fancy_traits_scalar_deque_predecessor)

    def test_vector_fancy_traits_scalar_deque_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2DequeBoolAndEnumOptionalValuesRunAtBothOptimizations', 'TranslateTest.CoreV2DequeBoolOptionalCopyDistinguishesFalseAndEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2DequeByteEnumOptionalCopyAssignmentEngagementRunAtBothOptimizations', 'TranslateTest.CoreV2DequeByteOptionalCopyAssignmentSegmentsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeDoubleOptionalCopyAssignmentPreservesPaddingRunAtBothOptimizations', 'TranslateTest.CoreV2DequeFloatingOptionalBoundsAndUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2DequeIntegralOptionalBlockIteratorsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeIntegralOptionalCopyAssignmentPreservesPrefixBytesRunAtBothOptimizations', 'TranslateTest.CoreV2DequeIntegralOptionalFillAndAliasGrowRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalCopyConstructionAcrossSegmentsRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalMoveAssignmentRetainsSegmentReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2DequePointerOptionalCopyAssignmentNullAndPaddingRunAtBothOptimizations', 'TranslateTest.CoreV2DequePointerOptionalCountAndDefaultGrowRunAtBothOptimizations', 'TranslateTest.CoreV2DequePointerOptionalNullAndEngagedRunAtBothOptimizations', 'TranslateTest.CoreV2DequeSignedByteOptionalCopyRetainsScalarRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListIntegralOptionalOwnerCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOptionalDefaultCountAndGrowRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOptionalFixedEnumPayloadRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOptionalNullPointerPresenceRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListScalarOptionalElementStorageRunAtBothOptimizations', 'TranslateTest.CoreV2ListIntegralOptionalOwnerCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListOptionalBoolValuePresenceRunAtBothOptimizations', 'TranslateTest.CoreV2ListOptionalDefaultCountAndGrowRunAtBothOptimizations', 'TranslateTest.CoreV2ListOptionalFloatingPayloadRunAtBothOptimizations', 'TranslateTest.CoreV2ListScalarOptionalElementStorageRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorTrivialTransferRecordDefaultEffectsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyAllocatorConstructRollbackBeforeCallerGuardRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyAllocatorFallbackDestroyCopyAndMoveUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorIntegralPairAllocatorFailedFillRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPaddedPairMemberwisePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRawAllocatorImplicitDestroyReplacementUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRawAllocatorNontrivialDestructorMoveUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRawAllocatorNontrivialDestructorUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRawAllocatorRecordFallbackConstructAndDestroyRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRawAllocatorRecordImplicitDestroyUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScalarPairAllocatorCopySuffixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorStatelessAllocatorObservableEqualMoveRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeOptionalCountSourceRecordRejected', 'TranslateTest.CoreV2RejectDequeOptionalOwningPayloadRejected', 'TranslateTest.CoreV2RejectDequeOptionalSourceRecordRejected', 'TranslateTest.CoreV2RejectDequeOwningOptionalCopyWithUnprovedRepresentationRejected', 'TranslateTest.CoreV2RejectForwardListDefaultOptionalRecordPayloadRejected', 'TranslateTest.CoreV2RejectListDefaultOptionalOwningPayloadRejected', 'TranslateTest.CoreV2RejectListOptionalRecordElementRejected', 'TranslateTest.CoreV2RejectVectorAllocatorUnprovedNontrivialMoveConstructionRejected', 'TranslateTest.CoreV2RejectVectorBoolPairAllocatorCopyHooksRejected', 'TranslateTest.CoreV2RejectVectorFancyAllocatorPotentiallyThrowingElementDestructorRejected', 'TranslateTest.CoreV2RejectVectorFancyRecordEffectfulPointerDecrementRejected', 'TranslateTest.CoreV2RejectVectorNontrivialRecordAssignmentUnderCopyHookRejected', 'TranslateTest.CoreV2RejectVectorPotentiallyThrowingElementDestructorRejected', 'TranslateTest.CoreV2RejectVectorStatelessAllocatorComparisonObservesIdentityRejected']
        extractor = module('extract_vector_fancy_traits_scalar_deque_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.vector_fancy_traits_scalar_deque_maintained, selected)
        self.assertEqual(report['selected_count'], 51)
        self.assertEqual(report['original_test_names'], 11275)


    def test_typed_optional_array_allocator_preserves_previous_source(self):
        self.assertEqual(self.typed_optional_array_allocator_maintained + self.typed_optional_array_allocator_suffix,
                         self.typed_optional_array_allocator_registered)
        self.assertEqual(self.adapter.restore_typed_optional_array_allocator_history(
            self.typed_optional_array_allocator_registered, self.typed_optional_array_allocator_suffix),
            self.typed_optional_array_allocator_predecessor)

    def test_typed_optional_array_allocator_extracts_exact_programs(self):
        selected = ['TranslateTest.CoreV2DequeIteratorArrowOptionalPresenceEvaluatesReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalArrayIteratorArrowAcrossBlocksRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalIntegralArrayCopyGrowAndStealRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalSmallArrayIteratorsAndCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOptionalFixedArrayDefaultGrowAndCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListOptionalFixedArrayNodeStorageAndCopyRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyAllocatorEqualMoveAndSelfMoveRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyAllocatorReplacementAllocationFailureRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyAllocatorUninstantiatedMoveOverloadAndFillRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeOptionalSmallArrayCopyAssignmentWithoutByteProofRejected', 'TranslateTest.CoreV2RejectDequeOptionalWideArrayCopyAssignmentWithoutByteProofRejected', 'TranslateTest.CoreV2RejectOptionalPresenceFromUnprovedSourceArrowReceiverRejected', 'TranslateTest.CoreV2RejectVectorFancyAllocatorLazyMoveOverloadWithVectorCopyRejected', 'TranslateTest.CoreV2RejectVectorFancyAllocatorSelectedMoveWithoutOwnedDefinitionRejected', 'TranslateTest.CoreV2RejectVectorFancyAllocatorUninstantiatedMoveWithoutOwnedDefinitionRejected']
        extractor = module('extract_typed_optional_array_allocator_tests', 'utils/ci/extract_cpp_gtests.py')
        _, report = extractor.extract(self.typed_optional_array_allocator_maintained, selected)
        self.assertEqual(report['selected_count'], 15)
        self.assertEqual(report['original_test_names'], 11290)


    def test_bounded_width_optionals_preserve_exact_history(self):
        self.assertEqual(self.bounded_width_maintained + self.bounded_width_suffix, self.bounded_width_registered)
        self.assertEqual(hashlib.sha256(self.bounded_width_predecessor).hexdigest(), '1e0fb0d8aaa4ed57e6eccbfc03d2aa81eea80bf36594dd8dd62b1ebdfb1e1198')
        with self.assertRaises(AssertionError):
            self.adapter.restore_bounded_width_optional_containers_history(
                b'changed' + self.bounded_width_registered, self.bounded_width_suffix)


    def test_bounded_width_optionals_extract_exact_programs(self):
        source, report = self.extractor.extract(self.bounded_width_maintained, ['TranslateTest.CoreV2DequeOptionalSmallArrayCopyAssignmentPromotedRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalWideArrayCopyAssignmentPromotedRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalFixedArrayOneCopyAndSegmentBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalUnsignedArrayThreeCopyAndShrinkRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalWideFixedArrayCopySegmentBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalWideUintArrayCopySegmentBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedOptionalByteAndShortArrayNodeLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeOptionalArrayOverCheckedWidthRejected', 'TranslateTest.CoreV2RejectLinkedOptionalBoolArrayWithoutLayoutProofRejected', 'TranslateTest.CoreV2RejectVectorFloatingArrayOptionalAllocatorHookWithoutProofRejected', 'TranslateTest.CoreV2VectorOptionalArrayFancyCopyHookUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalArrayRawMoveHookUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalWideIntArrayRawMoveUnwindRunAtBothOptimizations'])
        self.assertEqual(report['selected_count'], 13)
        self.assertEqual(report['original_test_names'], 11301)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), '7046a422aa300c954fe63408e6aebe75a273e1678bb761f91dbbe48c5c3da198')


    def test_checked_optional_lifetimes_optionals_preserve_exact_history(self):
        self.assertEqual(self.checked_optional_lifetimes_maintained + self.checked_optional_lifetimes_suffix, self.checked_optional_lifetimes_registered)
        self.assertEqual(hashlib.sha256(self.checked_optional_lifetimes_predecessor).hexdigest(), 'afe29fe1cd6ee5836dcedd438f06fc53bb78a6871b44ac3bd3ba39a769fe2dab')
        with self.assertRaises(AssertionError):
            self.adapter.restore_checked_optional_lifetimes_optionals_history(
                b'altered' + self.checked_optional_lifetimes_registered, self.checked_optional_lifetimes_suffix)


    def test_checked_optional_lifetimes_optionals_extract_all_exact_programs(self):
        source, report = self.extractor.extract(self.checked_optional_lifetimes_maintained, ['TranslateTest.CoreV2RejectLinkedOptionalBoolArrayWithoutLayoutProofRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalFixedEnumArrayCopyPrefixRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedOptionalFixedEnumArrayLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2RejectListOptionalNonfixedEnumArrayWithoutProofRejected', 'TranslateTest.CoreV2VectorOptionalFixedEnumArrayMoveUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2DequeBoolArrayOptionalCopySegmentBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalFloatArrayCopyAndSegmentBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2DequePromotedBoolArrayDefaultValueRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListBoolArrayOptionalMoveLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedOptionalFloatDoubleArrayNodeLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeOptionalBoolArrayOvercheckedWidthRejected', 'TranslateTest.CoreV2RejectLinkedOptionalLongDoubleArrayUnprovedLayoutRejected', 'TranslateTest.CoreV2VectorOptionalBoolArrayFancyAllocatorUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalDoubleArrayAllocatorMoveUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalFloatArrayConstructOnlyAndAllocationUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalConstPointerArrayCopyBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2ListForwardListOptionalPointerArrayAliasesRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeOptionalFunctionPointerArrayUnprovedRejected', 'TranslateTest.CoreV2RejectFancyDefaultHookEffectfulArrowRejected', 'TranslateTest.CoreV2RejectFancyDefaultHookRecordCustomDestroyRunAtBothOptimizations', 'TranslateTest.CoreV2RejectListOptionalPointerToRecordArrayUnprovedRejected', 'TranslateTest.CoreV2VectorFancyDefaultHookRecordClearFallbackRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyDefaultHookRecordPrefixUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalPointerArrayAllocatorFailureRunAtBothOptimizations', 'TranslateTest.CoreV2RejectFancyDefaultExplicitDestroyEffectfulArrowRejected', 'TranslateTest.CoreV2RejectFancyDefaultHookPotentiallyThrowingDestroyRejected', 'TranslateTest.CoreV2VectorFancyDefaultHookExplicitDestroyPrefixUnwindRunAtBothOptimizations'])
        self.assertEqual(report['selected_count'], 27)
        self.assertEqual(report['original_test_names'], 11327)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), 'b63db278a3a256900bdce7213aad691fc257b9a498b6532b7bb672f4bc900578')


    def test_counted_hooks_padded_optionals_preserve_exact_history(self):
        self.assertEqual(self.padded_optionals_maintained + self.padded_optionals_suffix, self.padded_optionals_registered)
        self.assertEqual(hashlib.sha256(self.padded_optionals_predecessor).hexdigest(), '10ccfaf3efeb501b44eb2f19c9aa7af9fa3ca7121af2943e59ba50dcec909623')
        with self.assertRaises(AssertionError):
            self.adapter.restore_counted_hooks_padded_optionals_history(self.padded_optionals_registered + b'!',
                                                                         self.padded_optionals_suffix)

    def test_counted_hooks_padded_optionals_preserve_every_selected_body(self):
        source, report = self.extractor.extract(self.padded_optionals_maintained, ['TranslateTest.CoreV2VectorFancyFillExplicitDestroyClearOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyFillExplicitDestroyPrefixBeforeCallerRunAtBothOptimizations', 'TranslateTest.CoreV2RejectFancyFillExplicitDestroyEffectfulDecrementRejected', 'TranslateTest.CoreV2RejectFancyFillPotentiallyThrowingDestroyRejected', 'TranslateTest.CoreV2DequeEmptyArrayOptionalCopySegmentBoundariesRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedEmptyArrayOptionalNodeLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmptyArrayOptionalFancyCopyUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeEmptyOptionalArrayExtendedFloatRejected', 'TranslateTest.CoreV2RejectVectorEmptyArrayOptionalSubscriptRejected', 'TranslateTest.CoreV2DequeDenseRecordArrayOptionalCopySegmentsRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedDenseRecordArrayOptionalLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDenseRecordArrayOptionalFancyCopyUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeOptionalArrayOfPaddedSourceRecordRejected', 'TranslateTest.CoreV2DequeEmptyArrayOptionalCopySegmentBoundariesThroughOptionalArrowRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedEmptyArrayOptionalNodeLifetimeThroughOptionalArrowRunAtBothOptimizations', 'TranslateTest.CoreV2OptionalArrayArrowObserversEvaluateReceiverOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmptyArrayOptionalFancyCopyUnwindThroughOptionalArrowRunAtBothOptimizations', 'TranslateTest.CoreV2RejectArrayCapacityThroughArbitraryArrowRejected', 'TranslateTest.CoreV2VectorFancyDualCountAllocatorPrefixUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFancyDualCountAllocatorClearAndPopRunAtBothOptimizations', 'TranslateTest.CoreV2RejectFancyDualCountAllocatorPossiblyThrowingDestroyRejected', 'TranslateTest.CoreV2RejectFancyDualCountAllocatorEffectfulDecrementRejected', 'TranslateTest.CoreV2LinkedOptionalArrayNaturalFieldPaddingRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedOptionalArrayNaturalTailPaddingRunAtBothOptimizations', 'TranslateTest.CoreV2RejectLinkedOptionalArrayExplicitRecordAlignmentRejected', 'TranslateTest.CoreV2RejectLinkedOptionalArrayPackedRecordRejected', 'TranslateTest.CoreV2VectorOptionalRecordArrayFixedEnumFieldAndAllocatorUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalRecordArraysWithFixedEnumFieldRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedOptionalRecordArrayWithFixedEnumFieldRunAtBothOptimizations', 'TranslateTest.CoreV2RejectLinkedOptionalRecordArrayWithBoolBackedEnumFieldRejected', 'TranslateTest.CoreV2RejectLinkedOptionalRecordArrayWithUnfixedEnumFieldRejected', 'TranslateTest.CoreV2ListEmplaceBackReleasesOnlyFailedNodeBeforeUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceBackExceptionKeepsEmptyOwnerReusableRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceFrontExceptionKeepsEmptyOwnerReusableRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceFrontReleasesOnlyFailedNodeBeforeUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2RejectForwardListEmplaceAfterThrowingNodeRejected'])
        self.assertEqual(report['selected_count'], 36)
        self.assertEqual(report['original_test_names'], 11363)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), '20172ca0edfc7f8acd105cae2bfc0ec81597fc79b51e6d9112f0cd6b65948f4f')


    def test_record_pointer_positional_preserves_historical_guards(self):
        self.assertEqual(self.record_pointer_positional_maintained + self.record_pointer_positional_suffix,
                         self.record_pointer_positional_registered)
        self.assertEqual(hashlib.sha256(self.record_pointer_positional_predecessor).hexdigest(), 'aa72daaafb88fc666b898e340387068cd5ca9563064c236c562be8a600560dd1')
        with self.assertRaises(AssertionError):
            self.adapter.restore_record_pointer_positional_predecessor(
                self.record_pointer_positional_registered + b'!', self.record_pointer_positional_suffix)

    def test_record_pointer_positional_preserves_every_selected_body(self):
        source, report = self.extractor.extract(self.record_pointer_positional_maintained, ['TranslateTest.CoreV2DequeOptionalConstRecordPointerArrayTypedCopyRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalEmptyArrayOfOwnedRecordPointerRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceAfterFailureKeepsEmptyOwnerReusableRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceAfterPreservesSuccessorRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedOptionalEmptyArrayOfConstRecordPointerRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedOptionalRecordPointerArrayAliasingRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceFrontReleasesUnlinkedNodeRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceMiddlePreservesIteratorAndLinksRunAtBothOptimizations', 'TranslateTest.CoreV2ListOptionalOwnedRecordPointerArrayDistinctEngagementRunAtBothOptimizations', 'TranslateTest.CoreV2RejectListOptionalPointerToIncompleteRecordArrayRejected', 'TranslateTest.CoreV2RejectListOptionalRecordPointerToNontrivialElementRejected', 'TranslateTest.CoreV2RejectListRawRecordPointerArrayDoesNotInheritOptionalProofRejected', 'TranslateTest.CoreV2RejectOptionalArrayOfVolatileRecordPointersRejected', 'TranslateTest.CoreV2VectorOptionalRecordPointerArrayAllocatorUnwindRunAtBothOptimizations'])
        self.assertEqual(report['selected_count'], 14)
        self.assertEqual(report['original_test_names'], 11375)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), 'b55ff4366c7b4d505bd4a84a80abdcdeff1f0bd9f9c5ed2c103682b3c2146c46')


    def test_heap_owner_operands_preserves_historical_guards(self):
        self.assertEqual(self.heap_owner_operands_maintained + self.heap_owner_operands_suffix,
                         self.heap_owner_operands_registered)
        self.assertEqual(hashlib.sha256(self.heap_owner_operands_predecessor).hexdigest(), '3a56973bd66c5d93322de3e1b8478ef27dbf0430c27bfaf62bd5ed302623db3b')
        with self.assertRaises(AssertionError):
            self.adapter.restore_heap_owner_operands_predecessor(
                self.heap_owner_operands_registered + b'!', self.heap_owner_operands_suffix)

    def test_heap_owner_operands_preserves_every_selected_body(self):
        source, report = self.extractor.extract(self.heap_owner_operands_maintained, ['TranslateTest.CoreV2DequeOptionalDenseDoubleRecordArrayRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalDenseIeeeAndBoolFieldArrayCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceAfterTwoScalarsRollsBackRunAtBothOptimizations', 'TranslateTest.CoreV2HeapVectorSelectedAllocatorConstructorRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceTwoScalarsRollsBackBeforeLinkRunAtBothOptimizations', 'TranslateTest.CoreV2ListOptionalPaddedArrayIeeeFieldRecordsRunAtBothOptimizations', 'TranslateTest.CoreV2OptionalArrowArrayEndpointsAliasAndEvaluateOnceRunAtBothOptimizations', 'TranslateTest.CoreV2RejectArbitraryArrowArrayEndpointRejected', 'TranslateTest.CoreV2RejectDequeOptionalArrayWithIeeeRecordPaddingRejected', 'TranslateTest.CoreV2RejectForwardListThrowingConstructorWithThreeScalarsRejected', 'TranslateTest.CoreV2RejectListOptionalArrayWithBoolBitfieldRejected', 'TranslateTest.CoreV2RejectListOptionalArrayWithExtendedFloatFieldRejected', 'TranslateTest.CoreV2RejectListTwoScalarThrowingEmplacementWithDefaultRejected', 'TranslateTest.CoreV2RejectOptionalArrowEmptyArrayEndpointRejected', 'TranslateTest.CoreV2RejectThrowingVectorInBorrowedPlacementStorageRejected', 'TranslateTest.CoreV2RejectThrowingVectorNewInsideConditionalRejected', 'TranslateTest.CoreV2VectorHeapOwnerAllocatorAllocateThrowsBeforeBufferRunAtBothOptimizations', 'TranslateTest.CoreV2VectorHeapOwnerAllocatorConstructUnwindsPrefixAndRawOwnerRunAtBothOptimizations', 'TranslateTest.CoreV2VectorHeapOwnerZeroCountAndFailedFirstElementRunAtBothOptimizations'])
        self.assertEqual(report['selected_count'], 19)
        self.assertEqual(report['original_test_names'], 11393)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), '7865e29878d33ea5e7931785dce42e297538f73139bb986f35754e03d8835515')


    def test_typed_allocator_state_preserves_historical_guards(self):
        self.assertEqual(self.typed_allocator_state_maintained + self.typed_allocator_state_suffix,
                         self.typed_allocator_state_registered)
        self.assertEqual(hashlib.sha256(self.typed_allocator_state_predecessor).hexdigest(), '00570d764da7e97fd49e155bcb1eb3b354b29e1d1096d1af5f3bc486d69b0611')
        with self.assertRaises(AssertionError):
            self.adapter.restore_typed_allocator_state_predecessor(
                self.typed_allocator_state_registered + b'!', self.typed_allocator_state_suffix)

    def test_typed_allocator_state_preserves_every_selected_body(self):
        source, report = self.extractor.extract(self.typed_allocator_state_maintained, ['TranslateTest.CoreV2DequeOptionalDirectRecordEngagementRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalRecordCountRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalRecordPushRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOptionalRecordDisengagedNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ListOptionalDirectRecordReverseRunAtBothOptimizations', 'TranslateTest.CoreV2ListOptionalRecordCopyAndReverseRunAtBothOptimizations', 'TranslateTest.CoreV2OptionalDenseRecordPlainControlRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeDirectRecordBitfieldRejected', 'TranslateTest.CoreV2RejectDequeDirectRecordMutableRejected', 'TranslateTest.CoreV2RejectDequeDirectRecordNestedRejected', 'TranslateTest.CoreV2RejectDequeDirectRecordOversizeRejected', 'TranslateTest.CoreV2RejectDequeDirectRecordPaddingRejected', 'TranslateTest.CoreV2RejectListDirectRecordEffectfulDestructorRejected', 'TranslateTest.CoreV2RejectVectorDefaultAllocatorCtorThrowsRejected', 'TranslateTest.CoreV2RejectVectorDefaultAllocatorExplicitPotentialThrowRejected', 'TranslateTest.CoreV2RejectVectorDefaultAllocatorNonemptyBodyRejected', 'TranslateTest.CoreV2RejectVectorDefaultAllocatorObservableInitCallRejected', 'TranslateTest.CoreV2RejectVectorDefaultAllocatorPartiallyInitializedRejected', 'TranslateTest.CoreV2RejectVectorOptionalDirectRecordPaddingRejected', 'TranslateTest.CoreV2VectorCountAndEmptyStatefulDefaultAllocatorLiteralsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralAllocatorNoexceptIntCountRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralAllocatorNoexceptIntEmptyCountRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralAllocatorNoexceptIntUintBoolCountRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralAllocatorNoexceptIntUintBoolEmptyCountRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralAllocatorNoexceptIntUintEmptyCountRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralDefaultAllocatorStateRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalDirectRecordFancyCopyUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalRecordAllocatorHooksRunAtBothOptimizations'])
        self.assertEqual(report['selected_count'], 28)
        self.assertEqual(report['original_test_names'], 11415)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), 'dec5d40b669e41434d95140aa164467122c73eb29987fbe6ac8922e6aa5f85a0')


    def test_bounded_linked_arguments_preserves_historical_guards(self):
        self.assertEqual(self.bounded_linked_arguments_maintained + self.bounded_linked_arguments_suffix,
                         self.bounded_linked_arguments_registered)
        self.assertEqual(hashlib.sha256(self.bounded_linked_arguments_predecessor).hexdigest(), '1e3aa7a7074883c68dc78a68faa41ec38412a2cc677df9adf6baba83905592f7')
        with self.assertRaises(AssertionError):
            self.adapter.restore_bounded_linked_arguments_predecessor(
                self.bounded_linked_arguments_registered + b'!', self.bounded_linked_arguments_suffix)

    def test_bounded_linked_arguments_preserves_every_selected_body(self):
        source, report = self.extractor.extract(self.bounded_linked_arguments_maintained, ['TranslateTest.CoreV2ForwardListEmplaceAfterFiveScalarsUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceAfterTrailingLiteralsUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListThreeScalarConstructorRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceBackExplicitUnusedDefaultRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceBackThrowOmittedLiteralRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceFiveScalarsUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceTrailingLiteralsUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListSuppliedDefaultedParameterRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2RejectForwardListThrowingEmplaceWithBaseRejected', 'TranslateTest.CoreV2RejectListThrowingEmplaceDefaultCallsHelperRejected', 'TranslateTest.CoreV2RejectListThrowingEmplaceDefaultConversionRejected', 'TranslateTest.CoreV2RejectListThrowingEmplaceDefaultReferenceRejected', 'TranslateTest.CoreV2RejectVectorAllocatorCountAddAfterMaskRejected', 'TranslateTest.CoreV2RejectVectorAllocatorCountMaskAboveLimitRejected', 'TranslateTest.CoreV2RejectVectorAllocatorCountRemainderAboveLimitRejected', 'TranslateTest.CoreV2RejectVectorAllocatorCountSignedRemainderRejected', 'TranslateTest.CoreV2RejectVectorAllocatorCountUnprovedDivisorRejected', 'TranslateTest.CoreV2VectorAllocatorMaskOnLeftAtLiteralMaximumRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorMaskOnRightAtLiteralMaximumRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorMaskedFillAllocationAndConstructionUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorRemainderFillAllocationAndConstructionUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorSizeTypeRemainderAtMaximumRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorUnsignedRemainderAtMaximumRunAtBothOptimizations'])
        self.assertEqual(report['selected_count'], 23)
        self.assertEqual(report['original_test_names'], 11436)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), '59a7f7325ef3add0290080d9dc9f39bea0478fe20e643c3f7c84bfc80bbdbe67')


    def test_conditional_owner_addresses_preserves_historical_guards(self):
        self.assertEqual(self.conditional_owner_addresses_maintained + self.conditional_owner_addresses_suffix,
                         self.conditional_owner_addresses_registered)
        self.assertEqual(hashlib.sha256(self.conditional_owner_addresses_predecessor).hexdigest(), '8c01968740e7eaf65243d73b045857dbc67ccec3950d70b79367510b6d50e098')
        with self.assertRaises(AssertionError):
            self.adapter.restore_conditional_owner_addresses_predecessor(
                self.conditional_owner_addresses_registered + b'!', self.conditional_owner_addresses_suffix)

    def test_conditional_owner_addresses_preserves_every_selected_body(self):
        source, report = self.extractor.extract(self.conditional_owner_addresses_maintained, ['TranslateTest.CoreV2ConditionalVectorNewAllocatorConstructorRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListConstRecordAddressArrayTypedCopyAndMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ListArrayOfRecordPointersValueInitializationRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordAddressArrayAtCheckedExtentRunAtBothOptimizations', 'TranslateTest.CoreV2ListRecordAddressArrayTypedCopyGrowthAndAliasRunAtBothOptimizations', 'TranslateTest.CoreV2RejectListRecordAddressArrayAboveCheckedExtentRejected', 'TranslateTest.CoreV2RejectListRecordAddressArrayIncompletePointeeRejected', 'TranslateTest.CoreV2RejectListRecordAddressArrayOwningPointeeRejected', 'TranslateTest.CoreV2RejectListRecordAddressArrayVolatilePointeeRejected', 'TranslateTest.CoreV2RejectVectorAllocatorConditionalCountNegativeRejected', 'TranslateTest.CoreV2RejectVectorAllocatorConditionalCountUncheckedAlternativeRejected', 'TranslateTest.CoreV2RejectVectorAllocatorConditionalCountUnsafeAlternativeRejected', 'TranslateTest.CoreV2RejectVectorAllocatorLiteralPlusMaskAboveMaximumRejected', 'TranslateTest.CoreV2RejectVectorAllocatorOffsetUncheckedSumRejected', 'TranslateTest.CoreV2RejectVectorConditionalHeapOwnerBorrowedAlternativeRejected', 'TranslateTest.CoreV2RejectVectorConditionalHeapOwnerNestedAlternativeRejected', 'TranslateTest.CoreV2RejectVectorConditionalHeapOwnerPlacementStorageRejected', 'TranslateTest.CoreV2VectorAllocatorConditionalBoundsOnlyReadSelectedArmRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorConditionalCountBothFailureStagesRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorConditionalCountLiteralArmsQueryOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorConditionalCountNestedInSelectedArmRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorLiteralPlusMaskAtMaximumRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorMaskPlusLiteralAtMaximumRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorOffsetBoundedCountUnwindsPrefixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorAllocatorWideRemainderPlusLiteralRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConditionalHeapOwnerBothArmsUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConditionalHeapOwnerOneArmUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConditionalNullAndFailedBufferReleaseRunAtBothOptimizations'])
        self.assertEqual(report['selected_count'], 28)
        self.assertEqual(report['original_test_names'], 11462)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), 'f447c01f167e20e85813b934c9e9051db798348c12dcce1344cd763c45466cfc')


    def test_growth_nested_owners_preserves_historical_guards(self):
        self.assertEqual(self.growth_nested_owners_maintained + self.growth_nested_owners_suffix,
                         self.growth_nested_owners_registered)
        self.assertEqual(hashlib.sha256(self.growth_nested_owners_predecessor).hexdigest(), '310f5a4e94939d5d5765bf9e08a1af2c914961f929c35be9c9c4511c13ddf005')
        with self.assertRaises(AssertionError):
            self.adapter.restore_growth_nested_owners_predecessor(
                self.growth_nested_owners_registered + b'!', self.growth_nested_owners_suffix)

    def test_growth_nested_owners_preserves_every_selected_body(self):
        source, report = self.extractor.extract(self.growth_nested_owners_maintained, ['TranslateTest.CoreV2DequeDirectNestedRecordEngagementRunAtBothOptimizations', 'TranslateTest.CoreV2DequeNestedKeyOptionalCopyAndResetRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListNestedKeyOptionalRepeatRunAtBothOptimizations', 'TranslateTest.CoreV2ListNestedKeyOptionalTypedLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2NestedVectorAllocationRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeNestedKeyInnerPaddingRejected', 'TranslateTest.CoreV2RejectDequeNestedKeyMutableChildRejected', 'TranslateTest.CoreV2RejectDequeNestedKeyTooDeepRejected', 'TranslateTest.CoreV2RejectVectorNestedChoiceOverDepthRejected', 'TranslateTest.CoreV2RejectVectorNestedChoicePlacementNewRejected', 'TranslateTest.CoreV2RejectVectorNestedChoiceUnknownBorrowRejected', 'TranslateTest.CoreV2RejectVectorReserveDynamicMaskTooLargeRejected', 'TranslateTest.CoreV2RejectVectorReserveUnboundedAlternativeRejected', 'TranslateTest.CoreV2RejectVectorReserveUnsafeConditionalSizeRejected', 'TranslateTest.CoreV2RejectVectorResizeOverflowOffsetRejected', 'TranslateTest.CoreV2RejectVectorResizeUnsafeRemainderRejected', 'TranslateTest.CoreV2RejectVectorResizeVariableDivisorRejected', 'TranslateTest.CoreV2VectorNestedChoiceLeftArmFailureRunAtBothOptimizations', 'TranslateTest.CoreV2VectorNestedChoiceRightArmFailureRunAtBothOptimizations', 'TranslateTest.CoreV2VectorNestedChoiceUnselectedBranchesRunAtBothOptimizations', 'TranslateTest.CoreV2VectorReserveBoundedRelocationRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2VectorReserveOffsetRollsBackPrefixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorResizeBoundedDefaultRelocationRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2VectorResizeCheckedFillAliasRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceReserveCountChoiceNoOpRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceReserveSmallMaskOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceResizeExactRemainderRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceResizeTwoCheckedArmsRunAtBothOptimizations'])
        self.assertEqual(report['selected_count'], 28)
        self.assertEqual(report['original_test_names'], 11488)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), 'e2ce34cce6831401255c5c1c91db9b6a74fd230ea1f6e89761c3fa1dcf459903')


    def test_aggregate_ownership_preserves_historical_guards(self):
        self.assertEqual(self.aggregate_ownership_maintained + self.aggregate_ownership_suffix,
                         self.aggregate_ownership_registered)
        self.assertEqual(hashlib.sha256(self.aggregate_ownership_predecessor).hexdigest(), '93740f3d37058a146904e82f4a1216f428c6dff485ab068c83d3ae23ce47ed82')
        with self.assertRaises(AssertionError):
            self.adapter.restore_aggregate_ownership_predecessor(
                self.aggregate_ownership_registered + b'!', self.aggregate_ownership_suffix)

    def test_aggregate_ownership_preserves_every_selected_body(self):
        source, report = self.extractor.extract(self.aggregate_ownership_maintained, ['TranslateTest.CoreV2DeepConditionalVectorAllocationRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2DequeDeepOptionalAggregateEngagementRunAtBothOptimizations', 'TranslateTest.CoreV2DequeOptionalDeepKeyEngagementRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOptionalDeepKeyCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListOptionalDeepKeyNaturalPaddingRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeDeepKeyBitfieldRejected', 'TranslateTest.CoreV2RejectDequeDeepKeyInnerPaddingRejected', 'TranslateTest.CoreV2RejectDequeDeepKeyMutableLeafRejected', 'TranslateTest.CoreV2RejectVectorDeepChoiceBorrowedFirstRejected', 'TranslateTest.CoreV2RejectVectorDeepChoiceBorrowedLastRejected', 'TranslateTest.CoreV2RejectVectorDeepChoicePlacementNewRejected', 'TranslateTest.CoreV2RejectVectorOptionalNestedKeyBitfieldRejected', 'TranslateTest.CoreV2RejectVectorOptionalNestedKeyDefaultMemberRejected', 'TranslateTest.CoreV2RejectVectorOptionalNestedKeyMutableRejected', 'TranslateTest.CoreV2RejectVectorOptionalNestedKeyPaddingRejected', 'TranslateTest.CoreV2RejectVectorOptionalNestedKeyTailPaddingRejected', 'TranslateTest.CoreV2RejectVectorOptionalNestedKeyWideRejected', 'TranslateTest.CoreV2VectorDeepBranchAlternateOwnerUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDeepBranchInsideOutOwnerUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDeepBranchLeftOwnerFirstThrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDeepBranchLeftStackSpillUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDeepBranchNullAndDelayedUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDeepBranchRightOwnerLastThrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalNestedKeyFancyCopyUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalNestedKeyFancyFailAfterEmptyRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalNestedKeyFancyFailAfterValueRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalNestedKeyFancyFailFirstRunAtBothOptimizations', 'TranslateTest.CoreV2VectorOptionalNestedKeyFancyFloatRunAtBothOptimizations'])
        self.assertEqual(report['selected_count'], 28)
        self.assertEqual(report['original_test_names'], 11514)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), 'fb58ce7573b97d592bad4039c3ea09ae5065fcf2e3baa3ca2438724290ab064d')


    def test_linked_rebind_preserves_historical_guards(self):
        self.assertEqual(self.linked_rebind_maintained + self.linked_rebind_suffix,
                         self.linked_rebind_registered)
        self.assertEqual(hashlib.sha256(self.linked_rebind_predecessor).hexdigest(), '1a299ff19370ffc7e4224df218639b26959d801ce47160036888849c24628410')
        with self.assertRaises(AssertionError):
            self.adapter.restore_linked_rebind_predecessor(
                self.linked_rebind_registered + b'!', self.linked_rebind_suffix)

    def test_linked_rebind_preserves_every_selected_body(self):
        source, report = self.extractor.extract(self.linked_rebind_maintained, ['TranslateTest.CoreV2ForwardListCopyPlainFieldsDetachedRangeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyPlainFieldsSelfPushRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopySourceAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCountConstructionProvedPlainCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceCheckedIntegerDefaultRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceProvedPlainRecordMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEraseRangeSourceAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListFreeSwapSourceAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInitializerListConstructionProvedPlainCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertInitializerListProvedPlainCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertIteratorRangeProvedPlainCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListLongSourceAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPushFrontProvedPlainRecordCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPushFrontProvedPlainRecordMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListSpliceSingleSourceAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListStatelessRebindRangeAssignmentRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListStatelessRebindReverseAndEraseRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListStatelessRebindSplicePreservesAddressRunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyPlainFieldsCountAndInsertRunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyPlainFieldsSelfAliasedFillRunAtBothOptimizations', 'TranslateTest.CoreV2ListCountAssignmentProvedPlainGrowthCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListCountConstructionProvedPlainCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceCheckedIntegerDefaultRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceRepresentableIntMaximumDefaultRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceRepresentableShortDefaultRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertCountProvedPlainRecordCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertPointerRangeProvedPlainCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListRangeAssignmentProvedPlainGrowthCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListRangeConstructionProvedPlainCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListResizeFillProvedPlainRecordCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListStatelessRebindCopyGrowsIndependentChainRunAtBothOptimizations', 'TranslateTest.CoreV2ListStatelessRebindCountInsertAndEraseRunAtBothOptimizations', 'TranslateTest.CoreV2ListStatelessRebindReverseStableNodeRunAtBothOptimizations', 'TranslateTest.CoreV2ListThrowingEmplaceDefaultConversionRunAtBothOptimizations', 'TranslateTest.CoreV2ListUserDefinedIntegerAllocatorRunAtBothOptimizations', 'TranslateTest.CoreV2RejectForwardListRebindEffectfulConversionRejected', 'TranslateTest.CoreV2RejectListCopyCallsOwnedHelperInFieldRejected', 'TranslateTest.CoreV2RejectListCopyMutatingMemberReadRejected', 'TranslateTest.CoreV2RejectListCopyNonemptyBodyThrowRejected', 'TranslateTest.CoreV2RejectListEmplaceBoolDefaultThroughConversionRejected', 'TranslateTest.CoreV2RejectListEmplaceIntegerDefaultExpressionRejected', 'TranslateTest.CoreV2RejectListEmplaceLossyDefaultNarrowingRejected', 'TranslateTest.CoreV2RejectListEmplaceSignedDefaultOutOfRangeRejected', 'TranslateTest.CoreV2RejectListRebindEffectfulDeallocateRejected', 'TranslateTest.CoreV2RejectListRebindEffectfulDefaultRejected', 'TranslateTest.CoreV2RejectListRebindExplicitConstructionHookRejected', 'TranslateTest.CoreV2RejectListRebindStatefulStorageRejected'])
        self.assertEqual(report['selected_count'], 47)
        self.assertEqual(report['original_test_names'], 11540)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), '388589c6dffe6d58f24fff28bec9968cd8aa3a7d1ddc6d838f95d0230e857b69')


    def test_relocation_node_preserves_historical_guards(self):
        self.assertEqual(self.relocation_node_maintained + self.relocation_node_suffix,
                         self.relocation_node_registered)
        self.assertEqual(hashlib.sha256(self.relocation_node_predecessor).hexdigest(), '57a5b2b5fc221cd42546c49962625b16a1fa20b0e924bce3ececdf1f83d8a43d')
        with self.assertRaises(AssertionError):
            self.adapter.restore_relocation_node_predecessor(
                self.relocation_node_registered + b'!', self.relocation_node_suffix)

    def test_relocation_node_preserves_every_selected_body(self):
        source, report = self.extractor.extract(self.relocation_node_maintained, ['TranslateTest.CoreV2DirectThrowingVectorElementConstructionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceAfterAliasedCopyUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceAfterAliasedMoveUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceAfterCopyConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceAfterMoveConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceFrontCopyConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceFrontMoveConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertAfterAliasedCopyUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertAfterAliasedMoveUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertAfterCopyConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertAfterMoveConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolDoubleInitializerInsertRetainsPositionRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolEmplaceAfterTrailingLiteralsUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolFixedArrayElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolFixedEnumMergePreservesStoredAddressRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolIntegralOptionalOwnerCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolMoveOnlyWithoutDefaultRvalueEmplaceRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolOptionalDeepKeyCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolOptionalFixedArrayDefaultGrowAndCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolPointerMergeKeepsNodeAndPointeeRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolRecordNestedAndMultidimensionalArraysRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPushFrontCopyConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPushFrontMoveConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceAliasedCopyUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceAliasedMoveUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceBackCopyConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceBackMoveConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceCopyConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceFrontCopyConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceFrontMoveConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceMoveConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertAliasedCopyUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertAliasedMoveUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertCopyConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertMoveConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolConstPointeeRangeCopiesPointerValuesRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolEmplaceTrailingLiteralsUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolEmptyArrayLifetimesRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolFixedRecordArrayElementsRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolFloatStableMergeRetainsTheOriginalNodesRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolIntegralOptionalOwnerCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolMoveOnlyElementInsertionAndResizeRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolNestedTrivialRecordSpliceStabilityRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolOptionalDeepKeyNaturalPaddingRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolRecordFixedArrayValueCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListPushBackCopyConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListPushBackMoveConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListPushFrontCopyConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ListPushFrontMoveConditionalUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2RejectForwardListPoolCustomAllocationRejected', 'TranslateTest.CoreV2RejectForwardListPoolOptionalDestructorRejected', 'TranslateTest.CoreV2RejectForwardListUnwindCopyUnprovedRangeRejected', 'TranslateTest.CoreV2RejectForwardListUnwindMoveMutatingGuardRejected', 'TranslateTest.CoreV2RejectListPoolAggregateStoredAllocationRejected', 'TranslateTest.CoreV2RejectListPoolAggregateVolatilePayloadRejected', 'TranslateTest.CoreV2RejectListPoolOwningThrowingElementDestructorRejected', 'TranslateTest.CoreV2RejectListPoolOwningValueDestroyHookRejected', 'TranslateTest.CoreV2RejectListUnwindCopyDefaultedExtraArgumentRejected', 'TranslateTest.CoreV2RejectListUnwindCopyExtraStatementRejected', 'TranslateTest.CoreV2RejectListUnwindCopyGuardCallRejected', 'TranslateTest.CoreV2RejectListUnwindCopyUnprovedMultipleInsertRejected', 'TranslateTest.CoreV2RejectVectorConstHookIncompatibleSourceRejected', 'TranslateTest.CoreV2RejectVectorConstHookRvalueAppendRejected', 'TranslateTest.CoreV2RejectVectorConstHookThrowingDestroyRejected', 'TranslateTest.CoreV2RejectVectorConstHookThrowingElementCopyRejected', 'TranslateTest.CoreV2VectorConstCopyHookAllocationUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstCopyHookRollbackAppendBeforePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstCopyHookRollbackAppendPrefixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstCopyHookRollbackAppendTailRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstCopyHookRollbackReserveFirstRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstCopyHookRollbackReservePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstCopyHookRollbackResizeBeforePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstCopyHookRollbackResizePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstCopyHookRollbackResizeTailRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectElementEvaluateArgumentOnceRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectElementRejectArrayRejected', 'TranslateTest.CoreV2VectorDirectElementRejectConditionalRejected', 'TranslateTest.CoreV2VectorDirectElementRejectDiscardedRejected', 'TranslateTest.CoreV2VectorDirectElementRejectHeapRejected', 'TranslateTest.CoreV2VectorDirectElementRejectStaticRejected', 'TranslateTest.CoreV2VectorDirectElementRejectTemporaryReferenceRejected', 'TranslateTest.CoreV2VectorDirectElementRethrowEndsLocalLifetimeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectElementSuccessAndRetryRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectElementThrowAcrossFunctionRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectElementUnwindConstInitializerRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectElementUnwindEmplaceAfterLocalRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectElementUnwindFirstRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectElementUnwindListInitializedRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectElementUnwindNestedGuardsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectElementUnwindReverseRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectElementUnwindSameDeclarationRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectElementUnwindSuccessThenFailureRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMoveEmptyExplicitRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMoveEmptyHelperRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMoveEmptyMutatedRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMoveGrowthExplicitRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMoveGrowthHelperRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMoveGrowthMutatedRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMovePrefixExplicitRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMovePrefixHelperRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMovePrefixMutatedRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMoveRejectDefaultArgumentRejected', 'TranslateTest.CoreV2VectorDirectMoveRejectNonScalarMemberRejected', 'TranslateTest.CoreV2VectorDirectMoveRejectPossiblyThrowingCopyRejected', 'TranslateTest.CoreV2VectorDirectMoveRejectPossiblyThrowingDestructorRejected', 'TranslateTest.CoreV2VectorDirectMoveRejectUndelegatedTemporaryRejected', 'TranslateTest.CoreV2VectorDirectMoveRejectUnprovedInsertionRejected', 'TranslateTest.CoreV2VectorDirectMoveSpareExplicitRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMoveSpareHelperRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMoveSpareMutatedRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMoveStaticCastNoThrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMoveStdMoveNoThrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorFixedReserveOverMaxSizeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitFillAliasedRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitFillCleanupRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitFillFullRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitFillRethrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitFillSpareLimitRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitFillZeroRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitPushAliasedCleanupRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitPushAliasedRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitPushCleanupRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitPushOneRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitPushRethrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitPushTwoRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitPushZeroRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitRejectConditionalRejected', 'TranslateTest.CoreV2VectorLiteralLimitRejectFillCountRejected', 'TranslateTest.CoreV2VectorLiteralLimitRejectResizeEffectRejected', 'TranslateTest.CoreV2VectorLiteralLimitRejectShiftRejected', 'TranslateTest.CoreV2VectorLiteralLimitRejectSignedRemainderRejected', 'TranslateTest.CoreV2VectorLiteralLimitRejectUncheckedRejected', 'TranslateTest.CoreV2VectorLiteralLimitReserveCleanupRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitReserveFullRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitReserveRethrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitReserveSpareLimitRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitReserveZeroRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitResizeCleanupRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitResizeFullRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitResizeRethrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitResizeSpareLimitRunAtBothOptimizations', 'TranslateTest.CoreV2VectorLiteralLimitResizeZeroRunAtBothOptimizations', 'TranslateTest.CoreV2VectorMiddleEmplaceThrowingElementRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementCalleeRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementDiscardResultRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementEmptyGrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementEmptySpareRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementGrowFirstRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementGrowLastRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementGrowMiddleRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementGrowRetryAppendRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementGrowRetryInsertRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementGrowRetryPrependRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementRejectAssignmentRejected', 'TranslateTest.CoreV2VectorPositionalElementRejectDefaultParameterRejected', 'TranslateTest.CoreV2VectorPositionalElementRejectDestructorRejected', 'TranslateTest.CoreV2VectorPositionalElementRejectMoveRejected', 'TranslateTest.CoreV2VectorPositionalElementRejectNonScalarMemberRejected', 'TranslateTest.CoreV2VectorPositionalElementRejectVolatileRejected', 'TranslateTest.CoreV2VectorPositionalElementRethrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementReturnedIteratorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementSpareFirstRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementSpareLastRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementSpareMiddleRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementSpareRetryAppendRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementSpareRetryInsertRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalElementSpareRetryPrependRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRebindCopyHookMaxSizeAliasedFillRunAtBothOptimizations', 'TranslateTest.CoreV2VectorSourceAllocatorCopyRelocationHookRunAtBothOptimizations', 'TranslateTest.CoreV2VectorThrowingDirectMoveRunAtBothOptimizations'])
        self.assertEqual(report['selected_count'], 170)
        self.assertEqual(report['original_test_names'], 11709)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), '4dbd1752e3f54440d1bd9b35d0769a47319d7a5b21001f5000fe35299715a098')


    def test_segment_member_preserves_historical_guards(self):
        self.assertEqual(self.segment_member_maintained + self.segment_member_suffix,
                         self.segment_member_registered)
        self.assertEqual(hashlib.sha256(self.segment_member_predecessor).hexdigest(), 'e1bfd1f54e3950c0dcdb1980c3d1f35bf2672f12b67fe2c13403d0c3ce27f3de')
        with self.assertRaises(AssertionError):
            self.adapter.restore_segment_member_predecessor(
                self.segment_member_registered + b'!', self.segment_member_suffix)

    def test_segment_member_preserves_every_selected_body(self):
        source, report = self.extractor.extract(self.segment_member_maintained, ['TranslateTest.CoreV2ArrayScalarMemberFrame1RunAtBothOptimizations', 'TranslateTest.CoreV2ArrayScalarMemberFrame2RunAtBothOptimizations', 'TranslateTest.CoreV2ArrayScalarMemberFrame3RunAtBothOptimizations', 'TranslateTest.CoreV2ArrayScalarMemberInitializationUnwindRunAtBothOptimizations', 'TranslateTest.CoreV2ArrayScalarMemberLocal1RunAtBothOptimizations', 'TranslateTest.CoreV2ArrayScalarMemberLocal2RunAtBothOptimizations', 'TranslateTest.CoreV2ArrayScalarMemberLocal3RunAtBothOptimizations', 'TranslateTest.CoreV2ArrayScalarMemberOrder1RunAtBothOptimizations', 'TranslateTest.CoreV2ArrayScalarMemberOrder2RunAtBothOptimizations', 'TranslateTest.CoreV2ArrayScalarMemberOrder3RunAtBothOptimizations', 'TranslateTest.CoreV2ArrayScalarMemberRethrow1RunAtBothOptimizations', 'TranslateTest.CoreV2ArrayScalarMemberRethrow2RunAtBothOptimizations', 'TranslateTest.CoreV2ArrayScalarMemberRethrow3RunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentBool64GrowRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentBool64ShrinkRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentBoolGrowRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentBoolShrinkRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentDoubleGrowRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentDoubleShrinkRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentFlagGrowRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentFlagShrinkRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentMeasurementGrowRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentMeasurementShrinkRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentPaddedGrowRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentPaddedShrinkRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentSingleGrowRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentSingleShrinkRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentTailGrowRunAtBothOptimizations', 'TranslateTest.CoreV2DequeArraySegmentTailShrinkRunAtBothOptimizations', 'TranslateTest.CoreV2DequeBoolArraySegmentCopyRunAtBothOptimizations', 'TranslateTest.CoreV2DequePaddedArraySegmentCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListAssignIteratorRangePotentiallyThrowingElementAssignmentExplicitFalseRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCheckedFieldAddressCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCheckedFieldAddressMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCheckedFieldDoubleCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCheckedFieldDoubleMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCheckedFieldEnumCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCheckedFieldEnumMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCheckedFieldSingleCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCheckedFieldSingleMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyRangeConstRollbackPrefix0RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyRangeConstRollbackPrefix1RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyRangeConstRollbackPrefix2RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyRangeConstRollbackPrefix3RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyRangeMiddleRollbackPrefix0RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyRangeMiddleRollbackPrefix1RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyRangeMiddleRollbackPrefix2RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyRangeMiddleRollbackPrefix3RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyRangeMutableRollbackPrefix0RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyRangeMutableRollbackPrefix1RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyRangeMutableRollbackPrefix2RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListCopyRangeMutableRollbackPrefix3RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListDetachedRangeUnwindsConstructedPrefixRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListEmplaceAfterAliasedMoveLiteralDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListForwardsNodeAllocationToMatchingBaseRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertAfterAliasedCopyLiteralDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertAfterCopyCheckedPointerRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertAfterCopyLiteralDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListInsertAfterMoveCheckedPointerRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListIteratorRangeAssignScalarStoresRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOwnerAssignScalarStoresRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListOwnerCopyAssignmentPotentiallyThrowingElementAssignmentExplicitFalseRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolDoubleInitializerInsertRetainsPositionDirectAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolDoubleInitializerInsertRetainsPositionDirectBothRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolDoubleInitializerInsertRetainsPositionDirectDeallocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolEmplaceAfterTrailingLiteralsUnwindDirectAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolEmplaceAfterTrailingLiteralsUnwindDirectBothRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolEmplaceAfterTrailingLiteralsUnwindDirectDeallocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolFixedArrayElementsDirectAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolFixedArrayElementsDirectBothRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolFixedArrayElementsDirectDeallocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolFixedEnumMergePreservesStoredAddressDirectAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolFixedEnumMergePreservesStoredAddressDirectBothRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolFixedEnumMergePreservesStoredAddressDirectDeallocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolIntegralOptionalOwnerCopyDirectAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolIntegralOptionalOwnerCopyDirectBothRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolIntegralOptionalOwnerCopyDirectDeallocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolMoveOnlyWithoutDefaultRvalueEmplaceDirectAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolMoveOnlyWithoutDefaultRvalueEmplaceDirectBothRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolMoveOnlyWithoutDefaultRvalueEmplaceDirectDeallocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolOptionalFixedArrayDefaultGrowAndCopyDirectBothRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPoolOptionalFixedArrayDefaultGrowAndCopyDirectDeallocateRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPrefixScalarAssignmentF32RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPrefixScalarAssignmentF64RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPrefixScalarAssignmentPointerRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPrefixScalarAssignmentSmallRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPrefixScalarAssignmentSubtractRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPrefixScalarAssignmentTagRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPrefixScalarAssignmentTruthRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPrefixScalarAssignmentU64RunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPrefixScalarAssignmentUnsignedRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPrefixScalarAssignmentXorRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPushFrontCopyCheckedPointerRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPushFrontMoveCheckedPointerRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ForwardListPushFrontMoveLiteralDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedCopyPlacementDefaultRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedPointerCheckedMoveRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedPointerOutOfLineCopyRunAtBothOptimizations', 'TranslateTest.CoreV2LinkedPointerOutOfLineMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ListAssignIteratorRangePotentiallyThrowingElementAssignmentExplicitFalseRunAtBothOptimizations', 'TranslateTest.CoreV2ListAssignPointerRangePotentiallyThrowingCopyAssignmentExplicitFalseRunAtBothOptimizations', 'TranslateTest.CoreV2ListCheckedFieldAddressCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListCheckedFieldAddressMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ListCheckedFieldDoubleCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListCheckedFieldDoubleMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ListCheckedFieldEnumCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListCheckedFieldEnumMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ListCheckedFieldSingleCopyRunAtBothOptimizations', 'TranslateTest.CoreV2ListCheckedFieldSingleMoveRunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyRangeConstRollbackPrefix0RunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyRangeConstRollbackPrefix1RunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyRangeConstRollbackPrefix2RunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyRangeConstRollbackPrefix3RunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyRangeMiddleRollbackPrefix0RunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyRangeMiddleRollbackPrefix1RunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyRangeMiddleRollbackPrefix2RunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyRangeMiddleRollbackPrefix3RunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyRangeMutableRollbackPrefix0RunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyRangeMutableRollbackPrefix1RunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyRangeMutableRollbackPrefix2RunAtBothOptimizations', 'TranslateTest.CoreV2ListCopyRangeMutableRollbackPrefix3RunAtBothOptimizations', 'TranslateTest.CoreV2ListCountAssignPotentiallyThrowingSelectedAssignmentExplicitFalseRunAtBothOptimizations', 'TranslateTest.CoreV2ListCountAssignScalarStoresRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceAliasedMoveLiteralDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceBackMoveLiteralDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2ListEmplaceFrontCopyLiteralDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2ListInitializerAssignmentPotentiallyThrowingElementAssignmentExplicitFalseRunAtBothOptimizations', 'TranslateTest.CoreV2ListInitializerListAssignScalarStoresRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertAliasedCopyLiteralDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertCopyCheckedPointerRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertCopyLiteralDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2ListInsertMoveCheckedPointerRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ListIteratorRangeAssignScalarStoresRunAtBothOptimizations', 'TranslateTest.CoreV2ListPointerRangeAssignScalarStoresRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolConstPointeeRangeCopiesPointerValuesDirectAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolConstPointeeRangeCopiesPointerValuesDirectBothRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolConstPointeeRangeCopiesPointerValuesDirectDeallocateRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolEmplaceTrailingLiteralsUnwindDirectAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolEmplaceTrailingLiteralsUnwindDirectBothRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolEmplaceTrailingLiteralsUnwindDirectDeallocateRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolFloatStableMergeRetainsTheOriginalNodesDirectAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolFloatStableMergeRetainsTheOriginalNodesDirectBothRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolFloatStableMergeRetainsTheOriginalNodesDirectDeallocateRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolMoveOnlyElementInsertionAndResizeDirectAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolMoveOnlyElementInsertionAndResizeDirectBothRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolMoveOnlyElementInsertionAndResizeDirectDeallocateRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolNestedTrivialRecordSpliceStabilityDirectAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolNestedTrivialRecordSpliceStabilityDirectBothRunAtBothOptimizations', 'TranslateTest.CoreV2ListPoolNestedTrivialRecordSpliceStabilityDirectDeallocateRunAtBothOptimizations', 'TranslateTest.CoreV2ListPrefixScalarAssignmentF32RunAtBothOptimizations', 'TranslateTest.CoreV2ListPrefixScalarAssignmentF64RunAtBothOptimizations', 'TranslateTest.CoreV2ListPrefixScalarAssignmentPointerRunAtBothOptimizations', 'TranslateTest.CoreV2ListPrefixScalarAssignmentSmallRunAtBothOptimizations', 'TranslateTest.CoreV2ListPrefixScalarAssignmentSubtractRunAtBothOptimizations', 'TranslateTest.CoreV2ListPrefixScalarAssignmentTagRunAtBothOptimizations', 'TranslateTest.CoreV2ListPrefixScalarAssignmentTruthRunAtBothOptimizations', 'TranslateTest.CoreV2ListPrefixScalarAssignmentU64RunAtBothOptimizations', 'TranslateTest.CoreV2ListPrefixScalarAssignmentUnsignedRunAtBothOptimizations', 'TranslateTest.CoreV2ListPrefixScalarAssignmentXorRunAtBothOptimizations', 'TranslateTest.CoreV2ListPushBackCopyCheckedPointerRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ListPushBackMoveCheckedPointerRollbackRunAtBothOptimizations', 'TranslateTest.CoreV2ListPushBackMoveLiteralDefaultsRunAtBothOptimizations', 'TranslateTest.CoreV2RejectDequeArraySegmentBoolExtentRejected', 'TranslateTest.CoreV2RejectDequeArraySegmentDoubleExtentRejected', 'TranslateTest.CoreV2RejectDequeArraySegmentFieldAlignRejected', 'TranslateTest.CoreV2RejectDequeArraySegmentFloatExtentRejected', 'TranslateTest.CoreV2RejectDequeArraySegmentMutableRejected', 'TranslateTest.CoreV2RejectDequeArraySegmentNestedRejected', 'TranslateTest.CoreV2RejectDequeArraySegmentPointerRejected', 'TranslateTest.CoreV2RejectDequeArraySegmentWidePaddedRejected', 'TranslateTest.CoreV2RejectDerivedTraitsAliasRejected', 'TranslateTest.CoreV2RejectDerivedTraitsAlignedRejected', 'TranslateTest.CoreV2RejectDerivedTraitsCompareRejected', 'TranslateTest.CoreV2RejectDerivedTraitsCtorRejected', 'TranslateTest.CoreV2RejectDerivedTraitsEqualRejected', 'TranslateTest.CoreV2RejectDerivedTraitsLengthRejected', 'TranslateTest.CoreV2RejectDerivedTraitsMaterializedRejected', 'TranslateTest.CoreV2RejectDerivedTraitsPlatformReferenceRejected', 'TranslateTest.CoreV2RejectDerivedTraitsStaticRejected', 'TranslateTest.CoreV2RejectDerivedTraitsTagRejected', 'TranslateTest.CoreV2RejectDerivedTraitsTwoBasesRejected', 'TranslateTest.CoreV2RejectDerivedTraitsUsingRejected', 'TranslateTest.CoreV2RejectForwardListAddressRollbackCallRejected', 'TranslateTest.CoreV2RejectForwardListAddressRollbackMutatingTestRejected', 'TranslateTest.CoreV2RejectForwardListAddressRollbackThrowAfterMutationRejected', 'TranslateTest.CoreV2RejectForwardListCopyRangeComputedFieldRejected', 'TranslateTest.CoreV2RejectForwardListCopyRangeExtraActionRejected', 'TranslateTest.CoreV2RejectForwardListCopyRangeGuardCallRejected', 'TranslateTest.CoreV2RejectForwardListCopyRangeGuardOtherRejected', 'TranslateTest.CoreV2RejectForwardListCopyRangeMutatingGuardRejected', 'TranslateTest.CoreV2RejectForwardListCopyRangeOptionalTailRejected', 'TranslateTest.CoreV2RejectForwardListDirectAllocateAdjustCountRejected', 'TranslateTest.CoreV2RejectForwardListDirectAllocateCounterRejected', 'TranslateTest.CoreV2RejectForwardListDirectAllocateLiteralRejected', 'TranslateTest.CoreV2RejectForwardListDirectAllocateNoexceptRejected', 'TranslateTest.CoreV2RejectForwardListDirectDeallocateAdjustCountRejected', 'TranslateTest.CoreV2RejectForwardListDirectDeallocateAdjustPointerRejected', 'TranslateTest.CoreV2RejectForwardListDirectDeallocateCounterRejected', 'TranslateTest.CoreV2RejectForwardListFloatFieldExchangeRejected', 'TranslateTest.CoreV2RejectForwardListFloatFieldShiftRejected', 'TranslateTest.CoreV2RejectForwardListPrefixStoreBranchRejected', 'TranslateTest.CoreV2RejectForwardListPrefixStoreCrossoverRejected', 'TranslateTest.CoreV2RejectForwardListPrefixStoreExtraStoreRejected', 'TranslateTest.CoreV2RejectForwardListPrefixStoreLossyRejected', 'TranslateTest.CoreV2RejectForwardListPrefixStorePartialRejected', 'TranslateTest.CoreV2RejectForwardListPrefixStoreReadThisRejected', 'TranslateTest.CoreV2RejectForwardListPrefixStoreSideEffectRejected', 'TranslateTest.CoreV2RejectLinkedDefaultBoundReferenceRejected', 'TranslateTest.CoreV2RejectLinkedDefaultConvertedBoolRejected', 'TranslateTest.CoreV2RejectLinkedDefaultIncrementRejected', 'TranslateTest.CoreV2RejectLinkedDefaultNarrowByteRejected', 'TranslateTest.CoreV2RejectLinkedDefaultNegativeRejected', 'TranslateTest.CoreV2RejectListAddressConditionalCopyRejected', 'TranslateTest.CoreV2RejectListAddressCopyExtraParameterRunAtBothOptimizations', 'TranslateTest.CoreV2RejectListAddressCopyMutatesPointeeRejected', 'TranslateTest.CoreV2RejectListAddressLoadThroughPointerRejected', 'TranslateTest.CoreV2RejectListAddressOffsetInCopyRejected', 'TranslateTest.CoreV2RejectListCopyRangeComputedFieldRejected', 'TranslateTest.CoreV2RejectListCopyRangeExtraActionRejected', 'TranslateTest.CoreV2RejectListCopyRangeGuardCallRejected', 'TranslateTest.CoreV2RejectListCopyRangeGuardOtherRejected', 'TranslateTest.CoreV2RejectListCopyRangeMutatingGuardRejected', 'TranslateTest.CoreV2RejectListCopyRangeOptionalTailRejected', 'TranslateTest.CoreV2RejectListDirectAllocateAdjustCountRejected', 'TranslateTest.CoreV2RejectListDirectAllocateCounterRejected', 'TranslateTest.CoreV2RejectListDirectAllocateLiteralRejected', 'TranslateTest.CoreV2RejectListDirectAllocateNoexceptRejected', 'TranslateTest.CoreV2RejectListDirectDeallocateAdjustCountRejected', 'TranslateTest.CoreV2RejectListDirectDeallocateAdjustPointerRejected', 'TranslateTest.CoreV2RejectListDirectDeallocateCounterRejected', 'TranslateTest.CoreV2RejectListEnumFieldByBranchRejected', 'TranslateTest.CoreV2RejectListEnumFieldConversionRejected', 'TranslateTest.CoreV2RejectListPrefixStoreBranchRejected', 'TranslateTest.CoreV2RejectListPrefixStoreCrossoverRejected', 'TranslateTest.CoreV2RejectListPrefixStoreExtraStoreRejected', 'TranslateTest.CoreV2RejectListPrefixStoreLossyRejected', 'TranslateTest.CoreV2RejectListPrefixStorePartialRejected', 'TranslateTest.CoreV2RejectListPrefixStoreReadThisRejected', 'TranslateTest.CoreV2RejectListPrefixStoreSideEffectRejected', 'TranslateTest.CoreV2RejectScalarMemberAfterDefaultRejected', 'TranslateTest.CoreV2RejectScalarMemberArithmeticRejected', 'TranslateTest.CoreV2RejectScalarMemberBodyEffectRejected', 'TranslateTest.CoreV2RejectScalarMemberDelegationRejected', 'TranslateTest.CoreV2RejectScalarMemberIndirectRejected', 'TranslateTest.CoreV2RejectScalarMemberNoexceptRejected', 'TranslateTest.CoreV2RejectScalarMemberRecordArrayRejected', 'TranslateTest.CoreV2RejectScalarMemberUncheckedPartialSubobjectRejected', 'TranslateTest.CoreV2RejectStringAdapterAdjustCountRejected', 'TranslateTest.CoreV2RejectStringAdapterAdjustReleaseRejected', 'TranslateTest.CoreV2RejectStringAdapterBeforeAllocateRejected', 'TranslateTest.CoreV2RejectStringAdapterBeforeReleaseRejected', 'TranslateTest.CoreV2RejectStringAdapterDestructorRejected', 'TranslateTest.CoreV2RejectStringAdapterEffectfulEqualityRejected', 'TranslateTest.CoreV2RejectStringAdapterMaxSizeRejected', 'TranslateTest.CoreV2RejectStringAdapterPropagationRejected', 'TranslateTest.CoreV2RejectStringAdapterStateRejected', 'TranslateTest.CoreV2RejectStringAdapterUnequalRejected', 'TranslateTest.CoreV2RejectVectorHookConditionalRejected', 'TranslateTest.CoreV2RejectVectorHookMoveTemporaryRejected', 'TranslateTest.CoreV2RejectVectorHookResultRejected', 'TranslateTest.CoreV2RejectVectorHookRvalueByValueRejected', 'TranslateTest.CoreV2RejectVectorHookRvalueMoveOnlyRejected', 'TranslateTest.CoreV2RejectVectorHookRvalueMutableRejected', 'TranslateTest.CoreV2RejectVectorHookRvalueThrowCopyRejected', 'TranslateTest.CoreV2RejectVectorHookRvalueThrowDestroyRejected', 'TranslateTest.CoreV2RejectVectorHookTemporaryCastRejected', 'TranslateTest.CoreV2RejectVectorHookTemporaryRejected', 'TranslateTest.CoreV2RejectVectorMoveDefaultCallRejected', 'TranslateTest.CoreV2RejectVectorMoveDefaultIncrementRejected', 'TranslateTest.CoreV2RejectVectorMoveDefaultLossyRejected', 'TranslateTest.CoreV2RejectVectorMoveDefaultReferenceRejected', 'TranslateTest.CoreV2RejectVectorPositionDefaultCallRejected', 'TranslateTest.CoreV2RejectVectorPositionDefaultDoubleRejected', 'TranslateTest.CoreV2RejectVectorPositionDefaultExpressionRejected', 'TranslateTest.CoreV2RejectVectorPositionDefaultLossyRejected', 'TranslateTest.CoreV2RejectVectorPositionDefaultReferenceRejected', 'TranslateTest.CoreV2RejectVectorScaledLeftTooFarRejected', 'TranslateTest.CoreV2RejectVectorScaledMultiplyLeftOverRejected', 'TranslateTest.CoreV2RejectVectorScaledMultiplyOverRejected', 'TranslateTest.CoreV2RejectVectorScaledNestedMultiplyOverRejected', 'TranslateTest.CoreV2RejectVectorScaledOffsetOverRejected', 'TranslateTest.CoreV2RejectVectorScaledQuotientOverRejected', 'TranslateTest.CoreV2RejectVectorScaledReversedDivisorRejected', 'TranslateTest.CoreV2RejectVectorScaledRightTooShortRejected', 'TranslateTest.CoreV2RejectVectorScaledUnboundedQuotientRejected', 'TranslateTest.CoreV2RejectVectorScaledUnprovedLeftRejected', 'TranslateTest.CoreV2RejectVectorScaledVariableDivisorRejected', 'TranslateTest.CoreV2RejectVectorScaledVariableFactorRejected', 'TranslateTest.CoreV2RejectVectorScaledVariableRightShiftRejected', 'TranslateTest.CoreV2RejectVectorScaledVariableShiftRejected', 'TranslateTest.CoreV2StringDelegatingAllocatorCountedBytesRunAtBothOptimizations', 'TranslateTest.CoreV2StringDelegatingAllocatorDirectMoveAssignRunAtBothOptimizations', 'TranslateTest.CoreV2StringDelegatingAllocatorInitializerListRunAtBothOptimizations', 'TranslateTest.CoreV2StringDelegatingAllocatorMoveRunAtBothOptimizations', 'TranslateTest.CoreV2StringDelegatingAllocatorOwningSuffixRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyAdapterCopyLongRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyAdapterCopyShortRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyAdapterCountedZeroRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyAdapterCstringRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyAdapterFillRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyAdapterListZeroRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyAdapterLongCountRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyAdapterRangeRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyAdapterShortNamedRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyAdapterSubstringRunAtBothOptimizations', 'TranslateTest.CoreV2StringEmptyAdapterSuffixRunAtBothOptimizations', 'TranslateTest.CoreV2StringEqualAdapterDirectMoveRunAtBothOptimizations', 'TranslateTest.CoreV2StringEqualAdapterImplicitMoveRunAtBothOptimizations', 'TranslateTest.CoreV2StringEqualAdapterMoveLongRunAtBothOptimizations', 'TranslateTest.CoreV2StringEqualAdapterReplaceLongRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsAllocatorCopyRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsAllocatorRangeRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsAppendViewRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsCompareRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsComparisonRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsCopyLongRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsExplicitAppendViewRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsFilledRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsFindRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsInitializerListRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsIteratorReplaceRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsMoveAssignRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsNamedMoveRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsOwnCountRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsReplaceSliceRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsSliceRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsSubstringRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsViewAssignRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsViewCountRunAtBothOptimizations', 'TranslateTest.CoreV2StringInheritedTraitsViewSliceRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueCastCapacity0Live0RunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueCastCapacity1Live0RunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueCastCapacity1Live1RunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueCastCapacity2Live2RunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueCastCapacity3Live2RunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueCastCapacity3Live3RunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueCastFailureAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueCastFailureBeforePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueCastFailurePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueCastFailureSpareRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueCastFailureTailRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueMoveCapacity0Live0RunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueMoveCapacity1Live0RunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueMoveCapacity1Live1RunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueMoveCapacity2Live2RunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueMoveCapacity3Live2RunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueMoveCapacity3Live3RunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueMoveFailureAllocateRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueMoveFailureBeforePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueMoveFailurePrefixRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueMoveFailureSpareRunAtBothOptimizations', 'TranslateTest.CoreV2VectorConstHookXvalueMoveFailureTailRunAtBothOptimizations', 'TranslateTest.CoreV2VectorDirectMovePlacementDefaultRunAtBothOptimizations', 'TranslateTest.CoreV2VectorElementMemberGrowthAndSpareRunAtBothOptimizations', 'TranslateTest.CoreV2VectorElementMemberGuardedAcrossFrameRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmplaceDefaultsEmptyGrowRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmplaceDefaultsEmptySpareRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmplaceDefaultsGrowRetryAppendRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmplaceDefaultsGrowRetryInsertRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmplaceDefaultsGrowRetryPrependRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmplaceDefaultsSpareRetryAppendRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmplaceDefaultsSpareRetryInsertRunAtBothOptimizations', 'TranslateTest.CoreV2VectorEmplaceDefaultsSpareRetryPrependRunAtBothOptimizations', 'TranslateTest.CoreV2VectorMoveDefaultsEmptyHelperRunAtBothOptimizations', 'TranslateTest.CoreV2VectorMoveDefaultsEmptyMutatedRunAtBothOptimizations', 'TranslateTest.CoreV2VectorMoveDefaultsGrowthHelperRunAtBothOptimizations', 'TranslateTest.CoreV2VectorMoveDefaultsGrowthMutatedRunAtBothOptimizations', 'TranslateTest.CoreV2VectorMoveDefaultsPrefixHelperRunAtBothOptimizations', 'TranslateTest.CoreV2VectorMoveDefaultsPrefixMutatedRunAtBothOptimizations', 'TranslateTest.CoreV2VectorMoveDefaultsSpareHelperRunAtBothOptimizations', 'TranslateTest.CoreV2VectorMoveDefaultsSpareMutatedRunAtBothOptimizations', 'TranslateTest.CoreV2VectorPositionalPlacementDefaultRunAtBothOptimizations', 'TranslateTest.CoreV2VectorRvalueBindsAllocatorConstReferenceRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledConstructDivideMaskRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledConstructMultiplyLeftRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledConstructMultiplyRightRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledConstructShiftQuotientRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledConstructTopBitsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledConstructWideDivisorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledConstructZeroMultiplierRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledConstructionFailuresChoiceRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledConstructionFailuresDivideRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledConstructionFailuresMultiplyRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledConstructionFailuresRemainderRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledReserveDivideMaskRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledReserveMultiplyLeftRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledReserveMultiplyRightRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledReserveRollbackQuarterRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledReserveRollbackRightRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledReserveRollbackShiftRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledReserveRollbackTripleRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledReserveShiftQuotientRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledReserveTopBitsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledReserveWideDivisorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledReserveZeroMultiplierRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeAliasRollbackFactorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeAliasRollbackQuarterRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeAliasRollbackShiftRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeDivideMaskRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeInitialRollbackFactorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeInitialRollbackQuarterRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeInitialRollbackShiftRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeMultiplyLeftRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeMultiplyRightRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeShiftQuotientRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeTopBitsRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeWideDivisorRunAtBothOptimizations', 'TranslateTest.CoreV2VectorScaledResizeZeroMultiplierRunAtBothOptimizations'])
        self.assertEqual(report['selected_count'], 408)
        self.assertEqual(report['original_test_names'], 12084)
        self.assertFalse(report['selected_bodies_modified'])
        self.assertEqual(hashlib.sha256(source).hexdigest(), '1c065a8367604aae3556116b7e98e808afe8a97df2d25ef43ec282cbbbccccd2')


    def test_checks_the_current_and_archived_sources_before_replaying_history(self):
        adapter = module('registry_archive', 'utils/ci/not_fn_registered_gtests.py')
        current = self.rebased_registered
        with mock.patch.object(adapter, '_read_stl_registry_base', return_value=b'wrong archive') as read:
            with self.assertRaises(AssertionError):
                adapter.restore_rebased_stl_registry_history(current + b' ')
            read.assert_not_called()
            with self.assertRaises(AssertionError):
                adapter.restore_rebased_stl_registry_history(current)
            read.assert_called_once_with()


if __name__ == '__main__':
    unittest.main()
