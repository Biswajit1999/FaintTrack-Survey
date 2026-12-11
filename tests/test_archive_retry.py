import unittest
from unittest.mock import patch, MagicMock
from urllib.error import HTTPError
from ztf_archive import read_bounded
class RetryTests(unittest.TestCase):
    @patch('ztf_archive.time.sleep')
    @patch('ztf_archive.urlopen')
    def test_transient(self, call, sleep):
        response=MagicMock();response.__enter__.return_value.read.return_value=b'ok'
        call.side_effect=[HTTPError('https://example.org',503,'temporary',None,None),response]
        self.assertEqual(read_bounded('https://example.org'),b'ok')
        self.assertEqual(call.call_count,2)
    @patch('ztf_archive.urlopen')
    def test_permanent(self,call):
        call.side_effect=HTTPError('https://example.org',404,'missing',None,None)
        with self.assertRaises(HTTPError):read_bounded('https://example.org')
        self.assertEqual(call.call_count,1)
