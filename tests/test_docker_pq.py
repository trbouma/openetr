"""Static deployment guards; an actual image build runs on the target host."""
from pathlib import Path
import unittest

import yaml


ROOT = Path(__file__).parents[1]


class DockerPQTests(unittest.TestCase):
    def test_compose_preserves_bundled_library_default(self):
        compose = yaml.safe_load((ROOT / 'docker-compose.yaml').read_text())
        self.assertEqual(compose['services']['web']['environment']['OPENETR_LIBOQS_PATH'],
                         '${OPENETR_LIBOQS_PATH:-/opt/liboqs/lib/liboqs.so}')

    def test_native_profiles_and_runtime_smoke_check(self):
        dockerfile = (ROOT / 'app/Dockerfile').read_text()
        self.assertIn('ARG LIBOQS_REF=5a1a854b0dc9f2141bdc771c555ee60c37950183', dockerfile)
        self.assertIn('COPY --from=pq-builder /opt/liboqs /opt/liboqs', dockerfile)
        self.assertIn('OPENETR_LIBOQS_PATH=/opt/liboqs/lib/liboqs.so', dockerfile)
        for profile in ('44', '65', '87'):
            self.assertIn('SIG_ml_dsa_' + profile, dockerfile)
        for hash_name in ('sha2', 'shake'):
            for parameter in ('128s', '128f', '192s', '192f', '256s', '256f'):
                self.assertIn(f'SIG_slh_dsa_pure_{hash_name}_{parameter}', dockerfile)
        runtime = dockerfile.split('AS runtime', 1)[1]
        self.assertIn('libssl3', runtime)
        self.assertNotIn('build-essential', runtime)
        self.assertIn('PQBackend(', runtime.split('USER openetr', 1)[1])
