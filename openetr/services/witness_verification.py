"""Receipt semantics around Stroma cryptography; no authority or clock trust."""

import hashlib
import json
import os
from functools import lru_cache

from stroma import validate_signed_event
from stroma.event_algorithms import select_algorithm
from stroma.pq import PQBackend

CLASSICAL = 'nostr-schnorr-secp256k1-v1'
MAX_INTEGER = 2**53 - 1


@lru_cache(maxsize=4)
def _backend(path, algorithm):
    return PQBackend(path, algorithm=algorithm)


class UnsupportedReceipt(ValueError):
    pass


def _verify(event, backend):
    algorithm = select_algorithm(event.get('pubkey'), event.get('tags'))
    if algorithm != 'schnorr' and backend is None:
        path = os.getenv('OPENETR_LIBOQS_PATH', '').strip()
        if not path:
            raise UnsupportedReceipt('PQ verification requires OPENETR_LIBOQS_PATH')
        try:
            backend = _backend(path, algorithm)
        except (OSError, ValueError, RuntimeError):
            raise UnsupportedReceipt('Configured PQ backend is unavailable') from None
    return validate_signed_event(event, pq_backend=backend)


def _profile(algorithm):
    return CLASSICAL if algorithm == 'schnorr' else f'nostr-{algorithm.lower()}-event-id-v1'


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_witness_record(receipt, subject, *, pq_backend=None):
    """Return separate cryptographic/binding and unevaluated trust dimensions."""
    result = {'status': 'Invalid', 'detail': '', 'authorization': 'Not evaluated',
              'authority': 'Not evaluated', 'time_policy': 'Not evaluated'}
    try:
        body = json.loads(receipt['content'])
        _require(isinstance(body, dict), 'Receipt body must be an object')
        version = body.get('schema_version')
        if type(version) is not int or version not in (1, 2, 3, 4, 5):
            raise UnsupportedReceipt('Unsupported receipt version')
        if subject is None:
            result.update(status='Incomplete', detail='Exact subject event is unavailable')
            return result
        receipt_algorithm = _verify(receipt, pq_backend)
        subject_algorithm = _verify(subject, pq_backend)
        _require(subject['created_at'] <= MAX_INTEGER, 'Subject time exceeds receipt profile range')
        fields = {'schema', 'schema_version', 'subject_profile', 'event_id',
                  'signed_event_digest', 'observed_at_ms', 'issued_at_ms',
                  'clock_uncertainty_ms', 'validation', 'observation_mode',
                  'witness_policy_digest', 'authorization_event_id'}
        if version in (2, 3):
            fields |= {'clock_accuracy', 'clock_basis'}
        if version in (4, 5):
            fields |= {'receipt_profile', 'witness_service_pubkey', 'clock_mode'}
        _require(set(body) == fields and json.dumps(body, sort_keys=True, separators=(',', ':'),
                 ensure_ascii=False) == receipt['content'], 'Noncanonical receipt content or unexpected fields')
        _require(body['schema'] == 'org.spurline.observation-receipt'
                 and receipt['kind'] == 1418 and subject['kind'] != 1418,
                 'Invalid receipt schema or subject kind')
        _require(body['subject_profile'] == _profile(subject_algorithm)
                 and body['validation'] == 'event-id-and-signature'
                 and body['observation_mode'] in ('live', 'backfill'), 'Invalid subject profile')
        if version <= 3:
            _require(receipt_algorithm == subject_algorithm == 'schnorr', 'Legacy receipts require classical signatures')
        else:
            _require(body['receipt_profile'] == _profile(receipt_algorithm), 'Receipt signing profile mismatch')
            public = body['witness_service_pubkey']
            _require(isinstance(public, str) and len(public) == 64
                     and all(c in '0123456789abcdef' for c in public), 'Invalid service public key')
            _require((version == 4 and receipt_algorithm != 'schnorr') or
                     (version == 5 and receipt_algorithm == 'schnorr' and public == receipt['pubkey']),
                     'Receipt signer does not match version or service binding')
        for field in ('observed_at_ms', 'issued_at_ms'):
            _require(type(body[field]) is int and 0 <= body[field] <= MAX_INTEGER, 'Invalid receipt time')
        _require(body['observed_at_ms'] <= body['issued_at_ms']
                 and receipt['created_at'] == body['issued_at_ms'] // 1000, 'Inconsistent receipt times')
        mode = body.get('clock_mode', {1: 'bounded', 2: 'operational', 3: 'system'}.get(version))
        _require(mode in ('bounded', 'operational', 'system'), 'Invalid clock mode')
        uncertainty = body['clock_uncertainty_ms']
        if mode == 'bounded':
            _require(type(uncertainty) is int and 0 <= uncertainty
                     and body['observed_at_ms'] + uncertainty <= MAX_INTEGER, 'Invalid clock uncertainty')
        else:
            _require(uncertainty is None, 'Clock uncertainty must be unspecified')
        if version in (2, 3):
            _require(body['clock_accuracy'] == 'unspecified' and body['clock_basis'] ==
                     ('system-clock' if version == 3 else 'ntp-synchronized-system-clock'), 'Invalid clock declarations')
        for field in ('witness_policy_digest', 'authorization_event_id'):
            value = body[field]
            _require(isinstance(value, str) and len(value) == 64
                     and all(c in '0123456789abcdef' for c in value), 'Invalid evidence reference')
        digest = hashlib.sha256(b'spurline.observed-signed-event.v1\x00' +
                                bytes.fromhex(subject['id']) + bytes.fromhex(subject['sig'])).hexdigest()
        _require(body['event_id'] == subject['id'] and body['signed_event_digest'] == digest,
                 'Receipt does not bind the exact signed subject')
        tags = [['e', subject['id']], ['p', subject['pubkey']], ['k', str(subject['kind'])],
                ['t', f'spurline-observation-receipt-v{version}']]
        if version == 5 or (version == 4 and (receipt_algorithm != 'ML-DSA-44'
                or ['alg', receipt_algorithm] in receipt['tags'])):
            tags.append(['alg', receipt_algorithm])
        _require(receipt['tags'] == tags, 'Receipt tags do not match subject and profile')
        result.update(status='Signatures and binding valid',
                      detail='Stroma verified both signatures; receipt profile and exact subject binding checked.')
    except UnsupportedReceipt as exc:
        result.update(status='Unsupported', detail=str(exc))
    except (ValueError, TypeError, KeyError, RuntimeError) as exc:
        result['detail'] = str(exc)
    return result
