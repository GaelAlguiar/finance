import os
import unittest
from unittest import mock

os.environ["FINANCE_DISABLE_BACKGROUND"] = "1"

import main


class FakeIloc:
    def __getitem__(self, index):
        return 17.5


class FakeClose:
    iloc = FakeIloc()


class FakeHistory:
    empty = False

    def __getitem__(self, key):
        if key != "Close":
            raise KeyError(key)
        return FakeClose()


class FakeTicker:
    def history(self, period):
        return FakeHistory()


class FinanceRefreshTest(unittest.TestCase):
    def tearDown(self):
        main.latest_price = None
        main.raw_price = None
        main.previous_price = None
        main.last_update_time = None

    def test_refresh_updates_timestamp_when_price_is_unchanged(self):
        main.latest_price = 17.55
        main.raw_price = 17.5
        main.previous_price = 17.4
        main.last_update_time = 900

        with (
            mock.patch.object(main.yf, "Ticker", return_value=FakeTicker()),
            mock.patch.object(main.time, "time", return_value=1000),
        ):
            self.assertTrue(main.refrescar_precio())

        self.assertEqual(main.latest_price, 17.55)
        self.assertEqual(main.raw_price, 17.5)
        self.assertEqual(main.previous_price, 17.4)
        self.assertEqual(main.last_update_time, 1000)

    def test_precio_returns_cached_rate_when_refresh_is_unavailable(self):
        main.latest_price = 17.55
        main.raw_price = 17.5
        main.previous_price = 17.4
        main.last_update_time = 900

        with (
            mock.patch.object(main.time, "time", return_value=1000),
            mock.patch.object(main, "refrescar_precio", return_value=False),
        ):
            response = main.obtener_precio()

        self.assertEqual(response["MXN=X"], 17.55)
        self.assertTrue(response["stale"])


if __name__ == "__main__":
    unittest.main()
