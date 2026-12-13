"""Receipt semantics around Stroma cryptography; no authority or clock trust."""

import hashlib
import json
import os
from functools import lru_cache

from coincurve import PublicKeyXOnly
from stroma import Event, validate_signed_event
from stroma.event_algorithms import ALGORITHMS, select_algorithm
from stroma.pq import PQBackend

CLASSICAL = 'nostr-schnorr-secp256k1-v1'
MAX_INTEGER = 2**53 - 1


@lru_cache(maxsize=4)
def _backend(path, algorithm):
    return PQBackend(path, algorithm=algorithm)


class UnsupportedReceipt(ValueError):
    pass


def _legacy_algorithm(key, tags):
    """Recognize only the three retired wire forms, never retry a bad signature."""
    if not isinstance(key, str) or not isinstance(tags, list) or any(
            not isinstance(tag, list) or not all(isinstance(v, str) for v in tag)
            for tag in tags):
        return None
    declarations = [tag for tag in tags if tag and tag[0] == 'alg']
    if not declarations and len(key) == 2624:
        return 'ML-DSA-44'
    if len(key) == 64 and len(declarations) == 1 and len(declarations[0]) == 2:
        name = declarations[0][1]
        if name in ALGORITHMS and ALGORITHMS[name].public_bytes == 32:
            return name
    return None


def _verify_legacy(event, algorithm, backend):
    # The marker and alg tags participate in the ID. Never insert or remove them.
    for field, maximum in [('kind', 65535), ('created_at', 2**63 - 1)]:
        value = event[field]
        _require(isinstance(value, int) and not isinstance(value, bool)
                 and 0 <= value <= maximum, 'Invalid legacy event integer')
    _require(isinstance(event['content'], str), 'Invalid legacy event content')
    profile = ALGORITHMS[algorithm]
    for field, size in [('pubkey', profile.public_bytes), ('sig', profile.signature_bytes)]:
        value = event[field]
        _require(isinstance(value, str) and len(value) == size * 2
                 and all(c in '0123456789abcdef' for c in value), 'Invalid legacy encoding')
    _require(Event.load(event).calculate_id() == event['id'], 'Legacy event ID mismatch')
    key, sig, message = (bytes.fromhex(event[k]) for k in ('pubkey', 'sig', 'id'))
    if algorithm == 'schnorr':
        valid = PublicKeyXOnly(key).verify(sig, message)
    else:
        signer = backend if backend.algorithm == algorithm else backend.for_algorithm(algorithm)
        valid = signer.verify(message, sig, key, context=b'')
    _require(valid, 'Invalid legacy signature')


def _verify(event, backend):
    legacy = _legacy_algorithm(event.get('pubkey'), event.get('tags'))
    algorithm = legacy or select_algorithm(event.get('pubkey'), event.get('tags'))
    if algorithm != 'schnorr' and backend is None:
        path = os.getenv('OPENETR_LIBOQS_PATH', '').strip()
        if not path:
            raise UnsupportedReceipt('PQ verification requires OPENETR_LIBOQS_PATH')
        try:
            backend = _backend(path, algorithm)
        except (OSError, ValueError, RuntimeError):
            raise UnsupportedReceipt('Configured PQ backend is unavailable') from None
    if legacy:
        _verify_legacy(event, algorithm, backend)
        return algorithm, True
    return validate_signed_event(event, pq_backend=backend), False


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
        receipt_algorithm, old_receipt = _verify(receipt, pq_backend)
        subject_algorithm, old_subject = _verify(subject, pq_backend)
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
        key = subject['pubkey']
        author = key if subject_algorithm == 'schnorr' else f'{subject_algorithm}~{key}'
        tags = [['e', subject['id']], ['p', author], ['k', str(subject['kind'])],
                ['t', f'spurline-observation-receipt-v{version}']]
        if version == 4 and not (old_receipt and receipt_algorithm == 'ML-DSA-44'):
            tags.append(['alg', receipt_algorithm])
        if version == 5 and old_receipt:
            tags.append(['alg', 'schnorr'])
        bare_tags = [tags[0], ['p', key], *tags[2:]]
        # Older Spurline used bare references before marked keys existed.
        bare_pq = author != key and len(key) != 66 and receipt['tags'] == bare_tags
        _require(receipt['tags'] == tags or bare_pq, 'Receipt tags do not match subject and profile')
        legacy = old_receipt or old_subject or (bare_pq and subject_algorithm != 'ML-DSA-44')
        result.update(status='Signatures and binding valid',
                      detail=('Legacy encoding: both signatures and exact subject binding verified.'
                              if legacy else 'Stroma verified both signatures; receipt profile and exact subject binding checked.'))
    except UnsupportedReceipt as exc:
        result.update(status='Unsupported', detail=str(exc))
    except (ValueError, TypeError, KeyError, RuntimeError) as exc:
        result['detail'] = str(exc)
    return result
