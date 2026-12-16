"""Portable synthetic tests for both native backend audit modes."""
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from verify_native_routes import main, verify


def fixture(replay=True):
    events = []
    session = 'abcde12345fedcba'
    request_id = 10000

    def request(channel, route, reason='no_response', probe=None, frames=0):
        nonlocal request_id
        request_id += 1
        baud = {1: 500000, 2: 125000, 3: 500000, 4: 250000}[channel]

        def emit(kind, target='UNKNOWN', why='none', outcome='unknown', **extra):
            events.append(dict(format='virtualcar-backend-v1', kind=kind,
                               channel=channel, protocol=6 if channel == 3 else 5,
                               baud=baud, route=target, reason=why, outcome=outcome,
                               tick=len(events) + 1, freq=1000, session_id=session,
                               request_id=request_id, **extra))

        emit('tx_received')
        if probe:
            emit('probe_classified', probe=probe)
        emit('route_selected', route)
        if not frames:
            emit('request_completed', route, reason, 'no_response')
            return
        emit('response_generated', 'CEM' if channel == 1 else 'UNKNOWN')
        for _ in range(frames):
            emit('filter_pass')
            emit('rx_queued')
            emit('rx_dequeued')
        emit('request_completed', outcome='responded')

    for channel in [1, 1, 1, 2, 2, 2, 3]:
        request(channel, 'ECM')
    request(2, 'CEM', 'missing_profile', 'D2_40_B9FB')
    request(1, 'CEM', 'missing_profile', 'D2_50_B9FB', 13 if replay else 0)
    for channel in ([4, 2] if replay else [4]):
        request(channel, 'CEM', 'unsupported_bus', 'D2_50_B9FB')
    request(1, 'UNHANDLED', 'unhandled_request', 'P3_726_F114')
    request(3, 'CEM', 'unimplemented_probe', 'P3_726_F114')
    request(3, 'ECU_OTHER')
    if replay:
        request(3, 'ECM', frames=1)
    return events


class NativeAuditTests(unittest.TestCase):
    def test_silence_default_and_mode_mismatch(self):
        report = verify(map(json.dumps, fixture(False)))
        self.assertEqual(report['summary']['requests'], 13)
        self.assertEqual(report['synthetic_mode'], 'silence')
        for mode in [True, False]:
            with self.assertRaises(ValueError):
                verify(map(json.dumps, fixture(not mode)), mode)

    def test_replay_redacted_and_unattributed_ecm(self):
        events = fixture()
        events[0]['payload'] = 'private-test-data'
        report = verify(map(json.dumps, events), True)
        self.assertEqual(report['summary']['requests'], 15)
        delivered = [r for r in report['transactions'] if r['status'] == 'delivered']
        self.assertEqual([(r['route'], r['service'], r['target'], r['rx_dequeued'])
                          for r in delivered], [('CEM', 'B9FB', '0x50', 13), ('ECM', None, None, 1)])
        self.assertFalse(report['identity_verified'])
        self.assertFalse(report['client_acceptance_verified'])
        for private in ['private-test-data', 'abcde12345fedcba', '10001']:
            self.assertNotIn(private, json.dumps(report))

    def test_poll_can_queue_ahead(self):
        events = fixture()
        i = next(i for i, e in enumerate(events) if e['kind'] == 'rx_dequeued')
        events.insert(i + 2, events.pop(i))
        for tick, event in enumerate(events, 1):
            event['tick'] = tick
        verify(map(json.dumps, events), True)
        # A dequeue between filter approval and insertion cannot occur.
        events[i+1]['kind'], events[i+2]['kind'] = 'rx_dequeued', 'rx_queued'
        with self.assertRaises(ValueError):
            verify(map(json.dumps, events), True)

    def test_every_event_required_exactly_once(self):
        for mode in (False, True):
            events = fixture(mode)
            for i in range(len(events)):
                with self.subTest(mode=mode, index=i):
                    with self.assertRaises(ValueError):
                        verify(map(json.dumps, events[:i] + events[i+1:]), mode)
                    with self.assertRaises(ValueError):
                        verify(map(json.dumps, events[:i+1] + events[i:]), mode)

    def test_balanced_but_short_replay(self):
        events = fixture()
        i = next(i for i, e in enumerate(events) if e['kind'] == 'filter_pass')
        del events[i:i+3]
        with self.assertRaises(ValueError):
            verify(map(json.dumps, events), True)

    def test_inconsistent_evidence(self):
        for kind, change in [
            ('rx_dequeued', {'channel': 2}), ('rx_queued', {'baud': 125000}),
            ('rx_queued', {'protocol': 6}), ('filter_pass', {'kind': 'filter_drop'}),
            ('response_generated', {'route': 'ECU_OTHER'}), ('rx_dequeued', {'tick': 1}),
            ('probe_classified', {'probe': 'D2_50_B9FB'}),
            ('request_completed', {'reason': 'unhandled_request'}),
            ('tx_received', {'session_id': '0000000000000000'}),
        ]:
            with self.subTest(kind=kind, change=change):
                events = fixture()
                next(e for e in events if e['kind'] == kind).update(change)
                with self.assertRaises(ValueError):
                    verify(map(json.dumps, events), True)

    def test_cli_writes_new_report_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, out = Path(tmp)/'events.jsonl', Path(tmp)/'report.json'
            source.write_text('\n'.join(map(json.dumps, fixture())), encoding='utf-8')
            args = [str(source), '--identity-replay', '--output', str(out)]
            with redirect_stdout(StringIO()):
                self.assertEqual(main(args), 0)
            report = out.read_bytes()
            self.assertEqual(json.loads(report)['synthetic_mode'], 'identity')
            with redirect_stderr(StringIO()):
                self.assertEqual(main(args), 2)
            self.assertEqual(out.read_bytes(), report)


if __name__ == '__main__':
    unittest.main()
