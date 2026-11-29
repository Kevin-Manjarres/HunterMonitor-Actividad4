import unittest
from monitor import check_ping, validate_item, filter_results


class TestHunterMonitor(unittest.TestCase):
    def test_ping_localhost(self):
        ok, _ = check_ping("127.0.0.1", timeout=1)
        self.assertTrue(ok)

    def test_validacion_puerto_invalido(self):
        ok, _ = validate_item({"nombre": "Test", "host": "127.0.0.1", "tipo": "tcp", "puerto": 99999})
        self.assertFalse(ok)

    def test_filtro_por_estado(self):
        datos = [{"nombre": "Srv1", "host": "10.0.0.1", "estado": "OK"}, {"nombre": "Srv2", "host": "10.0.0.2", "estado": "FAIL"}]
        self.assertEqual(len(filter_results(datos, "FAIL")), 1)


if __name__ == "__main__":
    unittest.main()
