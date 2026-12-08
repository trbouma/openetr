import asyncio
import base64
import os
import unittest
from unittest.mock import AsyncMock, patch

from fastapi import Request
from app import main


class PublicWitnessRecordsTests(unittest.TestCase):
    def test_qr_lookup_renders_witness_results_without_login(self):
        digest = 'a' * 64
        compact = base64.urlsafe_b64encode(bytes.fromhex(digest)).decode().rstrip('=')
        for reference in (digest, compact):
            for status in ('Signatures and binding valid', 'Unsupported', 'Invalid', None):
                with self.subTest(reference=reference, status=status):
                    records = [] if status is None else [{
                        'id': 'b' * 64, 'subject_id': 'c' * 64, 'status': status,
                        'detail': 'Fixture assessment', 'receipt_profile': 'nostr-ml-dsa-44-event-id-v1',
                        'version': 4, 'observed_at_ms': 1800000000000,
                        'sources': ['wss://spurline.safebox.dev'], 'raw_event': {}}]
                    context = {'no_events': True, 'witness_records': {
                        'records': records, 'sources': [{'relay': 'wss://spurline.safebox.dev',
                            'status': 'Completed'}], 'queried_at': '2026-12-08T00:00:00Z',
                        'receipt_limit': 100, 'subject_limit_reached': False}}
                    request = Request({'type': 'http', 'method': 'GET',
                        'path': '/etr/' + reference, 'headers': [], 'session': {},
                        'scheme': 'http', 'server': ('localhost', 8000), 'query_string': b''})
                    with patch.dict(os.environ, {
                        'OPENETR_QUERY_RELAYS': 'wss://spurline.safebox.dev',
                        'OPENETR_QUERY_RELAYS_FILE': ''}), \
                        patch.object(main, 'validate_relays', AsyncMock(return_value='wss://spurline.safebox.dev')), \
                        patch.object(main, 'build_query_etr_result', AsyncMock(return_value=context)) as query, \
                        patch.object(main, 'enrich_query_controller_profile_for_identity', AsyncMock()), \
                        patch.object(main, 'blossom_media_preview_for_digest', AsyncMock(return_value=None)), \
                        patch.object(main, 'get_available_profiles', AsyncMock(return_value=[])), \
                        patch.object(main, 'qr_context_for_digest', return_value={}):
                        response = asyncio.run(main.public_etr_lookup(request, reference,
                            qr_encoding=None, identity={'logged_in': False, 'pubkey_hex': None}))
                    html = response.body.decode()
                    self.assertIn('Witness records', html)
                    self.assertIn('wss://spurline.safebox.dev', html)
                    self.assertIn('have not been evaluated', html)
                    self.assertIn(status or 'No matching witness records were returned', html)
                    self.assertEqual(query.call_args.kwargs['digest'], digest)
                    self.assertEqual(query.call_args.kwargs['relays'], 'wss://spurline.safebox.dev')
