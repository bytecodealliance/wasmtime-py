import unittest

from wasmtime import *

def engine_with_shared_memory() -> Engine:
    config = Config()
    config.shared_memory = True
    return Engine(config)

class TestSharedMemory(unittest.TestCase):
    def test_new(self):
        engine = engine_with_shared_memory()
        memory_type = MemoryType(Limits(1, 2), is_64=False, shared=True)
        assert(not memory_type.is_64)
        shared_memory = SharedMemory(engine, memory_type)
        with self.assertRaises(TypeError):
            shared_memory.grow('')  # type: ignore
        with self.assertRaises(WasmtimeError):
            shared_memory.grow(-1)
        self.assertEqual(shared_memory.data_ptr()[0], 0)
        self.assertEqual(shared_memory.data_len(), 65536)
        self.assertTrue(isinstance(shared_memory.type(), MemoryType))

    def test_grow(self):
        engine = engine_with_shared_memory()
        memory_type = MemoryType(Limits(1, 2), shared=True)
        shared_memory = SharedMemory(engine, memory_type)
        assert(shared_memory.grow(1) == 1)
        assert(shared_memory.grow(0) == 2)
        with self.assertRaises(WasmtimeError):
            shared_memory.grow(1)

    def test_errors(self):
        engine = engine_with_shared_memory()
        ty = MemoryType(Limits(1, 2), shared=True)
        with self.assertRaises(AttributeError):
            SharedMemory(1, ty)  # type: ignore
        with self.assertRaises(AttributeError):
            SharedMemory(engine, 1)  # type: ignore

    def test_shared_memory_type_fails_if_no_max_specified(self):
        with self.assertRaises(WasmtimeError):
            # Shared memories must have a max size
            MemoryType(Limits(0x100000000, None), shared=True)

    def test_shared_memory_type_works_if_min_max_i64_is_set(self):
        ty = MemoryType(Limits(0x100000000, 0x100000000), is_64=True, shared=True)
        assert(ty.limits.min == 0x100000000)
        assert(ty.limits.max == 0x100000000)
        assert(ty.is_64)

    def test_shared_memory_type_fails_if_is_too_large(self):
        with self.assertRaises(WasmtimeError):
            MemoryType(Limits(1, 0x100000000), shared=True)

    def test_size_and_as_extern(self):
        # Regression test for #318: `size()` and `_as_extern()` used to
        # double-wrap the shared memory pointer, raising TypeError.
        engine = engine_with_shared_memory()
        memory_type = MemoryType(Limits(2, 3), shared=True)
        shared_memory = SharedMemory(engine, memory_type)
        self.assertEqual(shared_memory.size(), 2)
        # Previously raised "incompatible types, LP_LP_wasmtime_sharedmemory
        # instance instead of LP_wasmtime_sharedmemory instance".
        extern = shared_memory._as_extern()
        self.assertEqual(extern.kind, 4)  # WASMTIME_EXTERN_SHAREDMEMORY

    def test_memory_type_has_to_be_shared(self):
        engine = engine_with_shared_memory()
        ty = MemoryType(Limits(1, 2))
        with self.assertRaises(WasmtimeError):
            SharedMemory(engine, ty)
