#!/usr/bin/env python3
"""Check only synthetic evidence produced by verify_native_routes.ps1.

This is a native DLL regression gate, not an analyzer of arbitrary vehicle logs.
Neither passing nor delivered RX establishes diagnostic-client acceptance.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import NamedTuple

from audit_backend_evidence import audit


class Request(NamedTuple):
    channel: int
    route: str
    reason: str = 'no_response'
    probe: str | None = None
    frames: int = 0


# The isolated harness opens these channels in a fixed order.
CHANNELS = {1: ('CAN', 500000), 2: ('CAN', 125000),
            3: ('ISO15765', 500000), 4: ('CAN', 250000)}


PROBE_DETAILS = {
    None: (None, None),
    'D2_40_B9FB': ('B9FB', '0x40'),
    'D2_50_B9FB': ('B9FB', '0x50'),
    'P3_726_F114': ('22F114', None),
}


def scenario(identity_replay):
    yield from [Request(1, 'ECM')] * 3
    yield from [Request(2, 'ECM')] * 3
    yield Request(3, 'ECM')
    yield Request(2, 'CEM', 'missing_profile', 'D2_40_B9FB')
    if identity_replay:
        yield Request(1, 'CEM', 'none', 'D2_50_B9FB', 13)
    else:
        yield Request(1, 'CEM', 'missing_profile', 'D2_50_B9FB')
    yield Request(4, 'CEM', 'unsupported_bus', 'D2_50_B9FB')
    if identity_replay:
        yield Request(2, 'CEM', 'unsupported_bus', 'D2_50_B9FB')
    yield Request(1, 'UNHANDLED', 'unhandled_request', 'P3_726_F114')
    yield Request(3, 'CEM', 'unimplemented_probe', 'P3_726_F114')
    yield Request(3, 'ECU_OTHER')
    if identity_replay:
        # The DLL does not emit a probe token for physical ECM F190.
        # The PowerShell harness checks the actual response bytes separately.
        yield Request(3, 'ECM', 'none', frames=1)


def check_events(events, request):
    expected = [('tx_received', 'UNKNOWN', None, 'unknown', 'none')]
    if request.probe:
        expected.append(('probe_classified', 'UNKNOWN', request.probe, 'unknown', 'none'))
    expected.append(('route_selected', request.route, None, 'unknown', 'none'))
    if request.frames:
        generated_route = request.route if request.probe else 'UNKNOWN'
        expected.append(('response_generated', generated_route, None, 'unknown', 'none'))
        # A poll may enqueue the next D2 frame before reading the previous one.
        # The auditor checks queue balance and rejects dequeues before enqueue.
        expected.extend([('filter_pass', 'UNKNOWN', None, 'unknown', 'none'),
                         ('rx_queued', 'UNKNOWN', None, 'unknown', 'none')] * request.frames)
        expected.append(('request_completed', 'UNKNOWN', None, 'responded', 'none'))
    else:
        expected.append(('request_completed', request.route, None, 'no_response', request.reason))
    dequeue = ('rx_dequeued', 'UNKNOWN', None, 'unknown', 'none')
    # enqueue_status logs approval and queue insertion under the same lock.
    if any(event[0] == 'filter_pass' and events[i + 1][0] != 'rx_queued'
           for i, event in enumerate(events[:-1])):
        raise ValueError('interrupted_synthetic_enqueue')
    if events.count(dequeue) != request.frames or [e for e in events if e != dequeue] != expected:
        raise ValueError('unexpected_synthetic_events')


def verify(lines, identity_replay=False):
    expected = list(scenario(identity_replay))
    events = [[] for _ in expected]

    def collect(ordinal, *event):
        # The fixture issues one synchronous request at a time.
        # At most TX, probe, route, generation, completion and three events per frame.
        if ordinal > len(expected) or len(events[ordinal - 1]) >= 5 + 3 * expected[ordinal - 1].frames:
            raise ValueError('excess_synthetic_events')
        if ordinal > 1 and events[ordinal - 2][-1][0] != 'request_completed':
            raise ValueError('overlapping_synthetic_requests')
        events[ordinal - 1].append(event)

    report = audit(lines, on_event=collect)
    statuses = {'unverified': 8, 'no_fixture': 2, 'unsupported': 3}
    if identity_replay:
        statuses = {'unverified': 8, 'no_fixture': 1, 'unsupported': 4, 'delivered': 2}
    if report['summary'] != {
            'requests': len(expected), 'sessions': 1, 'invalid_lines': 0,
            'statuses': statuses}:
        raise ValueError('unexpected_synthetic_summary')
    for transaction, observed, wanted in zip(report['transactions'], events, expected):
        check_events(observed, wanted)
        status, reason = {
            'none': ('delivered', 'j2534_rx_only'),
            'no_response': ('unverified', 'explicit_no_response'),
            'missing_profile': ('no_fixture', 'explicit_missing_profile'),
        }.get(wanted.reason, ('unsupported', wanted.reason))
        if (transaction['channel'] != wanted.channel or transaction['route'] != wanted.route
                or (transaction['protocol'], transaction['baud_bps']) != CHANNELS[wanted.channel]
                or (transaction['service'], transaction['target']) != PROBE_DETAILS[wanted.probe]
                or not transaction['terminal_seen'] or transaction['evidence_conflicts']
                or transaction['elapsed_ms'] is None
                or transaction['rx_queued'] != wanted.frames
                or transaction['rx_dequeued'] != wanted.frames
                or (transaction['status'], transaction['reason']) != (status, reason)):
            raise ValueError('incomplete_or_conflicting_native_evidence')
    report['native_route_regression_verified'] = True
    report['synthetic_mode'] = 'identity' if identity_replay else 'silence'
    report['evidence_scope'] = 'synthetic_native_dll_only'
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Isolated synthetic backend JSONL')
    parser.add_argument('--output', required=True, type=Path, help='New redacted audit path')
    parser.add_argument('--identity-replay', action='store_true',
                        help='Require the isolated 13-frame B9FB and one ECM reply scenario')
    args = parser.parse_args(argv)
    try:
        if args.source.resolve() == args.output.resolve():
            raise ValueError('same_file')
        with args.source.open(encoding='utf-8') as source:
            report = verify(source, args.identity_replay)
        with args.output.open('x', encoding='utf-8') as output:
            json.dump(report, output, indent=2)
            output.write('\n')
    except (OSError, ValueError):
        print('Native route evidence verification failed', file=sys.stderr)
        return 2
    print('PASS: synthetic native DLL route evidence (' + report['synthetic_mode']
          + '); ECU identity remains unverified')
    return 0


if __name__ == '__main__':
    sys.exit(main())
