"""Compare two public, read-only MCP tools to saved Emble Labs exercises."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
import hashlib
from http.client import HTTPSConnection, HTTPException
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent / 'sources'
PINS = {
    'calls.csv': 'c2eb4a5823ae029fa9f20737c4edfe97a31a225a701eaf792cc2b428777ff42b',
    'appointments.json': '2bc9cf034554804863db734c330c61ecc7ea0275dd3ae4244d80bf05bde16a8b',
    'summary.csv': 'cf01c03786cdb5bbc4f939aea2744d3f06494b533dfa1c3e16771edd09ba6f38',
    'actions.csv': '7638fa24c1ce5699e7080e7f362c6e4e5bca52f98b2f2904c5f0bd165330db31',
}
CLINIC, ORDER = 'audit_clinic_bookings', 'compare_odoo_confirmation'
VERSION = '2025-11-25'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source(name):
    data = (ROOT / name).read_bytes()
    require(hashlib.sha256(data).hexdigest() == PINS[name], 'Changed source ' + name)
    if name.endswith('.json'):
        return json.loads(data)
    return list(csv.DictReader(data.decode('utf-8').splitlines()))


def expectations():
    calls = [(r['call'], r['confirmed_for']) for r in source('calls.csv') if r['confirmed_for']]
    snapshots = source('appointments.json')
    for summary in source('summary.csv'):
        case = summary['scenario']
        rows = snapshots[case]
        saved = [(r['supportingInformation'][0]['identifier']['value'], r['start'][11:16])
                 for r in rows if r['status'] == 'booked']
        occupancy = Counter(slot for _, slot in saved)
        promises = []
        for call, time in calls:
            times = [slot for key, slot in saved if key == call]
            promises.append(dict(call=call, promised=time, saved=times, occupancy=occupancy[time],
                                 exclusive=times == [time] and occupancy[time] == 1))
        good = sum(p['exclusive'] for p in promises)
        cancelled = sum(r['status'] == 'cancelled' for r in rows)
        counts = [len(rows), len(saved), cancelled, len({c for c, _ in saved}), len(occupancy), good]
        require(counts == [int(n) for key, n in summary.items() if key != 'scenario'],
                case + ' summary differs from the saved appointments')
        yield CLINIC, {'scenario': case}, dict(scenario=case, booked=len(saved), cancelled=cancelled,
                                                exclusiveMatches=good, promises=promises)
    actions = {int(row['step']): row for row in source('actions.csv')}
    original, edited, applied = [int(Decimal(actions[n]['saved_usd']) * 100) for n in (0, 5, 6)]
    initial, current = applied - original, applied - edited
    require(initial == Decimal(actions[5]['delta_usd']) * 100 and
            current == Decimal(actions[6]['delta_usd']) * 100, 'Saved price change mismatch')
    require(actions[5]['decision'] == 'changed-order' and actions[6]['decision'] == 'apply'
            and int(actions[6]['received']) == 0, 'Unexpected change or receipt')
    yield ORDER, {}, dict(initialDeltaCents=initial, currentDeltaCents=current,
                          shortageByDeadline=int(actions[6]['build_short']), decision='hold_for_review')


def request(i, method, params):
    payload = dict(jsonrpc='2.0', method=method, params=params)
    if i is not None:
        payload['id'] = i
    conn = HTTPSConnection('emblelabs.com', timeout=10)
    try:
        conn.request('POST', '/api/workflow-audit', json.dumps(payload).encode(), headers={
            'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream',
            'MCP-Protocol-Version': VERSION})
        response = conn.getresponse()
        require(response.status == (202 if i is None else 200), f'{method} HTTP {response.status}')
        if i is None:
            return
        require(response.getheader('Content-Type', '').split(';')[0].lower() == 'application/json',
                'Expected a JSON response')
        data = response.read(65537)
        require(len(data) <= 65536, 'Response too large')
        rpc = json.loads(data)
        require(rpc['jsonrpc'] == '2.0' and rpc['id'] == i and 'error' not in rpc, method + ' failed')
        return rpc['result']
    finally:
        conn.close()


def compare(expected, result):
    for key, value in expected.items():
        require(key in result and json.dumps(value, sort_keys=True) == json.dumps(result[key], sort_keys=True),
                expected.get('scenario', ORDER) + ' mismatch in ' + key)


TRIALS = {
    CLINIC: 'https://github.com/emblelabs/.github/tree/561b8b815a5609304c96f84766988a25f6fbe9da/buyer-review/clinic-handover/fhir',
    ORDER: 'https://github.com/emblelabs/odoo-receipt-replay/blob/2ed741b15ff91b2896adb43e4c45cebe308ea78a/skills/odoo-supplier-confirmation/actions.csv',
}


def check_reply(name, expected, result):
    require(not result.get('isError'), name + ' failed')
    data = result['structuredContent']
    parts = result['content']
    require(len(parts) == 1 and parts[0]['type'] == 'text', 'Expected exactly one text result')
    require(json.dumps(json.loads(parts[0]['text']), sort_keys=True) == json.dumps(data, sort_keys=True),
            'Text and structured results disagree')
    compare(dict(expected, referenceTrial=TRIALS[name]), data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--offline', action='store_true', help='Only inspect the four local files')
    modes.add_argument('--self-test', action='store_true', help='Run positive and negative controls offline')
    opts = parser.parse_args()
    samples = list(expectations())
    if opts.self_test:
        for name, _, expected in samples:
            key = 'exclusiveMatches' if name == CLINIC else 'currentDeltaCents'
            good = dict(expected, referenceTrial=TRIALS[name])
            def reply(data, text=None):
                return dict(structuredContent=data, content=[dict(type='text', text=json.dumps(text or data))])
            check_reply(name, expected, reply(good))
            wrong = {**good, key: expected[key] + 1}
            for bad in (reply(wrong), reply(good, wrong), reply(dict(good, referenceTrial='wrong'))):
                try:
                    check_reply(name, expected, bad)
                except ValueError:
                    continue
                raise ValueError('An incorrect reply was accepted')
        print('PASS offline controls, six matches and 18 rejected changes')
        return
    if not opts.offline:
        info = request(1, 'initialize', dict(protocolVersion=VERSION, capabilities={},
                                            clientInfo=dict(name='emble-record-check', version='1.0.0')))
        require(info['protocolVersion'] == VERSION and info['serverInfo']['name'] == 'com.emblelabs/workflow-audit',
                'Unexpected server or protocol')
        request(None, 'notifications/initialized', {})
        tools = {tool['name']: tool for tool in request(2, 'tools/list', {})['tools']}
        for name in (CLINIC, ORDER):
            require(tools[name]['annotations']['readOnlyHint'] is True, 'Missing read-only annotation')
    for i, (name, args, expected) in enumerate(samples, start=3):
        if not opts.offline:
            result = request(i, 'tools/call', dict(name=name, arguments=args))
            check_reply(name, expected, result)
        if name == CLINIC:
            print('{scenario:9} {booked} booked, {cancelled} cancelled, {exclusiveMatches}/4 exclusive'.format(**expected))
        else:
            print('Order     USD {:.2f} before edit, USD {:.2f} after edit'.format(
                expected['initialDeltaCents'] / 100, expected['currentDeltaCents'] / 100))
    print('PASS saved records only' if opts.offline else 'PASS six public checks, supplier decision held for review')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, HTTPException) as exc:
        sys.exit('Check incomplete: ' + str(exc))
