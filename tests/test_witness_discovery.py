import json
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from aiohttp import web
from jinja2 import Environment, FileSystemLoader, select_autoescape

from openetr.services.witness_records import discover_witness_records, query_witness_relay, witness_claim


def receipt(version=4):
    return {'id': 'b' * 64, 'kind': 1418, 'pubkey': '12' * 1312,
            'tags': [['e', 'a' * 64]], 'content': json.dumps({
                'schema': 'org.spurline.observation-receipt', 'schema_version': version,
                'event_id': 'a' * 64, 'receipt_profile': 'nostr-ml-dsa-44-event-id-v1',
                'observed_at_ms': 1800000000000})}


class WitnessDiscoveryTests(unittest.IsolatedAsyncioTestCase):
    async def test_merge_sources_and_partial_failure(self):
        async def query(url, ids, timeout):
            self.assertEqual(ids, ['a' * 64])
            if url.endswith('failed'):
                raise TimeoutError()
            return [receipt(), receipt()], url.endswith('limited')
        with patch('openetr.services.witness_records.query_witness_relay', side_effect=query):
            result = await discover_witness_records([SimpleNamespace(id='a' * 64)],
                'wss://first,wss://limited,wss://failed', 5)
        self.assertEqual(len(result['records']), 1)
        self.assertEqual(result['records'][0]['sources'], ['wss://first', 'wss://limited'])
        self.assertEqual(result['records'][0]['status'], 'Not verified')
        self.assertEqual(result['sources'][1]['status'], 'Limit reached')
        self.assertEqual(result['sources'][2]['status'], 'Unavailable or incomplete')
        self.assertEqual(result['authorization'], 'Not evaluated')

    async def test_no_subjects_no_network(self):
        with patch('openetr.services.witness_records.query_witness_relay', new_callable=AsyncMock) as query:
            result = await discover_witness_records([], 'wss://example.org', 1)
            query.assert_not_called()
        self.assertEqual(result['records'], [])

    async def test_raw_pq_discovery_and_eose(self):
        async def relay(request):
            socket = web.WebSocketResponse()
            await socket.prepare(request)
            frame = await socket.receive_json()
            self.assertEqual(frame[2], {'kinds': [1418], '#e': ['a' * 64], 'limit': 100})
            await socket.send_json(['EVENT', 'unrelated', receipt()])
            await socket.send_json(['EVENT', frame[1], receipt()])
            await socket.send_json(['EOSE', frame[1]])
            await socket.close()
            return socket
        app = web.Application()
        app.router.add_get('/', relay)
        runner = web.AppRunner(app)
        await runner.setup()
        try:
            site = web.TCPSite(runner, '127.0.0.1', 0)
            await site.start()
            port = site._server.sockets[0].getsockname()[1]
            records, limited = await query_witness_relay(f'ws://127.0.0.1:{port}/', ['a' * 64], 1)
            self.assertEqual(records, [receipt()])
            self.assertFalse(limited)
        finally:
            await runner.cleanup()

    def test_untrusted_claims_are_never_verified(self):
        for version in (1, 2, 3, 4, 5, 999):
            self.assertEqual(witness_claim(receipt(version), ['a' * 64])['status'], 'Not verified')
        for value in (None, {}, {'kind': 1418, 'content': 'null'},
                      {**receipt(), 'tags': [['e', 'c' * 64]]}):
            self.assertIsNone(witness_claim(value, ['a' * 64]))

    async def test_template_escapes_claimed_values(self):
        env = Environment(loader=FileSystemLoader('app/templates'), autoescape=select_autoescape())
        item = witness_claim(receipt(), ['a' * 64])
        item['receipt_profile'] = '<script>alert(1)</script>'
        html = env.get_template('witness_records.html').render(query={'witness_records': {
            'records': [item], 'sources': [], 'receipt_limit': 100}})
        self.assertNotIn('<script>', html)
        self.assertIn('Not verified', html)
        self.assertIn('do not change the control result', html)
