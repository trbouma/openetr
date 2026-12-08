"""Bounded discovery of witness claims, separate from verification and control."""

import asyncio
import hashlib
import json
import secrets
from datetime import datetime, timezone
from .witness_verification import verify_witness_record

import aiohttp

MAX_RECEIPTS = 100
MAX_SUBJECTS = 200


async def query_witness_relay(relay, subject_ids, timeout):
    subscription = secrets.token_hex(8)
    events = []
    # Retain unsupported/invalid candidates for explicit assessment, not silent omission.
    async with asyncio.timeout(timeout):
        async with aiohttp.ClientSession() as session:
            async with session.ws_connect(relay, max_msg_size=262144) as socket:
                await socket.send_json(['REQ', subscription, {
                    'kinds': [1418], '#e': subject_ids, 'limit': MAX_RECEIPTS}])
                for _ in range(500):
                    message = await socket.receive()
                    if message.type != aiohttp.WSMsgType.TEXT:
                        raise ValueError('Connection closed before end of stored events')
                    frame = json.loads(message.data)
                    if not isinstance(frame, list) or len(frame) < 2 or frame[1] != subscription:
                        continue
                    if frame[0] == 'EOSE':
                        return events, False
                    if frame[0] == 'CLOSED':
                        raise ValueError('Relay refused witness query')
                    if frame[0] == 'EVENT' and len(frame) == 3:
                        events.append(frame[2])
                        if len(events) >= MAX_RECEIPTS:
                            return events, True
                return events, True


def witness_claim(event, subject_ids):
    """Recognize references only; no signature, policy, or time acceptance."""
    if not isinstance(event, dict) or event.get('kind') != 1418:
        return None
    try:
        body = json.loads(event['content'])
        if not isinstance(body, dict) or body.get('schema') != 'org.spurline.observation-receipt':
            return None
        subject_id = body.get('event_id')
        if subject_id not in subject_ids or ['e', subject_id] not in event['tags']:
            return None
        event_id = event['id']
        if not isinstance(event_id, str) or len(event_id) != 64 or any(c not in '0123456789abcdef' for c in event_id):
            return None
        return {'id': event_id, 'subject_id': subject_id,
                'signer': str(event.get('pubkey', '')),
                'version': body.get('schema_version'),
                'observed_at_ms': body.get('observed_at_ms'),
                'receipt_profile': body.get('receipt_profile', 'Classical profile claimed'),
                'status': 'Not verified', 'raw_event': event, 'sources': []}
    except (ValueError, TypeError, KeyError):
        return None


async def discover_witness_records(subjects, relays, timeout):
    ids = list(dict.fromkeys(event.id for event in subjects))
    report = {'records': [], 'sources': [], 'queried_at': datetime.now(timezone.utc).isoformat(),
              'subject_limit_reached': len(ids) > MAX_SUBJECTS, 'receipt_limit': MAX_RECEIPTS,
              'authorization': 'Not evaluated', 'time_policy': 'Not evaluated'}
    if not ids:
        return report
    ids = ids[:MAX_SUBJECTS]
    semaphore = asyncio.Semaphore(4)

    async def retrieve(relay):
        async with semaphore:
            try:
                events, limited = await query_witness_relay(relay, ids, min(timeout, 8))
                return relay, events, {'relay': relay, 'status': 'Limit reached' if limited else 'Completed'}
            except (TimeoutError, aiohttp.ClientError, ValueError):
                return relay, [], {'relay': relay, 'status': 'Unavailable or incomplete'}

    merged = {}
    for relay, events, source in await asyncio.gather(*(
            retrieve(url.strip()) for url in dict.fromkeys(relays.split(',')) if url.strip())):
        report['sources'].append(source)
        for event in events:
            claim = witness_claim(event, ids)
            if claim is None:
                continue
            # Exact duplicate copies merge; conflicting signed bytes remain visible.
            fingerprint = hashlib.sha256(json.dumps(event, sort_keys=True).encode()).hexdigest()
            item = merged.setdefault(fingerprint, claim)
            if relay not in item['sources']:
                item['sources'].append(relay)
    report['records'] = list(merged.values())
    subject_data = {event.id: event.data() for event in subjects if hasattr(event, 'data')}
    def assess():
        for record in report['records']:
            record.update(verify_witness_record(record['raw_event'], subject_data.get(record['subject_id'])))
    await asyncio.to_thread(assess)
    return report
