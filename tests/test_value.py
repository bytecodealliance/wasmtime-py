import unittest

from wasmtime import *


class TestValue(unittest.TestCase):
    def test_i32(self):
        with self.assertRaises(TypeError):
            Val.i32('')  # type: ignore
        with self.assertRaises(TypeError):
            Val.i32(1.2)  # type: ignore

        i = Val.i32(1)
        self.assertEqual(i.as_i32(), 1)
        i = Val.i32(0xffffffff)
        self.assertEqual(i.as_i32(), -1)
        i = Val.i32(0x800000000)
        self.assertEqual(i.as_i32(), 0)

        self.assertEqual(None, i.as_i64())
        self.assertEqual(None, i.as_f32())
        self.assertEqual(None, i.as_f64())
        self.assertEqual(i.type, ValType.i32())

    def test_i64(self):
        with self.assertRaises(TypeError):
            Val.i64('')  # type: ignore
        with self.assertRaises(TypeError):
            Val.i64(1.2)  # type: ignore

        i = Val.i64(1)
        self.assertEqual(i.as_i64(), 1)
        i = Val.i64(0xffffffff)
        self.assertEqual(i.as_i64(), 0xffffffff)
        i = Val.i64(0x800000000)
        self.assertEqual(i.as_i64(), 0x800000000)
        i = Val.i64(0xffffffffffffffff)
        self.assertEqual(i.as_i64(), -1)
        i = Val.i64(0x80000000000000000)
        self.assertEqual(i.as_i64(), 0)

        self.assertEqual(None, i.as_i32())
        self.assertEqual(None, i.as_f32())
        self.assertEqual(None, i.as_f64())
        self.assertEqual(i.type, ValType.i64())

    def test_f32(self):
        with self.assertRaises(TypeError):
            Val.f32('')  # type: ignore
        with self.assertRaises(TypeError):
            Val.f32(1)

        i = Val.f32(1.0)
        self.assertEqual(i.as_f32(), 1.0)
        self.assertEqual(None, i.as_i64())
        self.assertEqual(None, i.as_i32())
        self.assertEqual(None, i.as_f64())
        self.assertEqual(i.type, ValType.f32())

    def test_f64(self):
        with self.assertRaises(TypeError):
            Val.f64('')  # type: ignore
        with self.assertRaises(TypeError):
            Val.f64(1)

        i = Val.f64(1.0)
        self.assertEqual(i.as_f64(), 1.0)
        self.assertEqual(None, i.as_i32())
        self.assertEqual(None, i.as_i64())
        self.assertEqual(None, i.as_f32())
        self.assertEqual(i.type, ValType.f64())

    def test_v128(self):
        with self.assertRaises(TypeError):
            Val.v128('')  # type: ignore
        with self.assertRaises(TypeError):
            Val.v128(b'\x00' * 15)  # type: ignore

        vec = bytes(range(16))
        v = Val.v128(vec)
        self.assertEqual(v.as_v128(), vec)
        self.assertEqual(v.type, ValType.v128())
        self.assertEqual(None, v.as_i32())
        self.assertEqual(None, v.as_i64())
        self.assertEqual(None, v.as_f32())
        self.assertEqual(None, v.as_f64())

        # v128 parameter/result roundtrip through an exported function
        store = Store()
        module = Module(store.engine,
                        '(module (func (export "id") (param v128) (result v128) local.get 0))')
        instance = Instance(store, module, [])
        f = instance.exports(store)["id"]
        ft = f.type(store)
        self.assertEqual([str(t) for t in ft.params], ['v128'])
        self.assertEqual([str(t) for t in ft.results], ['v128'])
        self.assertEqual(f(store, vec), vec)
