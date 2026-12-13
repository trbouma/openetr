import hashlib
import asyncio
import json
import os
import unittest
from unittest.mock import patch, AsyncMock

from stroma import Event, Keys, sign_pq_event
from stroma.pq import PQBackend
from openetr.services.witness_verification import verify_witness_record, CLASSICAL
from openetr.services.witness_records import discover_witness_records


def sign(fields, backend=None):
    if backend:
        pair = backend.generate_signing_keypair()
        return sign_pq_event(fields, public_key=pair.public_key.hex(),
                             secret_key=pair.secret_key, backend=backend)
    event = Event(**fields)
    event.sign(Keys(priv_k='11' * 32))
    return event.data()


def legacy_sign(fields, backend):
    keys = Keys(priv_k='11' * 32)
    if backend:
        pair = backend.generate_signing_keypair()
        public = pair.public_key.hex()
        if backend.algorithm != 'ML-DSA-44':
            fields['tags'].append(['alg', backend.algorithm])
    else:
        public = keys.public_key_hex()
    event = Event(pub_key=public, **fields)
    message = bytes.fromhex(event.calculate_id())
    event.sig = (backend.sign(message, pair.secret_key, context=b'') if backend
                 else keys.private_key.sign_schnorr(message)).hex()
    return event.data()


def fixture(version=3, subject_backend=None, receipt_backend=None, mode='system', legacy=False):
    issue = legacy_sign if legacy else sign
    subject = issue(dict(kind=1415, content='subject', tags=[], created_at=100), subject_backend)
    service = Keys(priv_k='11' * 32).public_key_hex()
    profile = lambda backend: f'nostr-{backend.algorithm.lower()}-event-id-v1' if backend else CLASSICAL
    body = dict(schema='org.spurline.observation-receipt', schema_version=version,
                subject_profile=profile(subject_backend), event_id=subject['id'],
                signed_event_digest=hashlib.sha256(b'spurline.observed-signed-event.v1\x00' +
                    bytes.fromhex(subject['id']) + bytes.fromhex(subject['sig'])).hexdigest(),
                observed_at_ms=101000, issued_at_ms=102000,
                clock_uncertainty_ms=10 if mode == 'bounded' else None,
                validation='event-id-and-signature', observation_mode='live',
                witness_policy_digest='a' * 64, authorization_event_id='b' * 64)
    if version in (2, 3):
        body.update(clock_accuracy='unspecified', clock_basis='system-clock' if version == 3 else 'ntp-synchronized-system-clock')
    if version in (4, 5):
        body.update(receipt_profile=profile(receipt_backend), witness_service_pubkey=service, clock_mode=mode)
    tags = [['e', subject['id']], ['p', subject['pubkey']], ['k', '1415'],
            ['t', f'spurline-observation-receipt-v{version}']]
    if subject_backend and not legacy:
        tags[1][1] = subject_backend.algorithm + '~' + subject['pubkey']
    if version == 5 and legacy:
        tags.append(['alg', 'schnorr'])
    return issue(dict(kind=1418, created_at=102, tags=tags,
                     content=json.dumps(body, sort_keys=True, separators=(',', ':'))), receipt_backend), subject


