"""Offline QMS evidence classifier. No network, secrets or wallet operations."""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

EXPECTED_CHAIN_ID = 19480
RPC_SOURCE = 'https://rpc.testnet.qms.finance'
EXPLORER_SOURCE = 'https://testnet.qmsscan.io/api?module=block&action=eth_block_number'
MAX_AGE_SECONDS = 120

def timestamp(value):
    parsed = dt.datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError('timestamp must include timezone')
    return parsed

def inspect(data):
    rpc = data.get('rpc', {})
    http = rpc.get('http_status')
    chain = None
    status = 'unavailable'
    if http == 200:
        try:
            v = rpc.get('chain_id')
            if isinstance(v, bool) or not isinstance(v, (int, str)):
                raise ValueError('invalid chain ID')
            chain = int(v, 16) if isinstance(v, str) and v.lower().startswith('0x') else int(v)
            if chain < 0:
                raise ValueError('negative chain ID')
            status = 'available'
        except (ValueError, TypeError):
            chain = None
            status = 'invalid_response'
    identity = 'unverified' if chain is None else ('verified' if chain == EXPECTED_CHAIN_ID else 'mismatch')
    exp = {'source': EXPLORER_SOURCE, 'status': 'invalid_evidence', 'height_delta': None,
           'age_seconds': None, 'interval_seconds': None}
    try:
        samples = data['explorer_samples']
        if len(samples) != 2:
            raise ValueError('exactly two samples required')
        first, last = samples
        if any(s['http_status'] != 200 or type(s['height']) is not int or s['height'] < 0 for s in samples):
            raise ValueError('invalid height or HTTP status')
        interval = (timestamp(last['utc']) - timestamp(first['utc'])).total_seconds()
        age = (timestamp(data['evaluated_at']) - timestamp(last['utc'])).total_seconds()
        if interval <= 0 or age < 0:
            raise ValueError('invalid time ordering')
        delta = last['height'] - first['height']
        exp.update(height_delta=delta, interval_seconds=interval, age_seconds=age,
                   first_height=first['height'], last_height=last['height'])
        if age > MAX_AGE_SECONDS:
            exp['status'] = 'stale_evidence'
        elif delta > 0:
            exp['status'] = 'progressing'
        elif delta == 0:
            exp['status'] = 'no_progress_observed'
        else:
            exp['status'] = 'height_regressed'
    except (KeyError, ValueError, TypeError, OverflowError):
        pass
    if identity == 'mismatch':
        finding = 'chain_mismatch'
    elif exp['status'] == 'progressing':
        finding = ('chain_verified_explorer_progress_observed' if identity == 'verified'
                   else 'explorer_progress_observed_chain_identity_unverified')
    else:
        finding = exp['status']
    return {
        'schema_version': 1,
        'mode': 'offline_fixture',
        'evaluated_at': data.get('evaluated_at'),
        'chain_identity': {'expected_chain_id': EXPECTED_CHAIN_ID,
                           'verified_chain_id': chain if identity == 'verified' else None,
                           'reported_chain_id': chain, 'status': identity},
        'rpc': {'source': RPC_SOURCE, 'status': status, 'http_status': http},
        'explorer': exp,
        'finding': finding,
        'limitations': ['Explorer head observations are not proof of chain identity, consensus finality, uptime or network-wide health.',
                        'An observed 403 indicates unavailable direct RPC access from that client, not chain outage.',
                        'No progress over one sampling interval is not proof of outage.',
                        'Historical evaluation time is not a live check.']
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('fixture', nargs='?', default=str(Path(__file__).with_name('captured_observation.json')), help='JSON input path or - for stdin')
    args = parser.parse_args()
    try:
        data = json.load(sys.stdin) if args.fixture == '-' else json.loads(Path(args.fixture).read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            raise ValueError('expected JSON object')
        print(json.dumps(inspect(data), indent=2))
    except (ValueError, TypeError, OSError, AttributeError) as exc:
        print(json.dumps({'error': 'invalid fixture', 'detail': str(exc)}), file=sys.stderr)
        return 2
    return 0
if __name__ == '__main__':
    sys.exit(main())
