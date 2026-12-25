import unittest
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient
from backend import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        app.active_chains.clear()
        self.addCleanup(app.active_chains.clear)
        self.client = TestClient(app.app)
        self.addCleanup(self.client.close)
        factory = patch.object(app, 'build_rag_chain')
        self.build = factory.start()
        self.addCleanup(factory.stop)

    def test_invalid_requests_do_not_contact_providers(self):
        for endpoint, body, status in [
            ('initialize', {'video_id': ''}, 400),
            ('chat', {'video_id': 'abc', 'question': ''}, 400),
            ('chat', {'video_id': 'abc'}, 422),
        ]:
            with self.subTest(body=body):
                response = self.client.post('/api/' + endpoint, json=body)
                self.assertEqual(response.status_code, status)
        self.build.assert_not_called()

    def test_reuses_initialized_chain(self):
        for _ in range(2):
            response = self.client.post('/api/initialize', json={'video_id': 'abc'})
            self.assertEqual(response.json()['status'], 'success')
        self.build.assert_called_once_with('abc')

    def test_auto_initializes_each_video_separately(self):
        for video in ['abc', 'xyz', 'abc']:
            chain = app.active_chains.get(video)
            if chain is None:
                chain = Mock()
                self.build.return_value = chain
            chain.invoke.return_value = video
            response = self.client.post('/api/chat', json={'video_id': video, 'question': 'Topic?'})
            self.assertEqual(response.json(), {'answer': video})
            chain.invoke.assert_called_with('Topic?')
        self.assertEqual(self.build.call_count, 2)

    def test_failed_initialization_can_be_retried(self):
        self.build.side_effect = [ValueError('No captions'), Mock()]
        for status in [500, 200]:
            response = self.client.post('/api/initialize', json={'video_id': 'abc'})
            self.assertEqual(response.status_code, status)