class WitnessVerificationTests(unittest.TestCase):
    def test_legacy_tagged_schnorr(self):
        receipt, subject = fixture(5, legacy=True)
        result = verify_witness_record(receipt, subject)
        self.assertEqual(result['status'], 'Signatures and binding valid', result)
        self.assertIn('Legacy', result['detail'])
        receipt['tags'].pop()
        self.assertEqual(verify_witness_record(receipt, subject)['status'], 'Invalid')

    @unittest.skipUnless(os.getenv('OPENETR_TEST_LIBOQS_PATH'), 'Native liboqs not configured')
    def test_slh_128s_receipt_and_author_binding(self):
        path = os.environ['OPENETR_TEST_LIBOQS_PATH']
        slh = PQBackend(path, algorithm='SLH-DSA-SHA2-128s')
        for backend in (None, slh):
            receipt, subject = fixture(4, backend, slh)
            self.assertEqual(len(receipt['pubkey']), 66)
            self.assertTrue(receipt['pubkey'].startswith('00'))
            self.assertEqual(receipt['tags'][-1], ['alg', slh.algorithm])
            with patch.dict(os.environ, {'OPENETR_LIBOQS_PATH': path}), patch(
                    'openetr.services.witness_records.query_witness_relay',
                    AsyncMock(return_value=([receipt], False))):
                report = asyncio.run(discover_witness_records([Event.load(subject)], 'wss://example.org', 1))
            self.assertEqual(report['records'][0]['status'], 'Signatures and binding valid')
            for bad in [dict(pubkey='01' + receipt['pubkey'][2:]), dict(sig='00' * 7856)]:
                self.assertEqual(verify_witness_record({**receipt, **bad}, subject, pq_backend=slh)['status'], 'Invalid')
        receipt, subject = fixture(5, slh)
        for prefix in ('', 'SLH-DSA-SHA2-128f~'):
            receipt['tags'][1][1] = prefix + subject['pubkey']
            bad = sign({k: receipt[k] for k in ('kind', 'created_at', 'tags', 'content')})
            result = verify_witness_record(bad, subject, pq_backend=slh)
            self.assertEqual(result['status'], 'Invalid')
            self.assertIn('tags', result['detail'])

    @unittest.skipUnless(os.getenv('OPENETR_TEST_LIBOQS_PATH'), 'Native liboqs not configured')
    def test_legacy_pq_wire_forms(self):
        path = os.environ['OPENETR_TEST_LIBOQS_PATH']
        ml = PQBackend(path)
        slh = PQBackend(path, algorithm='SLH-DSA-SHA2-128f')
        for signer, author in [(ml, None), (slh, ml), (ml, slh), (None, slh)]:
            receipt, subject = fixture(4 if signer else 5, author, signer, legacy=True)
            result = verify_witness_record(receipt, subject, pq_backend=ml)
            self.assertEqual(result['status'], 'Signatures and binding valid', result)
            self.assertIn('Legacy', result['detail'])
            receipt['sig'] = '0' * len(receipt['sig'])
            self.assertEqual(verify_witness_record(receipt, subject, pq_backend=ml)['status'], 'Invalid')

    def test_discovery_assesses_receipt_using_exact_subject(self):
        receipt, subject = fixture()
        with patch('openetr.services.witness_records.query_witness_relay',
                   AsyncMock(return_value=([receipt], False))):
            report = asyncio.run(discover_witness_records([Event.load(subject)], 'wss://example.org', 1))
        self.assertEqual(report['records'][0]['status'], 'Signatures and binding valid')
        self.assertEqual(report['records'][0]['authorization'], 'Not evaluated')

    def test_classical_profiles(self):
        for version, mode in [(1, 'bounded'), (2, 'operational'), (3, 'system'), (5, 'system')]:
            with self.subTest(version=version):
                result = verify_witness_record(*fixture(version, mode=mode))
                self.assertEqual(result['status'], 'Signatures and binding valid', result)
                self.assertEqual(result['authorization'], 'Not evaluated')
                self.assertEqual(result['time_policy'], 'Not evaluated')

    def test_tampered_subject_and_receipt(self):
        receipt, subject = fixture()
        self.assertEqual(verify_witness_record({**receipt, 'sig': '00' * 64}, subject)['status'], 'Invalid')
        self.assertEqual(verify_witness_record(receipt, {**subject, 'content': 'changed'})['status'], 'Invalid')
        self.assertEqual(verify_witness_record(receipt, None)['status'], 'Incomplete')

    def test_resigned_bad_bindings_and_profiles(self):
        receipt, subject = fixture()
        for field, value in [('signed_event_digest', '00' * 32), ('subject_profile', 'wrong'),
                             ('observed_at_ms', True), ('issued_at_ms', 0),
                             ('clock_uncertainty_ms', 0), ('extra', 'field')]:
            with self.subTest(field=field):
                body = {**json.loads(receipt['content']), field: value}
                bad = sign(dict(kind=1418, created_at=102, tags=receipt['tags'],
                    content=json.dumps(body, sort_keys=True, separators=(',', ':'))))
                self.assertEqual(verify_witness_record(bad, subject)['status'], 'Invalid')
        body = {**json.loads(receipt['content']), 'schema_version': 99}
        self.assertEqual(verify_witness_record({**receipt, 'content': json.dumps(body)}, subject)['status'], 'Unsupported')

    @unittest.skipUnless(os.getenv('OPENETR_TEST_LIBOQS_PATH'), 'Native liboqs not configured')
    def test_native_cross_algorithm_matrix(self):
        path = os.environ['OPENETR_TEST_LIBOQS_PATH']
        backends = [None, PQBackend(path), PQBackend(path, algorithm='SLH-DSA-SHA2-128f')]
        for subject_backend in backends:
            for receipt_backend in backends:
                for mode in ('bounded', 'operational', 'system'):
                    version = 4 if receipt_backend else 5 if subject_backend else {'bounded': 1, 'operational': 2, 'system': 3}[mode]
                    with self.subTest(subject=subject_backend, signer=receipt_backend, mode=mode):
                        receipt, subject = fixture(version, subject_backend, receipt_backend, mode)
                        result = verify_witness_record(receipt, subject, pq_backend=backends[1])
                        self.assertEqual(result['status'], 'Signatures and binding valid', result)
                        if subject_backend or receipt_backend:
                            with patch.dict(os.environ, {'OPENETR_LIBOQS_PATH': ''}):
                                self.assertEqual(verify_witness_record(receipt, subject)['status'], 'Unsupported')
                            with patch.dict(os.environ, {'OPENETR_LIBOQS_PATH': path}):
                                self.assertEqual(verify_witness_record(receipt, subject)['status'], 'Signatures and binding valid')
                            with patch.dict(os.environ, {'OPENETR_LIBOQS_PATH': '/nonexistent/liboqs.so'}):
                                self.assertEqual(verify_witness_record(receipt, subject)['status'], 'Unsupported')
