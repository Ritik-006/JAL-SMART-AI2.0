import unittest
from jal_smart import create_app
class TestAPI(unittest.TestCase):
 def setUp(self):
  self.app=create_app();self.client=self.app.test_client()
 def test_health(self):self.assertEqual(self.client.get("/api/health").status_code,200)
 def test_schemes(self):self.assertGreater(len(self.client.get("/api/schemes").json["items"]),0)
if __name__=="__main__":unittest.main()
