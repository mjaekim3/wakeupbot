import unittest
from unittest.mock import Mock
from scripts.wakeup import run, BotError

class WakeupTests(unittest.TestCase):
    def scenario(self, statuses, dry=False):
        request = Mock()
        result = run('ref', 'secret', dry, Mock(side_effect=statuses), request, lambda _: None)
        return result, request

    def test_active_no_restore(self):
        _, request = self.scenario(['ACTIVE_HEALTHY'])
        request.assert_not_called()

    def test_paused_restore_once(self):
        _, request = self.scenario(['INACTIVE', 'INACTIVE', 'COMING_UP', 'ACTIVE_HEALTHY'])
        request.assert_called_once_with('POST', 'ref', 'secret', '/restore')

    def test_transition_no_duplicate(self):
        _, request = self.scenario(['COMING_UP', 'ACTIVE_HEALTHY'])
        request.assert_not_called()

    def test_dry_run(self):
        _, request = self.scenario(['INACTIVE'], True)
        request.assert_not_called()

    def test_unknown_no_restore(self):
        request = Mock()
        with self.assertRaises(BotError):
            run('ref', 'secret', False, lambda *_: 'ACTIVE_UNHEALTHY', request, lambda _: None)
        request.assert_not_called()

    def test_timeout_no_duplicate(self):
        request = Mock()
        with self.assertRaises(BotError):
            run('ref', 'secret', False, lambda *_: 'INACTIVE', request, lambda _: None)
        self.assertEqual(request.call_count, 1)

if __name__ == '__main__':
    unittest.main()
